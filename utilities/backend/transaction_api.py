"""Money operations through the API: sending transfers and checking balances, without the UI."""

import uuid

from utilities.backend.backendBase import rpc, table
from utilities.consts import CURRENCY, Functions, Tables


__all__ = ["sendFunds", "getIlsBalanceMinor"]


def sendFunds(userMail, amount, currency):
    """Send money from the default user to a recipient by email, and return the transfer details.

    amount is in minor units (agorot / cents), e.g. 1000 = 10.00 ILS.
    Same flow as the UI: find recipient -> create quote -> execute.
    """
    recipient = rpc(Functions.LOOKUP_RECIPIENT, {"p_email": userMail})
    quote = rpc(Functions.CREATE_TRANSFER_QUOTE, {
        "p_recipient_id": recipient[0]["user_id"],
        "p_sending_currency": currency,
        "p_amount_minor": amount,
        "p_input_side": "send",  # the amount is what the sender pays (not what the recipient receives)
    })
    return rpc(Functions.EXECUTE_TRANSFER, {
        "p_quote_id": quote["quote_id"],
        # A unique key prevents the same transfer from running twice if the request is retried.
        "p_idempotency_key": str(uuid.uuid4()),
    })


def getIlsBalanceMinor(userId, email=None, password=None):
    """Return the user's ILS wallet balance in agorot.

    Without email/password, the read is done as the default user (the sender).
    """
    wallets = table(
        Tables.WALLETS,
        {"user_id": f"eq.{userId}", "currency": f"eq.{CURRENCY.ILS}"},
        email=email,
        password=password,
    ).json()
    assert len(wallets) == 1, f"Expected exactly one ILS wallet for user {userId}"
    return wallets[0]["balance_minor"]
