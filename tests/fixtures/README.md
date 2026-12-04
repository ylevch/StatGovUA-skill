# Recorded public-data fixtures

Source: **State Statistics Service of Ukraine (Ukrstat)**, public [SDMX API](https://stat.gov.ua/en/development-api), retrieved 22 October 2026.

Base endpoint: `https://stat.gov.ua/sdmx/workspaces/default:integration/registry/sdmx/3.0`

| Files | Source flow and selection |
|---|---|
| `price-sample.json` | `SSSU:DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD(13.0.5)`, Ukraine, wheat, annual, last 2 observations per series |
| `wheat-prices.json`, `wheat-prices-structure.json` | Same flow, `APRI_AGR_OUT_ENT_APRC`, Ukraine, wheat, annual, 2020–2024; DSD 10.0.0 |
| `wheat-harvests.json`, `wheat-harvests-structure.json` | `SSSU:DF_AREA_HARVESTS_CROP_YIELD_A(2.0.1)`, `VOL_AGRICULTURAL_CROP`, Ukraine, wheat `C_0040`, enterprises, all land, total size, 2020–2024; DSD 18.0.0 |
| `france-services.json`, `france-services-structure.json` | `SSSU:DF_FOREIGN_TRADE_SERVICES(12.0.0)`, Ukraine, France, total services, annual, 2020–2024; DSD 8.0.0 |
| `wheat-prices-monthly.json` | Agricultural sales flow above, `APRI_AGR_OUT_ENT_APRC`, Ukraine, wheat, monthly, requested dates 2024-01-01–2024-12-31 |

Data responses are parsed and reserialized JSON. Structure fixtures retain the original DSD/concept definitions but reduce codelists to codes needed by the recorded observations; they are **not complete codelists** and must not be used for live discovery. Dataset and series notes are retained for decoding tests. These fixtures establish parser behavior, not current statistical results or analytical comparability.

Data and metadata are third-party source material. The repository's MIT software license does not relicense Ukrstat material. Consult source terms for further use and attribute Ukrstat and the specific dataset.
