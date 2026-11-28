import re
from playwright.sync_api import expect, Page

from pages.basePage import BasePage


class WalletsPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

    def open(self) -> None:
        self.page.get_by_role("link", name="Wallets").click()

    def get_wallets_link(self):
        return self.page.get_by_role("link", name="Wallets")

    def get_header(self,header):
        return self.page.get_by_role("heading", name=header)

    def clickAddWallet(self):
        self.page.get_by_role("button", name="Add wallet").click()

    def get_add_wallet_dialog(self):
        return self.page.get_by_role("dialog")

    def get_dialog_title(self):
        return self.get_add_wallet_dialog().get_by_role(
            "heading", name="Add a currency wallet"
        )

    def get_currency_combobox(self):
        return self.get_add_wallet_dialog().get_by_role(
            "combobox", name="Currency"
        )

    def fill_currency_combobox(self, currency):
        self.get_currency_combobox().click()
        self.page.get_by_role("option", name=currency).click()

    def get_add_wallet_button(self):
        return self.get_add_wallet_dialog().get_by_role(
            "button", name="Add wallet"
        )

    def get_cancel_button(self):
        return self.get_add_wallet_dialog().get_by_role(
            "button", name="Cancel"
        )
  
    def get_exchange_rates_header(self):
        return self.page.get_by_text("Exchange rates", exact=True)

    def get_conversion_currencies(self) -> tuple[str, str]:
        from_currency = self.page.locator("#convert-from").inner_text().strip()
        to_currency = self.page.locator("#convert-to").inner_text().strip()
        return from_currency, to_currency

    def fill_conversion_amount(self, amount: str) -> None:
        self.page.locator("#convert-amount").fill(amount)

    def get_exchange_rate_text(self) -> str:
        rate = self.page.get_by_text(re.compile(r"^Rate:"))
        expect(rate).to_be_visible()
        return rate.inner_text()

    def get_conversion_result_text(self) -> str:
        result = self.page.locator('[data-testid="conversion-result"]')
        expect(result).not_to_have_text("—")
        return result.inner_text()

