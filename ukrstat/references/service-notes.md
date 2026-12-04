# Ukrstat service notes

Verified against the public service on 22 October 2026. Examples are discovery leads, not permanent identifiers or a frozen catalogue.

## Service and SDMX model

Base URL: `https://stat.gov.ua/sdmx/workspaces/default:integration/registry/sdmx/3.0`

- Catalogue: `structure/dataflow/all/all/latest?detail=full&references=none`
- Structure: `structure/datastructure/{agency}/{id}/{version}?detail=full&references=descendants`
- Data: `data/dataflow/{agency}/{flow}/{flowVersion}/*`
- Availability: `availability/dataflow/{agency}/{flow}/{flowVersion}/*/*`
- Topics: `structure/categoryscheme/all/all/latest` and `structure/categorisation/all/all/latest`.

`Accept: application/json` worked for structures, availability, and data. Structure responses identified SDMX-JSON structure version 2.0.0; data use the SDMX-JSON 2.0 shape (`data.structures[]` and `data.dataSets[]`). The REST URL version is not the serialization version. The current upstream REST documentation also covers SDMX 3.1; do not assume newer features exist on this 3.0 service.

The live catalogue contained 121 latest dataflows. Each has agency, ID, version, bilingual names, descriptions, and a DSD URN. Many descriptions are statistical-operation codes rather than prose. `PORTAL_DEFAULT_HIERARCHY` supplies nested topics; categorisations link dataflows to categories. The categorisation response was about 2 MB and contained historical scheme references, so fetching it on every keyword search is wasteful.

URN example: `urn:sdmx:org.sdmx.infomodel.datastructure.DataStructure=SSSU:DSD_AREA_HARVESTS_CROP_YIELD(18.0+.0)`. Resolve the version expression from the returned artefact, which had concrete version `18.0.0`. Pin concrete flow versions with `--version` when replaying a retrieval, and retain resolved DSD metadata. Metadata and data retrieval are separate requests, not an atomic snapshot.

DSD `dataStructureComponents.dimensionList.dimensions` are ordered by `position` (zero-based here). `timeDimensions` is separate. Ordinary dimensions form positional keys with dots; `*` wildcards. Named query parameters such as `c[REGION]=UA00000000000000000` avoid positional-key errors. The helper uses `*` plus named filters. URL-encode query parameters, especially literal `+` in time expressions.

To label a component, prefer its local representation if present; otherwise inherit the referenced concept's `coreRepresentation`. Resolve enumeration to a codelist, then code to `names.en` / `names.uk`. Concept IDs can differ from DSD IDs (e.g. `FREQ` refers to `FREQUENCY`, `UNITS_OF_MEASURE` to `UNIT_OF_MEASURE`). Descendants fetched the required concepts and codelists in one response, but payloads were about 5 MB because of shared geography codes. Cache them. If a future response omits a referenced artefact, fetch that exact concept scheme or codelist; do not invent labels.

## Time and response traps

- `c[TIME_PERIOD]=ge:2020-01-01+le:2024-12-31` returned exactly 2020–2024 for annual wheat prices. The same query using `ge:2020+le:2024` returned no observations.
- Legacy `startPeriod=2020&endPeriod=2024` returned 2015–2025: silently ignored on the tested 3.0 endpoint.
- `lastNObservations=2` returned different last years for different indicators. Never assume all series have the same coverage.
- A 2024 monthly enterprise wheat-price query returned 11 periods, `2024-M01` through `2024-M11`. Keep these strings and report the observed coverage; a monthly price can also describe a cumulative reporting period, so frequency alone does not establish its statistical meaning.
- HTTP 200 can contain zero series. Neither it nor a failed request establishes topic absence.
- Data dimensions often contain code IDs only; period entries use `value` rather than `id`. Decode observation indices using their own response-local arrays. Time array order can be unsorted across series.
- Data attributes occur at dataset, series, and observation levels. Enumerated attributes use integer indices, including zero; text attributes can be arrays containing multilingual objects. Observation arrays contain measure(s) first, then observation attributes. Null observations can carry flags and must be retained.
- Data structure indices select the corresponding `structures[]` element for each dataset. The helper supports current series and flat observation shapes, and multiple measures; it does not apply delta actions/history. Retain raw responses for anything unsupported.
- `Accept: application/vnd.sdmx.data+csv;version=2.0.0;labels=both` was accepted and returned readable column labels. The initial CSV probe had no observations because its time filter used bare years. Use the tested JSON-plus-metadata route for reliable labelled extracts; do not count a structural CSV row as an observation.

## Tested agricultural example

Price flow: `SSSU:DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD(13.0.5)` → DSD `10.0.0`.

- `INDICATOR=APRI_AGR_OUT_ENT_APRC`: average prices of agricultural products sold by enterprises.
- `AGRICULTURAL_PRODUCT_TYPE=WHEAT`, `REGION=UA00000000000000000`, `FREQ=A`; the returned `BASE_PERIOD` was `_Z`.
- Five annual observations for 2020–2024: 5017.5, 6433.6, 6095.2, 5344.8, 6588.
- Returned unit code `1090` is labelled UAH, scale `0` units. The API unit label alone does not state the physical denominator: consult the indicator's methodology before describing it as UAH/tonne or converting it.
- The allowed codelist also contains older-looking `AVR_SALE_PRICES_AGR_PRODUCTS`; availability showed the actual annual enterprise-price series under `APRI_AGR_OUT_ENT_APRC`. Allowed indicator names alone are insufficient.

Harvest flow: `SSSU:DF_AREA_HARVESTS_CROP_YIELD_A(2.0.1)` → DSD `18.0.0`.

- `INDICATOR=VOL_AGRICULTURAL_CROP`, `BREAKDOWN=C_0040` (wheat), `REGION=UA00000000000000000`, `FARM_TYPE=ENTERPRISES`, `LAND_TYPE=LAND_ALL`, `SIZE_AREA=_T`.
- Returned `BREAKDOWN_CATEGORY=TYPE_AGRICULTURAL_CROP`, `AGE=_Z`, `FREQ=A`.
- Five annual observations for 2020–2024. Unit `2400` is labelled Hundredweight, scale `3` Thousands. Preserve that source label; confirm the Ukrainian definition before converting to tonnes. Do not treat scaling as a precision indicator.
- Price product `WHEAT` and harvest breakdown `C_0040` are different classifications. Record the proposed correspondence; do not join directly on the raw code.
- Dataset notes describe territorial exclusions that change from 2022. Price notes also describe the enterprises covered by the survey; harvest series notes say enterprises include farms. These series are retrieval examples, not proof of identical statistical populations or suitability for regression. Source values are preserved without a plausibility correction.

Annual and monthly harvest dataflows share a DSD. Select the right flow and frequency; do not infer periodicity solely from the DSD.

## Authoritative references

- [Ukrstat developer API overview](https://stat.gov.ua/en/development-api)
- [Ukrstat SDMX 3.0 endpoints, filters, formats](https://stat.gov.ua/en/development-api/sdmx-api-v3)
- [Ukrstat worked metadata traversal examples](https://stat.gov.ua/uk/node/5823)
- [SDMX Technical Working Group REST documentation](https://github.com/sdmx-twg/sdmx-rest/blob/master/doc/index.md)
- [SDMX REST data queries and filter semantics](https://github.com/sdmx-twg/sdmx-rest/blob/master/doc/data.md)
- [SDMX REST availability queries](https://github.com/sdmx-twg/sdmx-rest/blob/master/doc/availability.md)
- [SDMX JSON specification and schemas](https://github.com/sdmx-twg/sdmx-json)
