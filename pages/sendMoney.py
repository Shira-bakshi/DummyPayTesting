"""Send Money page."""

from playwright.sync_api import expect

from pages.basePage import BasePage


class SendMoneyPage(BasePage):

    def open(self):
        self.openPath("send")

    def fillEmail(self, email):
        self.page.get_by_role("textbox", name="Recipient's email").fill(email)

    def clickFindRecipient(self):
        button = self.page.get_by_role("button", name="Find recipient")
        expect(button).to_be_visible()
        button.click()

    def clickContinue(self):
        button = self.page.get_by_role("button", name="Continue")
        expect(button).to_be_visible()
        button.click()

    def expectUnknownRecipientRejected(self) -> None:
        """Unregistered email: an error is shown, we stay on the recipient step and there is no Continue button."""
        main = self.page.get_by_role("main")
        expect(main.get_by_role("alert")).to_have_text("No registered user found with this email address.")
        expect(main.get_by_role("textbox", name="Recipient's email")).to_be_visible()
        expect(main.get_by_role("button", name="Continue", exact=True)).to_be_hidden()
