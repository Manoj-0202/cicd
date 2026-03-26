import re
import os
from playwright.sync_api import expect
 
def _ci(s):  # case-insensitive canonical
    return (s or "").strip().lower()
 
def _digits_only(s):
    return re.sub(r"\D+", "", (s or ""))
 
def _values_match(actual, expected):
    a = "" if actual is None else str(actual)
    e = "" if expected is None else str(expected)
    if _ci(a) == _ci(e):
        return True
    da = _digits_only(a)
    de = _digits_only(e)
    return bool(da and de and da == de)
 
def _safe_input_value(locator):
    if locator is None:
        return None
    getters = (
        lambda: locator.input_value(),
        lambda: locator.evaluate("el => el ? (el.value || el.innerText || el.textContent) : null"),
        lambda: locator.inner_text(),
    )
    for getter in getters:
        try:
            value = getter()
            if value is not None:
                return value
        except Exception:
            continue
    return None

def _check_by_label(page, label, checked=True):
    exact_re = re.compile(r"^\s*" + re.escape(label) + r"\s*$", re.I)
    strategies = (
        lambda: page.get_by_label(label, exact=True).first,
        lambda: page.get_by_role("radio", name=label, exact=True).first,
        lambda: page.get_by_role("checkbox", name=label, exact=True).first,
        lambda: page.get_by_text(label, exact=True).first,
        lambda: page.locator("label").filter(has_text=exact_re).locator(
            "input[type='checkbox'], input[type='radio'], [role='checkbox'], [role='radio']"
        ).first,
    )
    for factory in strategies:
        try:
            locator = factory()
            if locator.count() == 0:
                continue
            try:
                locator.scroll_into_view_if_needed(timeout=1000)
            except Exception:
                pass
            try:
                if checked:
                    locator.check()
                else:
                    locator.uncheck()
                return
            except Exception:
                locator.click()
                return
        except Exception:
            continue
    raise RuntimeError(f"Unable to {'check' if checked else 'uncheck'} option: {label}")

def _find_frame_for_field(page, label=None, placeholder=None):
    frames = getattr(page, "frames", []) or []
    for frame in frames:
        if label:
            try:
                locator = frame.get_by_label(label)
                if locator.count() > 0:
                    return frame
            except Exception:
                pass
            try:
                locator = frame.get_by_label(re.compile(r"^\s*" + re.escape(label) + r"\s*$", re.I))
                if locator.count() > 0:
                    return frame
            except Exception:
                pass
        if placeholder:
            try:
                locator = frame.get_by_placeholder(placeholder)
                if locator.count() > 0:
                    return frame
            except Exception:
                pass
    return None

def _safe_locator_text(locator):
    if locator is None:
        return None
    getters = (
        lambda: _safe_input_value(locator),
        lambda: locator.text_content(),
        lambda: locator.inner_text(),
        lambda: locator.evaluate("el => el ? (el.innerText || el.textContent || el.value) : null"),
    )
    for getter in getters:
        try:
            value = getter()
            if value is not None:
                return value
        except Exception:
            continue
    return None

def _dismiss_open_dropdowns(page):
    try:
        listbox = page.get_by_role("listbox").first
        if listbox.count() > 0 and listbox.is_visible(timeout=500):
            try:
                page.keyboard.press("Escape")
            except Exception:
                pass
    except Exception:
        pass

def _placeholder_variants(label, placeholder=None):
    values = []
    if placeholder:
        values.append(placeholder)
    base = (label or "").replace("*", "").strip()
    if base:
        values.append(base)
        values.append(f"Enter {base}")
        values.append(f"Enter {base.lower()}")
        values.append(f"Enter {base.title()}")
        words = [w for w in re.split(r"\s+", base) if w]
        if words:
            values.append(f"Enter {words[0]}")
            values.append(f"Enter {words[0].lower()}")
            values.append(f"Enter {words[0].title()}")
        if " on " in base.lower():
            first_chunk = re.split(r"\bon\b", base, flags=re.I)[0].strip()
            if first_chunk:
                values.append(first_chunk)
                values.append(f"Enter {first_chunk}")
    seen = set()
    out = []
    for item in values:
        key = (item or "").strip()
        if not key:
            continue
        norm = key.lower()
        if norm in seen:
            continue
        seen.add(norm)
        out.append(key)
    return out

_EDITABLE_SELECTOR = "input:not([type='hidden']), textarea, [contenteditable='true'], [role='textbox']"

def _editable_locator(locator):
    if locator is None:
        return locator
    candidates = []
    try:
        candidates.append(locator.locator(_EDITABLE_SELECTOR).first)
    except Exception:
        pass
    candidates.append(locator)
    for candidate in candidates:
        try:
            if candidate.count() > 0:
                return candidate
        except Exception:
            continue
    return locator

def _fill_locator(locator, value):
    text = str(value)
    target = _editable_locator(locator)
    attempts = [target]
    if target is not locator:
        attempts.append(locator)
    for candidate in attempts:
        try:
            try:
                wait_ms = int(os.getenv("SMARTAI_LOCATOR_WAIT_MS", "3000"))
            except Exception:
                wait_ms = 3000
            try:
                candidate.first.wait_for(state="attached", timeout=wait_ms)
            except Exception:
                pass
            if candidate.count() == 0:
                continue
            try:
                candidate.scroll_into_view_if_needed(timeout=1000)
            except Exception:
                pass
            try:
                candidate.click()
            except Exception:
                pass
            try:
                candidate.clear()
            except Exception:
                try:
                    candidate.press("Control+A")
                    candidate.press("Delete")
                except Exception:
                    pass
            try:
                candidate.fill(text)
                return
            except Exception:
                pass
            try:
                candidate.press_sequentially(text)
                return
            except Exception:
                pass
            try:
                candidate.evaluate(
                    '(el, val) => {'
                    'if (!el) { throw new Error("Missing element"); }'
                    'if ("value" in el) {'
                    '  el.focus();'
                    '  el.value = val;'
                    '} else if (el.isContentEditable) {'
                    '  el.focus();'
                    '  el.textContent = val;'
                    '} else {'
                    '  throw new Error("Element is not editable");'
                    '}'
                    'el.dispatchEvent(new Event("input", { bubbles: true }));'
                    'el.dispatchEvent(new Event("change", { bubbles: true }));'
                    '}',
                    text,
                )
                return
            except Exception:
                pass
        except Exception:
            continue
    raise RuntimeError("Unable to type into located element")

def _xpath_literal(text):
    value = str(text or "")
    if "'" not in value:
        return "'" + value + "'"
    if '"' not in value:
        return '"' + value + '"'
    parts = value.split("'")
    items = []
    for index, part in enumerate(parts):
        items.append("'" + part + "'")
        if index != len(parts) - 1:
            items.append('"\'"')
    return "concat(" + ", ".join(items) + ")"

def _select_timeout_ms():
    try:
        return int(os.getenv("SMARTAI_SELECT_TIMEOUT_MS", "2000"))
    except Exception:
        return 2000

def _select_fast_mode():
    return os.getenv("SMARTAI_SELECT_FAST", "").strip().lower() in ("1", "true", "yes", "y", "on")

def _select_by_label(page, label, value):
    target_page = _find_frame_for_field(page, label=label) or page
    exact_label_re = re.compile(r"^\s*" + re.escape(label) + r"\s*$", re.I)
    option_re = re.compile(r"^\s*" + re.escape(str(value)) + r"\s*$", re.I)
    x_label = _xpath_literal(label)
    opened_dropdown = False
    timeout_ms = _select_timeout_ms()
    fast_mode = _select_fast_mode()
    direct_targets = []
    try:
        direct_targets.append(target_page.get_by_label(label, exact=True).first)
    except Exception:
        pass
    try:
        direct_targets.append(target_page.get_by_label(exact_label_re).first)
    except Exception:
        pass
    if not fast_mode:
        for ph in _placeholder_variants(label, label):
            scoped_page = _find_frame_for_field(page, placeholder=ph) or target_page
            try:
                direct_targets.append(scoped_page.get_by_placeholder(ph).first)
            except Exception:
                pass
    try:
        direct_targets.append(target_page.get_by_role("combobox", name=label, exact=True).first)
    except Exception:
        pass
    try:
        direct_targets.append(target_page.get_by_role("combobox", name=exact_label_re).first)
    except Exception:
        pass
    if not fast_mode:
        try:
            direct_targets.append(
                target_page.locator(
                    "xpath=//*[normalize-space()=" + x_label + "]"
                    "/following::*[self::select or @role='combobox'][1]"
                ).first
            )
        except Exception:
            pass
        try:
            direct_targets.append(
                target_page.locator(
                    "xpath=//*[contains(translate(normalize-space(.),"
                    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
                    + _xpath_literal(str(label).strip().lower()) + ")]"
                    "/following::*[self::select or @role='combobox'][1]"
                ).first
            )
        except Exception:
            pass

    for locator in direct_targets:
        try:
            if locator.count() == 0:
                continue
            current_value = _safe_locator_text(locator)
            if _values_match(current_value, str(value)):
                _dismiss_open_dropdowns(page)
                return
            try:
                locator.scroll_into_view_if_needed(timeout=min(1000, timeout_ms))
            except Exception:
                pass
            try:
                locator.select_option(label=str(value), timeout=timeout_ms)
                _dismiss_open_dropdowns(page)
                return
            except Exception:
                pass
            try:
                locator.select_option(value=str(value), timeout=timeout_ms)
                _dismiss_open_dropdowns(page)
                return
            except Exception:
                pass
            try:
                locator.select_option(str(value), timeout=timeout_ms)
                _dismiss_open_dropdowns(page)
                return
            except Exception:
                pass
            if opened_dropdown:
                continue
            try:
                locator.click(timeout=timeout_ms)
                opened_dropdown = True
            except Exception:
                pass
        except Exception:
            continue

    if fast_mode:
        option_strategies = (
            lambda: target_page.get_by_role("option", name=str(value), exact=True).first,
            lambda: target_page.get_by_role("option", name=option_re).first,
        )
    else:
        option_strategies = (
            lambda: target_page.get_by_role("option", name=str(value), exact=True).first,
            lambda: target_page.get_by_role("option", name=option_re).first,
            lambda: target_page.get_by_role("radio", name=str(value), exact=True).first,
            lambda: target_page.get_by_role("checkbox", name=str(value), exact=True).first,
            lambda: target_page.get_by_label(str(value), exact=True).first,
            lambda: target_page.locator(
                "xpath=(//*[normalize-space()=" + x_label + "]"
                "/following::*[normalize-space()=" + _xpath_literal(str(value)) + "])[1]"
            ).first,
        )
    for factory in option_strategies:
        try:
            locator = factory()
            if locator.count() == 0:
                continue
            try:
                locator.scroll_into_view_if_needed(timeout=min(1000, timeout_ms))
            except Exception:
                pass
            try:
                locator.check(timeout=timeout_ms)
                _dismiss_open_dropdowns(page)
                return
            except Exception:
                pass
            locator.click(timeout=timeout_ms)
            _dismiss_open_dropdowns(page)
            return
        except Exception:
            continue
    raise RuntimeError(f"Unable to select {value!r} for {label!r}")

def _click_by_label(page, label):
    exact_re = re.compile(r"^\s*" + re.escape(label) + r"\s*$", re.I)
    _dismiss_open_dropdowns(page)
    strategies = (
        lambda: page.get_by_role("button", name=label, exact=True).first,
        lambda: page.locator("button").filter(has_text=exact_re).first,
        lambda: page.get_by_role("link", name=label, exact=True).first,
        lambda: page.get_by_text(label, exact=True).first,
        lambda: page.get_by_text(exact_re).first,
        lambda: page.locator("text=/^\\s*" + re.escape(label) + "\\s*$/i").first,
    )
    for factory in strategies:
        try:
            locator = factory()
            if locator.count() == 0:
                continue
            try:
                locator.scroll_into_view_if_needed(timeout=1000)
            except Exception:
                pass
            locator.click()
            return
        except Exception:
            continue
    raise RuntimeError(f"Unable to click action: {label}")

def _enter_value(page, label, value, placeholder=None):
    locators = []
    target_page = _find_frame_for_field(page, label=label, placeholder=placeholder) or page
    exact_re = re.compile(r"^\s*" + re.escape(label) + r"\s*$", re.I)
    x_label = _xpath_literal(label)
    search_pages = [target_page]
    if target_page is not page:
        search_pages.append(page)
    for scoped_page in search_pages:
        try:
            locators.append(scoped_page.get_by_role("textbox", name=label, exact=True).first)
        except Exception:
            pass
        try:
            locators.append(scoped_page.get_by_role("textbox", name=exact_re).first)
        except Exception:
            pass
    try:
        locators.append(target_page.get_by_label(label, exact=True).first)
    except Exception:
        pass
    try:
        locators.append(target_page.get_by_label(exact_re).first)
    except Exception:
        pass
    try:
        locators.append(
            target_page.locator("label").filter(has_text=exact_re).locator(
                "xpath=preceding::*[self::input or self::textarea or @contenteditable='true' or @role='textbox'][1]"
            ).first
        )
    except Exception:
        pass
    try:
        locators.append(
            target_page.locator("label").filter(has_text=exact_re).locator(
                "xpath=following::*[self::input or self::textarea or @contenteditable='true' or @role='textbox'][1]"
            ).first
        )
    except Exception:
        pass
    for ph in _placeholder_variants(label, placeholder):
        try:
            scoped_page = _find_frame_for_field(page, placeholder=ph) or page
            locators.append(scoped_page.get_by_placeholder(ph).first)
        except Exception:
            pass
    try:
        locators.append(target_page.get_by_text(label, exact=True).first.locator(_EDITABLE_SELECTOR).first)
    except Exception:
        pass
    try:
        locators.append(
            target_page.get_by_text(label, exact=True).first.locator(
                "xpath=ancestor::*[self::div or self::section or self::article or self::td or self::th or self::li][1]"
            ).locator(_EDITABLE_SELECTOR).first
        )
    except Exception:
        pass
    try:
        locators.append(
            target_page.locator(
                "xpath=(//*[normalize-space()=" + x_label + "]/preceding::*[self::input or self::textarea or @contenteditable='true' or @role='textbox'][1])[1]"
            ).first
        )
    except Exception:
        pass
    try:
        locators.append(
            target_page.locator(
                "xpath=(//*[normalize-space()=" + x_label + "]/following::*[self::input or self::textarea or @contenteditable='true' or @role='textbox'][1])[1]"
            ).first
        )
    except Exception:
        pass
    for locator in locators:
        try:
            _fill_locator(locator, value)
            return
        except Exception:
            continue
    raise RuntimeError(f"Unable to enter value for: {label}")


def click_my_home(page):
    try:
        page.get_by_role("button", name='My Home', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='My Home', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_my_home_link_my_home_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'My Home')

def assert_click_my_home_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_my_home_link_my_home_action')).to_be_visible(timeout=timeout)


def click_my_growth(page):
    try:
        page.get_by_role("button", name='My Growth', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='My Growth', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_my_growth_link_my_growth_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'My Growth')

def assert_click_my_growth_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_my_growth_link_my_growth_action')).to_be_visible(timeout=timeout)


def click_my_social(page):
    try:
        page.get_by_role("button", name='My Social', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='My Social', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_my_social_link_my_social_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'My Social')

def assert_click_my_social_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_my_social_link_my_social_action')).to_be_visible(timeout=timeout)


def enter_what_are_you_looking_for(page, value):
    try:
        _enter_value(page, 'What are you looking for ?', value, placeholder='What are you looking for ?')
        return
    except Exception:
        pass
    try:
        locator = page.smartAI('zing2_what_are_you_looking_for_textbox_what_are_you_looking_for_field')
        _fill_locator(locator, value)
        return
    except Exception:
        pass
    raise RuntimeError(f"Unable to enter value for: 'What are you looking for ?'")

def assert_enter_what_are_you_looking_for(page, expected: str, timeout: int = 6000):
    locator = page.smartAI('zing2_what_are_you_looking_for_textbox_what_are_you_looking_for_field')
    target = _editable_locator(locator)
    try:
        expect(target).to_have_value(str(expected), timeout=timeout)
    except Exception as e:
        actual = _safe_input_value(target)
        if not _values_match(actual, str(expected)):
            raise AssertionError(f"Assertion failed for 'zing2_what_are_you_looking_for_textbox_what_are_you_looking_for_field' expecting '{str(expected)}' but got '{actual}': {e}")


def assert_enter_what_are_you_looking_for_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_what_are_you_looking_for_textbox_what_are_you_looking_for_field')).to_be_visible(timeout=timeout)


def click_punch_out(page):
    try:
        page.get_by_role("button", name='Punch Out', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Punch Out', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_punch_out_button_punch_out_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Punch Out')

def assert_click_punch_out_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_punch_out_button_punch_out_action')).to_be_visible(timeout=timeout)


def click_emp_code(page):
    try:
        page.get_by_role("button", name='Emp Code', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Emp Code', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_emp_code_link_emp_code_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Emp Code')

def assert_click_emp_code_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_emp_code_link_emp_code_action')).to_be_visible(timeout=timeout)


def click_my_transaction_history(page):
    try:
        page.get_by_role("button", name='My Transaction History', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='My Transaction History', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_my_transaction_history_link_my_transaction_history_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'My Transaction History')

def assert_click_my_transaction_history_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_my_transaction_history_link_my_transaction_history_action')).to_be_visible(timeout=timeout)


def click_view_your_pending_actions(page):
    try:
        page.get_by_role("button", name='View Your Pending Actions', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='View Your Pending Actions', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_view_your_pending_actions_button_view_your_pending_actions_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'View Your Pending Actions')

def assert_click_view_your_pending_actions_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_view_your_pending_actions_button_view_your_pending_actions_action')).to_be_visible(timeout=timeout)


def click_view_more(page):
    try:
        page.get_by_role("button", name='VIEW MORE', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='VIEW MORE', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_view_more_link_view_more_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'VIEW MORE')

def assert_click_view_more_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_view_more_link_view_more_action')).to_be_visible(timeout=timeout)


def click_view_job_details(page):
    try:
        page.get_by_role("button", name='View job details', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='View job details', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_view_job_details_link_view_job_details_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'View job details')

def assert_click_view_job_details_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_view_job_details_link_view_job_details_action')).to_be_visible(timeout=timeout)


def click_team(page):
    try:
        page.get_by_role("button", name='Team', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Team', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_team_link_team_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Team')

def assert_click_team_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_team_link_team_action')).to_be_visible(timeout=timeout)


def click_apply_leave(page):
    try:
        page.get_by_role("button", name='Apply Leave', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Apply Leave', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_apply_leave_button_apply_leave_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Apply Leave')

def assert_click_apply_leave_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_apply_leave_button_apply_leave_action')).to_be_visible(timeout=timeout)


def click_regularize(page):
    try:
        page.get_by_role("button", name='Regularize', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Regularize', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_regularize_button_regularize_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Regularize')

def assert_click_regularize_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_regularize_button_regularize_action')).to_be_visible(timeout=timeout)


def click_apply_outdoor(page):
    try:
        page.get_by_role("button", name='Apply Outdoor', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Apply Outdoor', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_apply_outdoor_button_apply_outdoor_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Apply Outdoor')

def assert_click_apply_outdoor_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_apply_outdoor_button_apply_outdoor_action')).to_be_visible(timeout=timeout)


def click_personalize(page):
    try:
        page.get_by_role("button", name='Personalize', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Personalize', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_personalize_button_personalize_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Personalize')

def assert_click_personalize_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_personalize_button_personalize_action')).to_be_visible(timeout=timeout)


def click_read_more(page):
    try:
        page.get_by_role("button", name='Read More', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Read More', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_read_more_button_read_more_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Read More')

def assert_click_read_more_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_read_more_button_read_more_action')).to_be_visible(timeout=timeout)


def click_give_a_badge(page):
    try:
        page.get_by_role("button", name='Give a Badge', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Give a Badge', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_give_a_badge_button_give_a_badge_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Give a Badge')

def assert_click_give_a_badge_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_give_a_badge_button_give_a_badge_action')).to_be_visible(timeout=timeout)


def click_profile_icon(page):
    try:
        page.get_by_role("button", name='Profile icon', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Profile icon', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_profile_icon_iconbutton_profile_icon_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Profile icon')

def assert_click_profile_icon_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_profile_icon_iconbutton_profile_icon_action')).to_be_visible(timeout=timeout)


def click_calendar_icon(page):
    try:
        page.get_by_role("button", name='Calendar icon', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Calendar icon', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_calendar_icon_iconbutton_calendar_icon_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Calendar icon')

def assert_click_calendar_icon_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_calendar_icon_iconbutton_calendar_icon_action')).to_be_visible(timeout=timeout)


def click_search_icon(page):
    try:
        page.get_by_role("button", name='Search icon', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Search icon', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing2_search_icon_iconbutton_search_icon_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Search icon')

def assert_click_search_icon_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing2_search_icon_iconbutton_search_icon_action')).to_be_visible(timeout=timeout)



# ---- Allure step wrapper (added automatically) ----
try:
    import allure
except Exception:
    from contextlib import nullcontext
    class _AllureShim:
        def step(self, name):
            return nullcontext()
    allure = _AllureShim()

try:
    _step_prefixes = ('enter_', 'click_', 'select_', 'verify_', 'toggle_', 'hover_', 'upload_', 'check_', 'uncheck_', 'drag_', 'assert_')
    for _name, _obj in list(globals().items()):
        if callable(_obj) and any(_name.startswith(p) for p in _step_prefixes):
            def _make_wrapped(f, display_name=_name):
                def _wrapped(*a, **kw):
                    try:
                        dyn = getattr(allure, 'dynamic', None)
                        param_fn = None
                        if dyn and hasattr(dyn, 'parameter'):
                            param_fn = dyn.parameter
                        elif hasattr(allure, 'parameter'):
                            param_fn = allure.parameter
                        if param_fn:
                            start_idx = 1 if len(a) and getattr(a[0], '__class__', None) and getattr(a[0].__class__, '__name__', '').lower().find('page') != -1 else 0
                            for i, val in enumerate(a[start_idx:], start=1):
                                try:
                                    param_fn(f"{display_name}_arg{i}", str(val))
                                except Exception:
                                    pass
                            for k, v in kw.items():
                                try:
                                    param_fn(str(k), str(v))
                                except Exception:
                                    pass
                    except Exception:
                        pass
                    with allure.step(display_name):
                        return f(*a, **kw)
                return _wrapped
            globals()[_name] = _make_wrapped(_obj)
except Exception:
    pass
# ---- end wrapper ----
