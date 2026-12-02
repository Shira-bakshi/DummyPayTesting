"""Send Money tests: unknown recipient, invalid amount, and the transfer appearing in history."""

import json
import os
import re

import pytest
from playwright.sync_api import expect

from utilities.backend.backendBase import EMAIL, PASSWORD, rpc, signIn
from utilities.backend.transaction_api import getIlsBalanceMinor, sendFunds
from utilities.consts import CURRENCY, FILE_PATH, Functions

# The text at the top of the history page, e.g. "42 transactions".
TRANSACTION_COUNT_TEXT = re.compile(r"^\d+ transactions?$")


@pytest.mark.regression
def test_sendMoneyRejectsUnknownRecipient(sendMoneyPage):
    print("[CHECK] Searching for an unregistered email.")
    sendMoneyPage.fillEmail("missing-recipient-qa@example.invalid")
    sendMoneyPage.clickFindRecipient()
    sendMoneyPage.expectUnknownRecipientRejected()


@pytest.mark.regression
@pytest.mark.parametrize("amountMinor", [0, -1], ids=["zero-agorot", "negative-agora"])
def test_transferQuoteRejectsInvalidAmount(dashboard, amountMinor):
    """A quote request for 0 or a negative amount is rejected, and nothing changes (balance and history)."""
    recipient = rpc(
        Functions.LOOKUP_RECIPIENT,
        {"p_email": os.environ["TEST_RECIPIENT_EMAIL"]},
    )
    assert recipient and recipient[0].get("user_id"), "Test recipient must exist"
    senderId = signIn(EMAIL, PASSWORD)["user"]["id"]

    # State before: the history transaction count and the sender's ILS balance.
    page = dashboard.page
    dashboard.openRecentTransactions()
    expect(page).to_have_url(f"{FILE_PATH}history")
    transactionCount = page.get_by_role("main").get_by_text(TRANSACTION_COUNT_TEXT)
    expect(transactionCount).to_be_visible()
    countBefore = transactionCount.inner_text()
    balanceBefore = getIlsBalanceMinor(senderId)
    print(f"[CHECK] Before: {countBefore}, sender ILS balance {balanceBefore} agorot.")

    with pytest.raises(RuntimeError) as error:
        rpc(
            Functions.CREATE_TRANSFER_QUOTE,
            {
                "p_recipient_id": recipient[0]["user_id"],
                "p_sending_currency": CURRENCY.ILS,
                "p_amount_minor": amountMinor,
                "p_input_side": "send",
            },
        )

    # rpc() raises an error formatted "<fn>: <status> <body>" - split it to check the reason.
    operation, response = str(error.value).split(": ", 1)
    status, body = response.split(" ", 1)
    assert operation == Functions.CREATE_TRANSFER_QUOTE
    assert status == "400"
    reason = json.loads(body)["message"].partition(":")[0]
    assert reason == "INVALID_AMOUNT"
    print(f"[API] Rejected {amountMinor} agorot: HTTP {status} {reason}")

    # State after: no money was taken and no transaction was added.
    assert getIlsBalanceMinor(senderId) == balanceBefore, "Sender balance changed after rejection"
    page.reload()
    expect(transactionCount).to_have_text(countBefore)
    print("[OK] Balance and transaction count did not change.")


@pytest.mark.regression
def test_apiTransferAppearsInHistory(dashboard):
    """A transfer sent via the API appears at the top of the history in the UI."""
    recipientEmail = os.getenv("TEST_RECIPIENT_EMAIL")
    if not recipientEmail:
        pytest.fail("Set TEST_RECIPIENT_EMAIL to a test account in .env")

    recipientName = os.getenv("TEST_RECIPIENT_NAME", "נעמה שבת")
    amountIls = 10
    page = dashboard.page
    history = page.get_by_role("main")
    transactionCount = history.get_by_text(TRANSACTION_COUNT_TEXT)

    dashboard.openRecentTransactions()
    expect(page).to_have_url(f"{FILE_PATH}history")
    expect(transactionCount).to_be_visible()
    countBefore = int(transactionCount.inner_text().split()[0])
    print(f"[CHECK] {countBefore} transaction(s) before sending ₪{amountIls} via the API.")

    transaction = sendFunds(
        userMail=recipientEmail,
        amount=amountIls * 100,  # the API works in agorot
        currency=CURRENCY.ILS,
    )
    transactionId = transaction.get("transaction_id") or transaction.get("id")
    assert transactionId, "The transfer response did not include a transaction ID"
    print(f"[API] Transfer {transactionId} status: {transaction.get('status')}")

    page.reload()
    expect(transactionCount).to_have_text(f"{countBefore + 1} transactions")
    print(f"[OK] History now shows {countBefore + 1} transactions.")

    # The latest transaction in the list should be ours: "To <name> Sent ... ₪10.00".
    latestTransfer = history.get_by_role("listitem").first.get_by_role("button")
    amount = f"₪{amountIls:,.2f}"
    expect(latestTransfer).to_have_accessible_name(
        re.compile(rf"^To {re.escape(recipientName)} Sent\b.*{re.escape(amount)}$")
    )
    print(f"[OK] The latest transaction is the transfer to {recipientName}.")
