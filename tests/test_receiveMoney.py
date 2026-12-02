"""API-only test (no browser): the recipient receives the money sent to them."""

import os

import pytest

from utilities.backend.backendBase import signIn
from utilities.backend.transaction_api import getIlsBalanceMinor, sendFunds
from utilities.consts import CURRENCY


@pytest.mark.regression
def test_recipientReceivesMoney():
    # Arrange - recipient details and their balance before the transfer
    recipientEmail = os.getenv("TEST_RECIPIENT_EMAIL")
    recipientPassword = os.getenv("TEST_RECIPIENT_PASSWORD")
    assert recipientEmail, "Missing TEST_RECIPIENT_EMAIL"
    assert recipientPassword, "Missing TEST_RECIPIENT_PASSWORD"

    recipientId = signIn(recipientEmail, recipientPassword)["user"]["id"]
    amountIls = 10
    amountMinor = amountIls * 100  # the API works in agorot

    # Read the balance as the recipient, because users can only see their own wallets.
    balanceBefore = getIlsBalanceMinor(recipientId, recipientEmail, recipientPassword)
    print(f"[CHECK] Recipient ILS balance before: {balanceBefore} agorot.")

    # Act - the sender (default user) sends to the recipient
    transaction = sendFunds(userMail=recipientEmail, amount=amountMinor, currency=CURRENCY.ILS)

    # Assert - the transfer completed and reached the right recipient with the right amount
    assert transaction["status"] == "completed"
    assert transaction["recipient_user_id"] == recipientId
    assert transaction["receiving_amount_minor"] == amountMinor
    assert transaction["receiving_currency"] == CURRENCY.ILS
    print(f"[API] Sent ₪{amountIls:.2f}, status: {transaction['status']}")

    # Assert - the recipient's balance grew by exactly the transfer amount
    balanceAfter = getIlsBalanceMinor(recipientId, recipientEmail, recipientPassword)
    assert balanceAfter == balanceBefore + amountMinor, (
        f"Expected balance {balanceBefore + amountMinor}, but got {balanceAfter}"
    )

    print(f"[OK] Recipient balance: {balanceBefore} -> {balanceAfter} agorot (+{amountMinor}).")
