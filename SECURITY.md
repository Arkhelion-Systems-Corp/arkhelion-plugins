# Security

## Report a problem privately

Please do not open a public issue for a security problem.

Open this repository's **Security** tab and click
**Report a vulnerability**. Only Arkhelion can read that report.

We aim to reply within 7 days, and to ship a fix as soon as it is
confirmed. We will credit you in the CHANGELOG if you would like.

## What is in scope

- Any plugin in `plugins/`
- The marketplace file in `.claude-plugin/`

## How the plugins are built to stay safe

- No network: the page makers open no network connection.
- No secrets: no plugin asks for a key, token or password.
- No hooks, servers or background jobs: each plugin is one skill and
  two Python files that lay out the page (`make_page.py` and
  `onepage.py`).
- Plain source: every file is readable text, except these binary files:
  - each plugin's icon, `.claude-plugin/icon.png`;
  - the five pinned font files in each plugin's `scripts/fonts/` folder,
    under the SIL Open Font License (`OFL.txt` beside them);
  - the sample page picture, `assets/sample-appointment-page.png`;
  - one store picture for each plugin, in `assets/listing/`.
- Every plugin's package check and tests run on each change.

## Supported versions

Only the newest version of each plugin gets fixes.
