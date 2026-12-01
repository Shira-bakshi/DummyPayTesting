"""Base class for all Page Objects."""

from playwright.sync_api import Page

from utilities.consts import FILE_PATH


class BasePage:
    """Holds the Playwright page and shared navigation helpers."""

    def __init__(self, page: Page):
        self.page = page

    def openPage(self, url: str):
        """Open a full URL. Waits only for the DOM (not all network traffic) to keep tests fast."""
        self.page.goto(url, wait_until="domcontentloaded")

    def openPath(self, path: str = ""):
        """Open an app page by relative path, e.g. openPath("history")."""
        self.openPage(f"{FILE_PATH}{path}")

    def getTitle(self):
        return self.page.title()
