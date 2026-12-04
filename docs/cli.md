# Command-line reference


From this repository:

```sh
python ukrstat/scripts/ukrstat.py catalogue agricultural crop harvest price
python ukrstat/scripts/ukrstat.py inspect DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD
python ukrstat/scripts/ukrstat.py codes DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD INDICATOR --search price
python ukrstat/scripts/ukrstat.py availability DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD --select AGRICULTURAL_PRODUCT_TYPE=WHEAT --select FREQ=A
```

Download a bounded annual wheat-price series:

```sh
python ukrstat/scripts/ukrstat.py fetch DF_SALE_AGR_PROD_BY_ENTRPRS_HSHLD --select INDICATOR=APRI_AGR_OUT_ENT_APRC --select REGION=UA00000000000000000 --select AGRICULTURAL_PRODUCT_TYPE=WHEAT --select FREQ=A --start 2020-01-01 --end 2024-12-31 --out outputs/wheat-prices
```

The output directory must be new. Unspecified dimensions remain unrestricted. Search terms are ORed; an empty catalogue query lists all dataflows. Use `--out file.json` on discovery commands to save results. Global options go before the command:

```sh
python ukrstat/scripts/ukrstat.py --refresh catalogue harvest
python ukrstat/scripts/ukrstat.py --cache ./metadata-cache inspect DF_AREA_HARVESTS_CROP_YIELD_A
python ukrstat/scripts/ukrstat.py topics --out outputs/topics.json
python ukrstat/scripts/ukrstat.py --help
```

### Output files

| File | Contents |
|---|---|
| `data.csv`, `data.json` | Flattened observations, codes, labels, attributes, and notes |
| `raw.json` | Parsed and reserialized source data response |
| `structure.json`, `flow.json` | Structural metadata and dataflow snapshot |
| `requests.json` | Request URLs, timestamps, status, content type, and original HTTP-body hashes |
| `manifest.json` | Selection, concrete versions, row/series counts, periods, and output location |

Values preserve the source representation, often numeric strings. Nulls remain null. CSV notes containing multilingual objects are encoded as JSON text. `_LABEL_EN` and `_LABEL_UK` fields use translation fallback where needed. The manifest includes an absolute local output path; review generated bundles before sharing.

Exit codes: `0` success, `1` handled request/validation error, `2` successful fetch with no observations. Metadata is cached for 24 hours; availability and data requests are fresh. Requests use bounded retries for transient errors.

## Service details

See the [service notes](../ukrstat/references/service-notes.md) and [research report](../RESEARCH.md) for API behavior and retrieval limitations.
