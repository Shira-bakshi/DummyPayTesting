"""Sign in to the app in the browser without filling the sign-in form.

Supabase keeps its session in the browser's localStorage. We sign in through the API
and build a Playwright storage state that already holds the session, so each test starts signed in.
"""

import json
from urllib.parse import urlsplit

from playwright.sync_api import StorageState

from utilities.backend.backendBase import EMAIL, PASSWORD, URL, signIn
from utilities.consts import FILE_PATH


def createAuthStorageState() -> StorageState:
    """Return a storage state in which the default user is already signed in."""
    session = signIn(EMAIL, PASSWORD)

    appUrl = urlsplit(FILE_PATH)
    # The Supabase project ref is the first subdomain, and it is part of the localStorage key name.
    projectRef = urlsplit(URL).hostname.split(".", 1)[0]
    return {
        "cookies": [],
        "origins": [
            {
                "origin": f"{appUrl.scheme}://{appUrl.netloc}",
                "localStorage": [
                    {"name": f"sb-{projectRef}-auth-token", "value": json.dumps(session)}
                ],
            }
        ],
    }
