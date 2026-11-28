from decimal import ROUND_HALF_UP, Decimal
import re
from playwright.sync_api import expect


def test_check_button_menu(wallets_page):

    button = wallets_page.get_wallets_link()
    # מחלקת bg-primary אחראית לצבע רגע לראות שזה קיים בכפתור ומכך הכפתור מוגדש
    expect(button).to_have_class(
        re.compile(r"\bbg-primary\b")
    )

def test_check_header(wallets_page):

    header = wallets_page.get_header("Wallets")

    expect(header).to_be_visible()
    expect(header).to_have_text("Wallets")



def test_chack_Add_Wallet(wallets_page):
    wallets_page.clickAddWallet()
    header = wallets_page.get_dialog_title()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a currency wallet")
    wallets_page.fill_currency_combobox("EUR — Euro")
    expect(wallets_page.get_add_wallet_button()).to_be_visible()
    wallets_page.get_cancel_button().click()


def test_Currency_Conversion(wallets_page):
    # 1. Get selected currencies
    from_currency, to_currency = wallets_page.get_conversion_currencies()
    print(f"From: {from_currency}")
    print(f"To: {to_currency}")
    # 2. Enter amount
    amount = Decimal("100")
    wallets_page.fill_conversion_amount(str(amount))
    # 3. Get exchange rate displayed on the screen
    rate_text = wallets_page.get_exchange_rate_text()
    print(f"Exchange rate text: {rate_text}")
    # 4. Extract currencies and exchange rate
    # מחפש בתוך הטקסט את מטבע המקור שזה הקבוצה הראשונה 
    # הקבוצה הרשנייה זה הסכום - שער ההמרה
    # והשלישי המטבע המוחלף
    rate_match = re.search(
        r"Rate:\s*1\s+([A-Z]{3})\s*=\s*([\d.]+)\s+([A-Z]{3})",
        rate_text
    )
    assert rate_match, f"Invalid exchange rate format: {rate_text}"
# לוקח מהמשתנה את 3 הקבוצות למשתנים משלהם
    rate_from = rate_match.group(1)
    exchange_rate = Decimal(rate_match.group(2))
    rate_to = rate_match.group(3)
    # Verify that the displayed rate matches selected currencies
    assert rate_from == from_currency
    assert rate_to == to_currency
    # 5. Calculate expected result
    expected_amount = (amount * exchange_rate).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )
    # 6. Get actual conversion result
    result_text = wallets_page.get_conversion_result_text()
    result_match = re.search(
        r"\d[\d,]*(?:\.\d+)?",
        result_text
    )
    assert result_match, f"Invalid conversion result: {result_text}"
    actual_amount = Decimal(
        result_match.group().replace(",", ""))

    # 7. Compare expected and actual results
    print(f"Amount: {amount}")
    print(f"Exchange rate: {exchange_rate}")
    print(f"Expected result: {expected_amount}")
    print(f"Actual result: {actual_amount}")
    assert actual_amount == expected_amount, (
        f"Conversion mismatch!\n"
        f"Expected: {expected_amount}\n"
        f"Actual: {actual_amount}"
    )
    print("Currency conversion test passed!")

def test_Exchange_rates(wallets_page):
    header = wallets_page.get_exchange_rates_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Exchange rates")


