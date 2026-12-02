import re
from playwright.sync_api import expect 
import pytest
 
def test_check_button_menu(payment_cards_page):

    button = payment_cards_page.get_payment_cards_link()
# מחלקת bg-primary אחראית לצבע רגע לראות שזה קיים בכפתור ומכך הכפתור מוגדש
    expect(button).to_have_class(
        re.compile(r"\bbg-primary\b")
    )

def test_check_header(payment_cards_page):

    header = payment_cards_page.get_header()

    expect(header).to_be_visible()
    expect(header).to_have_text("Payment Cards")


def test_add_card(payment_cards_page):
    payment_cards_page.page.wait_for_load_state("networkidle")

    # Wait until the page is loaded
    expect(payment_cards_page.get_header()).to_be_visible()

    # Get the initial cards count
    cards = payment_cards_page.get_cards()
    initial_count = payment_cards_page.get_cards_count()
    print(f"Initial cards count: {initial_count}")

    # Verify the initial state
    if initial_count == 0:
        expect(
            payment_cards_page.get_empty_state_message()
        ).to_be_visible()
    else:
        expect(cards.first).to_be_visible()

    # Open Add Card dialog
    payment_cards_page.clickAddCard()

    header = payment_cards_page.get_add_card_dialog_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a simulated card")

    # Fill card details
    payment_cards_page.fill_cardholder_name("SHIRA BAKSHI")
    payment_cards_page.fill_card_number("4111 1111 1111 1111")
    payment_cards_page.fill_expiry("03/30")
    payment_cards_page.fill_cvv("737")

    # Add the card
    payment_cards_page.click_add_card()

    # Verify the cards count increased by one
    expect(cards).to_have_count(initial_count + 1, timeout=15000)

    print(f"Successfully added a card. Total cards: {initial_count + 1}")



def test_negtive_add_card(payment_cards_page):
    payment_cards_page.clickAddCard() 
    payment_cards_page.fill_cardholder_name("SHIRA BAKSHI")
    payment_cards_page.fill_card_number("4111 1111 1111 1111")
    payment_cards_page.fill_expiry("03/26")
    payment_cards_page.fill_cvv("737")
    payment_cards_page.click_add_card()
    # ציפייה לשגיאה
    alert = payment_cards_page.get_alert()
    alert = alert.filter(has_text="This card has expired.")
    expect(alert).to_have_text("This card has expired.")
    payment_cards_page.click_cancel()



def test_negative_invalid_card_number(payment_cards_page):

    payment_cards_page.clickAddCard()

    payment_cards_page.fill_cardholder_name("SHIRA BAKSHI")
    payment_cards_page.fill_card_number("4111")
    payment_cards_page.fill_expiry("03/30")
    payment_cards_page.fill_cvv("737")

    payment_cards_page.click_add_card()

    alert = payment_cards_page.get_alert()
    alert = alert.filter(has_text="Card number has an invalid length for Visa.")

    expect(alert).to_have_text(
        "Card number has an invalid length for Visa.")
    payment_cards_page.click_cancel()

def test_remove_card(payment_cards_page):
    payment_cards_page.page.wait_for_load_state("networkidle")

    # Wait until the page is loaded
    expect(payment_cards_page.get_header()).to_be_visible()

    # Get the initial cards count 
    cards = payment_cards_page.get_cards()
    initial_count = payment_cards_page.get_cards_count()
    print(f"Initial cards count: {initial_count}")

    # Skip the test if no cards exist
    if initial_count == 0:
        pytest.skip("No payment cards available to remove")

    # Verify that at least one card exists
    expect(cards.first).to_be_visible()

    # Remove the first card
    payment_cards_page.clickRemoveCard()

    # Verify the confirmation dialog
    payment_cards_page.checkCancelRemove()

    # Confirm removal
    payment_cards_page.clickRemove()

    # Verify the cards count decreased by one
    expect(cards).to_have_count(initial_count - 1, timeout=15000)

    print(f"Successfully removed a card. Remaining cards: {initial_count - 1}")



    

