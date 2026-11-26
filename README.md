# QA Validation Projects

Data quality, reconciliation, and automated QA validation suite built in Python and SQL using synthetic datasets only.

## Modules

| Module | Path | Status | What It Covers |
| :--- | :--- | :--- | :--- |
| **1. CSV Validator & Reconciliation** | `src/csv_validator.py`, `src/reconciliation.py`, `config/rules.json` | Implemented | Safe raw CSV loading, config-driven schema/rule checks, duplicate/null/domain audits, and source-to-target outer-merge reconciliation |
| **2. SQL Reconciliation & Window Checks** | `sql/` | In Progress | Source-vs-target SQL reconciliation (`FULL JOIN` + `CASE`) and window-function drift/dedupe checks |
| **3. API Validator & Offline Mocks** | `src/api_validator.py`, `tests/test_api_validator.py` | Planned | HTTP status, JSON schema, timeout, env-var auth, and `unittest.mock` failure simulations |
| **4. Playwright POM UI Suite & CI** | `ui_tests/`, `.github/workflows/ci.yml` | Planned | Page Object Model E2E tests, `page.route` network mocking, and headless GitHub Actions CI |

## How to Run Locally

~~~bash
python -m venv .venv
.venv\Scripts\activate
pip install pandas pytest

python src/csv_validator.py
python src/reconciliation.py
~~~

## Evidence & Verification

Validation reports, Jira-style bug reports, and independent checks (Excel cross-checks, control totals, and hand counts) are stored under `evidence/`.

## Known Limits

- Uses synthetic practice datasets only (no client or production data).
- `src/reconciliation.py` reports source and target group aggregates side by side without an automated per-group diff flag and does not deduplicate join keys before merging.
- Automated `pytest` suite (`tests/`), API validator, Playwright UI suite, and CI workflow are scaffolded and scheduled for upcoming milestones.
