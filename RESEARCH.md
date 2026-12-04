# Ukrstat SDMX skill: findings and verification

Research and live requests: 22 October 2026.

The service supports the requested workflow: discover topics and datasets, inspect series definitions and labels, narrow actual availability, and retrieve machine-readable data. The reusable skill is in [ukrstat/SKILL.md](ukrstat/SKILL.md), with a Python standard-library helper. Copy the entire `ukrstat` folder into the target agent's skill directory; its instructions and scripts are independent of Codex-specific tools. This project contains the skill source, experiments, and sample outputs; it does not install anything globally.

## What the service exposes

The latest-flow catalogue returned **121 datasets**. English and Ukrainian names are present on dataflows, concepts, codelists, and codes. A category scheme supplies portal topics, with categorisations linking flows into the topic hierarchy. Catalogue search is the quickest first step; topic associations are a larger optional request and include historical references.

Discovery follows this graph:

```text
category scheme ← categorisation → dataflow → DSD
                                            ├─ dimensions, positions, time
                                            ├─ measures
                                            └─ attributes + attachment levels
                                                  ↓ concept identity
                                             concept scheme
                                                  ↓ core representation
                                               codelist → codes + bilingual labels
```

A component's local representation takes precedence over the concept's inherited representation. `references=descendants` returned all required code and concept definitions for the three structures tested. Shared geography lists make these responses around 5 MB, which justifies a local metadata cache and compact search commands rather than repeatedly loading entire responses into agent context.

Dataflow and DSD versions are distinct. URNs can carry expressions such as `18.0+.0`; requests resolve them to concrete artefacts. The helper saves flow and structure snapshots, resolved versions, request URLs, retrieval times, and source HTTP hashes. Metadata caches expire after 24 hours and can be bypassed with `--refresh`; actual data and availability are fetched fresh.

## Important experimental findings

| Test | Observed result | Skill behavior |
|---|---|---|
| Legacy `startPeriod=2020&endPeriod=2024` on REST 3.0 | Returned 2015–2025 | Avoid these parameters |
| `c[TIME_PERIOD]=ge:2020+le:2024` | Empty observations | Use full ISO dates |
| `c[TIME_PERIOD]=ge:2020-01-01+le:2024-12-31` | Returned exactly 2020–2024 | Helper constructs this syntax |
| Allowed vs actual indicators | Price codelist contains indicators absent from the annual wheat availability result | Inspect availability and a data slice |
| `lastNObservations=2` | Different indicators ended in different years | Treat as per-series limit |
| JSON observation time entries | Use `value`, sometimes in unsorted order | Decode actual response indices |
| Missing values | Null value accompanied by observation flag code `0` | Preserve nulls and flags |
| Dataset attributes | Inline arrays containing bilingual notes | Decode and retain all attachment levels |
| CSV negotiation with `labels=both` | Accepted; labels on columns | JSON plus structure is the tested export path |

Your original traversal approach remains useful. The most consequential changes are verified time filtering, local-representation precedence, reuse of descendant metadata, actual-availability checks, explicit errors, and preservation of units, scaling, flags, and notes. The helper does not aggregate, model, or silently normalize source values.

## Agricultural proof of concept

Found and downloaded:

| Extract | Flow | Series | Observations |
|---|---|---|---|
| Wheat prices | `DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD` | Enterprise average sale price; wheat; Ukraine; annual | 5, 2020–2024 |
| Wheat harvests | `DF_AREA_HARVESTS_CROP_YIELD_A` | Gross production; wheat; enterprises; all lands; total size; Ukraine; annual | 5, 2020–2024 |
| France services trade | `DF_FOREIGN_TRADE_SERVICES` | Export and import; total services; Ukraine–France; annual | 10, 2020–2024 |
| Monthly wheat prices | `DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD` | Enterprise average sale price; wheat; Ukraine; monthly | 11, `2024-M01`–`2024-M11` |

Recorded responses and reduced structure fixtures are published in [tests/fixtures](tests/fixtures/README.md). Full local downloads are excluded from version control because they contain large shared codelists and machine-specific manifest paths. New downloads produced by the helper include labelled CSV and JSON, the source data response, structural metadata, and a provenance manifest.

The price source labels the unit as **UAH**, scale units, without establishing the physical denominator in that label. The harvest source labels its unit **Hundredweight**, scale thousands. A later analyst must establish methodology and unit meaning before conversion or regression. Price and harvest product codes differ (`WHEAT` versus `C_0040`); their population definitions are not proven identical. Notes identify changes in territorial coverage from 2022. Source values, including any apparent anomalies, are retained without correction.

No regression was performed.

## Verification and limits

Live smoke tests cover catalogue search, indicator search, availability, two agricultural structures, the original services-trade structure, and labelled downloads. Offline tests cover real source observations, null flags, unsorted time indices, bilingual notes, local-codelist overrides, flat observations, multiple measures, and structure indices. The skill frontmatter validator passes.

This is a focused client for the observed Ukrstat SDMX-JSON 2.0 service, not a universal SDMX library. It handles current replacement datasets; history/delta actions fail explicitly. A future missing reference, new response shape, or service change may require adapting the helper; raw responses are saved before data decoding. The helper checks returned component selections and annual year bounds; agents should inspect actual periods for every frequency, especially partial-year requests. No claim is made that all 121 datasets or every format has been tested.

The original exploratory scripts, complete HTTP records, and caches remain local and are excluded from the public repository. Public fixtures retain the responses needed for offline regression tests. Use the helper commands in the README to run fresh discovery and retrieval requests. Skill-specific details and source links are in [ukrstat/references/service-notes.md](ukrstat/references/service-notes.md).

## Primary documentation

- [Ukrstat API overview](https://stat.gov.ua/en/development-api)
- [Ukrstat REST 3.0 reference](https://stat.gov.ua/en/development-api/sdmx-api-v3)
- [Ukrstat metadata traversal examples](https://stat.gov.ua/uk/node/5823)
- [SDMX Technical Working Group REST documentation](https://github.com/sdmx-twg/sdmx-rest/blob/master/doc/index.md)
- [SDMX JSON specification](https://github.com/sdmx-twg/sdmx-json)
