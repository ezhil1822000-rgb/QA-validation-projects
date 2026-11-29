# QA Validation Projects

Data quality, reconciliation, and automated QA validation suite built in Python and SQL using synthetic datasets only.

## Modules

| Module | Path | Status | What It Covers |
| :--- | :--- | :--- | :--- |
| **1. CSV Validator, Reconciliation & Pytest Suite** | `src/csv_validator.py`, `src/reconciliation.py`, `config/rules.json`, `tests/`, `pytest.ini` | Implemented | Safe raw CSV loading, config-driven schema/rule checks, duplicate/null/domain audits, outer-merge reconciliation, and 12 automated `pytest` cases (fixtures, parametrization, `pytest.raises`, and custom markers) |
| **2. SQL Reconciliation & Window Checks** | `sql/mini_northwind.sql`, `sql/reconciliation.sql` | In Progress | MySQL seed schema and source-vs-target reconciliation (`LEFT`/`RIGHT JOIN` + `CASE`); window-function drift and dedupe checks planned |
| **3. API Validator & Offline Mocks** | `src/api_validator.py`, `tests/test_api_validator.py` | Planned | HTTP status, JSON schema, timeout, env-var auth, and `unittest.mock` failure simulations |
| **4. Playwright POM UI Suite & CI** | `ui_tests/`, `.github/workflows/ci.yml` | Planned | Page Object Model E2E tests, `page.route` network mocking, and headless GitHub Actions CI |

## How to Run Locally

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pandas pytest

# Run validation and reconciliation scripts
python src/csv_validator.py
python src/reconciliation.py

# Run full test suite (12 cases)
pytest -v -ra --tb=short

# Run selected test subsets by marker (-m) or keyword (-k)
pytest -m "schema" -v
pytest -m "rules" -v
pytest -k "missing" -v
~~~

## Evidence & Verification

Pre-run independent Excel checks (`evidence/defect_list_survey.md`) and the CSV validator validation report (`evidence/reports/csv_validator_validation_report.md`) are stored under `evidence/`. Additional module validation reports and Jira-style bug reports will be added as remaining modules are completed.

## Known Limits

- Uses synthetic practice datasets only (no client or production data).
- `src/reconciliation.py` reports source and target group aggregates side by side without an automated per-group diff flag and does not deduplicate join keys before merging.
- SQL window-function queries, Jira-style bug reports, the API validator, Playwright UI suite, and GitHub Actions CI workflow are planned for upcoming milestones.