# Data inventory

Every dataset in this repo, its source, classification, and handling.
Update this file in the same pull request as any data change.

| Dataset | Source | Classification | Grain | Stored |
|---|---|---|---|---|
| IPEDS directory (HD) | NCES complete data files | Public | Institution | Bronze CSV, gitignored |
| IPEDS enrollment (EF) | NCES complete data files | Public aggregate | Institution × level/line | Bronze CSV, gitignored |
| IPEDS completions (C) | NCES complete data files | Public aggregate | Institution × program × award | Bronze CSV, gitignored |
| IPEDS admissions (ADM) | NCES complete data files | Public aggregate | Institution | Bronze CSV, gitignored |
| IPEDS financial aid (SFA) | NCES complete data files | Public aggregate | Institution | Bronze CSV, gitignored |
| IPEDS finance (F1A) | NCES complete data files | Public aggregate | Institution | Bronze CSV, gitignored |
| IPEDS graduation rates (GR) | NCES complete data files | Public aggregate | Institution × cohort | Bronze CSV, gitignored |
| Silver tables | Built from bronze | Public aggregate | Per component | DuckDB, gitignored |
| Gold marts | Built from silver | Public aggregate + peer medians | Institution / program | DuckDB, gitignored |

Not present, by design: student-level records (FERPA), health records
(HIPAA/PHI), employee records, applicant records, internal institutional
extracts, credentials of any kind. See `SECURITY.md`.
