"""Shared pytest setup: the HTML report and fixtures that open each app page.

Most fixtures build on an already signed-in browser (authenticatedPage),
so tests don't have to go through the sign-in form every time.
"""

import os
import webbrowser
from pathlib import Path

import pytest
from playwright.sync_api import Page

from pages.bankAccountsPage import BankAccounts
from pages.dashboard import DashboardPage
from pages.historyPage import historyPage
from pages.loginPage import LoginPage
from pages.notifications import NotificationsPage
from pages.pageWallets import WalletsPage
from pages.paymentCardPage import PaymentCard
from pages.sendMoney import SendMoneyPage
from pages.settings import SettingsPage
from utilities.backend.browserAuth import createAuthStorageState

# Opens GitHub Issues for bugs and links them to XFAIL results (see utilities/bugTracker.py).
pytest_plugins = ["utilities.bugTracker"]


# ---------- HTML report and console output ----------

@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Write the HTML report to reports/test-report.html (unless --html is given) and add our stylesheet."""
    if config.option.collectonly or not config.pluginmanager.hasplugin("html"):
        return

    project_root = Path(__file__).resolve().parent
    if not config.option.htmlpath:
        config.option.htmlpath = str(project_root / "reports" / "test-report.html")
        config.option.self_contained_html = True

    stylesheet = str(project_root / "scripts" / "test-report.css")
    config.option.css = [stylesheet, *config.option.css]


def pytest_addoption(parser):
    parser.addoption(
        "--no-open-report", action="store_true", default=False,
        help="Don't open the HTML report in the browser when the run ends.",
    )


def pytest_unconfigure(config):
    """Open the HTML report in the default browser at the end of a local run.

    pytest-html writes the report before this hook runs. Skipped in CI
    (the CI variable is set there), on xdist workers, with --collect-only
    and with --no-open-report.
    """
    reportPath = getattr(config.option, "htmlpath", None)
    if (
        not reportPath
        or config.option.collectonly
        or config.getoption("--no-open-report")
        or os.environ.get("CI")
        or hasattr(config, "workerinput")
        or not Path(reportPath).is_file()
    ):
        return
    webbrowser.open(Path(reportPath).resolve().as_uri())


@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):
    report.title = "DummyPay | Test Report"


def pytest_runtest_logstart(nodeid: str) -> None:
    """Print each test name before it runs, so the output is easy to follow."""
    print(f"\n[TEST] {nodeid}", flush=True)


@pytest.fixture(scope="session")
def base_url(pytestconfig):
    # Overrides the pytest-playwright fixture for compatibility with pytest 9.2.
    return pytestconfig.getoption("--base-url") or pytestconfig.getini("base_url") or None


# ---------- Sign-in ----------

@pytest.fixture
def loginPage(page: Page) -> LoginPage:
    """The sign-in page in a signed-out browser, for testing the sign-in form itself."""
    print("[SETUP] Opening sign-in form for the UI login test.", flush=True)
    return LoginPage(page)


@pytest.fixture
def authenticatedPage(new_context) -> Page:
    """A page in a signed-in browser: the session is created via the API and injected into localStorage."""
    print("[SETUP] Loading API authentication state.", flush=True)
    context = new_context(storage_state=createAuthStorageState())
    return context.new_page()


# ---------- Pages opened by URL ----------

@pytest.fixture
def dashboard(authenticatedPage: Page) -> DashboardPage:
    print("[SETUP] Opening Dashboard.", flush=True)
    dashboardPage = DashboardPage(authenticatedPage)
    dashboardPage.open()
    return dashboardPage


@pytest.fixture
def sendMoneyPage(authenticatedPage: Page) -> SendMoneyPage:
    print("[SETUP] Opening Send Money.", flush=True)
    sendMoney = SendMoneyPage(authenticatedPage)
    sendMoney.open()
    return sendMoney


@pytest.fixture
def history(authenticatedPage: Page) -> historyPage:
    print("[SETUP] Opening Transaction History.", flush=True)
    historyView = historyPage(authenticatedPage)
    historyView.open()
    return historyView


@pytest.fixture
def notifications(authenticatedPage: Page) -> NotificationsPage:
    print("[SETUP] Opening Notifications.", flush=True)
    notificationPage = NotificationsPage(authenticatedPage)
    notificationPage.open()
    return notificationPage


@pytest.fixture
def settings(authenticatedPage: Page) -> SettingsPage:
    print("[SETUP] Opening Profile & Settings.", flush=True)
    settingsPage = SettingsPage(authenticatedPage)
    settingsPage.open()
    return settingsPage


# ---------- Pages opened from the menu (starting at the Dashboard) ----------

@pytest.fixture
def wallets_page(dashboard: DashboardPage) -> WalletsPage:
    print("[SETUP] Opening Wallets from the menu.", flush=True)
    wallets = WalletsPage(dashboard.page)
    wallets.open()
    return wallets


@pytest.fixture
def payment_cards_page(dashboard: DashboardPage) -> PaymentCard:
    print("[SETUP] Opening Payment Cards from the menu.", flush=True)
    paymentCards = PaymentCard(dashboard.page)
    paymentCards.open()
    return paymentCards


@pytest.fixture
def bank_accounts_page(dashboard: DashboardPage) -> BankAccounts:
    print("[SETUP] Opening Bank Accounts from the menu.", flush=True)
    bankAccounts = BankAccounts(dashboard.page)
    bankAccounts.open()
    return bankAccounts
