def test_positive_feature(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    page.mcs.enter_user_id("Hony")
    page.mcs.enter_password("Vaish@1234")
    page.mcs.click_sign_in()

def test_negative_feature(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    page.mcs.enter_user_id("InvalidUser")
    page.mcs.enter_password("WrongPassword")
    page.mcs.click_sign_in()
    # Assuming the page should not navigate away or show an error message

def test_edge_feature(page):
    page.goto("https://pilot.surepay.ndml.in/merchant-online/#/login")
    enter_user_id(page, "Hony" * 10)  # Edge case: long user ID
    page.mcs.enter_password("Vaish@1234")
    page.mcs.click_sign_in()
    # Assuming the page should handle long input gracefully