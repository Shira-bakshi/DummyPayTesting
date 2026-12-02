"""Transaction History tests: pagination, filters and transaction details."""

import re

import pytest
from playwright.sync_api import expect

from utilities.bugTracker import xfailKnownBug
from utilities.consts import CURRENCY

# Number of transactions shown per page.
PAGE_SIZE = 20


@pytest.mark.regression
def test_firstPageShowsExpectedTransactionCount(history):
    totalCount = history.getTransactionCount()
    print(f"[CHECK] {totalCount} transaction(s) in total, expecting {min(totalCount, PAGE_SIZE)} on page 1.")
    history.expectVisibleTransactionCount(min(totalCount, PAGE_SIZE))


@pytest.mark.regression
def test_canNavigateBetweenTransactionPages(history):
    totalCount = history.getTransactionCount()
    if totalCount <= PAGE_SIZE:
        print(f"[INFO] Only {totalCount} transaction(s) - a single page, no navigation to test.")
        history.expectVisibleTransactionCount(totalCount)
        history.expectNoNextPage()
        return

    # Ceiling division: 41 transactions = 3 pages.
    totalPages = (totalCount + PAGE_SIZE - 1) // PAGE_SIZE
    print(f"[CHECK] {totalCount} transactions across {totalPages} pages.")
    nextButton = history.getPaginationButton("Next")
    previousButton = history.getPaginationButton("Previous")

    history.expectCurrentPage(1, totalPages)
    expect(previousButton).to_be_disabled()
    expect(nextButton).to_be_enabled()

    for pageNumber in range(2, totalPages + 1):
        history.goToNextPage()
        history.expectCurrentPage(pageNumber, totalPages)
        remainingCount = totalCount - (pageNumber - 1) * PAGE_SIZE
        history.expectVisibleTransactionCount(min(remainingCount, PAGE_SIZE))
        print(f"[PAGE] {pageNumber}/{totalPages}: {min(remainingCount, PAGE_SIZE)} row(s)")
        expect(previousButton).to_be_enabled()
        assert history.getTransactionCount() == totalCount

    expect(nextButton).to_be_disabled()

    history.goToPreviousPage()
    history.expectCurrentPage(totalPages - 1, totalPages)
    print(f"[PAGE] Back to {totalPages - 1}/{totalPages}")
    history.expectVisibleTransactionCount(PAGE_SIZE)
    expect(nextButton).to_be_enabled()
    if totalPages == 2:
        expect(previousButton).to_be_disabled()


@pytest.mark.regression
def test_NoMatchingTransactions(history):
    # The test account has no GBP transactions, so this filter should show the empty state.
    firstCount = history.getTransactionCount()
    assert firstCount > 0, "Expected transactions before applying the GBP filter"
    print(f"[CHECK] {firstCount} transaction(s) before filtering by GBP.")
    history.selectCurrency(CURRENCY.GBP)
    history.expectNoMatchingTransactions()
    print("[FILTER] GBP: empty state shown.")
    history.clearFilters()
    history.expectVisibleTransactionCount(min(firstCount, PAGE_SIZE))
    assert history.getTransactionCount() == firstCount
    print(f"[OK] After Clear: {firstCount} transaction(s) again.")


@pytest.mark.regression
def test_historyFiltersByTypeAndCurrency(history):
    rows = history.getVisibleTransactions()
    # A sent transaction row contains "Sent ·", and a shekel amount looks like "−₪10.00".
    sent = history.page.get_by_text(re.compile(r"^Sent\s*·"))
    shekelAmount = history.page.get_by_text(re.compile(r"^[−+\-]?₪[\d,.]+$"))

    history.selectTransactionType("Sent")
    expect(rows.filter(has_not=sent)).to_have_count(0)
    expect(rows.filter(has=sent).first).to_be_visible()
    print(f"[FILTER] Sent: {rows.count()} row(s), all of type Sent.")

    history.selectCurrency(CURRENCY.ILS)
    expect(rows.filter(has_not=sent)).to_have_count(0)
    expect(rows.filter(has_not=shekelAmount)).to_have_count(0)
    expect(rows.filter(has=sent).filter(has=shekelAmount).first).to_be_visible()
    print(f"[FILTER] Sent + ILS: {rows.count()} row(s), all Sent in ILS.")


@pytest.mark.regression
def test_historyOpensAndClosesTransactionDetails(history):
    row = history.getVisibleTransactions().first
    # Each row has three lines of text: title, details, amount.
    title, _, amount = row.inner_text().splitlines()
    print(f"[CHECK] Opening details for: {title} | {amount}")

    history.openTransactionDetails(row)
    expect(history.transactionDetails.get_by_role("heading", name=title, exact=True)).to_be_visible()
    expect(history.transactionDetails.get_by_text(amount, exact=True)).to_be_visible()
    history.closeTransactionDetails()
    expect(row).to_be_visible()


@pytest.mark.regression
def test_historyClearResetsFilterLabels(history):
    totalCount = history.getTransactionCount()
    print(f"[CHECK] {totalCount} transaction(s) before filtering by GBP and clearing.")
    history.selectCurrency(CURRENCY.GBP)
    history.clearFilters()
    history.expectVisibleTransactionCount(min(totalCount, PAGE_SIZE))
    assert history.getTransactionCount() == totalCount

    # Known bug: Clear resets the results but the currency label stays on GBP.
    # Only that exact symptom becomes XFAIL, linked to its GitHub Issue (opened if needed).
    try:
        history.expectDefaultFilters()
    except AssertionError:
        if history.currencyDropdown.inner_text().strip() == CURRENCY.GBP.value:
            print("[BUG] Results were reset, but the Currency label still shows GBP.")
            xfailKnownBug("History: Clear restores transaction results but leaves the GBP currency label selected")
        raise

