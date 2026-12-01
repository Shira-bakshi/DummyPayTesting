"""Project-wide constants: app URL, currencies, tables and RPC function names."""

from enum import StrEnum


# Base URL of the DummyPay app (with a trailing /).
FILE_PATH = "https://dummypay.vercel.app/"


class CURRENCY(StrEnum):
    """Currencies supported by the app."""

    USD = "USD"
    ILS = "ILS"
    GBP = "GBP"
    EUR = "EUR"


class Tables(StrEnum):
    """Supabase tables read through REST."""

    WALLETS = "wallets"


class Functions(StrEnum):
    """Supabase RPC function names."""

    LOOKUP_RECIPIENT = "lookup_recipient"
    CREATE_TRANSFER_QUOTE = "create_transfer_quote"
    EXECUTE_TRANSFER = "execute_transfer"
    WALLET_SUMMARY = "get_wallet_summary"
