"""Bank Accounts page: adding and removing simulated bank accounts."""

import re

from playwright.sync_api import expect

from pages.basePage import BasePage


class BankAccounts(BasePage):

    def open(self) -> None:
        """Open via the menu link (tests also check that the link is marked active)."""
        self.get_bank_accounts_link().click()

    def get_bank_accounts_link(self):
        return self.page.get_by_role("link", name="Bank Accounts")

    def get_header(self):
        return self.page.get_by_role("heading", name="Bank Accounts")

    def get_bank_accounts(self):
        """All accounts shown in the list."""
        return self.page.get_by_test_id("bank-account-item")

    def get_alert(self):
        return self.page.get_by_role("alert")

    # ---------- Add account ----------

    def clickAddBankAccount(self):
        """Open the Add dialog."""
        self.page.get_by_role("button", name="Add bank account").click()

    def get_add_card_dialog_header(self):
        return self.page.get_by_role("heading", name="Add a simulated bank account")

    def fill_account_name(self, account_name):
        self.page.get_by_role("textbox", name="Account holder name").fill(account_name)

    def fill_bank_name(self, bank_name):
        self.page.get_by_role("textbox", name="Bank name").fill(bank_name)

    def _select_option(self, combobox_name, option_name):
        """Open a dropdown and pick an option by its label."""
        self.page.get_by_role("combobox", name=combobox_name).click()
        option = self.page.get_by_role("option", name=option_name)
        expect(option).to_be_visible()
        option.click()

    def fill_country(self, country):
        self._select_option("Country", country)

    def fill_currency(self, currency):
        self._select_option("Currency", currency)

    def fill_IBAN(self, iban):
        self.page.get_by_role("textbox", name="IBAN or account number").fill(iban)

    def click_add_bank_account(self):
        # Two buttons share this name: one on the page and one in the dialog. last = the dialog's button.
        button = self.page.get_by_role("button", name="Add bank account").last
        expect(button).to_be_enabled()
        button.click()

    def check_cancel(self):
        expect(self.page.get_by_role("button", name="Cancel")).to_be_visible()

    def click_cancel(self):
        self.page.get_by_role("button", name="Cancel").click()

    # ---------- Remove account ----------

    def clickRemoveAccount(self):
        """Click Remove on the first account in the list (opens a confirmation dialog)."""
        account = self.get_bank_accounts().first
        account.get_by_role("button", name=re.compile("Remove")).click()

    def checkCancelRemove(self):
        expect(self.page.get_by_role("button", name="Cancel")).to_be_visible()

    def clickRemove(self):
        """Confirm the removal in the confirmation dialog."""
        self.page.get_by_role("button", name="Remove").click()


# Note for later - locators for the "Payment received" notification:
# get_by_role("heading", name="Payment received")
# get_by_test_id("incoming-amount")  - the amount received
# get_by_role("button", name="Mark as read")
# get_by_role("button", name="View transaction")
