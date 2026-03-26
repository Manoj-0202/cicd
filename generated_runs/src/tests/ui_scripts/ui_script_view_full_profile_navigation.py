# Auto-generated ui runner
import sys
import os
import re
from pathlib import Path as _Path

_PROJECT_ROOT = _Path("C:\\Users\\RajeshIndlamudi\\OneDrive - Testhouse Limited\\Desktop\\jan_20\\Auto_Test_Studio\\backend\\organizations\\org\\417-ic") if "C:\\Users\\RajeshIndlamudi\\OneDrive - Testhouse Limited\\Desktop\\jan_20\\Auto_Test_Studio\\backend\\organizations\\org\\417-ic" else None

# Ensure src is on sys.path
_SCRIPT_PATH = _Path(__file__).resolve()
_ENV_SRC = os.getenv("SMARTAI_SRC_DIR", "").strip()
if _ENV_SRC:
    _SRC_ROOT = _Path(_ENV_SRC).resolve()
else:
    _SRC_ROOT = None
    for _parent in _SCRIPT_PATH.parents:
        if _parent.name == "src":
            _SRC_ROOT = _parent
            break
    if _SRC_ROOT is None:
        _SRC_ROOT = _SCRIPT_PATH.parents[2]

if str(_SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(_SRC_ROOT))

# Add backend root to sys.path
_ENV_BACKEND = os.getenv("SMARTAI_BACKEND_ROOT", "").strip()
if _ENV_BACKEND:
    _BACKEND_ROOT = _Path(_ENV_BACKEND).resolve()
else:
    _BACKEND_ROOT = None
    for _parent in _SCRIPT_PATH.parents:
        if _parent.name == "backend":
            _BACKEND_ROOT = _parent
            break
    if _BACKEND_ROOT is None:
        _BACKEND_ROOT = _SCRIPT_PATH.parents[7]

if str(_BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(_BACKEND_ROOT))

from playwright.sync_api import sync_playwright, expect
import pytest
import json
import inspect
import functools
from pathlib import Path
from pages.zing2_page_methods import *
from pages.zing3_page_methods import *
from lib.smart_ai import patch_page_with_smartai
from lib.ui_actions import safe_drag_and_drop
from lib.allure_runtime import run_allure_case, set_current_page

try:
    import allure  # type: ignore
    from allure_commons.types import AttachmentType  # type: ignore
except Exception:  # pragma: no cover
    allure = None
    AttachmentType = None

def _allure_attach_text(name, text):
    if not allure or not AttachmentType:
        return
    try:
        allure.attach(str(text), name=name, attachment_type=AttachmentType.TEXT)
    except Exception:
        pass

def _allure_attach_png(name, data):
    if not allure or not AttachmentType:
        return
    try:
        allure.attach(data, name=name, attachment_type=AttachmentType.PNG)
    except Exception:
        pass

def _attach_failure_context(page):
    try:
        url = page.url
    except Exception:
        url = ""
    if url:
        _allure_attach_text("page_url", url)

    action = getattr(page, "_last_action", None)
    if action:
        _allure_attach_text("last_action", action)

    locator = getattr(page, "_last_locator", None)
    if not locator:
        return

    meta = getattr(locator, "_element_meta", None)
    if meta:
        try:
            _allure_attach_text("last_element_meta", json.dumps(meta, indent=2))
        except Exception:
            pass

    try:
        target = locator.first if hasattr(locator, "first") else locator
    except Exception:
        target = locator

    try:
        outer_html = target.evaluate("el => (el && el.outerHTML) ? el.outerHTML : ''")
        if outer_html:
            _allure_attach_text("last_element_html", outer_html)
    except Exception:
        pass

    try:
        text = target.evaluate("el => (el && el.textContent) ? el.textContent : ''")
        if text:
            _allure_attach_text("last_element_text", text.strip())
    except Exception:
        pass

    try:
        bbox = target.bounding_box()
        if bbox:
            _allure_attach_text("last_element_bbox", json.dumps(bbox))
    except Exception:
        pass

def _safe_screenshot(page, name="failure"):
    try:
        _attach_failure_context(page)
        manager = getattr(page, "_visual_manager", None)
        if manager:
            manager.start_test(os.getenv("SMARTAI_VISUAL_TEST_NAME", "") or "unknown_test")
            manager.on_failure(label=name)
        try:
            locator = getattr(page, "_last_locator", None)
            if locator:
                target = locator.first if hasattr(locator, "first") else locator
                try:
                    target.scroll_into_view_if_needed(timeout=1000)
                except Exception:
                    pass
                try:
                    target.evaluate(
                        "el => { if (!el) return; el.setAttribute('data-smartai-highlight','1');"
                        "el.style.outline='3px solid #ff3b30'; el.style.outlineOffset='2px';"
                        "el.style.boxShadow='0 0 0 2px rgba(255,59,48,0.4)'; }"
                    )
                except Exception:
                    pass
        except Exception:
            pass
        data = page.screenshot(full_page=False)
    except Exception:
        return
    _allure_attach_png(name, data)

def _write_allure_environment():
    results_dir = os.getenv("ALLURE_RESULTS_DIR", "allure-results")
    try:
        project_dir = ""
        try:
            if _PROJECT_ROOT:
                project_dir = str(_PROJECT_ROOT)
        except Exception:
            project_dir = ""
        os.makedirs(results_dir, exist_ok=True)
        env_path = _Path(results_dir) / "environment.properties"
        lines = [
            "base_url=" + os.getenv("SITE_URL", ""),
            "project_id=" + os.getenv("SMARTAI_PROJECT_ID", ""),
            "project_dir=" + project_dir,
            "browser=chromium",
        ]
        env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except Exception:
        pass

def _attach_page_helpers(target_page):
    for name, helper in globals().items():
        if not inspect.isfunction(helper):
            continue
        module = getattr(helper, "__module__", "")
        if not module.startswith("pages."):
            continue
        if name.startswith("_"):
            continue
        if hasattr(target_page, name):
            continue
        setattr(target_page, name, functools.partial(helper, target_page))

def _dismiss_cookie_banner(page):
    selectors = [
        "text=/^Accept all$/i",
        "text=/^Accept$/i",
        "text=/^I agree$/i",
        "text=/^Agree$/i",
        "text=/^Close$/i",
        "text=/^Not now$/i",
        "text=/^Skip$/i",
        "text=/^No thanks$/i",
        "button:has-text('Accept all')",
        "button:has-text('Accept')",
        "button:has-text('I agree')",
        "button:has-text('Close')",
        "button:has-text('Not now')",
        "button:has-text('Skip')",
        "button:has-text('No thanks')",
        "button:has-text('×')",
        "button[aria-label*='close' i]",
        "[aria-label*='accept' i]",
        "[aria-label='close']",
        "[aria-label*='close' i]",
        "[class*='modal' i] [class*='close' i]",
        "[class*='login' i] [class*='close' i]",
        "span:has-text('×')",
        "svg[aria-label*='close' i]",
        "[id*='cookie' i] button",
        "[class*='cookie' i] button",
        "[data-testid*='cookie' i] button",
    ]
    for selector in selectors:
        try:
            locator = page.locator(selector).first
            if locator.is_visible(timeout=1000):
                locator.click(timeout=1000)
                return True
        except Exception:
            continue
    return False

def _find_frame_for_field(page, label=None, placeholder=None):
    for fr in page.frames:
        try:
            if label:
                loc = fr.get_by_label(label)
                if loc.count() > 0:
                    return fr
        except Exception:
            pass
        try:
            if placeholder:
                loc = fr.get_by_placeholder(placeholder)
                if loc.count() > 0:
                    return fr
        except Exception:
            pass
    return None

def _smart_fill(page, label, value, placeholder=None):
    def _placeholder_variants(lbl, ph):
        variants = []
        if ph:
            variants.append(ph)
        if lbl:
            variants.append(lbl)
            variants.append(f"Enter {lbl}")
            variants.append(f"Enter {lbl.lower()}")
            variants.append(f"Enter {lbl.title()}")
            parts = [p for p in re.split(r"\s+", lbl) if p]
            if parts:
                last = parts[-1]
                variants.append(f"Enter {last}")
                variants.append(f"Enter {last.lower()}")
                variants.append(f"Enter {last.title()}")
        # dedupe preserving order
        seen = set()
        out = []
        for v in variants:
            if v and v not in seen:
                seen.add(v)
                out.append(v)
        return out

    # Try label-based lookup inside frames first
    target = _find_frame_for_field(page, label=label) or page
    try:
        target.get_by_label(label).fill(value)
        return
    except Exception:
        pass

    # Try placeholder variants inside frames
    for ph in _placeholder_variants(label, placeholder):
        target = _find_frame_for_field(page, placeholder=ph) or page
        try:
            target.get_by_placeholder(ph).fill(value)
            return
        except Exception:
            continue

    # Last resort: main page label
    page.get_by_label(label).fill(value)

def fill_text(page, field_label, value):
    return _smart_fill(page, field_label, value)

def _xpath_literal(text):
    if "'" not in text:
        return "'" + text + "'"
    if '"' not in text:
        return '"' + text + '"'
    parts = text.split("'")
    items = []
    for index, part in enumerate(parts):
        items.append("'" + part + "'")
        if index != len(parts) - 1:
            items.append('"\'"')
    return "concat(" + ", ".join(items) + ")"

def _get_checkbox_locator(page, label):
    exact_re = re.compile(r"^\s*" + re.escape(label) + r"\s*$", re.I)
    exact_label = _xpath_literal(label)
    try:
        loc = page.get_by_label(label, exact=True)
        if loc.count() > 0:
            return loc.first
    except Exception:
        pass
    try:
        loc = page.get_by_label(re.compile(r"^" + re.escape(label) + r"$", re.I))
        if loc.count() > 0:
            return loc.first
    except Exception:
        pass
    try:
        loc = page.get_by_role("checkbox", name=label, exact=True)
        if loc.count() > 0:
            return loc.first
    except Exception:
        pass
    try:
        loc = page.get_by_role("checkbox", name=re.compile(r"^" + re.escape(label) + r"$", re.I))
        if loc.count() > 0:
            return loc.first
    except Exception:
        pass
    try:
        loc = page.locator("label").filter(has_text=exact_re).locator(
            "input[type='checkbox'], input[type='radio'], [role='checkbox'], [role='radio']"
        )
        if loc.count() > 0:
            return loc.first
    except Exception:
        pass
    try:
        xpath = (
            "//label[normalize-space(.)=" + exact_label + "]"
            "//input[@type='checkbox' or @type='radio']"
            " | //label[normalize-space(.)=" + exact_label + "]/preceding-sibling::input[@type='checkbox' or @type='radio'][1]"
            " | //label[normalize-space(.)=" + exact_label + "]/following-sibling::input[@type='checkbox' or @type='radio'][1]"
        )
        loc = page.locator("xpath=" + xpath)
        if loc.count() > 0:
            return loc.first
    except Exception:
        pass
    try:
        xpath = (
            "//*[self::div or self::li or self::td or self::tr or self::span]"
            "[normalize-space(.)=" + exact_label + "]"
            "/ancestor-or-self::*[self::div or self::li or self::td or self::tr][1]"
            "//*[self::input[@type='checkbox' or @type='radio'] or @role='checkbox' or @role='radio']"
        )
        loc = page.locator("xpath=" + xpath)
        if loc.count() > 0:
            return loc.first
    except Exception:
        pass
    return None

def check_checkbox(page, label):
    locator = _get_checkbox_locator(page, label)
    if not locator:
        raise RuntimeError("Checkbox not found for label: " + str(label))
    try:
        locator.scroll_into_view_if_needed(timeout=1000)
    except Exception:
        pass
    try:
        locator.check()
        return
    except Exception:
        pass
    locator.click()

def select_dropdown(page, field_label, value):
    locator = None
    try:
        locator = page.get_by_label(field_label, exact=True)
    except Exception:
        locator = None
    if not locator or locator.count() == 0:
        try:
            locator = page.get_by_label(re.compile(r"^" + re.escape(field_label) + r"$", re.I))
        except Exception:
            locator = None
    if not locator or locator.count() == 0:
        try:
            locator = page.get_by_role("combobox", name=field_label, exact=True)
        except Exception:
            locator = None
    if not locator or locator.count() == 0:
        try:
            locator = page.get_by_role("combobox", name=re.compile(r"^" + re.escape(field_label) + r"$", re.I))
        except Exception:
            locator = None
    if not locator or locator.count() == 0:
        try:
            locator = page.locator(
                "xpath=//*[normalize-space(.)='" + field_label + "']/following::*[self::select or @role='combobox'][1]"
            )
        except Exception:
            locator = None
    if not locator or locator.count() == 0:
        try:
            locator = page.locator(
                "xpath=//*[contains(translate(normalize-space(.),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"                "'" + field_label.lower() + "')]/following::*[self::select or @role='combobox'][1]"
            )
        except Exception:
            locator = None
    if not locator or locator.count() == 0:
        raise RuntimeError("Dropdown not found for label: " + str(field_label))

    target = locator.first
    try:
        target.scroll_into_view_if_needed(timeout=1000)
    except Exception:
        pass
    try:
        tag = target.evaluate("el => el && el.tagName ? el.tagName.toLowerCase() : ''")
    except Exception:
        tag = ""
    if tag == "select":
        try:
            target.select_option(label=value)
            return
        except Exception:
            pass
    try:
        target.click()
    except Exception:
        pass
    try:
        opt = page.get_by_role("option", name=value, exact=True)
        if opt.count() > 0:
            opt.first.click()
            return
    except Exception:
        pass
    try:
        opt = page.get_by_role("option", name=re.compile(r"^" + re.escape(value) + r"$", re.I))
        if opt.count() > 0:
            opt.first.click()
            return
    except Exception:
        pass
    try:
        page.get_by_text(value, exact=True).click()
        return
    except Exception:
        pass
    raise RuntimeError("Option not found: " + str(value) + " for dropdown " + str(field_label))

def click_button(page, label):
    label = str(label or "").strip()
    if not label:
        raise RuntimeError("Button label is required")

    def _click_locator(locator):
        try:
            if not locator or locator.count() == 0:
                return False
            target = locator.first
        except Exception:
            return False
        try:
            target.scroll_into_view_if_needed(timeout=1000)
        except Exception:
            pass
        try:
            target.click()
            return True
        except Exception:
            return False

    try:
        loc = page.get_by_role("button", name=label, exact=True)
        if _click_locator(loc):
            return
    except Exception:
        pass
    try:
        loc = page.get_by_role("button", name=re.compile(r"^" + re.escape(label) + r"$", re.I))
        if _click_locator(loc):
            return
    except Exception:
        pass
    try:
        loc = page.get_by_role("link", name=label, exact=True)
        if _click_locator(loc):
            return
    except Exception:
        pass
    try:
        loc = page.get_by_role("link", name=re.compile(r"^" + re.escape(label) + r"$", re.I))
        if _click_locator(loc):
            return
    except Exception:
        pass
    try:
        loc = page.locator(
            "xpath=(//*[self::input or self::textarea]["
            "@value=" + _xpath_literal(label) + " and ("
            "@readonly or @role='button' or @aria-haspopup or "
            "contains(translate(@style,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'cursor: pointer')"
            ")])[1]"
        )
        if _click_locator(loc):
            return
    except Exception:
        pass
    try:
        txt = page.get_by_text(label, exact=True)
        if txt.count() > 0:
            anc = txt.first.locator(
                "xpath=ancestor-or-self::*["
                "self::button or self::a or self::input or self::textarea or "
                "@role='button' or @onclick or @tabindex='0' or "
                "contains(translate(@style,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'cursor: pointer')"
                "][1]"
            )
            if _click_locator(anc):
                return
    except Exception:
        pass
    try:
        txt = page.get_by_text(label, exact=True)
        if _click_locator(txt):
            return
    except Exception:
        pass
    try:
        loc = page.get_by_role("link", name=re.compile(re.escape(label), re.I))
        if _click_locator(loc):
            return
    except Exception:
        pass
    try:
        loc = page.get_by_text(re.compile(re.escape(label), re.I))
        if _click_locator(loc):
            return
    except Exception:
        pass
    raise RuntimeError("Button not found: " + str(label))

def click_icon(page, label):
    raw = str(label or "").strip()
    if not raw:
        raise RuntimeError("Icon label is required")
    tokens = []
    tokens.append(raw)
    cleaned = re.sub(r"\b(icon|button|action)\b", "", raw, flags=re.I).strip()
    if cleaned and cleaned not in tokens:
        tokens.append(cleaned)
    if "avatar" in raw.lower() and "profile" not in tokens:
        tokens.append("profile")
    if "_" in raw:
        parts = [p for p in re.split(r"[_\s]+", raw) if p and p.lower() not in ("icon","button","action")]
        for p in parts:
            if p not in tokens:
                tokens.append(p)
    alias_tokens = []
    for token in tokens:
        alias_tokens.append(token)
        lowered = token.lower()
        if lowered == "mail":
            alias_tokens.extend(["envelope", "email"])
        elif lowered == "envelope":
            alias_tokens.extend(["mail", "email"])
        elif lowered == "email":
            alias_tokens.extend(["mail", "envelope"])
        elif lowered == "bell":
            alias_tokens.extend(["notification", "notifications"])
        elif lowered in ("notification", "notifications"):
            alias_tokens.extend(["bell", "notifications", "notification"])
        elif lowered in ("profile", "avatar", "user", "account"):
            alias_tokens.extend(["profile", "avatar", "user", "account"])
        elif lowered == "camera":
            alias_tokens.extend(["photo", "image"])
        elif lowered in ("photo", "image"):
            alias_tokens.extend(["camera", "photo", "image"])
        elif lowered == "settings":
            alias_tokens.extend(["gear", "cog"])
        elif lowered in ("gear", "cog"):
            alias_tokens.extend(["settings", "gear", "cog"])
        elif lowered == "cart":
            alias_tokens.extend(["shopping", "basket"])
        elif lowered == "shopping":
            alias_tokens.extend(["cart", "basket"])
    tokens = []
    for token in alias_tokens:
        cleaned_token = str(token or "").strip()
        if len(cleaned_token) < 3:
            continue
        if cleaned_token.lower() in ("icon", "button", "action", "alt"):
            continue
        if cleaned_token not in tokens:
            tokens.append(cleaned_token)
    if any(token.lower() in ("profile", "user", "account", "avatar") for token in tokens):
        try:
            viewport = page.viewport_size or dict()
        except Exception:
            viewport = dict()
        try:
            viewport_width = float(viewport.get("width") or 1280)
            viewport_height = float(viewport.get("height") or 720)
            candidates = page.locator(
                "a.anchor, "
                "[aria-label*='profile' i], [title*='profile' i], img[alt*='profile' i], "
                "[aria-label*='avatar' i], [title*='avatar' i], img[alt*='avatar' i], "
                "[aria-label*='account' i], [title*='account' i], "
                "[class*='avatar' i], [class*='account' i], [class*='user' i], "
                "a, button, [role='button'], img, svg, span"
            )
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
                for attr in ("aria-label", "title", "alt", "id", "class"):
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
                if any(
                    bad in haystack
                    for bad in (
                        "my profile",
                        "view full profile",
                        "update details",
                        "contact details",
                        "save corrections",
                        "cancel",
                        "organogram",
                    )
                ):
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
                try:
                    anc = best.locator(
                        "xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]"
                    )
                    if anc.count() > 0:
                        anc.first.click()
                        return
                except Exception:
                    pass
                best.click()
                return
        except Exception:
            pass
    for token in tokens:
        safe = token.replace('"', '\"')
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
                loc = page.locator(selector)
                if loc.count() > 0:
                    target = loc.first
                    try:
                        anc = target.locator(
                            "xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]"
                        )
                        if anc.count() > 0:
                            anc.first.click()
                            return
                    except Exception:
                        pass
                    target.click()
                    return
            except Exception:
                pass
        try:
            loc = page.locator(
                f"[aria-label*='{safe}' i], [title*='{safe}' i],"
                f" [data-testid*='{safe}' i], [data-test*='{safe}' i],"
                f" [class*='{safe}' i], img[alt*='{safe}' i],"
                f" svg[aria-label*='{safe}' i], button[aria-label*='{safe}' i],"
                f" a[aria-label*='{safe}' i]"
            )
            if loc.count() > 0:
                loc.first.click()
                return
        except Exception:
            pass
        if token.lower() in ("profile", "user", "account", "avatar"):
            for extra in ("avatar", "profile", "user", "account"):
                safe2 = extra.replace('"', '\"')
                try:
                    loc = page.locator(
                        f"[aria-label*='{safe2}' i], [title*='{safe2}' i],"
                        f" [data-testid*='{safe2}' i], [data-test*='{safe2}' i],"
                        f" [class*='{safe2}' i], img[alt*='{safe2}' i],"
                        f" svg[aria-label*='{safe2}' i], button[aria-label*='{safe2}' i],"
                        f" a[aria-label*='{safe2}' i]"
                    )
                    if loc.count() > 0:
                        loc.first.click()
                        return
                except Exception:
                    pass
            try:
                candidates = page.locator("img, svg, [role='img']")
                cap = min(candidates.count(), 40)
                best = None
                best_score = -1
                for i in range(cap):
                    el = candidates.nth(i)
                    try:
                        box = el.bounding_box()
                    except Exception:
                        box = None
                    if not box:
                        continue
                    w = box.get("width", 0)
                    h = box.get("height", 0)
                    if w < 32 or h < 32:
                        continue
                    if abs(w - h) > 8:
                        continue
                    try:
                        is_round = el.evaluate(
                            """(node) => {
                                try {
                                    const cs = getComputedStyle(node);
                                    const br = cs.borderRadius || "";
                                    if (br.includes("%")) {
                                        const pct = parseFloat(br);
                                        if (!isNaN(pct) && pct >= 45) return true;
                                    }
                                    const val = parseFloat(br);
                                    if (!isNaN(val)) {
                                        const min = Math.min(node.offsetWidth || 0, node.offsetHeight || 0);
                                        if (min && val >= min * 0.45) return true;
                                    }
                                } catch {}
                                return false;
                            }"""
                        )
                    except Exception:
                        is_round = False
                    if not is_round:
                        continue
                    area = w * h
                    y = box.get("y", 0) or 0
                    score = area - (y * 5)
                    if score > best_score:
                        best_score = score
                        best = el
                if best is not None:
                    try:
                        anc = best.locator(
                            "xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]"
                        )
                        if anc.count() > 0:
                            anc.first.click()
                            return
                    except Exception:
                        pass
                    try:
                        best.click()
                        return
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                candidates = page.locator("div, span, a, button")
                cap = min(candidates.count(), 60)
                best = None
                best_score = -1
                for i in range(cap):
                    el = candidates.nth(i)
                    try:
                        box = el.bounding_box()
                    except Exception:
                        box = None
                    if not box:
                        continue
                    w = box.get("width", 0)
                    h = box.get("height", 0)
                    if w < 32 or h < 32:
                        continue
                    if abs(w - h) > 8:
                        continue
                    try:
                        has_bg = el.evaluate(
                            """(node) => {
                                try {
                                    const cs = getComputedStyle(node);
                                    const bg = cs.backgroundImage || "";
                                    if (!bg || bg === "none") return false;
                                    return true;
                                } catch {}
                                return false;
                            }"""
                        )
                    except Exception:
                        has_bg = False
                    if not has_bg:
                        continue
                    try:
                        is_round = el.evaluate(
                            """(node) => {
                                try {
                                    const cs = getComputedStyle(node);
                                    const br = cs.borderRadius || "";
                                    if (br.includes("%")) {
                                        const pct = parseFloat(br);
                                        if (!isNaN(pct) && pct >= 45) return true;
                                    }
                                    const val = parseFloat(br);
                                    if (!isNaN(val)) {
                                        const min = Math.min(node.offsetWidth || 0, node.offsetHeight || 0);
                                        if (min && val >= min * 0.45) return true;
                                    }
                                } catch {}
                                return false;
                            }"""
                        )
                    except Exception:
                        is_round = False
                    if not is_round:
                        continue
                    area = w * h
                    y = box.get("y", 0) or 0
                    score = area - (y * 5)
                    if score > best_score:
                        best_score = score
                        best = el
                if best is not None:
                    try:
                        anc = best.locator(
                            "xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]"
                        )
                        if anc.count() > 0:
                            anc.first.click()
                            return
                    except Exception:
                        pass
                    try:
                        best.click()
                        return
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                target = page.evaluate(
                    """() => {
                        const nodes = Array.from(document.querySelectorAll('img, svg, div, span, a, button'));
                        const isVisible = (el) => {
                            const cs = getComputedStyle(el);
                            if (!cs || cs.display === 'none' || cs.visibility === 'hidden') return false;
                            if (parseFloat(cs.opacity || '1') <= 0.05) return false;
                            const r = el.getBoundingClientRect();
                            return r.width >= 32 && r.height >= 32;
                        };
                        const isRound = (el) => {
                            const cs = getComputedStyle(el);
                            const br = cs.borderRadius || '';
                            if (cs.clipPath && cs.clipPath.includes('circle')) return true;
                            if (br.includes('%')) {
                                const pct = parseFloat(br);
                                return !isNaN(pct) && pct >= 45;
                            }
                            const val = parseFloat(br);
                            if (!isNaN(val)) {
                                const min = Math.min(el.offsetWidth || 0, el.offsetHeight || 0);
                                return min && val >= min * 0.45;
                            }
                            return false;
                        };
                        let best = null;
                        let bestScore = -1;
                        for (const el of nodes) {
                            if (!isVisible(el)) continue;
                            const r = el.getBoundingClientRect();
                            const w = r.width, h = r.height;
                            if (Math.abs(w - h) > 10) continue;
                            if (!isRound(el)) continue;
                            const area = w * h;
                            const score = area - (r.y * 5);
                            if (score > bestScore) {
                                bestScore = score;
                                best = r;
                            }
                        }
                        if (!best) return null;
                        return { x: best.x + best.width / 2, y: best.y + best.height / 2 };
                    }"""
                )
                if target and isinstance(target, dict) and target.get("x") is not None and target.get("y") is not None:
                    page.mouse.click(float(target["x"]), float(target["y"]))
                    return
            except Exception:
                pass
            try:
                candidates = page.locator("img, svg")
                cap = min(candidates.count(), 20)
                for i in range(cap):
                    el = candidates.nth(i)
                    try:
                        box = el.bounding_box()
                    except Exception:
                        box = None
                    if not box:
                        continue
                    if box.get("width", 0) < 28 or box.get("height", 0) < 28:
                        continue
                    try:
                        anc = el.locator("xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]")
                        if anc.count() > 0:
                            anc.first.click()
                            return
                    except Exception:
                        pass
                    try:
                        el.click()
                        return
                    except Exception:
                        pass
            except Exception:
                pass
        try:
            loc = page.get_by_role("button", name=re.compile(re.escape(token), re.I))
            if loc.count() > 0:
                loc.first.click()
                return
        except Exception:
            pass
        try:
            loc = page.get_by_role("link", name=re.compile(re.escape(token), re.I))
            if loc.count() > 0:
                loc.first.click()
                return
        except Exception:
            pass
        try:
            txt = page.get_by_text(token)
            if txt.count() > 0:
                anc = txt.first.locator("xpath=ancestor-or-self::*[self::button or self::a or @role='button' or @onclick][1]")
                if anc.count() > 0:
                    anc.first.click()
                    return
        except Exception:
            pass
    raise RuntimeError("Icon not found: " + str(label))

RUN_TAGS = {
    "TS_002_TC_001_view_full_profile_navigation_positive": [
        "regression"
    ],
    "TS_002_TC_002_view_full_profile_navigation_negative": [
        "functional"
    ],
    "TS_002_TC_003_view_full_profile_navigation_edge": [
        "functional"
    ]
}

@pytest.mark.regression
def TS_002_TC_001_view_full_profile_navigation_positive():
    import time
    import os
    from pathlib import Path as _Path
    with sync_playwright() as p:
        _write_allure_environment()
        browser = p.chromium.launch(headless=False, slow_mo=300)

        # Attempt to restore cookies / localStorage from a Playwright storage_state file.
        # Priority: auth/storage.json
        storage_file = None
        restored_storage = False
        project_root = ""
        try:
            if _PROJECT_ROOT:
                project_root = str(_PROJECT_ROOT)
        except Exception:
            project_root = ""
        if not project_root:
            for parent in _Path(__file__).resolve().parents:
                if parent.name == "generated_runs":
                    project_root = str(parent.parent)
                    break
        if project_root:
            candidate = _Path(project_root) / "auth" / "storage.json"
            if candidate.exists():
                storage_file = candidate

        if storage_file and storage_file.exists():
            try:
                context = browser.new_context(storage_state=str(storage_file))
                page = context.new_page()
                print(f"[ui_runner] Restored storage_state from: {storage_file}")
                restored_storage = True
            except Exception as e:
                print(f"[ui_runner] Failed to restore storage_state: {e}")
                context = browser.new_context()
                page = context.new_page()
        else:
            expected = ""
            if project_root:
                expected = str(_Path(project_root) / "auth" / "storage.json")
            print(f"[ui_runner] No storage_state file found. Expected: {expected}")
            context = browser.new_context()
            page = context.new_page()
        set_current_page(page)
        _attach_page_helpers(page)
        # Patch SmartAI
        metadata_path = _SRC_ROOT / "metadata" / "after_enrichment.json"
        with open(metadata_path, "r") as f:
            actual_metadata = json.load(f)
        _allure_attach_text("story", "Given I navigate to \"https://zingnext.zinghr.com/portal\"\nAnd I enter \"testhouse\" in the company code field\nAnd I enter \"THI25021303\" in \"Employee Code\"\nAnd I enter \"Nagachetan1819!\" in \"Password\"\nAnd I click on \"Login\" button\nAnd I click on the profile icon\nAnd I click on \"My Profile\" button\nAnd I click on \"View Full Profile\" button")
        try:
            page.goto("https://zingnext.zinghr.com/portal")
            page.wait_for_load_state("domcontentloaded")
            _dismiss_cookie_banner(page)
            auth_landing = os.getenv("SMARTAI_AUTH_LANDING_URL", "").strip()
            if not auth_landing:
                project_root = ""
                try:
                        if _PROJECT_ROOT:
                            project_root = str(_PROJECT_ROOT)
                except Exception:
                        project_root = ""
                if not project_root:
                        for parent in _Path(__file__).resolve().parents:
                            if parent.name == "generated_runs":
                                    project_root = str(parent.parent)
                                    break
                if project_root:
                        landing_file = _Path(project_root) / "auth" / "landing_url.txt"
                        try:
                            if landing_file.exists():
                                    auth_landing = landing_file.read_text(encoding="utf-8").strip()
                        except Exception:
                            auth_landing = ""
            try:
                current_url = page.url or ""
            except Exception:
                current_url = ""
            if auth_landing:
                page.goto(auth_landing)
                page.wait_for_load_state("domcontentloaded")
                _dismiss_cookie_banner(page)
                try:
                        current_url = page.url or ""
                except Exception:
                        current_url = ""
            if restored_storage and current_url and any(k in current_url.lower() for k in ("login", "signin", "sign-in", "auth")):
                raise RuntimeError(
                        "Session not authenticated (still on login page). "
                        "Refresh auth storage and re-run."
                )
            patch_page_with_smartai(page, actual_metadata)
            enter_company_code(page, "testhouse")
            enter_employee_code(page, "THI25021303")
            enter_password(page, "Nagachetan1819!")
            click_login(page)
            click_profile_icon(page)
            click_button(page, "My Profile")
            click_button(page, "View Full Profile")

        except Exception:
            _safe_screenshot(page, "failure")
            raise
        try:
            pause_s = float(os.getenv("SMARTAI_POST_RUN_PAUSE_SEC", "1"))
        except Exception:
            pause_s = 1
        if pause_s > 0:
            time.sleep(pause_s)
        try:
            context.close()
        except Exception:
            pass
        browser.close()

@pytest.mark.functional
def TS_002_TC_002_view_full_profile_navigation_negative():
    import time
    import os
    from pathlib import Path as _Path
    with sync_playwright() as p:
        _write_allure_environment()
        browser = p.chromium.launch(headless=False, slow_mo=300)

        # Attempt to restore cookies / localStorage from a Playwright storage_state file.
        # Priority: auth/storage.json
        storage_file = None
        restored_storage = False
        project_root = ""
        try:
            if _PROJECT_ROOT:
                project_root = str(_PROJECT_ROOT)
        except Exception:
            project_root = ""
        if not project_root:
            for parent in _Path(__file__).resolve().parents:
                if parent.name == "generated_runs":
                    project_root = str(parent.parent)
                    break
        if project_root:
            candidate = _Path(project_root) / "auth" / "storage.json"
            if candidate.exists():
                storage_file = candidate

        if storage_file and storage_file.exists():
            try:
                context = browser.new_context(storage_state=str(storage_file))
                page = context.new_page()
                print(f"[ui_runner] Restored storage_state from: {storage_file}")
                restored_storage = True
            except Exception as e:
                print(f"[ui_runner] Failed to restore storage_state: {e}")
                context = browser.new_context()
                page = context.new_page()
        else:
            expected = ""
            if project_root:
                expected = str(_Path(project_root) / "auth" / "storage.json")
            print(f"[ui_runner] No storage_state file found. Expected: {expected}")
            context = browser.new_context()
            page = context.new_page()
        set_current_page(page)
        _attach_page_helpers(page)
        # Patch SmartAI
        metadata_path = _SRC_ROOT / "metadata" / "after_enrichment.json"
        with open(metadata_path, "r") as f:
            actual_metadata = json.load(f)
        _allure_attach_text("story", "Given I navigate to \"https://zingnext.zinghr.com/portal\"\nAnd I enter \"testhouse\" in the company code field\nAnd I enter \"THI25021303\" in \"Employee Code\"\nAnd I enter \"Nagachetan1819!\" in \"Password\"\nAnd I click on \"Login\" button\nAnd I click on the profile icon\nAnd I click on \"My Profile\" button\nAnd I click on \"View Full Profile\" button")
        try:
            page.goto("https://zingnext.zinghr.com/portal")
            page.wait_for_load_state("domcontentloaded")
            _dismiss_cookie_banner(page)
            auth_landing = os.getenv("SMARTAI_AUTH_LANDING_URL", "").strip()
            if not auth_landing:
                project_root = ""
                try:
                        if _PROJECT_ROOT:
                            project_root = str(_PROJECT_ROOT)
                except Exception:
                        project_root = ""
                if not project_root:
                        for parent in _Path(__file__).resolve().parents:
                            if parent.name == "generated_runs":
                                    project_root = str(parent.parent)
                                    break
                if project_root:
                        landing_file = _Path(project_root) / "auth" / "landing_url.txt"
                        try:
                            if landing_file.exists():
                                    auth_landing = landing_file.read_text(encoding="utf-8").strip()
                        except Exception:
                            auth_landing = ""
            try:
                current_url = page.url or ""
            except Exception:
                current_url = ""
            if auth_landing:
                page.goto(auth_landing)
                page.wait_for_load_state("domcontentloaded")
                _dismiss_cookie_banner(page)
                try:
                        current_url = page.url or ""
                except Exception:
                        current_url = ""
            if restored_storage and current_url and any(k in current_url.lower() for k in ("login", "signin", "sign-in", "auth")):
                raise RuntimeError(
                        "Session not authenticated (still on login page). "
                        "Refresh auth storage and re-run."
                )
            patch_page_with_smartai(page, actual_metadata)
            enter_company_code(page, "wrongcompany")
            enter_employee_code(page, "WRONGCODE")
            enter_password(page, "WrongPassword!")
            click_login(page)

        except Exception:
            _safe_screenshot(page, "failure")
            raise
        try:
            pause_s = float(os.getenv("SMARTAI_POST_RUN_PAUSE_SEC", "1"))
        except Exception:
            pause_s = 1
        if pause_s > 0:
            time.sleep(pause_s)
        try:
            context.close()
        except Exception:
            pass
        browser.close()

@pytest.mark.functional
def TS_002_TC_003_view_full_profile_navigation_edge():
    import time
    import os
    from pathlib import Path as _Path
    with sync_playwright() as p:
        _write_allure_environment()
        browser = p.chromium.launch(headless=False, slow_mo=300)

        # Attempt to restore cookies / localStorage from a Playwright storage_state file.
        # Priority: auth/storage.json
        storage_file = None
        restored_storage = False
        project_root = ""
        try:
            if _PROJECT_ROOT:
                project_root = str(_PROJECT_ROOT)
        except Exception:
            project_root = ""
        if not project_root:
            for parent in _Path(__file__).resolve().parents:
                if parent.name == "generated_runs":
                    project_root = str(parent.parent)
                    break
        if project_root:
            candidate = _Path(project_root) / "auth" / "storage.json"
            if candidate.exists():
                storage_file = candidate

        if storage_file and storage_file.exists():
            try:
                context = browser.new_context(storage_state=str(storage_file))
                page = context.new_page()
                print(f"[ui_runner] Restored storage_state from: {storage_file}")
                restored_storage = True
            except Exception as e:
                print(f"[ui_runner] Failed to restore storage_state: {e}")
                context = browser.new_context()
                page = context.new_page()
        else:
            expected = ""
            if project_root:
                expected = str(_Path(project_root) / "auth" / "storage.json")
            print(f"[ui_runner] No storage_state file found. Expected: {expected}")
            context = browser.new_context()
            page = context.new_page()
        set_current_page(page)
        _attach_page_helpers(page)
        # Patch SmartAI
        metadata_path = _SRC_ROOT / "metadata" / "after_enrichment.json"
        with open(metadata_path, "r") as f:
            actual_metadata = json.load(f)
        _allure_attach_text("story", "Given I navigate to \"https://zingnext.zinghr.com/portal\"\nAnd I enter \"testhouse\" in the company code field\nAnd I enter \"THI25021303\" in \"Employee Code\"\nAnd I enter \"Nagachetan1819!\" in \"Password\"\nAnd I click on \"Login\" button\nAnd I click on the profile icon\nAnd I click on \"My Profile\" button\nAnd I click on \"View Full Profile\" button")
        try:
            page.goto("https://zingnext.zinghr.com/portal")
            page.wait_for_load_state("domcontentloaded")
            _dismiss_cookie_banner(page)
            auth_landing = os.getenv("SMARTAI_AUTH_LANDING_URL", "").strip()
            if not auth_landing:
                project_root = ""
                try:
                        if _PROJECT_ROOT:
                            project_root = str(_PROJECT_ROOT)
                except Exception:
                        project_root = ""
                if not project_root:
                        for parent in _Path(__file__).resolve().parents:
                            if parent.name == "generated_runs":
                                    project_root = str(parent.parent)
                                    break
                if project_root:
                        landing_file = _Path(project_root) / "auth" / "landing_url.txt"
                        try:
                            if landing_file.exists():
                                    auth_landing = landing_file.read_text(encoding="utf-8").strip()
                        except Exception:
                            auth_landing = ""
            try:
                current_url = page.url or ""
            except Exception:
                current_url = ""
            if auth_landing:
                page.goto(auth_landing)
                page.wait_for_load_state("domcontentloaded")
                _dismiss_cookie_banner(page)
                try:
                        current_url = page.url or ""
                except Exception:
                        current_url = ""
            if restored_storage and current_url and any(k in current_url.lower() for k in ("login", "signin", "sign-in", "auth")):
                raise RuntimeError(
                        "Session not authenticated (still on login page). "
                        "Refresh auth storage and re-run."
                )
            patch_page_with_smartai(page, actual_metadata)
            enter_company_code(page, "testhouse")
            enter_employee_code(page, "THI25021303")
            enter_password(page, "Nagachetan1819!")
            click_login(page)
            click_profile_icon(page)
            click_button(page, "My Profile")
            click_button(page, "View Full Profile")
            # Assuming the edge case is to check if the profile loads correctly with large data
            expect(page.get_by_text("Profile Details", exact=True).first).to_be_visible()

        except Exception:
            _safe_screenshot(page, "failure")
            raise
        try:
            pause_s = float(os.getenv("SMARTAI_POST_RUN_PAUSE_SEC", "1"))
        except Exception:
            pause_s = 1
        if pause_s > 0:
            time.sleep(pause_s)
        try:
            context.close()
        except Exception:
            pass
        browser.close()


if __name__ == '__main__':
    import sys
    import os
    selected_tags = {t.strip().lower() for t in os.getenv('SMARTAI_RUN_TAGS', '').split(',') if t.strip()}
    selected_names = {n.strip() for n in os.getenv('SMARTAI_RUN_FUNCTIONS', '').split(',') if n.strip()}
    def _should_run(name):
        if selected_names:
            return name in selected_names
        if not selected_tags:
            return True
        return any(tag in selected_tags for tag in RUN_TAGS.get(name, []))
    failures = 0
    if _should_run('TS_002_TC_001_view_full_profile_navigation_positive'):
        try:
            print(f'\n[ui_runner] Running test: TS_002_TC_001_view_full_profile_navigation_positive...\n')
            run_allure_case('TS_002_TC_001_view_full_profile_navigation_positive', TS_002_TC_001_view_full_profile_navigation_positive)
            print(f'\n[ui_runner] TS_002_TC_001_view_full_profile_navigation_positive: PASS\n')
        except Exception as exc:
            failures += 1
            print(f'\n[ui_runner] TS_002_TC_001_view_full_profile_navigation_positive: FAIL\nDetails: {exc}\n')
    else:
        print(f'\n[ui_runner] Skipping TS_002_TC_001_view_full_profile_navigation_positive (tag filter)\n')
    if _should_run('TS_002_TC_002_view_full_profile_navigation_negative'):
        try:
            print(f'\n[ui_runner] Running test: TS_002_TC_002_view_full_profile_navigation_negative...\n')
            run_allure_case('TS_002_TC_002_view_full_profile_navigation_negative', TS_002_TC_002_view_full_profile_navigation_negative)
            print(f'\n[ui_runner] TS_002_TC_002_view_full_profile_navigation_negative: PASS\n')
        except Exception as exc:
            failures += 1
            print(f'\n[ui_runner] TS_002_TC_002_view_full_profile_navigation_negative: FAIL\nDetails: {exc}\n')
    else:
        print(f'\n[ui_runner] Skipping TS_002_TC_002_view_full_profile_navigation_negative (tag filter)\n')
    if _should_run('TS_002_TC_003_view_full_profile_navigation_edge'):
        try:
            print(f'\n[ui_runner] Running test: TS_002_TC_003_view_full_profile_navigation_edge...\n')
            run_allure_case('TS_002_TC_003_view_full_profile_navigation_edge', TS_002_TC_003_view_full_profile_navigation_edge)
            print(f'\n[ui_runner] TS_002_TC_003_view_full_profile_navigation_edge: PASS\n')
        except Exception as exc:
            failures += 1
            print(f'\n[ui_runner] TS_002_TC_003_view_full_profile_navigation_edge: FAIL\nDetails: {exc}\n')
    else:
        print(f'\n[ui_runner] Skipping TS_002_TC_003_view_full_profile_navigation_edge (tag filter)\n')

    if failures > 0:
        print(f'\n[ui_runner] Summary: {failures} test(s) failed.')
        sys.exit(1)
    else:
        print(f'\n[ui_runner] Summary: All tests passed.')
        sys.exit(0)
