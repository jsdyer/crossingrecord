# Crossing Record

Compare ICBC crash counts at Langley intersections before and after documented road work. [Open the tool](https://coolcode.ca/crossingrecord/).

<!-- coolcode:guide -->
Choose New Westminster to see ICBC’s yearly counts for Braid Street at Brunette Avenue, or search another exact intersection label. The municipality selector keeps coordinate coverage and project records tied to the selected city. Langley’s matched road-work comparisons still show the source project and complete years.
The road pages group junctions by exact street name. Check the complete ramp label before comparing an interchange with a single crossing.
<!-- /coolcode:guide -->

## Explore an intersection

In **Find a road**, try `88 Avenue at 208 Street` or `208 & 88`. Road terms can appear in either order. Check the full ICBC junction label above the comparison to distinguish turning lanes and similar names. **Clear search** restores the list while keeping the selected junction.

Choose a bar or use **Excluded year** to move the comparison. The bars show annual counts for the selected measure, while the two figures above show annual averages. Stripes mark the reference year. When comparing equal complete periods around a project, grey bars show other years outside those periods. A missing period is shown as unavailable. The address bar follows the selected junction, year, measure and comparison period. Search terms stay out of the link.

## Published junction profiles

[Browse documented road projects](https://coolcode.ca/crossingrecord/junctions/). Each profile links its municipal project record, the exact ICBC junction label and all available annual counts. For the comparison it takes the same number of consecutive complete calendar years immediately before and after the City’s project year. The last complete year is determined by the source retrieval date. Select “Open this junction and matched comparison on the map” to reproduce the chosen dates and junction. “All available years” remains the default when entering the map directly. Pages are regenerated from the checked dataset during publication. When the ICBC workbook rolls forward, its earlier complete years are retained for these matched projects with their original source-check dates. Newer official counts supersede earlier observations for the same year.

## Road comparisons

Register a road in `scripts/corridors.py` with its municipality, exact ICBC component and a reviewed explanation. The offline build adds its page, links and sitemap entry before publication. It sums only complete contiguous years, keeping full labels separate. Labels can appear on multiple roads. Expanding each row shows all yearly observations, including the year the interactive comparison sets aside. Recheck the coverage notes after source label changes. Test and publish with the same commands below.

## Sources and interpretation

ICBC assigns approximate locations when a crash report has enough detail. This view uses its Langley municipality field and exact junction labels, including turning lanes where recorded. Boundary records assigned to neighbouring municipalities and reports without a junction name are outside this selection. Zero means the extract has no matching report. A casualty crash is a crash involving injury or death. Traffic volume, construction and reporting can all change across years.

The collector extracts ICBC’s public Hyper table from its official packaged Tableau workbook. It selects INTERSECTION_CRASH=Y, MUNICIPALITY_NAME=LANGLEY and a nonblank road location. It sums TOTAL_CRASHES for all severities and separately for CASUALTY CRASH. It groups on the complete ROAD_LOCATION_DESCRIPTION, preserving distinct interchange and turning-lane labels. There is no deduplication by similar street names. The covered years move with ICBC’s workbook. Changes in reported crashes can reflect traffic exposure, disruption, development and reporting. At 208 Street and 88 Avenue, Township engineering report 25-22 supplies a peak-hour lower bound for each of two right turns and an eight-hour pedestrian count. The place name is matched exactly. These observations have different time bases and cannot be combined into a crash rate. [Township report 25-22, copy (PDF)](https://www.langleyunion.ca/content/files/2025/02/2025-02-24-Council-Meeting---Sliplanes-Report.pdf). The two project years come from Langley City’s completed pages, which give estimated durations rather than commissioning dates.

[ICBC public workbook](https://public.tableau.com/workbooks/ICBCReportedCrashes.twb). Contains information licensed under ICBC’s Open Data Licence.

## Data and maintenance

The page reports the retrieval date in UTC separately from the periods of observation. The offline build uses the last validated snapshot committed in `web/data/edition.json`. The monthly Actions workflow also supports manual runs. A failed refresh exits before replacing the published edition. Each dot retains a distinct latitude and longitude from the same workbook, matched on the complete junction label. Two labels in the 2021–2025 edition each have two published locations. Both dots select the same historical series. Counts apply to the label, without implying individual crashes occurred at a dot. All filtering runs in the browser. OpenStreetMap receives street-tile requests for the displayed area. Leaflet is bundled under the licence in web/vendor. The page downloads the edition from CoolCode and stores no selections.

Run `python3 scripts/refresh.py` to rebuild the data from source. Install the official Hyper reader with python3 -m pip install -r scripts/requirements.txt first.

Run `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests` and `python3 scripts/build.py`. Serve the generated `dist/` directory to preview. The Pages workflow tests desktop and mobile browser views before deployment.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [refresh.yml](.github/workflows/refresh.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/crossingrecord/actions) with the [published freshness data](https://coolcode.ca/crossingrecord/data/edition.json).
<!-- /schedule-reliability -->

## New Westminster junctions

[Open the New Westminster example](https://coolcode.ca/crossingrecord/new-westminster/). The existing monthly ICBC workbook import now selects the exact `NEW WESTMINSTER` municipality alongside `LANGLEY`. Both series require the same calendar years, intersection flag `Y`, a nonempty source junction label and a supported crash severity. Searchable records survive missing coordinates. Labels stay separate by municipality, and duplicate coordinates for one label do not multiply its crash count. Traffic exposure is unavailable for New Westminster. Its results include no project-effect estimate. The public edition's `count` sums named junction labels across both municipalities. The existing refresh and Pages workflows publish the expanded edition together.
