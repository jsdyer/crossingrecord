import {junctionMap} from './junction-map.mjs';
import { el, put, setOptions, showLink, start, table } from './ui.mjs';
import { periods, junctionsMatching, comparisonBars } from './model.mjs';
start(edition => {
  const initial = new URLSearchParams(location.search);
  const areas = edition.areas || {};
  const areaKey = Object.hasOwn(areas, initial.get('municipality')) ? initial.get('municipality') : 'langley';
  for (const [key, area] of Object.entries(areas)) el('municipality').add(new Option(area.name, key));
  el('municipality').value = areaKey;
  el('municipality').addEventListener('change', () => {
    const url = new URL(location.href);
    url.search = '';
    if (el('municipality').value !== 'langley') url.searchParams.set('municipality', el('municipality').value);
    location.assign(url);
  });
  const secondary = areas[areaKey];
  const data = secondary ? {...edition, ...secondary, projects:{}, projectProfiles:{}, projectArchive:{}} : edition;
  const withCoordinates = Object.keys(data.locations || {}).length;
  put('edition', `${secondary?.name || 'Langley'} · ${Object.keys(data.sites).length.toLocaleString('en-CA')} named junctions · ${withCoordinates.toLocaleString('en-CA')} with coordinates · ${edition.start}–${edition.end} · Source checked ${edition.retrieved}`);
  const sites = Object.keys(data.sites), projects = Object.keys(data.projects);
  const measures = ['All reported crashes','Casualty crashes'];
  const directory = [...projects,...sites.filter(s => !projects.includes(s))];
  const selected = sites.includes(initial.get('junction')) ? initial.get('junction') : (secondary?.example && sites.includes(secondary.example) ? secondary.example : projects[0] || sites[0]);
  setOptions('first',directory,selected);
  if (secondary) el('search').placeholder = 'e.g. Braid St';
  setOptions('second',measures,initial.get('measure') === 'casualty' ? measures[1] : measures[0]);
  const year = Number(initial.get('year'));
  function yearOptions(site) {
    const pivot = data.projectProfiles?.[site]?.year;
    return pivot && !data.years.includes(pivot) ? [...data.years, pivot].sort((a,b) => a-b) : data.years;
  }
  const initialYears = yearOptions(selected);
  const defaultYear = secondary ? initialYears[Math.floor(initialYears.length / 2)] : (data.projects[selected]?.year ?? data.years.at(-1));
  setOptions('year', initialYears, String(initialYears.includes(year) ? year : defaultYear));
  el('window').value = initial.get('window') === 'matched' ? 'matched' : 'all';
  el('first').addEventListener('change',()=>{
    const project = data.projects[el('first').value];
    const options = yearOptions(el('first').value);
    const prior = Number(el('year').value);
    setOptions('year', options, String(project && options.includes(project.year) ? project.year :
      options.includes(prior) ? prior : data.years.at(-1)));
  });
  const drawMap = junctionMap(data.locations || {}, name => {
    el('first').value = name;
    el('first').dispatchEvent(new Event('change',{bubbles:true}));
  });
  const countSite = '208 ST & 88 AVE & TURNING LANE';
  el('turnexample').addEventListener('click',()=>{
    el('search').value = '';
    setOptions('first',directory,countSite);
    el('first').dispatchEvent(new Event('change',{bubbles:true}));
    el('current-junction').focus();
  });
  let lastSite = selected;
  function filterJunctions() {
    const matches = junctionsMatching(directory, el('search').value);
    const site = matches.includes(lastSite) ? lastSite : matches[0];
    setOptions('first', matches, site);
    if (site && site !== lastSite) el('first').dispatchEvent(new Event('change',{bubbles:true}));
    else render(true);
  }
  el('search').addEventListener('input',filterJunctions);
  el('clear-search').addEventListener('click',()=>{
    el('search').value = '';
    filterJunctions();
    el('search').focus();
  });
  // The year buttons and the select share a single source of truth.
  el('annual-bars').addEventListener('click',event=>{
    const button = event.target.closest('button[data-year]');
    if (!button) return;
    const year = button.dataset.year;
    if (el('year').value === year) return;
    el('year').value = year;
    el('year').dispatchEvent(new Event('change',{bubbles:true}));
    el('annual-bars').querySelector('button[aria-pressed=true]')?.focus({preventScroll:true});
  });
  function showAnnual(bars, options, measure, matched) {
    const columns = bars.map(({year,count,period,fraction},i)=>{
      el('history').tBodies[0].rows[i].dataset.period = period;
      const column = document.createElement('button');
      column.type = 'button';
      column.dataset.period = period;
      column.dataset.year = year;
      const reference = period === 'excluded';
      column.setAttribute('aria-pressed',String(reference));
      column.disabled = !options.includes(year);
      const note = reference ? 'Excluded reference year' : period === 'outside' ?
        'Outside the comparison period' : period + ' the reference year';
      column.setAttribute('aria-label',year + ', ' + measure + ', ' + count + '. ' + note);
      const number = document.createElement('span');
      number.textContent = count;
      number.style.setProperty('--height', (fraction * 60) + '%');
      column.append(number, String(year));
      return column;
    });
    el('annual-bars').replaceChildren(...columns);
    const oneSide = ['before', 'after'].some(side => !bars.some(bar => bar.period === side));
    put('chart-tip', matched ?
      'The striped project year and any grey years are excluded. Choose a different year to leave the matched comparison.' :
      oneSide ? 'One side has no observations. Choose a year in the middle to compare both sides.' :
      'Choose a year to exclude it and compare the years on either side.');
  }
  function syncLocation(site) {
    const url = new URL(location.href);
    for (const key of ['junction', 'year', 'measure', 'window']) url.searchParams.delete(key);
    if (site) {
      url.searchParams.set('junction', site);
      url.searchParams.set('year', el('year').value);
      if (el('second').value === measures[1]) url.searchParams.set('measure', 'casualty');
      if (el('window').value === 'matched') url.searchParams.set('window', 'matched');
    }
    history.replaceState(null, '', url);
  }
  function render(updateURL = false) {
    const site = el('first').value, ref = Number(el('year').value), counts = data.sites[site];
    const hasSite = Boolean(site);
    const size = el('first').options.length;
    put('matches',size.toLocaleString('en-CA') + (size === 1 ? ' junction' : ' junctions') +
      (el('search').value.trim() ? ' found' : ' available'));
    el('clear-search').hidden = !el('search').value;
    for (const selector of ['.metrics','#current-junction','#chart','.map','.annual','#review']) {
      el('explore').querySelector(selector).hidden = !hasSite;
    }
    for (const key of ['first','second','year']) el(key).disabled = !hasSite;
    if (!hasSite) {
      el('window-control').hidden = true;
      put('finding','No matching junction. Try a street number or a shorter road name.');
      if (updateURL) syncLocation('');
      return;
    }
    lastSite = site;
    put('current-junction', site);
    drawMap(site, el('search').value, Array.from(el('first').options, option => option.value));
    put('turns', site === countSite
      ? 'Township engineers counted more than 400 northbound right turns per peak hour and more than 400 eastbound right turns per peak hour in early 2025. They counted 203 pedestrians at the north crosswalk over eight hours. The report gives a threshold for vehicles and a count for pedestrians.'
      : 'This edition has no matched turning count for this junction. The Township published a count for 208 Street at 88 Avenue. A junction-wide traffic rate would require counts from every approach over comparable periods.');
    el('turnlink').hidden = site !== countSite;
    if (secondary) put('turns', 'This edition has no matched traffic exposure for New Westminster. Annual crash totals do not give a rate per crossing or vehicle.');
    el('turnexample').hidden = Boolean(secondary) || site === countSite;
    const idx = measures.indexOf(el('second').value), project = data.projects[site];
    const profile = data.projectProfiles?.[site];
    el('window-control').hidden = !profile || profile.year !== ref;
    if (el('window-control').hidden) el('window').value = 'all';
    const matched = el('window').value === 'matched';
    const selectedYears = matched ? profile.pairedYears : data.years;
    const byYear = new Map(data.years.map((y, i) => [y, counts[i]]));
    const archive = data.projectArchive?.[site] || {};
    if (matched) for (const [y, item] of Object.entries(archive)) byYear.set(Number(y), item.counts);
    const selectedCounts = matched ? selectedYears.map(y => byYear.get(y)) : counts;
    const periodsToShow = periods(selectedYears,selectedCounts,ref,idx);
    el('profilelink').hidden = !profile;
    if (profile) showLink('profilelink', './' + profile.path);
    periodsToShow.forEach(({years,mean},i)=>{
      put('label'+(i+1),(i ? 'After ' : 'Before ') + ref + ' · ' + years + (years === 1 ? ' year' : ' years'));
      put('value'+(i+1),mean === null ? 'Unavailable' : mean.toFixed(1) + ' / year');
    });
    put('finding', 'Average ' + (idx ? 'casualty crashes' : 'reported crashes') + ' per year. ' +
        (matched ? 'Complete years compared are ' + selectedYears.join(', ') + '. The project year is excluded.'
          : project?.year === ref ? 'The comparison excludes the city’s project year.' : 'The reference year is user-selected.'));
    table('history',['Year','Reported crashes','Casualty crashes'],[...byYear.keys()].sort((a,b) => a-b)
      .map(y => [archive[y] && !data.years.includes(y) ? y + ' · source checked ' + archive[y].retrieved : y, ...byYear.get(y)]));
    showAnnual(comparisonBars(byYear,selectedYears,ref,idx),yearOptions(site),measures[idx],matched);
    put('project',project ? project.year + ' · ' + project.text : 'This edition has no documented project for this junction.');
    el('projectlink').hidden = !project;
    if (project) showLink('projectlink',project.url);
    if (updateURL) syncLocation(site);
  }
  for (const id of ['first','second','year','window']) {
    el(id).addEventListener('change',() => render(true));
  }
  render();
});
