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
        return self.page.get_by_role("listitem")
    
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


    # ---------- Add account ----------


# בדיקת על רשימת החשבונות
    def get_empty_state_message(self):
        return self.page.get_by_text("No bank accounts yet", exact=True)


    def get_account_count(self):
        return self.get_bank_accounts().count()


    def get_account_by_last_digits(self, last_digits):
        return self.get_bank_accounts().filter(
            has_text=last_digits
        )