from playwright.sync_api import expect, Page
import re
from pages.basePage import BasePage

class BankAccounts(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

    def open(self) -> None:
        self.page.get_by_role("link", name="Bank Accounts").click()

    def get_bank_accounts_link(self):
        return self.page.get_by_role("link", name="Bank Accounts")

    def get_header(self):
        return self.page.get_by_role("heading", name="Bank Accounts")

    def clickAddBankAccount(self):
        button = self.page.get_by_role("button", name="Add bank account")
        button.click()


#   בדיקות על הדיאלוג שנפתח כאשר לוחצים על הוספת חשבון בנק
    def get_add_card_dialog_header(self):
        return self.page.get_by_role(
            "heading", name="Add a simulated bank account")

    def fill_account_name(self, AccountName):
        self.page.get_by_role("textbox", name="Account holder name").fill(AccountName)

    def fill_bank_name(self, BankNumber):
        self.page.get_by_role("textbox", name="Bank name"
        ).fill(BankNumber)

    def fill_country(self, country):
        self.page.get_by_role("combobox", name="Country").click()
        option = self.page.get_by_role("option", name=country)
        expect(option).to_be_visible()
        option.click()

    def fill_currency(self, currency):
        self.page.get_by_role("combobox", name="Currency").click()
        option = self.page.get_by_role("option", name=currency)
        expect(option).to_be_visible()
        option.click()

    def fill_IBAN(self, IBAN):
        self.page.get_by_role("textbox", name="IBAN or account number").fill(IBAN)

    def chack_cancel(self):
        expect(self.page.get_by_role(
                    "button", name="Cancel"
                )).to_be_visible()

    def click_cancel(self):
        self.page.get_by_role("button", name="Cancel").click()

    def click_add_bank_account(self):
        btn = self.page.get_by_role("button", name="Add bank account").last
        expect(btn).to_be_enabled()
        btn.click()
        
    def get_bank_accounts(self):
        return self.page.get_by_test_id("bank-account-item")


    def clickRemoveAccount(self):
        account = self.get_bank_accounts().first
        button = account.get_by_role("button", name=re.compile("Remove"))
        button.click()

    def clickRemove(self):
        b= self.page.get_by_role("button", name="Remove")
        b.click()

    def checkCancelRemove(self):
        expect(
            self.page.get_by_role("button", name="Cancel")
            ).to_be_visible()

    def get_alert(self):
        return self.page.get_by_role("alert")


# קבלת כסף :
# get_by_role("button", name="Mark as read")
# get_by_role("button", name="View transaction")
# get_by_test_id("incoming-amount") סכום הכסף שהתקבל
# get_by_role("heading", name="Payment received")