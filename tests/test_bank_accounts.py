"""Tests for the Bank Accounts page.

Simulated account details come from .env: NameUser, BankName, Country, Currency, IBANNum.
"""

import os
import re

from playwright.sync_api import expect


def fill_bank_account_details(bank_accounts_page, *, account_name=None, iban=None):
    """Fill every form field with valid values from .env.

    Override the holder name or IBAN to test an invalid value.
    """
    if account_name is None:
        account_name = os.getenv("NameUser")
    if iban is None:
        iban = os.getenv("IBANNum")
    bank_accounts_page.fill_account_name(account_name)
    bank_accounts_page.fill_bank_name(os.getenv("BankName"))
    bank_accounts_page.fill_country(os.getenv("Country"))
    bank_accounts_page.fill_currency(os.getenv("Currency"))
    bank_accounts_page.fill_IBAN(iban)


def open_add_account_dialog(bank_accounts_page):
    """Open the Add dialog and check that its heading is shown."""
    bank_accounts_page.clickAddBankAccount()
    header = bank_accounts_page.get_add_card_dialog_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a simulated bank account")


def expect_alert(bank_accounts_page, message):
    print(f"[CHECK] Expecting alert: {message}")
    alert = bank_accounts_page.get_alert().filter(has_text=message)
    expect(alert).to_have_text(message)


def test_check_button_menu(bank_accounts_page):
    # The active page's menu link gets the bg-primary class (highlighted background).
    expect(bank_accounts_page.get_bank_accounts_link()).to_have_class(re.compile(r"\bbg-primary\b"))


def test_check_header(bank_accounts_page):
    header = bank_accounts_page.get_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Bank Accounts")


def test_add_bank_account(bank_accounts_page):
    # Wait for the list to load, otherwise the initial count may wrongly be 0.
    bank_accounts_page.page.wait_for_load_state("networkidle")
    accounts = bank_accounts_page.get_bank_accounts()
    initial_count = accounts.count()
    print(f"[CHECK] Accounts before adding: {initial_count}")

    open_add_account_dialog(bank_accounts_page)
    fill_bank_account_details(bank_accounts_page)
    bank_accounts_page.check_cancel()
    bank_accounts_page.click_add_bank_account()

    # If the server rejected the details, print the error so the failure is easy to understand.
    alerts = bank_accounts_page.get_alert()
    if alerts.count() > 0:
        print(f"[ALERT] {alerts.all_inner_texts()}")

    expect(accounts).to_have_count(initial_count + 1, timeout=15000)
    print(f"[OK] Accounts after adding: {initial_count + 1}")


def test_negative_add_bank_account_name(bank_accounts_page):
    bank_accounts_page.page.wait_for_load_state("networkidle")
    open_add_account_dialog(bank_accounts_page)
    fill_bank_account_details(bank_accounts_page, account_name="")
    bank_accounts_page.click_add_bank_account()
    expect_alert(bank_accounts_page, "Account holder name must be 2–100 characters.")
    bank_accounts_page.click_cancel()


def test_negative_add_bank_account_iban(bank_accounts_page):
    bank_accounts_page.page.wait_for_load_state("networkidle")
    open_add_account_dialog(bank_accounts_page)
    fill_bank_account_details(bank_accounts_page, iban="AS")
    bank_accounts_page.click_add_bank_account()
    expect_alert(bank_accounts_page, "IBAN format is not valid.")
    bank_accounts_page.click_cancel()


def test_remove_account(bank_accounts_page):
    bank_accounts_page.page.wait_for_load_state("networkidle")
    accounts = bank_accounts_page.get_bank_accounts()

    # If there is no account to remove, add one first so the test doesn't depend on the initial state.
    if accounts.count() == 0:
        print("[SETUP] No accounts to remove - adding one first.")
        bank_accounts_page.clickAddBankAccount()
        fill_bank_account_details(bank_accounts_page)
        bank_accounts_page.click_add_bank_account()

    expect(accounts.first).to_be_visible()
    initial_count = accounts.count()
    print(f"[CHECK] Accounts before removing: {initial_count}")

    bank_accounts_page.clickRemoveAccount()
    bank_accounts_page.checkCancelRemove()
    bank_accounts_page.clickRemove()

    expect(accounts).to_have_count(initial_count - 1)
    print(f"[OK] Accounts after removing: {initial_count - 1}")
