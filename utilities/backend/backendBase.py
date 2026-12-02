"""Direct access to Supabase (the DummyPay backend): sign-in, table reads and RPC calls.

Credentials are loaded from .env. The default user is the sender (TEST_USER_*).
"""

import os
import time
from functools import cache

import requests
from dotenv import load_dotenv

load_dotenv()

__all__ = ["signIn", "table", "rpc"]


URL = "https://vtimmqlnyoyxiwczfdwf.supabase.co"
ANON_KEY = os.environ["SUPABASE_ANON_KEY"]  # public (anon) key only
EMAIL = os.environ["TEST_USER_EMAIL"]
PASSWORD = os.environ["TEST_USER_PASSWORD"]

REQUEST_TIMEOUT_SECONDS = 15

# Refresh the session when less than 2 minutes remain before the token expires.
_SESSION_EXPIRY_BUFFER_SECONDS = 120


def signIn(email, password):
    """Return a Supabase session (access_token, user, expires_at...) for the user.

    Uses the cached session from _requestSession while it is still valid,
    so the whole test run makes only one sign-in API call per user.
    """
    session = _requestSession(email, password)
    if session["expires_at"] > time.time() + _SESSION_EXPIRY_BUFFER_SECONDS:
        return session

    # The cached token is about to expire: clear the cache and sign in again.
    # (functools.cache can't remove a single entry, so this clears every user.)
    _requestSession.cache_clear()
    return _requestSession(email, password)


@cache
def _requestSession(email, password):
    """Sign in through the API. @cache remembers the result per (email, password),
    so repeated calls with the same credentials don't send another request."""
    requested_at = int(time.time())
    r = requests.post(
        f"{URL}/auth/v1/token?grant_type=password",
        headers={"apikey": ANON_KEY},
        json={"email": email, "password": password},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    r.raise_for_status()
    session = r.json()
    # The browser app expects expires_at, but the response sometimes only has expires_in.
    if "expires_at" not in session:
        session["expires_at"] = requested_at + session["expires_in"]
    return session


def _authHeaders(email=None, password=None):
    """HTTP headers for an authenticated request. Without credentials, signs in as the default user."""
    token = signIn(email or EMAIL, password or PASSWORD)["access_token"]
    return {"apikey": ANON_KEY, "Authorization": f"Bearer {token}"}


def rpc(fn, params=None):
    """Call an RPC function as the default user and return the JSON.

    On failure raises RuntimeError formatted "<fn>: <status> <body>"
    (negative tests parse this message to check the rejection reason).
    """
    r = requests.post(
        f"{URL}/rest/v1/rpc/{fn}",
        headers=_authHeaders(),
        json=params or {},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    if not r.ok:
        raise RuntimeError(f"{fn}: {r.status_code} {r.text}")
    return r.json()


def table(tableName, params=None, email=None, password=None):
    """Read rows from a table. params are Supabase filters, e.g. {"currency": "eq.ILS"}.

    Pass email/password to read as a different user (e.g. the recipient).
    """
    r = requests.get(
        f"{URL}/rest/v1/{tableName}",
        headers=_authHeaders(email, password),
        params=params,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    r.raise_for_status()
    return r
