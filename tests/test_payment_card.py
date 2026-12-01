"""Tests for the Payment Cards page (simulated cards)."""

import re

from playwright.sync_api import expect

# Test Visa card. Its number ends in 1111, which is the card clickRemoveCard removes.
CARDHOLDER = "SHIRA BAKSHI"
VALID_CARD_NUMBER = "4111 1111 1111 1111"
VALID_EXPIRY = "03/30"
CVV = "737"


def fill_card_details(payment_cards_page, *, number=VALID_CARD_NUMBER, expiry=VALID_EXPIRY):
    """Fill the card form. Override the number or expiry to test an invalid value."""
    payment_cards_page.fill_cardholder_name(CARDHOLDER)
    payment_cards_page.fill_card_number(number)
    payment_cards_page.fill_expiry(expiry)
    payment_cards_page.fill_cvv(CVV)


def expect_alert(payment_cards_page, message):
    print(f"[CHECK] Expecting alert: {message}")
    alert = payment_cards_page.get_alert().filter(has_text=message)
    expect(alert).to_have_text(message)


def test_check_button_menu(payment_cards_page):
    # The active page's menu link gets the bg-primary class (highlighted background).
    expect(payment_cards_page.get_payment_cards_link()).to_have_class(re.compile(r"\bbg-primary\b"))


def test_check_header(payment_cards_page):
    header = payment_cards_page.get_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Payment Cards")


def test_add_card(payment_cards_page):
    # This test assumes the account has exactly one card before adding.
    cards = payment_cards_page.get_remove_card_buttons()
    expect(cards).to_have_count(1)
    initial_count = cards.count()
    print(f"[CHECK] Cards before adding: {initial_count}")

    payment_cards_page.clickAddCard()
    header = payment_cards_page.get_add_card_dialog_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a simulated card")

    fill_card_details(payment_cards_page)
    payment_cards_page.click_add_card()
    expect(cards).to_have_count(initial_count + 1)
    print(f"[OK] Cards after adding: {initial_count + 1}")


def test_negative_add_card(payment_cards_page):
    payment_cards_page.clickAddCard()
    fill_card_details(payment_cards_page, expiry="03/26")  # already expired
    payment_cards_page.click_add_card()
    expect_alert(payment_cards_page, "This card has expired.")
    payment_cards_page.click_cancel()


def test_negative_invalid_card_number(payment_cards_page):
    payment_cards_page.clickAddCard()
    fill_card_details(payment_cards_page, number="4111")  # too short for Visa
    payment_cards_page.click_add_card()
    expect_alert(payment_cards_page, "Card number has an invalid length for Visa.")
    payment_cards_page.click_cancel()


def test_remove_card(payment_cards_page):
    # Wait for the list to load, otherwise the initial count may be wrong.
    payment_cards_page.page.wait_for_load_state("networkidle")
    cards = payment_cards_page.get_remove_card_buttons()
    initial_count = cards.count()
    print(f"[CHECK] Cards before removing: {initial_count}")

    payment_cards_page.clickRemoveCard()
    payment_cards_page.checkCancelRemove()
    payment_cards_page.clickRemove()
    expect(cards).to_have_count(initial_count - 1)
    print(f"[OK] Cards after removing: {initial_count - 1}")
