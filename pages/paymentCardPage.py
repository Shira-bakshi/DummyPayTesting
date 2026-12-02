"""Payment Cards page: adding and removing simulated cards."""


import re


from playwright.sync_api import expect


from pages.basePage import BasePage




class PaymentCard(BasePage):


    def open(self) -> None:
        """Open via the menu link (tests also check that the link is marked active)."""
        self.get_payment_cards_link().click()


# 
    def get_payment_cards_link(self):
        return self.page.get_by_role("link", name="Payment Cards")


    def get_header(self):
        return self.page.get_by_role("heading", name="Payment Cards")


    def get_remove_card_buttons(self):
        """One Remove button per card, so this also counts the cards on the page."""
        return self.page.get_by_role("button", name=re.compile(r"Remove card ending in"))


    def get_alert(self):
        return self.page.get_by_role("alert")


    # ---------- Add card ----------


    def clickAddCard(self):
        """Open the Add dialog."""
        self.page.get_by_role("button", name="Add card").click()


    def get_add_card_dialog_header(self):
        return self.page.get_by_role("heading", name="Add a simulated card")


    def fill_cardholder_name(self, name):
        self.page.get_by_role("textbox", name="Cardholder name").fill(name)


    def fill_card_number(self, number):
        self.page.get_by_role("textbox", name="Card number").fill(number)


    def fill_expiry(self, expiry):
        """Expiry in MM/YY format."""
        self.page.get_by_role("textbox", name="Expiry (MM/YY)").fill(expiry)


    def fill_cvv(self, cvv):
        self.page.get_by_role("textbox", name="CVV").fill(cvv)


    def click_add_card(self):
        """Submit the form (the "Add card" button inside the dialog)."""
        self.page.get_by_role("button", name="Add card").click()


    def check_cancel(self):
        expect(self.page.get_by_role("button", name="Cancel")).to_be_visible()


    def click_cancel(self):
        self.page.get_by_role("button", name="Cancel").click()


    # ---------- Remove card ----------


    def clickRemoveCard(self):
        """Click Remove on the first card ending in 1111 (opens a confirmation dialog)."""
        self.page.get_by_role("button", name="Remove card ending in 1111").first.click()


    def checkCancelRemove(self):
        expect(self.page.get_by_role("button", name="Cancel")).to_be_visible()


    def clickRemove(self):
        """Confirm the removal in the confirmation dialog."""
        self.page.get_by_role("button", name="Remove").click()






    # Get all payment cards
    def get_cards(self):
        return self.page.locator('div[class*="aspect-[1.586]"]')




# Get the number of payment cards
    def get_cards_count(self):
        return self.get_cards().count()
 


    # Get the empty state message
    def get_empty_state_message(self):
        return self.page.get_by_text("No cards yet", exact=True)