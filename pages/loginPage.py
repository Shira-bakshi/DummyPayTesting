"""Sign-in page."""

import os

from dotenv import load_dotenv
from playwright.sync_api import Page, expect

from pages.basePage import BasePage

load_dotenv()


class LoginPage(BasePage):
    """The sign-in form. Creating the object already opens the page."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.openPath()

    def fillEmail(self, email: str | None = None):
        """Fill in the email. Defaults to the test user's email from .env."""
        if email is None:
            email = os.environ["TEST_USER_EMAIL"]
        self.page.get_by_role("textbox", name="Email").fill(email)

    def fillPassword(self, password: str | None = None):
        """Fill in the password. Defaults to the test user's password from .env."""
        if password is None:
            password = os.environ["TEST_USER_PASSWORD"]
        self.page.get_by_role("textbox", name="Password").fill(password)

    def clickSignInButton(self):
        self.page.get_by_role("button", name="Sign in").click()

    def clickForgotPasswordLink(self):
        """Go to the password reset page and check that its form loaded."""
        self.page.get_by_role("link", name="Forgot password?").click()
        expect(self.page.get_by_role("button", name="Send reset link")).to_be_visible()
