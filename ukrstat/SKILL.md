---
name: ukrstat
description: Discover datasets and retrieve labelled statistical data from Ukraine's State Statistics Service (stat.gov.ua) using SDMX. Use for Ukrstat topics, indicators, series, classifications, availability, and machine-readable downloads. Statistical modelling and regression are outside this skill.
---

# Ukrstat SDMX

Find appropriate published series, explain their meaning and coverage, and save reproducible data extracts. If a request combines retrieval with analysis, complete retrieval here and hand the saved data and caveats to the subsequent analysis workflow.

Use `scripts/ukrstat.py` relative to this skill directory, with Python 3.10 or newer. It uses only the standard library. Run from the user's working directory so the cache and outputs stay with their project. Do not assume a current directory or an absolute installation path.

## Discovery

1. Search the live catalogue using several English and Ukrainian synonyms. Terms are ORed; an empty query lists all flows. A topic can hide inside a broadly named dataset: agricultural prices occur in agricultural **sales**, for example. Search IDs, names, and descriptions; inspect likely indicators before concluding absence.
2. Inspect candidate flow structures, then search indicator and product codelists. Determine geography, frequency, measure, unit, scale, base period, population, and any other dimensions. Codelists describe allowed values, not combinations with observations.
3. Use availability with a partial selection to narrow actual choices, then fetch a small slice. Availability component values are marginal lists, not a guarantee that every Cartesian combination exists. Availability bounds are not a complete observation calendar. Preserve the raw constraint, including its include/exclude fields; do not reinterpret those fields as simple available-code lists without checking data.
4. Choose series based on statistical meaning. Distinguish price levels from price indices, production volume from yield and harvested area, enterprises from households or all holdings, and monthly values from cumulative year-to-date values. For multi-dataset tasks, document differences in classifications and population; identical labels alone do not establish comparability.

```sh
python <skill-dir>/scripts/ukrstat.py catalogue agricultural crop harvest price
python <skill-dir>/scripts/ukrstat.py inspect DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD
python <skill-dir>/scripts/ukrstat.py codes DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD INDICATOR --search price
python <skill-dir>/scripts/ukrstat.py codes DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD AGRICULTURAL_PRODUCT_TYPE --search wheat
python <skill-dir>/scripts/ukrstat.py availability DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD --select AGRICULTURAL_PRODUCT_TYPE=WHEAT --select FREQ=A
```

Use `--out file.json` to save discovery results rather than load large dictionaries into context. `topics --out topics.json` returns category schemes and categorisations if browsing the portal's topic hierarchy helps. These associations can refer to historical scheme versions; match agency, ID, version and category path carefully. Metadata is cached for 24 hours; put `--refresh` before the command to bypass it. Flow versions and DSD versions are different; never substitute one for the other.

## Retrieval

Use named `--select DIMENSION=CODE` filters derived from inspected metadata. Commas select multiple codes. Unspecified dimensions remain unrestricted, so check series counts and remaining dimensions before a full download. `--last 1` limits observations **per series**, not the number of series. Partition large requests by geography, product, or time; an HTTP error is not evidence of absent data.

Use ISO dates with `--start YYYY-MM-DD --end YYYY-MM-DD`. Ukrstat's 3.0 endpoint silently ignored legacy `startPeriod`/`endPeriod` in live tests. Bare years in its `c[TIME_PERIOD]` filters returned empty data. The helper uses tested full-date ranges. Check returned periods and counts; never infer absence from one empty query.

```sh
python <skill-dir>/scripts/ukrstat.py fetch DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD --select INDICATOR=APRI_AGR_OUT_ENT_APRC --select REGION=UA00000000000000000 --select AGRICULTURAL_PRODUCT_TYPE=WHEAT --select FREQ=A --start 2020-01-01 --end 2024-12-31 --out wheat-prices
```

The output directory must be new. Deliver `data.csv` and `data.json`, backed by `raw.json`, `structure.json`, `flow.json`, `requests.json`, and `manifest.json`. Codes stay intact; `_LABEL_EN` and `_LABEL_UK` fields add readable labels with fallback when a translation is missing. Observation values retain their source representation (often numeric strings); nulls remain null. Multilingual notes remain objects in JSON and JSON text in CSV. Source JSON is parsed and reserialized; request hashes refer to the original HTTP bytes.

Keep every identifying dimension, units, scale, status flags, and dataset/series/observation notes. Preserve period strings such as `2024`, `2024-Q1`, or `2024-M01`; do not coerce them all into years. Do not fill missing values with zero, silently drop flagged observations, aggregate overlapping totals, convert units, or merge distinct series. Unexpected response shapes must be inspected; the helper fails rather than guessing and saves the source first.

Report the selected flow and concrete versions, series definitions, actual observed periods, row/series counts, files, units/scale, and material coverage or comparability notes. Say exactly which scope was searched when a suitable series is not found. Retrieval ends here; a separate analysis task may consume the extracts.

Read [references/service-notes.md](references/service-notes.md) for endpoint mechanics, tested agricultural examples, known limitations, and authoritative documentation.
