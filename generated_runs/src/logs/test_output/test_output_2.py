def test_positive_feature(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    page.mcs.enter_user_id("Hony")
    page.mcs.enter_password("Vaish@1234")
    # Captcha handling is not automatable without specific POM or external service
    raise RuntimeError("Missing POM method for Captcha entry")
    page.mcs.click_sign_in()

def test_negative_feature(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    page.mcs.enter_user_id("InvalidUser")
    page.mcs.enter_password("WrongPassword")
    # Captcha handling is not automatable without specific POM or external service
    raise RuntimeError("Missing POM method for Captcha entry")
    page.mcs.click_sign_in()
    # Assuming the page should not navigate away on failure

def test_edge_feature(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    enter_user_id(page, "Hony1234567890")  # Edge case: long user ID
    enter_password(page, "Vaish@1234!")    # Edge case: special character in password
    # Captcha handling is not automatable without specific POM or external service
    raise RuntimeError("Missing POM method for Captcha entry")
    page.mcs.click_sign_in()