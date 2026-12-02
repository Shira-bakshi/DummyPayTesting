import re

from playwright.sync_api import expect, Page

from pages.basePage import BasePage


class PaymentCard(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

    def open(self) -> None:
        self.page.get_by_role("link", name="Payment Cards").click()
# כפתור בתפריט 

    def get_payment_cards_link(self):
        return self.page.get_by_role("link", name="Payment Cards")

# בדיקת כותרת 
    def get_header(self):
        return self.page.get_by_role("heading", name="Payment Cards")

# כפתור הוספת כרטיס

    def clickAddCard(self):
        button = self.page.get_by_role("button", name="Add card")
        button.click()
# כפתור הסרת כרטיס

    def clickRemoveCard(self):
        button = self.page.get_by_role("button", name="Remove card ending in 1111")
        button.first.click()

    def clickRemove(self):
        b= self.page.get_by_role("button", name="Remove")
        b.click()

    def checkCancelRemove(self):
        expect(
            self.page.get_by_role("button", name="Cancel")
            ).to_be_visible()
        
        

#   בדיקות על הדיאלוג שנפתח כאשר לוחצים על הוספת כרטיס
# 
# בדיקת כותרת

    def get_add_card_dialog_header(self):
        return self.page.get_by_role(
            "heading", name="Add a simulated card"
        )
# הוספת שם בעל כרטיס
#  get_by_role("textbox", name="Cardholder name")
    def fill_cardholder_name(self, name):
        self.page.get_by_role(
            "textbox", name="Cardholder name"
        ).fill(name)
# הוספת מספר כרטיס
# get_by_role("textbox", name="Card number")

    def fill_card_number(self, number):
        self.page.get_by_role(
            "textbox", name="Card number"
        ).fill(number)
#הוספת תוקף הכרטיס
# get_by_role("textbox", name="Expiry (MM/YY)")
    def fill_expiry(self, expiry):
        self.page.get_by_role(
            "textbox", name="Expiry (MM/YY)"
        ).fill(expiry)
# הוספת CVV
    def fill_cvv(self, cvv):
        self.page.get_by_role(
            "textbox", name="CVV"
        ).fill(cvv)
# לחיצה על ביטול 

    def chack_cancel(self):
        expect(self.page.get_by_role(
                    "button", name="Cancel"
                )).to_be_visible()
        
    def click_cancel(self):
        self.page.get_by_role(
            "button", name="Cancel").click()
# לחיצה על הוספת כרטיס
# get_by_role("button", name="Add card") 
    def click_add_card(self):
        self.page.get_by_role(
            "button", name="Add card"
        ).click()


    def get_alert(self):
        return self.page.get_by_role("alert")

    def get_remove_card_buttons(self):
        return self.page.get_by_role(
        "button",
        name=re.compile(r"Remove card ending in")
        )

    # Get all payment cards
    def get_cards(self):
        return self.page.locator('div[class*="aspect-[1.586]"]')


# Get the number of payment cards
    def get_cards_count(self):
        return self.get_cards().count()
 

    # Get the empty state message
    def get_empty_state_message(self):
        return self.page.get_by_text("No cards yet", exact=True)
