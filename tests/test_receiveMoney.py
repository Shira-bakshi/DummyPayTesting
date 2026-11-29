
import os
import pytest
from utilities.backend.backendBase import EMAIL, PASSWORD, rpc, signIn, table
from utilities.backend.transaction_api import sendFunds
from utilities.consts import CURRENCY, Tables



# שליפת יתרה של הנמען 
def getRecipientIlsBalance(recipientId, email, password):

    wallets = table(
        Tables.WALLETS,
        {
            "user_id": f"eq.{recipientId}",
            "currency": f"eq.{CURRENCY.ILS}"
        },
        email=email,
        password=password
    ).json()
    assert len(wallets) == 1, "Expected one ILS wallet for recipient"

    return wallets[0]["balance_minor"]


@pytest.mark.regression
def test_recipientReceivesMoney():

    # Arrange
    recipientEmail = os.getenv("TEST_RECIPIENT_EMAIL")
    recipientPassword = os.getenv("TEST_RECIPIENT_PASSWORD")

    assert recipientEmail, "Missing TEST_RECIPIENT_EMAIL"
    assert recipientPassword, "Missing TEST_RECIPIENT_PASSWORD"

    # Get recipient ID
    recipientSession = signIn(recipientEmail, recipientPassword)
    recipientId = recipientSession["user"]["id"]

    amountIls = 10
    amountMinor = amountIls * 100

    # Get recipient balance before transfer
    balanceBefore = getRecipientIlsBalance(
        recipientId,
        recipientEmail,
        recipientPassword
    )

    # Act - Send money from Shira to Naama
    transaction = sendFunds(
        userMail=recipientEmail,
        amount=amountMinor,
        currency=CURRENCY.ILS
    )

    # Assert - Verify transaction response
    assert transaction["status"] == "completed"
    assert transaction["recipient_user_id"] == recipientId
    assert transaction["receiving_amount_minor"] == amountMinor
    assert transaction["receiving_currency"] == CURRENCY.ILS

    # Get recipient balance after transfer
    balanceAfter = getRecipientIlsBalance(
        recipientId,
        recipientEmail,
        recipientPassword
    )

    # Verify recipient received the money
    assert balanceAfter == balanceBefore + amountMinor, (
        f"Expected balance {balanceBefore + amountMinor}, "
        f"but got {balanceAfter}"
    )

    print(
        f"\nNaama received ₪{amountIls:.2f} successfully. "
        f"Balance before: {balanceBefore}, "
        f"Balance after: {balanceAfter}"
    )
