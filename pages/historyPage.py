"""Transaction History page: filters, pagination and transaction details."""

import re

from playwright.sync_api import Locator, expect

from pages.basePage import BasePage
from utilities.consts import CURRENCY


class historyPage(BasePage):

    def open(self):
        self.openPath("history")

    # ---------- Filters ----------

    @property
    def typeDropdown(self) -> Locator:
        return self.page.get_by_role("combobox", name="Type", exact=True)

    @property
    def currencyDropdown(self) -> Locator:
        return self.page.get_by_role("combobox", name="Currency", exact=True)

    def selectTransactionType(self, transactionType: str) -> None:
        """Select a transaction type, e.g. "Sent"."""
        self.typeDropdown.click()
        self.page.get_by_role("option", name=transactionType, exact=True).click()

    def selectCurrency(self, currency: CURRENCY) -> None:
        self.currencyDropdown.click()
        self.page.get_by_role("option", name=currency.value, exact=True).click()
        expect(self.currencyDropdown).to_have_text(currency.value)

    def setDateRange(self, fromDate: str, toDate: str) -> None:
        self.page.locator("#filter-from").fill(fromDate)
        self.page.locator("#filter-to").fill(toDate)

    def clearFilters(self):
        self.page.get_by_role("button", name="Clear", exact=True).click()

    def expectDefaultFilters(self):
        """Check that all filters are at their defaults (no dates, all types, all currencies)."""
        expect(self.page.locator("#filter-from")).to_have_value("")
        expect(self.page.locator("#filter-to")).to_have_value("")
        expect(self.typeDropdown).to_have_text("All types")
        expect(self.currencyDropdown).to_have_text("All currencies")

    # ---------- Transaction list ----------

    def getVisibleTransactions(self) -> Locator:
        """Rows on the current page only (not the whole history)."""
        return self.page.get_by_test_id("transaction-row")

    def getTransactionCount(self) -> int:
        """Total number of transactions (across all pages), read from the "N transactions" text."""
        counter = self.page.get_by_role("main").get_by_text(
            re.compile(r"^\d+ transactions?$")
        )
        return int(counter.inner_text().split()[0])

    def expectVisibleTransactionCount(self, count: int) -> None:
        expect(self.getVisibleTransactions()).to_have_count(count)

    def expectNoMatchingTransactions(self) -> None:
        """Check the empty state: a message, zero rows and no next page."""
        emptyState = self.page.get_by_role("main").get_by_text(
            "No matching transactions", exact=True
        )
        expect(emptyState).to_be_visible()
        self.expectVisibleTransactionCount(0)
        self.expectNoNextPage()

    # ---------- Transaction details (dialog) ----------

    @property
    def transactionDetails(self) -> Locator:
        return self.page.get_by_role("dialog")

    def openTransactionDetails(self, row: Locator) -> None:
        row.click()
        expect(self.transactionDetails).to_be_visible()

    def closeTransactionDetails(self) -> None:
        self.transactionDetails.get_by_role("button", name="Close", exact=True).click()
        expect(self.transactionDetails).to_be_hidden()

    # ---------- Pagination ----------

    def getPaginationButton(self, name: str) -> Locator:
        """The "Next" or "Previous" button."""
        return self.page.get_by_role("main").get_by_role("button", name=name, exact=True)

    def goToNextPage(self) -> None:
        self.getPaginationButton("Next").click()

    def goToPreviousPage(self) -> None:
        self.getPaginationButton("Previous").click()

    def expectNoNextPage(self) -> None:
        """No next page: the Next button is hidden or disabled."""
        nextButton = self.getPaginationButton("Next")
        expect(nextButton.and_(self.page.locator(":enabled"))).to_be_hidden()

    def expectCurrentPage(self, pageNumber: int, totalPages: int) -> None:
        indicator = self.page.get_by_role("main").get_by_text(
            f"Page {pageNumber} of {totalPages}", exact=True
        )
        expect(indicator).to_be_visible()
