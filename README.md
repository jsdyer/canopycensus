# Canopy Census

Search municipal inventories by street, park, common name or scientific name. Each row groups matching inventory entries at one recorded location. The dated count identifies how many entries actually supply a usable planting year. No planting year is inferred.

[Open the explorer](https://coolcode.ca/canopycensus/) · [Saved results](https://coolcode.ca/canopycensus/results/)

<!-- coolcode:guide -->
Start with the Kwanzan cherries in Dunbar-Southlands, then change the city, neighbourhood or species. English, French and scientific names are searchable when the city supplies them. In Edmonton, choose the city’s edible-fruit flag to compare neighbourhoods, then search a recorded fruit type or species. Choose a botanical genus to compare its share of each city’s captured inventory. The record count uses the selected inventory or neighbourhood as its denominator. Planting-year ranges include only valid recorded years.

Use Check provincial status on a matched species to open the botanical record in Plant Atlas. Try Halifax red maple to see how a species can have different records for each variety.
<!-- /coolcode:guide -->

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

## Expand or customize

Edit `config/explorer.json` to change saved searches, source descriptions or related links. Each preset uses a city key, free-text query, title, description and a unique URL slug. Add another city by providing a source reader in `scripts/refresh.py` and matching configuration. The build verifies every saved example against real rows. It writes static HTML and a child sitemap. Searches opened with query parameters point back to the tool’s main canonical URL.

Run from the repository root:

```sh
python3 scripts/refresh.py
python3 scripts/build.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --directory dist
```

To test the mobile and desktop entry points, install `tests/browser-requirements.txt`, install Playwright Chromium and run `python3 tests/browser_smoke.py`. Publication builds use committed snapshots and need no municipal network access. `refresh.yml` acquires new data into temporary files and checks all cities before committing and dispatching `pages.yml`. Its monthly schedule also supports manual runs. `COOLCODE_SOURCE_CACHE` optionally points at previously downloaded original files for a reproducible local refresh. Recover an earlier capture from Git history.
