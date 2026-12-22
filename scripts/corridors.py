"""Keep each road's exact ICBC intersection labels separate, including ramp groups."""
from datetime import date
from html import escape
from urllib.parse import urlencode

# Municipality, complete road component, name, interpretation of the ICBC labels.
ROADS = {
    '200-street': ('langley', '200 ST', '200 Street',
                   'The 88 Avenue interchange record groups several Highway 1 ramps with 200 Street. Look for the full label before comparing it with the simpler 64 Avenue and 72 Avenue entries. A label containing only 200A Street would be outside this list.'),
    'langley-bypass': ('langley', 'LANGLEY BYPASS', 'Langley Bypass',
                       'Look for two separate Fraser Highway entries. One also names 208 Street. ICBC includes turning lanes in each label. The 200 Street junction also appears in the 200 Street list, so adding the two road totals would count it twice.'),
    'royal-avenue': ('new-westminster', 'ROYAL AVE', 'Royal Avenue',
                     'The McBride Boulevard entry also names Columbia Street and a highway ramp. This list includes it because Royal Avenue is one of its components. Entries naming only East Royal Avenue are outside this comparison.'),
    'brunette-avenue': ('new-westminster', 'BRUNETTE AVE', 'Brunette Avenue',
                        'Braid Street and Braid Station have separate records. Look for DeBeck Street, East Columbia Street and Strand Avenue together in another label. Records assigned to neighbouring municipalities are outside the New Westminster figures.'),
}


def links(prefix, skip=''):
    return ''.join(f'<li><a href="{prefix}roads/{slug}/">{name} · {place(muni)}</a></li>'
                   for slug, (muni, token, name, _) in ROADS.items() if slug != skip)


def place(muni):
    return 'Langley' if muni == 'langley' else 'New Westminster'


def select(data, municipality, token):
    years = data['years']
    if sorted(set(years)) != years:
        raise ValueError('Expected ordered distinct ICBC years')
    complete = [y for y in years if y < date.fromisoformat(data['retrieved']).year]
    if len(complete) < 2 or complete != list(range(complete[0],complete[-1]+1)):
        raise ValueError('Road comparisons require adjacent complete years')
    area = data if municipality == 'langley' else data['areas'][municipality]
    selected = []
    for label, values in area['sites'].items():
        if token not in label.split(' & '):
            continue
        if len(values) != len(years) or any(len(v) != 2 or not 0 <= v[1] <= v[0] for v in values):
            raise ValueError(f'Invalid ICBC series for {label}')
        rows = values[:len(complete)]
        total, casualty = (sum(col) for col in zip(*rows))
        if total:
            selected.append((label, total, casualty, rows))
    if len(selected) < 2:
        raise ValueError(f'Review coverage for {token}')
    return complete, sorted(selected, key=lambda item: (-item[1],item[0]))


def publish_roads(stage, base, layout, add_url):
    import json
    data = json.loads((stage / 'data/edition.json').read_text(encoding='utf-8'))
    for slug, (muni, token, road, note) in ROADS.items():
        years, records = select(data, muni, token)
        period = f'{years[0]}–{years[-1]}'
        total, casualty = [sum(row[i] for row in records) for i in (1,2)]
        description = (f'ICBC recorded {total:,} reported crashes at {len(records)} junction labels naming {road} '
                       f'in {place(muni)} during {period}. Of those crashes, {casualty:,} involved injury or death.')
        top, count, cases, _ = records[0]
        first_two = count + records[1][1]
        annual, listings = [], []
        def url(label):
            return '../../?' + escape(urlencode(dict(municipality=muni,junction=label,year=years[len(years)//2])))
        for i, year in enumerate(years):
            n, c = [sum(row[3][i][k] for row in records) for k in (0,1)]
            annual.append(f'<tr><th scope="row">{year}</th><td>{n:,}</td><td>{c:,}</td><td>{n-c:,}</td></tr>')
        for label, n, c, rows in records:
            history = ''.join(f'<tr><th scope="row">{year}</th><td>{x}</td><td>{y}</td></tr>'
                              for year,(x,y) in zip(years,rows))
            listings.append(f"""<details><summary><span>{escape(label)}</span>
<strong>{n:,} total · {c:,} casualty</strong>
<span class="roadbar" aria-hidden="true"><i style="width:{n/count*100:.3f}%"><b style="width:{100*c/n:.3f}%"></b></i></span></summary>
<a href="{url(label)}">Open this exact junction in Crossing Record →</a>
<table><caption>{escape(label)} · {period}</caption><thead><tr><th scope="col">Year</th><th scope="col">All crashes</th><th scope="col">Casualty crashes</th></tr></thead><tbody>{history}</tbody></table>
</details>""")
        content = f"""<div data-coolcode-commitments><small>No CoolCode account · No ads · <a href="/about/#our-commitments">How CoolCode works</a></small></div>
<section class="road-note"><h2>Where reports were concentrated</h2>
<p>The largest count belongs to <a href="{url(top)}">{escape(top)}</a>.
Its {count:,} crashes accounted for {100*count/total:.1f}% of this list. The top two labels combined accounted for {first_two:,} ({100*first_two/total:.1f}%).</p>
<p>{escape(note)}</p></section>
<section><h2>Reported crashes by year</h2>
<table><caption>All matching intersection labels · {road}, {place(muni)}</caption>
<thead><tr><th scope="col">Year</th><th scope="col">All</th><th scope="col">Casualty</th><th scope="col">Other</th></tr></thead>
<tbody>{''.join(annual)}</tbody><tfoot><tr><th scope="row">Total</th><td>{total:,}</td><td>{casualty:,}</td><td>{total-casualty:,}</td></tr></tfoot></table>
<p>A casualty crash involves injury or death. It counts once in the total regardless of how many people were hurt. Other crashes are the remaining reports.</p></section>
<section class="road-list"><h2>Compare {len(records)} junction records</h2><p>Expand a label for its yearly counts and map link. The full bar shows all crashes relative to the largest count. The striped portion shows casualty crashes.</p>
{''.join(listings)}</section>
<section><h2>Coverage and limits</h2>
<p>We kept complete calendar years in the ICBC extract for {place(muni)} and matched <strong>{token}</strong> as a whole road name separated by ampersands. These are named intersection records. They leave out mid-block crashes, unmatched locations and years still in progress. A zero means no matching report in the extract.</p>
<p>Traffic volume, junction layout and reporting affect counts. Estimating the risk per trip would require comparable travel volumes. The map’s comparison excludes a reference year. The annual table here includes every year shown.</p>
<p>Source checked {escape(data['retrieved'])} · <a href="{escape(data['source'])}">ICBC public workbook</a> · <a href="../../data/edition.json">Source counts (JSON)</a></p>
<p>Contains information licensed under <a href="https://www.icbc.com/about-icbc/newsroom/Statistics">ICBC’s Open Data Licence</a>.</p></section>
<section><h2>Other roads</h2><ul>{links('../../',slug)}</ul></section><footer>By Jeffrey Dyer <a href="../../">Explore another junction</a></footer>"""
        route = f'roads/{slug}/'
        folder = stage / route
        folder.mkdir(parents=True)
        html = layout(f'{road}, {place(muni)} ICBC crash counts by intersection', description,
                      base+route, '../../', f'{road} intersection crashes, {period}', content, place(muni))
        (folder / 'index.html').write_text(html,encoding='utf-8')
        add_url(base+route)
    home = stage / 'index.html'
    home.write_text(home.read_text().replace('<!-- road-records -->', links('./')))
