import re
from playwright.sync_api import expect 
import os
import pytest

def test_check_button_menu(bank_accounts_page):
    button = bank_accounts_page.get_bank_accounts_link()
    # מחלקת bg-primary אחראית לצבע רגע לראות שזה קיים בכפתור ומכך הכפתור מוגדש
    expect(button).to_have_class(re.compile(r"\bbg-primary\b"))


def test_check_header(bank_accounts_page):
    header = bank_accounts_page.get_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Bank Accounts")


def test_add_bank_account(bank_accounts_page):
    # Wait for the page to finish loading
    bank_accounts_page.page.wait_for_load_state("networkidle")

    # Wait until the bank accounts section is loaded
    expect(bank_accounts_page.get_header()).to_be_visible()

    # Get the initial bank accounts count
    accounts = bank_accounts_page.get_bank_accounts()
    initial_count = bank_accounts_page.get_account_count()
    print(f"Initial accounts count: {initial_count}")

    # Verify the initial state
    if initial_count == 0:
        expect(
            bank_accounts_page.get_empty_state_message()
        ).to_be_visible()
    else:
        expect(accounts.first).to_be_visible()
 
    # Get account data from .env
    bank_name = os.getenv("BankName")
    account_name = os.getenv("NameUser")
    iban = os.getenv("IBANNum")
    country = os.getenv("Country")
    currency = os.getenv("Currency")

    last_digits = iban[-4:]

    # Open Add Bank Account dialog
    bank_accounts_page.clickAddBankAccount()

    header = bank_accounts_page.get_add_card_dialog_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a simulated bank account")

    # Fill account details
    bank_accounts_page.fill_account_name(account_name)
    bank_accounts_page.fill_bank_name(bank_name)
    bank_accounts_page.fill_country(country)
    bank_accounts_page.fill_currency(currency)
    bank_accounts_page.fill_IBAN(iban)

    # Add the bank account
    bank_accounts_page.click_add_bank_account()

    # Verify the account count increased by one
    expect(accounts).to_have_count(initial_count + 1, timeout=15000)

    # Locate the last account in the list (the newly added account)
    new_account = bank_accounts_page.get_account_by_last_digits(last_digits).last

    # Verify account details
    expect(new_account).to_be_visible()
    expect(new_account).to_contain_text(bank_name)
    expect(new_account).to_contain_text(account_name)
    expect(new_account).to_contain_text(
        f"Account •••• {last_digits}"
    )

    print(f"Successfully added {bank_name}")
    print(f"Account last digits: {last_digits}")
    print(f"Accounts count increased from {initial_count} to {initial_count + 1}")

def test_negtive_add_bank_account_name(bank_accounts_page):
    bank_accounts_page.page.wait_for_load_state("networkidle")

    # accounts = bank_accounts_page.get_bank_accounts()
    # expect(accounts.first).to_be_visible()

    # initial_count = accounts.count()
    # print(f"Initial accounts count: {initial_count}")
    
    bank_accounts_page.clickAddBankAccount()
    header = bank_accounts_page.get_add_card_dialog_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a simulated bank account")
    bank_accounts_page.fill_account_name("")
    bank_accounts_page.fill_bank_name(os.getenv("BankName"))
    bank_accounts_page.fill_country(os.getenv("Country"))
    bank_accounts_page.fill_currency(os.getenv("Currency"))
    bank_accounts_page.fill_IBAN(os.getenv("IBANNum"))
    bank_accounts_page.click_add_bank_account()
    alert = bank_accounts_page.get_alert()
    alert = alert.filter(has_text="Account holder name must be 2–100 characters.")
    expect(alert).to_have_text("Account holder name must be 2–100 characters.")
    bank_accounts_page.click_cancel()

    # expect(accounts).to_have_count(initial_count)
    


def test_negtive_add_bank_account_iban(bank_accounts_page):
    bank_accounts_page.page.wait_for_load_state("networkidle")

    accounts = bank_accounts_page.get_bank_accounts()
    print(f"++++++++++++{accounts}++++++++++++\n+++++++++{accounts.first}+++++++++")
    expect(accounts.first).to_be_visible()

    initial_count = accounts.count()
    print(f"Initial accounts count: {initial_count}")
    bank_accounts_page.clickAddBankAccount()
    bank_accounts_page.fill_account_name(os.getenv("NameUser"))
    bank_accounts_page.fill_bank_name(os.getenv("BankName"))
    bank_accounts_page.fill_country(os.getenv("Country"))
    bank_accounts_page.fill_currency(os.getenv("Currency"))
    bank_accounts_page.fill_IBAN("AS")
    bank_accounts_page.click_add_bank_account()
    alert = bank_accounts_page.get_alert()
    alert = alert.filter(has_text="IBAN format is not valid.")
    expect(alert).to_have_text("IBAN format is not valid.")
    bank_accounts_page.click_cancel()

    expect(accounts).to_have_count(initial_count)

def test_remove_account(bank_accounts_page):
    # Wait for the page to finish loading
    bank_accounts_page.page.wait_for_load_state("networkidle")
    expect(bank_accounts_page.get_header()).to_be_visible()

    # Get the initial bank accounts count
    accounts = bank_accounts_page.get_bank_accounts()
    initial_count = bank_accounts_page.get_account_count()
    print(f"Initial accounts count: {initial_count}")

    # Skip the test if no bank accounts exist
    if initial_count == 0:
        pytest.skip("No bank accounts available to remove")

    # Verify that at least one account exists
    expect(accounts.first).to_be_visible()

    # Remove the first bank account
    bank_accounts_page.clickRemoveAccount()

    # Verify the confirmation dialog
    bank_accounts_page.checkCancelRemove()

    # Confirm removal
    bank_accounts_page.clickRemove()

    # Verify the account count decreased by one
    expect(accounts).to_have_count(initial_count - 1, timeout=15000)

    print("Bank account successfully removed")