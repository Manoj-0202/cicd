def test_positive_feature(page):
    page.goto("https://zingnext.zinghr.com/portal")
    page.zing3.enter_company_code("testhouse")
    page.zing3.enter_employee_code("THI25021303")
    page.zing3.enter_password("Nagachetan1819!")
    page.zing3.click_login()
    page.zing3.click_profile_icon()
    click_button(page, "My Profile")
    click_button(page, "View Full Profile")

def test_negative_feature(page):
    page.goto("https://zingnext.zinghr.com/portal")
    page.zing3.enter_company_code("wrongcompany")
    page.zing3.enter_employee_code("WRONGCODE")
    page.zing3.enter_password("WrongPassword!")
    page.zing3.click_login()
    # Assuming the page should not navigate away or show an error message

def test_edge_feature(page):
    page.goto("https://zingnext.zinghr.com/portal")
    page.zing3.enter_company_code("testhouse")
    page.zing3.enter_employee_code("THI25021303")
    page.zing3.enter_password("Nagachetan1819!")
    page.zing3.click_login()
    page.zing3.click_profile_icon()
    click_button(page, "My Profile")
    click_button(page, "View Full Profile")
    # Assuming the edge case is to check if the profile loads correctly with large data
    expect(page.get_by_text("Profile Details", exact=True).first).to_be_visible()