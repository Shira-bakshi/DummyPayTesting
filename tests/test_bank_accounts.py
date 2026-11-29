import re
from playwright.sync_api import expect 
import os

def test_check_button_menu(bank_accounts_page):
    button = bank_accounts_page.get_bank_accounts_link()
# מחלקת bg-primary אחראית לצבע רגע לראות שזה קיים בכפתור ומכך הכפתור מוגדש
    expect(button).to_have_class(
        re.compile(r"\bbg-primary\b")
    )


def test_check_header(bank_accounts_page):
    header = bank_accounts_page.get_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Bank Accounts")


def test_add_bank_account(bank_accounts_page):
    bank_accounts_page.page.wait_for_load_state("networkidle")

    accounts = bank_accounts_page.get_bank_accounts()
    # expect(accounts.first).to_be_visible()

    initial_count = accounts.count()
    print(f"Initial accounts count: {initial_count}")

    bank_accounts_page.clickAddBankAccount()
    header = bank_accounts_page.get_add_card_dialog_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a simulated bank account")

    bank_accounts_page.fill_account_name(os.getenv("NameUser"))
    bank_accounts_page.fill_bank_name(os.getenv("BankName"))
    bank_accounts_page.fill_country(os.getenv("Country"))
    bank_accounts_page.fill_currency(os.getenv("Currency"))
    bank_accounts_page.fill_IBAN(os.getenv("IBANNum"))

    bank_accounts_page.chack_cancel()
    bank_accounts_page.click_add_bank_account()

    alerts = bank_accounts_page.get_alert()
    if alerts.count() > 0:
        print("ALERT:", alerts.all_inner_texts())

    expect(accounts).to_have_count(initial_count + 1, timeout=15000)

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

    # accounts = bank_accounts_page.get_bank_accounts()
    # expect(accounts.first).to_be_visible()

    # initial_count = accounts.count()
    # print(f"Initial accounts count: {initial_count}")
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

    # expect(accounts).to_have_count(initial_count)

def test_remove_account(bank_accounts_page):
    bank_accounts_page.page.wait_for_load_state("networkidle")

    accounts = bank_accounts_page.get_bank_accounts()

    if accounts.count() == 0:
        bank_accounts_page.clickAddBankAccount()
        bank_accounts_page.fill_account_name(os.getenv("NameUser"))
        bank_accounts_page.fill_bank_name(os.getenv("BankName"))
        bank_accounts_page.fill_country(os.getenv("Country"))
        bank_accounts_page.fill_currency(os.getenv("Currency"))
        bank_accounts_page.fill_IBAN(os.getenv("IBANNum"))
        bank_accounts_page.click_add_bank_account()

    expect(accounts.first).to_be_visible()
    initial_count = accounts.count()

    bank_accounts_page.clickRemoveAccount()
    bank_accounts_page.checkCancelRemove()
    bank_accounts_page.clickRemove()

    expect(accounts).to_have_count(initial_count - 1)