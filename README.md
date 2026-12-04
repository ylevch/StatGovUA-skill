# Ukrstat SDMX skill

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An agent skill for **Codex and Claude Code** that discovers and retrieves statistical data from Ukraine's State Statistics Service.

> Use the ukrstat skill to find agricultural crop prices and harvest data, identify comparable annual series, and save labelled CSV files with their metadata.

The skill searches datasets, resolves English and Ukrainian labels, checks series availability, and saves data with source information.

## What it does

- Finds datasets and indicators by topic, in English or Ukrainian.
- Identifies available series, periods, regions, and units.
- Downloads CSV and JSON with readable labels.
- Preserves source codes, flags, notes, and metadata.

## Install

Send this message to Codex or Claude Code:

```text
Install the ukrstat skill from https://github.com/ylevch/StatGovUA-skill.
The skill is in the ukrstat/ directory. Install it for my user so it is
available across projects, including its scripts and references.
```

The agent can download the repository and place the skill in its local skills directory. It may ask for permission to download files or write to that directory. If the skill does not appear, start a new session.

Requires Python 3.10+ and internet access. No API key or additional Python packages are needed.

## Use

Ask in natural language:

> Use the ukrstat skill to find annual wheat prices and harvest volumes for Ukraine and save the data as CSV.

> Find which Ukrstat datasets cover international trade in services.

> Download Ukraine's service exports to France, with English labels and source metadata.

You can also invoke **`$ukrstat`** in Codex or **`/ukrstat`** in Claude Code.

## What you get

CSV and JSON files with the requested observations and readable labels, accompanied by the original data response, dataset definitions, source notes, and download details.

## License and attribution

Original code and documentation are available under the [MIT license](LICENSE). Ukrstat data and metadata remain subject to their source terms. Cite the State Statistics Service of Ukraine and the dataset when using retrieved data.

Independent community project; not affiliated with or endorsed by Ukrstat.
