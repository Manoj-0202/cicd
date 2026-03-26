# USER_STORY: Given I navigate to "https://zingnext.zinghr.com/portal" And I enter "testhouse" in the company code field And I enter "THI25021303" in "Employee Code" And I enter "Nagachetan1819!" in "Password" And I click on "Login" button And I click on the profile icon And I click on "My Profile" button And I click on "View Full Profile" button

import pytest

from playwright.sync_api import sync_playwright, expect

import json

from pathlib import Path

from lib.smart_ai import patch_page_with_smartai

from pages.zing2_page_methods import *

from pages.zing3_page_methods import *

@pytest.mark.regression
def test_TS_002_TC_001_test_view_full_profile_navigation_positive(page):
    page.goto("https://zingnext.zinghr.com/portal")
    enter_company_code(page, "testhouse")
    enter_employee_code(page, "THI25021303")
    enter_password(page, "Nagachetan1819!")
    click_login(page)
    click_profile_icon(page)
    click_button(page, "My Profile")
    click_button(page, "View Full Profile")


@pytest.mark.functional
def test_TS_002_TC_002_test_view_full_profile_navigation_negative(page):
    page.goto("https://zingnext.zinghr.com/portal")
    enter_company_code(page, "wrongcompany")
    enter_employee_code(page, "WRONGCODE")
    enter_password(page, "WrongPassword!")
    click_login(page)
    # Assuming the page should not navigate away or show an error message


@pytest.mark.functional
def test_TS_002_TC_003_test_view_full_profile_navigation_edge(page):
    page.goto("https://zingnext.zinghr.com/portal")
    enter_company_code(page, "testhouse")
    enter_employee_code(page, "THI25021303")
    enter_password(page, "Nagachetan1819!")
    click_login(page)
    click_profile_icon(page)
    click_button(page, "My Profile")
    click_button(page, "View Full Profile")
    # Assuming the edge case is to check if the profile loads correctly with large data
    expect(page.get_by_text("Profile Details", exact=True).first).to_be_visible()
