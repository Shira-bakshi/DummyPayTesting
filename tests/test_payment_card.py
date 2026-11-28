import re
from playwright.sync_api import expect 

 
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

    cards = payment_cards_page.get_remove_card_buttons()
    initial_count = cards.count()
    # print(f"Initial cards count: {initial_count} cards : {cards}")
    payment_cards_page.clickAddCard()

    header = payment_cards_page.get_add_card_dialog_header()
    expect(header).to_be_visible()
    expect(header).to_have_text("Add a simulated card")

    # מילוי פרטי כרטיס
    payment_cards_page.fill_cardholder_name("SHIRA BAKSHI")
    payment_cards_page.fill_card_number("4111 1111 1111 1111")
    payment_cards_page.fill_expiry("03/30")
    payment_cards_page.fill_cvv("737")
    # שלב 1: בדיקה שהכרטיס נוסף לדף
    # print(f"\nInitial cards count: {initial_count} cards : {cards}")

    payment_cards_page.click_add_card()
    expect(cards).to_have_count(initial_count + 1)
    # print("Card was added successfully!")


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

    cards = payment_cards_page.get_remove_card_buttons()
    initial_count = cards.count()
    # payment_cards_page.page.pause()
    payment_cards_page.clickRemoveCard()
    payment_cards_page.checkCancelRemove()
    payment_cards_page.clickRemove()
    expect(cards).to_have_count(initial_count - 1)




    

