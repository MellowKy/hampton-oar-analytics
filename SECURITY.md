# Security and compliance

Owner: Kyree Sullivan. This repo is public and must stay safe to publish
at every commit.

## Data classification

- **Public data only.** Every dataset here comes from IPEDS complete data
  files published by NCES. Institution-level aggregates only.
- **No PII.** No student, employee, applicant, or patient records. No
  names, emails, IDs, or dates of birth for any individual. Institution
  names and UNITIDs are public directory data.
- **FERPA:** no education records of any student are collected, stored,
  or derived here. If a future feature ever touches student-level data,
  it does not ship in this repo; it requires a separate private system,
  a legitimate educational interest, and written institutional approval
  before any code is written.
- **HIPAA:** no protected health information (PHI) is collected, stored,
  or derived here, and none belongs in this repo. Any future health-data
  work requires a separate compliant environment and a business
  associate agreement before any code is written.
- **Internal institutional data:** none. No employer-internal extracts,
  dashboards, or numbers. If it is not in the public IPEDS files, it is
  not here.

## Secrets

- No secrets in git, ever: no API keys, tokens, passwords, or private
  keys, in code, config, notebooks, or history.
- Runtime secrets come from `.env` (gitignored). `.env.example` carries
  placeholders only.
- If a secret is ever committed: rotate it first, then remove it, then
  purge history before any further publishing. Removal alone is not
  remediation.

## Handling rules

- Bronze raw downloads are gitignored and reproducible from the pull
  script; silver/gold databases are gitignored build outputs.
- Small-cell caution: IPEDS aggregates are published as-is by NCES; do
  not add derived cuts that could re-identify individuals. Peer medians
  are computed over peer groups, never over individuals.
- Dependencies are pinned in `uv.lock`; review Dependabot alerts.
- Every change lands by pull request with tests and lint green.

## Reporting

Found a problem? Open a GitHub issue without including any sensitive
values, or contact the owner through the Mellowego website assessment
form.
