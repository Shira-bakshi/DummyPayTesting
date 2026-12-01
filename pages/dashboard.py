"""Dashboard page: total balance, wallets, exchange rates and navigation links."""

import re
from decimal import Decimal

from playwright.sync_api import expect

from pages.basePage import BasePage
from utilities.consts import CURRENCY


class DashboardPage(BasePage):

    def open(self):
        self.openPath()

    @staticmethod
    def parseDisplayedBalance(text: str) -> Decimal:
        """Turn text like "-$1,234.56" into a Decimal (negative if a minus sign is shown)."""
        amount = re.search(r"\d[\d,]*\.\d{2}\b", text)
        assert amount, f"Expected a monetary amount, got {text!r}"
        value = Decimal(amount.group().replace(",", ""))
        # A negative balance can use a hyphen, a Unicode minus (−) or parentheses.
        return -value if re.search(r"[-−(]", text) else value

    def getTotalBalance(self) -> tuple[CURRENCY, Decimal, int]:
        """Return (display currency, total balance, wallet count) from the total balance card.

        The card shows text like "3 wallets · shown in USD".
        """
        card = self.page.get_by_test_id("total-balance")
        details = card.locator('[data-slot="card-content"]')
        pattern = re.compile(r"(\d+) wallets?\s*·\s*shown in ([A-Z]{3})")
        expect(details).to_have_text(pattern)  # waits for the data to load
        match = pattern.search(details.inner_text())
        assert match, "The total balance card must show a wallet count and a display currency"
        count, currency = match.groups()
        amount = self.parseDisplayedBalance(card.locator('[data-slot="card-title"]').inner_text())
        return CURRENCY(currency), amount, int(count)

    def getWalletBalances(self, expected_count: int) -> dict[CURRENCY, Decimal]:
        """Return {currency: available balance} for every wallet card on the page."""
        cards = self.page.locator('[data-testid^="wallet-"][data-slot="card"]')
        expect(cards).to_have_count(expected_count)
        balances = {}
        for card in cards.all():
            # Each card's test id is "wallet-<currency>", e.g. wallet-ILS.
            currency = CURRENCY(card.get_attribute("data-testid").removeprefix("wallet-"))
            amount = card.locator('p:text-is("Available balance") + p').inner_text()
            assert currency not in balances, f"Duplicate wallet for {currency}"
            balances[currency] = self.parseDisplayedBalance(amount)
        return balances

    def getExchangeRate(self, base: CURRENCY, target: CURRENCY) -> Decimal:
        """Return the rate from the rates card: how much target equals 1 base."""
        label = re.compile(rf"^1\s+{base.value}\s*→\s*{target.value}$")
        row = self.page.get_by_test_id("rates-card").get_by_role("listitem").filter(
            has=self.page.get_by_text(label)
        )
        rate = row.get_by_text(re.compile(r"^\d+\.\d+$"))
        expect(rate).to_be_visible()
        return Decimal(rate.inner_text().strip())

    def _clickMainNavigationLink(self, href: str):
        self.page.get_by_role("navigation", name="Main").locator(f'a[href="{href}"]').click()

    def openNotifications(self):
        self._clickMainNavigationLink("/notifications")

    def openRecentTransactions(self):
        self._clickMainNavigationLink("/history")

    def openSendMoneyButton(self):
        self.page.get_by_role("link", name="Send money", exact=True).click()
