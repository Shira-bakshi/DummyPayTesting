"""Wallets page tests: navigation, the Add wallet dialog and the conversion calculator."""

import re
from decimal import ROUND_HALF_UP, Decimal

from playwright.sync_api import expect



def test_check_button_menu(wallets_page):
    # The active page's menu link gets the bg-primary class (highlighted background).
    expect(wallets_page.get_wallets_link()).to_have_class(re.compile(r"\bbg-primary\b"))


def test_check_header(wallets_page):
    header = wallets_page.get_header("Wallets")
    expect(header).to_be_visible()
    expect(header).to_have_text("Wallets")


def test_check_add_wallet(wallets_page):
    """Open the Add dialog, select EUR and close it without adding."""
    wallets_page.clickAddWallet()
    header = wallets_page.get_dialog_title()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a currency wallet")
    wallets_page.fill_currency_combobox("EUR — Euro")
    expect(wallets_page.get_add_wallet_button()).to_be_visible()
    wallets_page.get_cancel_button().click()


def test_currency_conversion(wallets_page):
    """Calculator result = amount × displayed rate, rounded to 2 decimal places."""
    from_currency, to_currency = wallets_page.get_conversion_currencies()
    amount = Decimal("100")
    wallets_page.fill_conversion_amount(str(amount))

    # The text looks like "Rate: 1 USD = 3.70 ILS".
    # Group 1 = source currency, group 2 = rate, group 3 = target currency.
    rate_text = wallets_page.get_exchange_rate_text()
    rate_match = re.search(r"Rate:\s*1\s+([A-Z]{3})\s*=\s*([\d.]+)\s+([A-Z]{3})", rate_text)
    assert rate_match, f"Invalid exchange rate format: {rate_text}"
    rate_from, exchange_rate, rate_to = rate_match.groups()
    exchange_rate = Decimal(exchange_rate)

    # The displayed rate must match the currencies selected in the calculator.
    assert rate_from == from_currency
    assert rate_to == to_currency

    expected_amount = (amount * exchange_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    # Extract the number from the result text (e.g. "€92.50" -> 92.50).
    result_text = wallets_page.get_conversion_result_text()
    result_match = re.search(r"\d[\d,]*(?:\.\d+)?", result_text)
    assert result_match, f"Invalid conversion result: {result_text}"
    actual_amount = Decimal(result_match.group().replace(",", ""))

    print(f"[CALC] {amount} {from_currency} × {exchange_rate} = {expected_amount} {to_currency}")
    print(f"[COMPARE] Calculator shows: {actual_amount} {to_currency}")
    assert actual_amount == expected_amount, (
        f"Conversion mismatch! Expected: {expected_amount}, Actual: {actual_amount}"
    )


def test_exchange_rates(wallets_page):
    header = wallets_page.get_exchange_rates_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Exchange rates")
