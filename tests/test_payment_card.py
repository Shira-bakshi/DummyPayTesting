"""Tests for the Payment Cards page (simulated cards)."""

import re
import os
import pytest
from playwright.sync_api import expect

# Test Visa card. Its number ends in 1111, which is the card clickRemoveCard removes.
CARDHOLDER = os.getenv("NAMEUSER")
VALID_CARD_NUMBER = os.getenv("CARDNUMBER")
VALID_EXPIRY = os.getenv("EXPIRY")
CVV = os.getenv("CVV")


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
    payment_cards_page.page.wait_for_load_state("networkidle")

    expect(payment_cards_page.get_header()).to_be_visible()

    cards = payment_cards_page.get_cards()
    initial_count = payment_cards_page.get_cards_count()
    print(f"Initial cards count: {initial_count}")

    if initial_count == 0:
        expect(
            payment_cards_page.get_empty_state_message()
        ).to_be_visible()
    else:
        expect(cards.first).to_be_visible()

    payment_cards_page.clickAddCard()

    header = payment_cards_page.get_add_card_dialog_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a simulated card")

    payment_cards_page.fill_cardholder_name("SHIRA BAKSHI")
    payment_cards_page.fill_card_number("4111 1111 1111 1111")
    payment_cards_page.fill_expiry("03/30")
    payment_cards_page.fill_cvv("737")

    payment_cards_page.click_add_card()

    expect(cards).to_have_count(initial_count + 1, timeout=15000)

    print(f"Successfully added a card. Total cards: {initial_count + 1}")

def test_negative_add_card(payment_cards_page):
    payment_cards_page.page.wait_for_load_state("networkidle")

    # Get the initial cards count
    cards = payment_cards_page.get_cards()
    initial_count = cards.count()
    print(f"Initial cards count: {initial_count}")

    # Open Add Card dialog
    payment_cards_page.clickAddCard()

    # Fill card details with expired date
    fill_card_details(payment_cards_page, expiry="03/26")

    # Try to add the expired card
    payment_cards_page.click_add_card()

    # Verify the error message
    expect_alert(payment_cards_page, "This card has expired.")

    # Close the dialog
    payment_cards_page.click_cancel()

    # Verify that the cards count has not changed
    expect(cards).to_have_count(initial_count, timeout=15000)

    print("Expired card was rejected successfully")

def test_negative_invalid_card_number(payment_cards_page):
    payment_cards_page.page.wait_for_load_state("networkidle")

    # Get the initial cards count
    cards = payment_cards_page.get_cards()
    initial_count = cards.count()
    print(f"Initial cards count: {initial_count}")

    # Open Add Card dialog
    payment_cards_page.clickAddCard()

    # Fill card details with invalid number
    fill_card_details(payment_cards_page, number="4111")

    # Try to add the invalid card
    payment_cards_page.click_add_card()

    # Verify the error message
    expect_alert(
        payment_cards_page,
        "Card number has an invalid length for Visa."
    )

    # Close the dialog
    payment_cards_page.click_cancel()

    # Verify that the cards count has not changed
    expect(cards).to_have_count(initial_count, timeout=15000)

    print("Invalid card number was rejected successfully")

def test_remove_card(payment_cards_page):
    payment_cards_page.page.wait_for_load_state("networkidle")

    expect(payment_cards_page.get_header()).to_be_visible()

    cards = payment_cards_page.get_cards()
    initial_count = payment_cards_page.get_cards_count()
    print(f"Initial cards count: {initial_count}")

    if initial_count == 0:
        pytest.skip("No payment cards available to remove")

    expect(cards.first).to_be_visible()

    payment_cards_page.clickRemoveCard()

    payment_cards_page.checkCancelRemove()

    payment_cards_page.clickRemove()

    expect(cards).to_have_count(initial_count - 1, timeout=15000)
    print(f"Successfully removed a card. Remaining cards: {initial_count - 1}")