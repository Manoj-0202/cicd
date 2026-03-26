def test_positive_feature(page):
    page.goto("https://zingnext.zinghr.com/portal")
    fill_text(page, "Company Code", "testhouse")
    fill_text(page, "Employee Code", "THI25021303")
    fill_text(page, "Password", "Nagachetan1819!")
    click_button(page, "Login")
    page.zing2.click_profile_icon()
    click_button(page, "My Profile")
    click_button(page, "View Full Profile")

def test_negative_feature(page):
    page.goto("https://zingnext.zinghr.com/portal")
    fill_text(page, "Company Code", "wrongcode")
    fill_text(page, "Employee Code", "WRONGCODE")
    fill_text(page, "Password", "WrongPassword!")
    click_button(page, "Login")
    expect(page).to_have_url("https://zingnext.zinghr.com/portal")  # Assuming it stays on the same page

def test_edge_feature(page):
    page.goto("https://zingnext.zinghr.com/portal")
    fill_text(page, "Company Code", "testhouse")
    fill_text(page, "Employee Code", "THI25021303")
    fill_text(page, "Password", "Nagachetan1819!@#$%^&*()_+")
    click_button(page, "Login")
    page.zing2.click_profile_icon()
    click_button(page, "My Profile")
    click_button(page, "View Full Profile")