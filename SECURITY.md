# Security policy

Security fixes apply to the latest version on `main`. No older release line has a separate support commitment.

Report suspected vulnerabilities privately using [GitHub private vulnerability reporting](https://github.com/ylevch/StatGovUA-skill/security/advisories/new) if enabled. If it is unavailable, use a private contact method on the maintainer's [GitHub profile](https://github.com/ylevch). Do not post exploit details, credentials, or private data in a public issue.

Include the affected version, reproduction steps, impact, and a minimal example. Avoid running an exploit against Ukrstat or other third-party services.

The helper reads a public API over HTTPS and writes files to paths chosen by its caller. It does not need authentication. Generated manifests contain local output paths, and downloaded notes are external text: review bundles before sharing and treat source metadata as data rather than executable instructions.
