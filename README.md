# Canopy Census

Search municipal inventories by street, park, common name or scientific name. Each row groups matching inventory entries at one recorded location. The dated count identifies how many entries actually supply a usable planting year. No planting year is inferred.

[Open the explorer](https://coolcode.ca/canopycensus/) · [Saved results](https://coolcode.ca/canopycensus/results/)

<!-- coolcode:guide -->
Which has more maples in Vancouver, Maple St or Oak St? Switch from Count to Share to see the answer flip. Try Spruce St, then switch from maples to spruces. Select a bar to see the matching records.

Search for Kwanzan cherries in Dunbar-Southlands, then change the city, neighbourhood or species. English, French and scientific names are searchable when the city supplies them. The Montréal maple explorer has an interactive French edition with borough comparisons; its maple filter uses the exact botanical genus Acer, not a text substring. In Edmonton, choose the city’s edible-fruit flag to compare neighbourhoods, then search a recorded fruit type or species. Choose a botanical genus to compare its share of each city’s captured inventory. The record count uses the selected inventory or neighbourhood as its denominator. Planting-year ranges include only valid recorded years.

Use Check provincial status on a matched species to open the botanical record in Plant Atlas. Try Halifax red maple to see how a species can have different records for each variety.

In Fort Langley, open the printable Fort to Fort tree hunt. Try the pine and spruce clues, then narrow the distance from the mapped trail to see how many Township inventory records remain. Look only from signed public paths and respect closures.
<!-- /coolcode:guide -->

## Vancouver street signs

[Compare Maple St and Oak St](https://coolcode.ca/canopycensus/#streets). In the City of Vancouver inventory checked December 17, 2026, **Oak St had more than twice as many maple records as Maple St**. Switch to [Share](https://coolcode.ca/canopycensus/?first=Maple+St&second=Oak+St&tree=Acer&measure=share#streets) and Maple St comes out ahead. One reason the two questions give different answers is that Oak St has more than six times as many inventory records.

| Exact street label | Maple records | All records | Maple share |
| --- | ---: | ---: | ---: |
| Maple St | 154 | 414 | 37.2% |
| Oak St | 366 | 2,609 | 14.0% |
| Spruce St | 59 | 82 | 72.0% |

Now [try spruces on Spruce St](https://coolcode.ca/canopycensus/?first=Spruce+St&second=Maple+St&tree=Picea&measure=count#streets). The same snapshot has zero recorded matches there for the genus *Picea*. That tells us only what the inventory lists. Private trees and the reasons for naming streets are outside its scope.

To reproduce the totals, use the [public trees CSV](https://opendata.vancouver.ca/explore/dataset/public-trees/) and group the address field after stripping the initial civic number as in `scripts/refresh.py`. Match the full remaining street label across all neighbourhoods. For maples, count rows with genus_name equal to Acer. Divide by every row for that address label, including entries such as stumps, then multiply by 100. A bar opens those matching records grouped by species and neighbourhood. The total link opens every group for that street. In Count, bar widths use the larger count as the full scale. In Share, a full bar means 100%. The links preserve the choices and use the latest available snapshot.

### Did Maple St lose a maple?

[Compare two December checks](https://coolcode.ca/canopycensus/#maple-change). Between December 17 and December 25, 2026, Maple St went from 414 to 415 inventory records. The count of maples held at 154. The only group difference was one additional Endeavor Elm entry in Shaughnessy. This cannot date the planting or establish which individual trees changed.

The [saved comparison](web/data/maple-december-2026.json) contains both counts by neighbourhood, common name and scientific name, without civic numbers. The first edition uses the linked December 17 grouped inventory. For the second, the City of Vancouver marked the export modified December 21. The December 25 check verified all 184,468 records against the metadata count and checked unique asset IDs with the existing Vancouver importer. To reproduce another comparison, pass the complete checked export through city_rows and aggregate in scripts/refresh.py. Keep the groups whose normalised address is exactly Maple St. Join both sets on the three labels above, retaining groups present in only one edition. Archive a separate dated file before publishing another result. The scheduled city refresh and its dates are unaffected.

## Montréal: bilingual maple explorer

[Les érables recensés à Montréal (français)](https://coolcode.ca/canopycensus/results/montreal-maple-trees/fr/) · [English saved result](https://coolcode.ca/canopycensus/results/montreal-maple-trees/)

The French edition and the English maple example use the same monthly consolidated inventory and exact botanical genus `Acer` (the first scientific-name token). A free-text search for “Acer” can also match names such as `Platanus x acerifolia`; these other genera are excluded from the maple view. With the 2026-12-17 snapshot, this corrects 95,892 free-text matches to 95,877 actual genus matches out of 339,673 inventory records. The French page regenerates on every build, displays municipal French names, supports street/park/species and borough filters entirely in the browser, and compares maple share within each borough's captured inventory.

Each row's count is inventory entries with the same borough, recorded location label and species. The location label takes `Rue` where present, otherwise `NOM_PARC`. It does not establish the type of site or count distinct locations. The number of dated entries and reported year range use only parseable planting years. The consolidated file is not a census of all Montréal trees. The French page and the English page link to each other, with separate canonical URLs and language alternates.

## Sources and coverage

- [City of Vancouver](https://opendata.vancouver.ca/explore/dataset/public-trees/) — Public trees in Vancouver’s municipal inventory. Addresses are grouped by street, and this release does not include planting dates. [Use terms](https://opendata.vancouver.ca/pages/licence/).
- [Ville de Montréal](https://donnees.montreal.ca/dataset/arbres) — Street and off-street records from boroughs in the city’s consolidated inventory. Separately published borough files are outside this capture. Park names stand in for missing streets where available. [Use terms](https://creativecommons.org/licenses/by/4.0/).
- [Halifax Regional Municipality](https://services2.arcgis.com/11XBiaBYA9Ep0yNJ/arcgis/rest/services/Public_Trees/FeatureServer/0) — Only installed trees owned by Halifax Regional Municipality. The source provides a street or location, with no neighbourhood field. Planting-year confidence varies by record. [Use terms](https://www.halifax.ca/home/open-data/open-data-licence).

- [City of Edmonton Trees](https://data.edmonton.ca/Environmental-Services/Trees/eecg-fc54) — The Alberta source covers City-owned and City-maintained boulevard and open-space trees. The City notes that some City-owned trees are absent. The source edition date comes from the portal’s rowsUpdatedAt timestamp. The municipal inventory gives a neighbourhood, location type, species, reported planting date and city edible-fruit flag. A missing flag stays unreported. Fruit names use the first line of the city’s type field. For the city’s full notes use the source. The collector excludes future dates and groups trees without publishing coordinates. [Use terms](https://data.edmonton.ca/stories/s/Open-Government-Licence-Edmonton/msh8-if28/).

[Compare flagged trees in Edmonton neighbourhoods](https://coolcode.ca/canopycensus/results/edmonton-edible-fruit-trees/). The ranked table uses all inventoried trees within each neighbourhood as the denominator. Many planting records share June 1, 1990. The source date alone does not establish tree age.

Vancouver supplies one current public-tree CSV. Montréal supplies the consolidated corporate borough file, which includes both street and off-street entries. Halifax supplies installed, municipally owned assets of type tree. Halifax and Vancouver civic numbers are stripped from the start of street labels. The collector does not publish coordinates or individual tree IDs. These inventory records do not measure canopy area, all trees, age or bloom dates.

The snapshot check date in `web/data/index.json` is the oldest included city check. Each city lists its own retrieval date. City observation dates, if provided, appear separately. The site serves static files and processes filters in the browser. No account, API key or geolocation is required.

## Import checks

Each refresh checks CSV headers, quoting and row widths. It reconciles source rows with the grouped inventory counts before replacing any city’s capture. A missing row, repeated key or unresolved difference stops publication for review. The log reports the number of records and groups for each city.

- Vancouver uses the public-trees catalogue count and checks each asset ID once.
- Montréal compares the consolidated CSV with the city’s byte count and MD5 checksum, then checks the exact portal row count. Street and off-street inventories can reuse the same location number. The key is the pair `INV_TYPE` and `EMP_NO`.
- Edmonton checks each page size, the total and the source edition. A portal row ID that repeats between pages is an error, even when the total matches.
- Halifax online collection checks disjoint ArcGIS object-ID ranges and the filtered record total.

These keys apply within one download only. No individual identifier is published or matched across refreshes. When replaying cached CSVs, keep their catalogue metadata and count responses together. Use the Edmonton pages with the `check_id` column (`edmonton-verified-<offset>.csv`).

## Explore the same species

Each build reconciles grouped counts to the city total and writes exact scientific names and municipal counts to `data/tree-species.json`. The browser checks the public `/plantatlas/data/canonical-names.json` for a unique accepted binomial before offering a link. A link sends only that scientific name, VASCAN ID and province. Streets, neighbourhoods, private search terms, cultivar labels and uncertain name matches stay out. Return links filter the city by the exact scientific name. Municipal plantings alone cannot establish native status.

## Fort to Fort tree hunt

[Open the field card](https://coolcode.ca/canopycensus/langley/) · [View the reviewed Trailglass segment](https://coolcode.ca/trailglass/?region=langley&segment=362&name=Fort+to+Fort+Trail#map-title)

The Township of Langley’s [self-guided nature tour (PDF)](https://web-docs.tol.ca/docs/neighbourhood-nature-tour.pdf) lists the Fort-to-Fort Trail at stop 3. This short observation exercise uses the roughly 300 m segment numbered 362 in the [Trails layer](https://services5.arcgis.com/frpHL0Fv8koQRVWY/arcgis/rest/services/Trails/FeatureServer/0). Check current signs and closures. No individual tree locations or private-property directions are published.

On December 18, 2026 the [Township Tree Inventory](https://services5.arcgis.com/frpHL0Fv8koQRVWY/arcgis/rest/services/Tree_Inventory/FeatureServer/0) contained 30,416 records, including 48 tagged Heritage Tree across the whole layer. The walk only counts municipal records near the segment. For each of 1,230 distinct inventory points in the surrounding query envelope, we used the shortest point-to-segment distance along the polyline, including endpoints, in a local equirectangular projection at 49.1726° N. The nested 10, 20 and 30 m bands contain 12, 42 and 47 records respectively. Each row is one source label, including genus-only labels. Clues group matching labels and link to botanical references. A tick is a private observation in this page only. The four-city inventory totals and monthly refresh exclude this separate dated sample.

Contains information licensed under the [Open Government License – Township of Langley](https://www.tol.ca/connect/freedom-of-information-and-data-use/open-data-licence).

## Expand or customize

For Vancouver, edit `config/streets.json` to add a genus with its plain-language plural or a new pair of exact street labels and a genus. The first pair provides the opening comparison. The build validates the starter pairs against the captured street list. All reported labels are available in the two sign menus. Run the build, tests and browser checks below, review the two counts and shares, and commit the configuration and any revised notes to main. No fresh download is needed for a new pairing.

To expand this walk, add a name, exact inventory label prefix, observation clue and HTTPS reference to `config/langley-clues.json`. Set distance thresholds in `BANDS` in `scripts/langley.py` and regenerate the counts if changing them. Keep the query envelope wider than the largest threshold on every side. Recheck the Township guide and segment before publishing. Run `python3 scripts/langley.py` for the five public query URLs. Save the responses to a temporary directory outside this repository using the printed filenames, then run `python3 scripts/langley.py --input /path/to/responses --date YYYY-MM-DD > /tmp/langley-counts.json` with the actual retrieval date. Compare counts before replacing `config/langley-counts.json`, update the dated examples and regression checks, then build and test below. The monthly city download is unnecessary for a walk-only change. Commit only the aggregate and reviewed source changes and push to main to publish.


Edit `config/explorer.json` to change saved searches, source descriptions or related links. Each preset uses a city key, free-text query (or exact genus in the optional `genus` field), title, description and a unique URL slug. The Montréal French edition uses `config/montreal-fr.html`, `scripts/montreal.py` and `web/montreal-fr.mjs`; it rebuilds from the same municipal snapshot. Add another city by providing a source reader in `scripts/refresh.py` and matching configuration. The build verifies every saved example against real rows. It writes static HTML and a child sitemap. Searches opened with query parameters point back to the tool’s main canonical URL.

Run from the repository root:

```sh
python3 scripts/refresh.py
python3 scripts/build.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --directory dist
```

To test the mobile and desktop entry points, install `tests/browser-requirements.txt`, install Playwright Chromium and run `python3 tests/browser_smoke.py`. Publication builds use committed snapshots and need no municipal network access. `refresh.yml` acquires new data into temporary files and checks all cities before committing and dispatching `pages.yml`. Its monthly schedule also supports manual runs. `COOLCODE_SOURCE_CACHE` optionally points at previously downloaded original files for a reproducible local refresh. Recover an earlier capture from Git history.
