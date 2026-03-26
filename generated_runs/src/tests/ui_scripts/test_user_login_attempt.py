# USER_STORY: Given I am on the https://pilot.surepay.ndml.in/merchant-online/#/login And I enter "Hony" in "User Id" field And I enter "Vaish@1234" in "Password" field And I capture Captcha and I enter in "Captcha" field And I click on "Sign In" button

import pytest

from playwright.sync_api import sync_playwright, expect

import json

from pathlib import Path

from lib.smart_ai import patch_page_with_smartai

from pages.mcs_page_methods import *

@pytest.mark.regression
def test_TS_002_TC_001_test_user_login_attempt_positive(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    enter_user_id(page, "Hony")
    enter_password(page, "Vaish@1234")
    # Captcha handling is not automatable without specific POM or external service
    raise RuntimeError("Missing POM method for Captcha entry")
    click_sign_in(page)


@pytest.mark.functional
def test_TS_002_TC_002_test_user_login_attempt_negative(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    enter_user_id(page, "InvalidUser")
    enter_password(page, "WrongPassword")
    # Captcha handling is not automatable without specific POM or external service
    raise RuntimeError("Missing POM method for Captcha entry")
    click_sign_in(page)
    # Assuming the page should not navigate away on failure


@pytest.mark.functional
def test_TS_002_TC_003_test_user_login_attempt_edge(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    enter_user_id(page, "Hony1234567890")  # Edge case: long user ID
    enter_password(page, "Vaish@1234!")    # Edge case: special character in password
    # Captcha handling is not automatable without specific POM or external service
    raise RuntimeError("Missing POM method for Captcha entry")
    click_sign_in(page)
