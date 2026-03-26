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

def _icon_aliases(token):
    mapping = {
        "mail": ("envelope", "email"),
        "envelope": ("mail", "email"),
        "email": ("mail", "envelope"),
        "bell": ("notification", "notifications"),
        "notification": ("bell", "notifications"),
        "notifications": ("bell", "notification"),
        "profile": ("avatar", "user", "account"),
        "avatar": ("profile", "user", "account"),
        "user": ("profile", "avatar", "account"),
        "account": ("profile", "avatar", "user"),
        "settings": ("gear", "cog"),
        "gear": ("settings", "cog"),
        "cog": ("settings", "gear"),
        "camera": ("photo", "image"),
        "photo": ("camera", "image"),
        "image": ("camera", "photo"),
        "heart": ("like", "favorite"),
        "favorite": ("heart", "star"),
        "bookmark": ("save",),
        "calendar": ("date",),
        "cart": ("shopping", "basket"),
        "shopping": ("cart", "basket"),
        "share": ("send",),
    }
    out = []
    base = (token or "").strip().lower()
    if not base:
        return out
    out.append(base)
    if base.endswith("s") and len(base) > 4:
        singular = base[:-1]
        if singular not in out:
            out.append(singular)
    for alias in mapping.get(base, ()):
        if alias not in out:
            out.append(alias)
    return out

def _icon_tokens(label, intent=None, hints=None):
    out = []
    noise = {"icon", "button", "action", "alt"}

    def _add(token):
        text = (token or "").strip().lower()
        if len(text) < 3 or text in noise:
            return
        for alias in _icon_aliases(text):
            if alias not in out:
                out.append(alias)

    for raw in [label, intent] + list(hints or []):
        if not raw:
            continue
        base = str(raw).strip()
        cleaned = re.sub(r"\\b(icon|button|action)\\b", " ", base, flags=re.I).strip()
        for part in re.split(r"[_\\W]+", cleaned):
            _add(part)
        lowered = base.lower()
        if "profile" in lowered or "avatar" in lowered:
            for extra in ("profile", "avatar", "user", "account"):
                _add(extra)
    return out

def _click_icon_target(locator):
    try:
        target = locator.first
    except Exception:
        target = locator
    try:
        anc = target.locator(
            "xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]"
        )
        if anc.count() > 0:
            target = anc.first
    except Exception:
        pass
    try:
        target.scroll_into_view_if_needed(timeout=1000)
    except Exception:
        pass
    target.click()
    return True

def _click_icon(page, label, intent=None, hints=None):
    _dismiss_open_dropdowns(page)
    tokens = _icon_tokens(label, intent, hints=hints)
    if len(tokens) > 6:
        tokens = tokens[:6]
    for token in tokens:
        safe = token.replace('"', '\\"')
        selectors = (
            f"button:has(svg[class*='{safe}' i])",
            f"[role='button']:has(svg[class*='{safe}' i])",
            f"a:has(svg[class*='{safe}' i])",
            f"button:has([data-lucide*='{safe}' i])",
            f"[role='button']:has([data-lucide*='{safe}' i])",
            f"a:has([data-lucide*='{safe}' i])",
            f"svg[class*='lucide-{safe}' i]",
            f"svg[class*='{safe}' i]",
            f"[data-lucide*='{safe}' i]",
            f"img[alt*='{safe}' i]",
            f"[aria-label*='{safe}' i]",
            f"[title*='{safe}' i]",
            f"[data-testid*='{safe}' i]",
            f"[data-test*='{safe}' i]",
        )
        for selector in selectors:
            try:
                locator = page.locator(selector).first
                if locator.count() > 0:
                    _click_icon_target(locator)
                    return
            except Exception:
                pass
        try:
            locator = page.locator(
                f"[aria-label*='{safe}' i], [title*='{safe}' i],"
                f" [data-testid*='{safe}' i], [data-test*='{safe}' i],"
                f" [class*='{safe}' i], img[alt*='{safe}' i],"
                f" svg[aria-label*='{safe}' i], button[aria-label*='{safe}' i],"
                f" a[aria-label*='{safe}' i]"
            ).first
            if locator.count() > 0:
                _click_icon_target(locator)
                return
        except Exception:
            pass
        try:
            locator = page.get_by_role("button", name=re.compile(re.escape(token), re.I)).first
            if locator.count() > 0:
                _click_icon_target(locator)
                return
        except Exception:
            pass
        try:
            locator = page.get_by_role("link", name=re.compile(re.escape(token), re.I)).first
            if locator.count() > 0:
                _click_icon_target(locator)
                return
        except Exception:
            pass
        try:
            txt = page.get_by_text(token)
            if txt.count() > 0:
                anc = txt.first.locator(
                    "xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]"
                )
                if anc.count() > 0:
                    _click_icon_target(anc.first)
                    return
        except Exception:
            pass
    raise RuntimeError(f"Unable to click icon action: {label}")

def _try_profile_icon_candidate(page):
    selector = (
        "a.anchor, "
        "[aria-label*='profile' i], [title*='profile' i], img[alt*='profile' i], "
        "[aria-label*='avatar' i], [title*='avatar' i], img[alt*='avatar' i], "
        "[aria-label*='account' i], [title*='account' i], "
        "[class*='avatar' i], [class*='account' i], [class*='user' i], "
        "a, button, [role='button'], img, svg, span"
    )
    banned = (
        "my profile",
        "view full profile",
        "update details",
        "contact details",
        "save corrections",
        "cancel",
        "organogram",
    )
    try:
        viewport = page.viewport_size or {}
    except Exception:
        viewport = {}
    try:
        viewport_width = float(viewport.get("width") or 1280)
        viewport_height = float(viewport.get("height") or 720)
        candidates = page.locator(selector)
        best = None
        best_score = -1
        seen = set()
        cap = min(candidates.count(), 60)
        for i in range(cap):
            locator = candidates.nth(i)
            try:
                if not locator.is_visible(timeout=200):
                    continue
            except Exception:
                continue
            try:
                box = locator.bounding_box()
            except Exception:
                box = None
            if not box:
                continue
            w = float(box.get("width", 0) or 0)
            h = float(box.get("height", 0) or 0)
            x = float(box.get("x", 0) or 0)
            y = float(box.get("y", 0) or 0)
            if w < 16 or h < 12:
                continue
            try:
                text = (locator.inner_text() or "").strip()
            except Exception:
                text = ""
            parts = [text]
            for attr in ("aria-label", "title", "alt", "id", "class", "src"):
                try:
                    value = locator.get_attribute(attr) or ""
                except Exception:
                    value = ""
                if value:
                    parts.append(str(value))
            haystack = " | ".join(part for part in parts if part).lower()
            if not haystack or haystack in seen:
                continue
            seen.add(haystack)
            if any(bad in haystack for bad in banned):
                continue
            try:
                anc = locator.locator(
                    "xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]"
                )
                clickable = anc.count() > 0
            except Exception:
                clickable = False
            score = 0.0
            if x >= viewport_width * 0.55:
                score += 40
            if x >= viewport_width * 0.75:
                score += 60
            if y <= max(150.0, viewport_height * 0.25):
                score += 45
            if clickable:
                score += 35
            if "anchor" in haystack:
                score += 25
            if any(token in haystack for token in ("profile", "avatar", "account", "user")):
                score += 120
            elif x >= viewport_width * 0.75 and y <= 100 and 2 <= len(text) <= 40:
                score += 45
            if score > best_score:
                best_score = score
                best = locator
        if best is not None and best_score >= 70:
            _click_icon_target(best)
            return True
    except Exception:
        pass
    return False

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


def enter_company(page, value):
    try:
        _enter_value(page, 'Company', value, placeholder='Company')
        return
    except Exception:
        pass
    try:
        locator = page.smartAI('zing3_company_textbox_company_field')
        _fill_locator(locator, value)
        return
    except Exception:
        pass
    raise RuntimeError(f"Unable to enter value for: 'Company'")

def assert_enter_company(page, expected: str, timeout: int = 6000):
    locator = page.smartAI('zing3_company_textbox_company_field')
    target = _editable_locator(locator)
    try:
        expect(target).to_have_value(str(expected), timeout=timeout)
    except Exception as e:
        actual = _safe_input_value(target)
        if not _values_match(actual, str(expected)):
            raise AssertionError(f"Assertion failed for 'zing3_company_textbox_company_field' expecting '{str(expected)}' but got '{actual}': {e}")


def assert_enter_company_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_company_textbox_company_field')).to_be_visible(timeout=timeout)


def enter_employee_id(page, value):
    try:
        _enter_value(page, 'Employee ID', value, placeholder='Employee ID')
        return
    except Exception:
        pass
    try:
        locator = page.smartAI('zing3_employee_id_textbox_employee_id_field')
        _fill_locator(locator, value)
        return
    except Exception:
        pass
    raise RuntimeError(f"Unable to enter value for: 'Employee ID'")

def assert_enter_employee_id(page, expected: str, timeout: int = 6000):
    locator = page.smartAI('zing3_employee_id_textbox_employee_id_field')
    target = _editable_locator(locator)
    try:
        expect(target).to_have_value(str(expected), timeout=timeout)
    except Exception as e:
        actual = _safe_input_value(target)
        if not _values_match(actual, str(expected)):
            raise AssertionError(f"Assertion failed for 'zing3_employee_id_textbox_employee_id_field' expecting '{str(expected)}' but got '{actual}': {e}")


def assert_enter_employee_id_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_employee_id_textbox_employee_id_field')).to_be_visible(timeout=timeout)


def enter_password(page, value):
    try:
        _enter_value(page, 'Password', value, placeholder='Password')
        return
    except Exception:
        pass
    try:
        locator = page.smartAI('zing3_password_textbox_password_field')
        _fill_locator(locator, value)
        return
    except Exception:
        pass
    raise RuntimeError(f"Unable to enter value for: 'Password'")

def assert_enter_password(page, expected: str, timeout: int = 6000):
    locator = page.smartAI('zing3_password_textbox_password_field')
    target = _editable_locator(locator)
    try:
        expect(target).to_have_value(str(expected), timeout=timeout)
    except Exception as e:
        actual = _safe_input_value(target)
        if not _values_match(actual, str(expected)):
            raise AssertionError(f"Assertion failed for 'zing3_password_textbox_password_field' expecting '{str(expected)}' but got '{actual}': {e}")


def assert_enter_password_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_password_textbox_password_field')).to_be_visible(timeout=timeout)


def select_chat_with_zingbot(page, value):
    try:
        page.smartAI('zing3_chat_with_zingbot_select_chat_with_zingbot_select').select_option(value)
        return
    except Exception:
        pass
    _select_by_label(page, 'Chat with ZingBot', value)
    raise RuntimeError(f"Unable to select {value!r} for: 'Chat with ZingBot'")

def assert_select_chat_with_zingbot_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_chat_with_zingbot_select_chat_with_zingbot_select')).to_be_visible(timeout=timeout)


def click_for_support_email_us_at_support_zinghr_com(page):
    try:
        page.get_by_role("button", name='For support email us at support@zinghr.com', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='For support email us at support@zinghr.com', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing3_for_support_email_us_at_support_zinghr_com_link_for_support_email_us_at_supportzinghrcom_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'For support email us at support@zinghr.com')

def assert_click_for_support_email_us_at_support_zinghr_com_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_for_support_email_us_at_support_zinghr_com_link_for_support_email_us_at_supportzinghrcom_action')).to_be_visible(timeout=timeout)


def enter_company_code(page, value):
    try:
        _enter_value(page, 'Company Code', value, placeholder='Company Code')
        return
    except Exception:
        pass
    try:
        locator = page.smartAI('zing3_company_code_textbox_company_code_field')
        _fill_locator(locator, value)
        return
    except Exception:
        pass
    raise RuntimeError(f"Unable to enter value for: 'Company Code'")

def assert_enter_company_code(page, expected: str, timeout: int = 6000):
    locator = page.smartAI('zing3_company_code_textbox_company_code_field')
    target = _editable_locator(locator)
    try:
        expect(target).to_have_value(str(expected), timeout=timeout)
    except Exception as e:
        actual = _safe_input_value(target)
        if not _values_match(actual, str(expected)):
            raise AssertionError(f"Assertion failed for 'zing3_company_code_textbox_company_code_field' expecting '{str(expected)}' but got '{actual}': {e}")


def assert_enter_company_code_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_company_code_textbox_company_code_field')).to_be_visible(timeout=timeout)


def enter_employee_code(page, value):
    try:
        _enter_value(page, 'Employee Code', value, placeholder='Employee Code')
        return
    except Exception:
        pass
    try:
        locator = page.smartAI('zing3_employee_code_textbox_employee_code_field')
        _fill_locator(locator, value)
        return
    except Exception:
        pass
    raise RuntimeError(f"Unable to enter value for: 'Employee Code'")

def assert_enter_employee_code(page, expected: str, timeout: int = 6000):
    locator = page.smartAI('zing3_employee_code_textbox_employee_code_field')
    target = _editable_locator(locator)
    try:
        expect(target).to_have_value(str(expected), timeout=timeout)
    except Exception as e:
        actual = _safe_input_value(target)
        if not _values_match(actual, str(expected)):
            raise AssertionError(f"Assertion failed for 'zing3_employee_code_textbox_employee_code_field' expecting '{str(expected)}' but got '{actual}': {e}")


def assert_enter_employee_code_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_employee_code_textbox_employee_code_field')).to_be_visible(timeout=timeout)


def check_remember_me(page):
    try:
        page.smartAI('zing3_remember_me_checkbox_remember_me_checkbox').check()
        return
    except Exception:
        pass
    _check_by_label(page, 'Remember Me', checked=True)

def uncheck_remember_me(page):
    try:
        page.smartAI('zing3_remember_me_checkbox_remember_me_checkbox').uncheck()
        return
    except Exception:
        pass
    _check_by_label(page, 'Remember Me', checked=False)

def assert_check_remember_me_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_remember_me_checkbox_remember_me_checkbox')).to_be_visible(timeout=timeout)


def assert_check_remember_me_checked(page, timeout: int = 6000):
    expect(page.smartAI('zing3_remember_me_checkbox_remember_me_checkbox')).to_be_checked(timeout=timeout)


def assert_uncheck_remember_me_unchecked(page, timeout: int = 6000):
    expect(page.smartAI('zing3_remember_me_checkbox_remember_me_checkbox')).not_to_be_checked(timeout=timeout)


def click_login(page):
    try:
        page.get_by_role("button", name='Login', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Login', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing3_login_button_login_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Login')

def assert_click_login_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_login_button_login_action')).to_be_visible(timeout=timeout)


def click_punch_in(page):
    try:
        page.get_by_role("button", name='Punch In', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Punch In', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing3_punch_in_button_punch_in_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Punch In')

def assert_click_punch_in_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_punch_in_button_punch_in_action')).to_be_visible(timeout=timeout)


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
        page.smartAI('zing3_punch_out_button_punch_out_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Punch Out')

def assert_click_punch_out_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_punch_out_button_punch_out_action')).to_be_visible(timeout=timeout)


def click_unlock_account(page):
    try:
        page.get_by_role("button", name='Unlock Account', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Unlock Account', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing3_unlock_account_link_unlock_account_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Unlock Account')

def assert_click_unlock_account_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_unlock_account_link_unlock_account_action')).to_be_visible(timeout=timeout)


def click_forgot_password(page):
    try:
        page.get_by_role("button", name='Forgot Password?', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Forgot Password?', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing3_forgot_password_link_forgot_password_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Forgot Password?')

def assert_click_forgot_password_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_forgot_password_link_forgot_password_action')).to_be_visible(timeout=timeout)


def click_profile_icon(page):
    try:
        page.get_by_role("button", name='profile icon', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='profile icon', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing3_profile_icon_iconbutton_profile_icon_action').click()
        return
    except Exception:
        pass
    try:
        if _try_profile_icon_candidate(page):
            return
    except Exception:
        pass
    try:
        _click_icon(page, 'profile icon', intent='profile_icon_action', hints=['profile', 'avatar', 'user', 'account'])
        return
    except Exception:
        pass
    _click_by_label(page, 'profile icon')

def assert_click_profile_icon_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_profile_icon_iconbutton_profile_icon_action')).to_be_visible(timeout=timeout)


def click_privacy(page):
    try:
        page.get_by_role("button", name='Privacy', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.get_by_role("link", name='Privacy', exact=True).first.click()
        return
    except Exception:
        pass
    try:
        page.smartAI('zing3_privacy_link_privacy_action').click()
        return
    except Exception:
        pass
    _click_by_label(page, 'Privacy')

def assert_click_privacy_visible(page, timeout: int = 6000):
    expect(page.smartAI('zing3_privacy_link_privacy_action')).to_be_visible(timeout=timeout)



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
