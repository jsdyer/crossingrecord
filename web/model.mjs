export function periods(years, counts, pivot, index) {
  const summarize = values => ({years:values.length, mean:values.length ? values.reduce((a,b)=>a+b,0)/values.length : null});
  const before = [], after = [];
  years.forEach((year,i) => {
    if (year < pivot) before.push(counts[i][index]);
    if (year > pivot) after.push(counts[i][index]);
  });
  return [summarize(before),summarize(after)];
}

// Expand common road names only when matching a search. Keep ICBC labels intact.
const roads = new Map([
  ['AVENUE','AVE'], ['STREET','ST'], ['ROAD','RD'], ['DRIVE','DR'],
  ['CRESCENT','CRES'], ['HIGHWAY','HWY'], ['COURT','CRT'], ['PLACE','PL']
]);
export function junctionsMatching(labels, search) {
  const raw = search.trim().toUpperCase();
  const terms = raw.split(/[\s.,&/@+]+/).filter(t => t && t !== 'AT' && t !== 'AND')
    .map(t => roads.get(t) || t);
  return labels.filter(label => label.includes(raw) ||
    (terms.length && terms.every(t => label.includes(t))));
}

export function comparisonBars(byYear, selectedYears, reference, measure) {
  const annual = [...byYear].sort(([a],[b]) => a-b);
  const high = Math.max(1,...annual.map(([,values]) => values[measure]));
  return annual.map(([year, values]) => ({
    year, count: values[measure], fraction: values[measure] / high,
    period: year === reference ? 'excluded' : !selectedYears.includes(year) ? 'outside' :
      year < reference ? 'before' : 'after'
  }));
}
