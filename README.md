# DummyPayTesting

Automated tests for DummyPay. The suite combines browser UI checks with Supabase API calls to verify sign-in, dashboard, history, notifications, settings, wallets, simulated payment cards and bank accounts, and transfers from both sender and recipient perspectives.

## Test Documents and Results

- [Software Test Plan (STP)](docs/STP.md)
- [Software Test Description (STD)](docs/STD.md)
- [Latest local HTML test report](reports/test-report.html). Each pytest run updates the report with results for the selected tests. Download CI reports from the `test-output` artifact.
- [Firefox and WebKit smoke report](reports/cross-browser-smoke.html). Available locally after a cross-browser smoke run.

The historical November 26, 2026 run used Chromium on Windows with Python 3.15. Of the 29 cases, 26 passed, 2 were skipped, and 1 was recorded as an expected failure (XFail). Password reset was skipped in that run. The mark-as-read case skipped because there were no unread notifications. The history filter case recorded an XFail because the GBP label remained selected after clearing the filters.

Chromium collection yields 47 cases across 10 active modules, including 5 marked `smoke`, 25 marked `regression`, and 17 unmarked cases. The full-suite command includes all three groups. The recipient API test runs without a browser.

| Module | Cases | Coverage |
| --- | ---: | --- |
| `test_login.py` | 3 | Valid and invalid sign-in, password reset navigation |
| `test_dashboard.py` | 4 | Total balance in the display currency, links to Send Money, history, and notifications |
| `test_history.py` | 6 | Pagination, type and currency filters, empty state, details, and filter reset |
| `test_notifications.py` | 3 | Unread badge count, filters, and marking all notifications as read |
| `test_sendMoney.py` | 4 | Unknown recipient, invalid transfer quote amounts, and transfer visibility in history |
| `test_settings.py` | 9 | Change and Save button states, display-name validation, save requests, and persistence after reload |
| `test_receiveMoney.py` | 1 | Completed transfer and recipient ILS wallet balance increase |
| `test_wallets.py` | 5 | Active navigation, page heading, add-wallet dialog, conversion, and exchange-rate section |
| `test_payment_card.py` | 6 | Active navigation, page heading, simulated card addition and removal, expired card, and invalid Visa length |
| `test_bank_accounts.py` | 6 | Active navigation, page heading, simulated account addition and removal, holder-name and IBAN validation |

## Technologies

| Component | Purpose |
| --- | --- |
| Python 3.14 | CI runtime |
| Playwright 1.64.1 | Browser automation via the sync API, screenshots, video, and traces |
| pytest 9.2.0 and pytest-playwright 0.10.0 | Discovery, execution, fixtures, and browser selection |
| pytest-html 4.2.0 | HTML reports with results and step screenshots from the settings tests |
| requests and python-dotenv | HTTP requests and loading settings from `.env` |
| Supabase and Vercel | Authentication, REST/RPC, and hosting for the DummyPay UI |
| GitHub Actions | Automated execution and upload of reports and failure artifacts |

## Browsers and Operating Systems

| Operating system | Browser | Project status |
| --- | --- | --- |
| Ubuntu Linux (`ubuntu-latest`) | Chromium | Configured in GitHub Actions |
| Windows | Chromium | See the local report for the latest execution |
| Windows | Firefox and WebKit | All five smoke tests passed in each engine. Regression coverage remains unverified |
| Linux and macOS | Firefox and WebKit | Available in Playwright subject to system requirements. Project compatibility remains unverified |
| Windows, Linux, and macOS | Google Chrome and Microsoft Edge | Playwright channels are available for installed browsers. Project compatibility remains unverified |

WebKit provides engine coverage relevant to Safari. See the official Playwright documentation for supported operating systems and browser channels. [System requirements](https://playwright.dev/python/docs/intro#system-requirements) · [Browsers](https://playwright.dev/python/docs/browsers)

## Installation and Configuration

From the repository root, make sure Python 3.14 is on your PATH, then create and activate a virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS, activate it with `source .venv/bin/activate`. Install the dependencies and Chromium.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
```

On Linux, you can also install browser system dependencies with `python -m playwright install --with-deps chromium`.

Create a `.env` file in the repository root with values for the test environment.

```dotenv
TEST_USER_EMAIL=
TEST_USER_PASSWORD=
SUPABASE_ANON_KEY=
TEST_RECIPIENT_EMAIL=
TEST_RECIPIENT_NAME=
TEST_RECIPIENT_PASSWORD=
NAMEUSER=
BankName=
Country=
Currency=
IBANNum=
CARDNUMBER=
EXPIRY=
CVV=
# Optional: lets local runs open GitHub Issues (see "Bug Tracking with GitHub Issues")
GITHUB_TOKEN=
```

The backend helper requires the first three variables at import time, even for `--collect-only`. Use an anon or publishable Supabase key. Set the sender-side recipient email and exact display name, and supply the recipient password for the recipient-balance case. Set `NAMEUSER` and the four bank variables to simulated account details accepted by the form, using the visible Country and Currency option labels. `NAMEUSER` is also the cardholder name. Set `CARDNUMBER`, `EXPIRY` (MM/YY), and `CVV` to a simulated Visa card; the negative card cases change only the number or the expiry. The application and API URLs are defined in `utilities/consts.py` and `utilities/backend/backendBase.py`. Git ignores `.env`.

Prepare a dedicated sender with an ILS wallet holding at least ILS 20 available for two ILS 10 transfers, an existing recipient with exactly one ILS wallet, and transaction history with at least one sent ILS transaction and no GBP transactions. Seed more than 20 transactions to exercise navigation between pages. The mark-as-read test requires an unread notification. A full run can send two ILS 10 transfers, mark notifications as read, and add or remove simulated bank accounts and cards. The add cases work with any starting count, including an empty list. The negative bank-account cases need at least one existing account, and the remove cases skip when the list is empty. Use disposable test records because removal can act on an existing record. The wallet dialog case requires EUR to be available for selection. The display-name persistence test attempts to restore the original name in a `finally` block. Run tests serially when they share an account.

## Running Tests and Generating Reports

```sh
python -m pytest --collect-only -q -o addopts=
python -m pytest -m smoke
python -m pytest -m regression
python -m pytest tests/test_settings.py --headed
python -m pytest --strict-markers --browser chromium
```

The last command runs all cases, including the 17 unmarked cases. Each normal run writes a standalone report to `reports/test-report.html`, including when tests fail. A filtered run reports the selected cases. Use `--html=reports/another-run.html --self-contained-html` to keep a separate report. Collection with `--collect-only` leaves the default report untouched. Settings in `pytest.ini` retain failure screenshots, traces, and video under `test-results/`. To open a trace locally, run `python -m playwright show-trace PATH_TO_TRACE_ZIP`. At the end of a local run, the report opens in the default browser. Add `--no-open-report` to skip this. It never opens in CI.

Generate the optional settings-only report to view step screenshots. The existing presentation report generator uses Hebrew labels.

```sh
python -m pytest tests/test_settings.py --html=reports/settings-pytest.html --self-contained-html
python scripts/buildSettingsReport.py reports/settings-pytest.html reports/settings-report.html
```

To run smoke tests in Firefox and WebKit, install both engines and select them in pytest.

```sh
python -m playwright install firefox webkit
python -m pytest -m smoke --browser firefox --browser webkit --html=reports/cross-browser-smoke.html --self-contained-html
```

## Repository Structure

- `tests/` contains ten test modules.
- `pages/` contains `basePage.py` and nine feature Page Objects mapped in the STD.
- `utilities/backend/` contains sign-in, authenticated browser state, REST/RPC calls, and transfer helpers.
- `utilities/bugTracker.py` is a pytest plugin that opens GitHub Issues for failures and links them to XFAIL results.
- `conftest.py` and `pytest.ini` contain fixtures, markers, and run defaults. Authenticated browser fixtures and API helpers reuse a per-account Supabase session cached in memory. Each browser case gets an isolated context that closes after the test. Login tests exercise the form directly.
- `scripts/` contains the settings report generator.
- `docs/` contains the test documents. `reports/` contains locally generated HTML reports.

## GitHub Actions

The workflow in `.github/workflows/ci.yml` runs on pushes to `main`, pull requests from the same repository, and manual dispatch. The job excludes Dependabot. Define the fourteen configuration variables as secrets in `myEnvironment`. The workflow maps `BANKNAME`, `COUNTRY`, `CURRENCY`, and `IBANNUM` to the mixed-case variables used by the tests and passes `NAMEUSER`, `CARDNUMBER`, `EXPIRY`, and `CVV` unchanged. The job has `issues: write` permission and passes the built-in `GITHUB_TOKEN`, so failures open GitHub Issues. Download `test-output` from the workflow run in the Actions tab. Reports and screenshots may contain test account information. Keep locally generated reports out of commits.

## Bug Tracking with GitHub Issues

`utilities/bugTracker.py` is loaded as a pytest plugin from `conftest.py`. When a test fails an assertion or records an XFAIL, it opens a GitHub Issue labeled `automated-bug`, or reuses the open issue for the same test, and adds the link to the XFAIL reason, the console output, and the HTML report. Setup errors, timeouts, and other non-assertion exceptions do not open issues. A closed issue is not reused, so a regression opens a new one.

For a known product bug, check the exact symptom and call `xfailKnownBug("short description")` instead of `pytest.xfail`. If no issue can be found or opened, the original failure stays visible. See `test_historyClearResetsFilterLabels` for an example.

- `GITHUB_TOKEN` needs Issues write access. Without it, local runs only find existing issues in a public repository and open none.
- `GITHUB_REPOSITORY` (`owner/repo`) defaults to the `origin` remote.
- `--no-github-issues` or `GITHUB_ISSUES=0` turns the plugin off, for example while debugging tests locally.

Values of the account credentials, `NAMEUSER`, `BankName`, `IBANNum`, the card variables, and `GITHUB_TOKEN` are replaced with `***` before anything is sent to GitHub. A card number formatted differently from `CARDNUMBER` (for example with spaces) is not masked.
