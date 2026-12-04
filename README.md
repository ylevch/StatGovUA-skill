# Ukrstat SDMX skill

[![Tests](https://github.com/ylevch/StatGovUA-skill/actions/workflows/test.yml/badge.svg)](https://github.com/ylevch/StatGovUA-skill/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)

An agent skill for **Codex and Claude Code** that discovers and retrieves statistical data from Ukraine's State Statistics Service through its public SDMX API.

> Use the ukrstat skill to find agricultural crop prices and harvest data, identify comparable annual series, and save labelled CSV files with their metadata.

The skill searches datasets, resolves English and Ukrainian labels, checks actual series availability, and saves data with provenance. Analysis and regression belong to a subsequent workflow.

Independent community project; not affiliated with or endorsed by Ukrstat.

## What it does

- Searches the live dataflow catalogue by English or Ukrainian terms, with optional portal topic browsing.
- Inspects dimensions, indicators, codelists, measures, units, and scales.
- Checks which dimension values occur in actual data before downloading.
- Exports CSV and JSON while retaining source codes, bilingual labels, nulls, flags, and coverage notes.
- Records flow/structure versions, request URLs, retrieval times, and source-response hashes.

Python **3.10+**, internet access, and no third-party Python dependencies or API key are required for the helper. Offline tests need no network access.

## Install

Clone this repository:

```sh
git clone https://github.com/ylevch/StatGovUA-skill.git
cd StatGovUA-skill
```

Copy the **entire `ukrstat` directory**, not just `SKILL.md`, to the skill directory for your agent. Choose one location per agent to avoid duplicate skills.

| Agent | Personal installation | Project installation |
|---|---|---|
| Codex | `~/.agents/skills/ukrstat/` | `.agents/skills/ukrstat/` |
| Claude Code | `~/.claude/skills/ukrstat/` | `.claude/skills/ukrstat/` |

For Codex versions configured to use `$CODEX_HOME/skills` (commonly `~/.codex/skills`), use that location instead of creating a second copy. See the current [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills) and [Claude Code skill documentation](https://code.claude.com/docs/en/skills).

Personal installation in PowerShell, run from the clone:

```powershell
# Codex
New-Item -ItemType Directory -Force "$HOME/.agents/skills" | Out-Null
Copy-Item -Recurse ./ukrstat "$HOME/.agents/skills/ukrstat"

# Claude Code
New-Item -ItemType Directory -Force "$HOME/.claude/skills" | Out-Null
Copy-Item -Recurse ./ukrstat "$HOME/.claude/skills/ukrstat"
```

On macOS/Linux, create the chosen parent directory and use `cp -R ukrstat <parent>/ukrstat`. These instructions assume a new destination; review or back up an existing installation before replacing it. Start a new agent session if the skill is not yet listed.

In Codex, ask **“Use $ukrstat to find …”**. In Claude Code, use **`/ukrstat`** followed by your request. Natural-language requests can also trigger the skill automatically.

## Use the helper directly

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

## Service caveats

Live checks on **22 October 2026** found 121 latest dataflows and successfully retrieved annual and monthly wheat prices, annual wheat harvests, and Ukraine–France services trade. These are historical verification results, not a promise of today's catalogue or coverage.

- On the tested REST 3.0 endpoint, legacy `startPeriod`/`endPeriod` parameters were silently ignored. The helper uses full-date `c[TIME_PERIOD]` ranges.
- An allowed codelist value does not guarantee observations. Availability lists do not guarantee every combination exists.
- Preserve periods such as `2024-M01`; do not assume every series contains all months or ends in the same year.
- Unit labels may be insufficient to infer a denominator. Check methodology before conversions or comparisons.
- Territorial coverage and survey populations can change. Preserve notes, especially around 2022.

The helper targets the observed Ukrstat SDMX-JSON 2.0 representation. It rejects delta/history actions and unsupported shapes rather than guessing. See the [research report](RESEARCH.md) and [service notes](ukrstat/references/service-notes.md) for details and source documentation.

## Development

```sh
python -m unittest discover -s tests -v
python ukrstat/scripts/ukrstat.py --help
```

Tests use compact recorded public-data fixtures. CI runs them on Python 3.10 and 3.13, on Linux and Windows, and builds a downloadable skill ZIP containing `ukrstat/` and the software license. Full data downloads and caches are excluded from version control. See [CHANGELOG.md](CHANGELOG.md) for release history.

See [CONTRIBUTING.md](CONTRIBUTING.md) for changes and bug reports, and [SECURITY.md](SECURITY.md) for private security reporting.

## License and data attribution

Original code, skill instructions, and project documentation are available under the [MIT license](LICENSE). Ukrstat data and metadata remain third-party material subject to their source terms; the software license does not relicense them. Recorded fixtures are attributed in [tests/fixtures/README.md](tests/fixtures/README.md). Cite the State Statistics Service of Ukraine and the specific dataset when using retrieved data.
