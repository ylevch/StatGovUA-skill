# Contributing

Bug reports and focused pull requests are welcome. Keep this skill scoped to Ukrstat discovery, metadata, availability, and retrieval. Modelling and general statistical analysis are outside its scope.

## Report a bug

Include the helper command, Python version, operating system, expected behavior, actual behavior, and any HTTP status or error. For a service issue, include the public request URL, flow/DSD versions, and retrieval date when available. Review attachments for local paths, credentials, and unrelated data before posting.

Do not equate an empty query result or network failure with a dataset being absent.

## Make a change

1. Create a branch and keep the change focused.
2. Add a regression test when behavior changes. Prefer offline fixtures over live API calls in CI.
3. Run `python -m unittest discover -s tests -v` and the helper's `--help` command.
4. Update the skill/reference documentation when the change affects how an agent should use the service.
5. Explain the problem, resulting behavior, and verification in the pull request.

Use Python 3.10-compatible standard-library code. Avoid runtime dependencies unless a concrete retrieval need justifies them. Keep raw values, nulls, flags, units, notes, and identifying dimensions intact. Do not silently repair or aggregate source data.

The [command-line reference](docs/cli.md) covers direct helper usage and output formats. API caveats and historical verification details are in the [service notes](ukrstat/references/service-notes.md) and [research report](RESEARCH.md).

New fixtures should be small, public, attributed, and free of machine-specific paths or secrets. Note whether a fixture is an unmodified response, reserialized response, or reduced structure. Do not commit caches or complete research/download directories.

By contributing original work, you agree to make it available under this repository's MIT license. Third-party material must retain its attribution and applicable terms.
