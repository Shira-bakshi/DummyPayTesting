"""Settings page tests: preferred currency and display name.

Each step is screenshotted into the HTML report (see captureStep) so the flow can be presented.
"""

from base64 import b64encode
from pathlib import Path

import pytest
from playwright.sync_api import expect
from pytest_html import extras as htmlExtras

from utilities.consts import CURRENCY


@pytest.fixture
def captureStep(settings, request, pytestconfig, extras):
    """Return capture(title), which screenshots the page, saves it to a file and adds it to the HTML report."""
    directory = Path(pytestconfig.getoption("--output")) / "settings-steps" / request.node.name
    directory.mkdir(parents=True, exist_ok=True)

    def capture(title):
        path = directory / f"{len(extras) + 1:02d}-{title}.png"
        screenshot = settings.page.screenshot(path=path, full_page=True)
        extras.append(htmlExtras.png(b64encode(screenshot).decode("ascii"), name=path.stem))
        print(f"[STEP] {path.stem}")

    return capture


@pytest.mark.regression
def test_changeButtonRequiresDifferentCurrency(settings, captureStep):
    originalCurrency = settings.getPreferredCurrency()
    newCurrency = next(currency for currency in CURRENCY if currency != originalCurrency)
    print(f"[CHECK] Saved currency: {originalCurrency}. Switching to {newCurrency} and back.")

    settings.expectSelectedCurrency(originalCurrency)
    settings.expectCurrencyChangeDisabled()
    captureStep("original-currency-change-disabled")

    settings.selectCurrency(newCurrency)
    settings.expectCurrencyChangeClickable()
    captureStep("different-currency-change-enabled")

    settings.selectCurrency(originalCurrency)
    settings.expectCurrencyChangeDisabled()
    captureStep("original-currency-restored")


@pytest.fixture
def displayNameSettings(settings):
    """The settings page with all write requests to the server blocked.

    This lets us click "Save" without actually changing the test user's name.
    """
    def blockWrites(route):
        if route.request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            route.abort()
        else:
            route.continue_()

    settings.page.route("**/*", blockWrites)
    return settings


@pytest.mark.regression
def test_saveButtonRequiresDifferentDisplayName(displayNameSettings, captureStep):
    settings = displayNameSettings
    originalName = settings.getDisplayName()
    newName = "QA name" if originalName != "QA name" else "QA display name"
    print(f"[CHECK] Original name: {originalName!r}. Typing {newName!r} and back.")

    settings.expectDisplayNameSaveDisabled()
    captureStep("original-name-save-disabled")
    settings.fillDisplayName(newName)
    settings.expectDisplayNameSaveClickable()
    captureStep("different-name-save-enabled")
    settings.fillDisplayName(originalName)
    settings.expectDisplayNameSaveDisabled()
    captureStep("original-name-restored")


@pytest.mark.regression
@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("", "Display name must be at least 2 characters."),
        (" A ", "Display name must be at least 2 characters."),
        ("A" * 51, "Display name must be at most 50 characters."),
    ],
    ids=["empty", "one-character-after-trimming", "above-maximum"],
)
def test_displayNameRejectsInvalidLength(displayNameSettings, name, message, captureStep):
    originalName = displayNameSettings.getDisplayName()
    print(f"[CHECK] Original name: {originalName!r}. Trying invalid name {name!r} ({len(name)} chars).")
    captureStep("original-display-name")
    displayNameSettings.fillDisplayName(name)
    captureStep("invalid-name-before-save")
    displayNameSettings.saveDisplayName()
    displayNameSettings.expectDisplayNameError(message)
    captureStep("validation-error-after-save")
    displayNameSettings.page.reload()
    displayNameSettings.expectSavedDisplayName(originalName)
    captureStep("original-name-after-reload")


@pytest.mark.regression
def test_displayNamePersistsAfterReload(settings, captureStep):
    # This test really saves (no blocking), so the finally block always restores the original name.
    originalName = settings.getDisplayName()
    newName = "QA Tester" if originalName != "QA Tester" else "QA Reviewer"
    print(f"[CHECK] Original name: {originalName!r}. Saving {newName!r} for real.")
    captureStep("original-display-name")

    try:
        settings.fillDisplayName(newName)
        captureStep("new-name-before-save")
        settings.saveDisplayName()
        settings.expectSavedDisplayName(newName)
        captureStep("new-name-after-save")

        settings.page.reload()
        settings.expectSavedDisplayName(newName)
        captureStep("new-name-after-reload")
    finally:
        print(f"[CLEANUP] Restoring the original name {originalName!r}.")
        settings.open()
        if settings.getDisplayName() != originalName:
            settings.fillDisplayName(originalName)
            settings.saveDisplayName()
            settings.expectSavedDisplayName(originalName)

        settings.page.reload()
        settings.expectSavedDisplayName(originalName)
        captureStep("original-name-restored-after-reload")


@pytest.mark.regression
@pytest.mark.parametrize("name", ["12", "!@", "A" * 50], ids=["digits", "symbols", "maximum"])
def test_validDisplayNameReachesSaveRequest(displayNameSettings, name, captureStep):
    settings = displayNameSettings
    originalName = settings.getDisplayName()
    # If the original name equals the test value, Save would be disabled, so use a different value.
    if name == originalName:
        name = name[::-1] if name != "A" * 50 else "B" * 50

    print(f"[CHECK] Original name: {originalName!r}. Saving valid name {name!r} ({len(name)} chars) - the request is blocked.")
    captureStep("original-display-name")
    settings.fillDisplayName(name)
    captureStep("valid-name-before-save")
    # Expect the browser to try sending the name to the server (the request is blocked), meaning client-side validation passed.
    with settings.page.expect_event(
        "requestfailed",
        lambda request: request.method in {"POST", "PUT", "PATCH"}
        and name in (request.post_data or "")
    ):
        settings.saveDisplayName()
    print("[OK] The browser sent the save request (client-side validation passed).")
    settings.expectDisplayNameSaveClickable()
    captureStep("after-save-request-blocked")

    settings.open()
    expect(settings.displayNameField).to_have_value(originalName)
    captureStep("original-name-after-reopening")
