"""Sign-in form tests (run in a signed-out browser)."""

import os

import pytest
from playwright.sync_api import expect

from pages.loginPage import LoginPage
from utilities.consts import FILE_PATH


@pytest.mark.smoke
def test_negativeLoginPage(loginPage: LoginPage):
    # Wrong password for an existing user - we stay on the sign-in page.
    loginPage.fillEmail(os.getenv("TEST_USER_EMAIL"))
    loginPage.fillPassword("11111111")
    loginPage.clickSignInButton()
    expect(loginPage.page).to_have_url(f"{FILE_PATH}login")
    print("[OK] Wrong password: stayed on the sign-in page.")

    # Invalid email - we also stay on the sign-in page.
    loginPage.fillEmail("shirab7641")
    loginPage.fillPassword("11111111")
    loginPage.clickSignInButton()
    expect(loginPage.page).to_have_url(f"{FILE_PATH}login")
    print("[OK] Invalid email: stayed on the sign-in page.")


@pytest.mark.smoke
def test_loginPage(loginPage: LoginPage):
    loginPage.fillEmail()
    loginPage.fillPassword()
    loginPage.clickSignInButton()
    # The main menu only appears after a successful sign-in.
    expect(loginPage.page.get_by_role("navigation", name="Main")).to_be_visible()


@pytest.mark.regression
def test_forgotPassword(loginPage: LoginPage):
    loginPage.clickForgotPasswordLink()
    expect(loginPage.page).to_have_url(f"{FILE_PATH}forgot-password")
