"""Wallets page: adding a currency wallet and the conversion calculator."""

import re

from playwright.sync_api import expect

from pages.basePage import BasePage


class WalletsPage(BasePage):

    def open(self) -> None:
        """Open via the menu link (tests also check that the link is marked active)."""
        self.get_wallets_link().click()

    def get_wallets_link(self):
        return self.page.get_by_role("link", name="Wallets")

    def get_header(self, header):
        return self.page.get_by_role("heading", name=header)

    # ---------- "Add wallet" dialog ----------

    def clickAddWallet(self):
        self.page.get_by_role("button", name="Add wallet").click()

    def get_add_wallet_dialog(self):
        return self.page.get_by_role("dialog")

    def get_dialog_title(self):
        return self.get_add_wallet_dialog().get_by_role("heading", name="Add a currency wallet")

    def get_currency_combobox(self):
        return self.get_add_wallet_dialog().get_by_role("combobox", name="Currency")

    def fill_currency_combobox(self, currency):
        """Select a currency by its full label, e.g. "EUR — Euro"."""
        self.get_currency_combobox().click()
        self.page.get_by_role("option", name=currency).click()

    def get_add_wallet_button(self):
        return self.get_add_wallet_dialog().get_by_role("button", name="Add wallet")

    def get_cancel_button(self):
        return self.get_add_wallet_dialog().get_by_role("button", name="Cancel")

    # ---------- Exchange rates and calculator ----------

    def get_exchange_rates_header(self):
        return self.page.get_by_text("Exchange rates", exact=True)

    def get_conversion_currencies(self) -> tuple[str, str]:
        """Return the (from, to) currencies currently selected in the calculator."""
        from_currency = self.page.locator("#convert-from").inner_text().strip()
        to_currency = self.page.locator("#convert-to").inner_text().strip()
        return from_currency, to_currency

    def fill_conversion_amount(self, amount: str) -> None:
        self.page.locator("#convert-amount").fill(amount)

    def get_exchange_rate_text(self) -> str:
        """The full rate text, e.g. "Rate: 1 USD = 3.70 ILS"."""
        rate = self.page.get_by_text(re.compile(r"^Rate:"))
        expect(rate).to_be_visible()
        return rate.inner_text()

    def get_conversion_result_text(self) -> str:
        """The conversion result. Waits for it to update ("—" is shown before calculating)."""
        result = self.page.get_by_test_id("conversion-result")
        expect(result).not_to_have_text("—")
        return result.inner_text()
