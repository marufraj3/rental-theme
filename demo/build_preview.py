#!/usr/bin/env python3
"""Build a static preview of signin.rental rendered inside layout.rental.

Replaces the panel's [placeholder] tokens with sample values so the page can
be viewed in a normal browser (demo only — the real panel does this itself).

Usage:  python3 demo/build_preview.py
Output: demo/index.html  (served as the demo site root)
"""
import re
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "demo" / "index.html"

LAYOUT = (ROOT / "layout.rental").read_text(encoding="utf-8")
PAGE = (ROOT / "signin.rental").read_text(encoding="utf-8")
NAV = (ROOT / "protected_area" / "template.panel.nav.without-login").read_text(encoding="utf-8")

LOGO = (
    '<span style="display:inline-flex;align-items:center;gap:8px;font-weight:700;">'
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none">'
    '<rect width="24" height="24" rx="6" fill="#087825"/>'
    '<path d="M12 4.5l6.5 3.7v7.6L12 19.5l-6.5-3.7V8.2L12 4.5z" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/>'
    '<path d="M12 4.5V12m0 0l6.5-3.8M12 12l-6.5-3.8" stroke="#fff" stroke-width="1.2" opacity=".75"/></svg>'
    'GreenCube</span>'
)

MENU = """
<li class="nav-item"><a class="nav-link menu_item" href="#">Home</a></li>
<li class="nav-item"><a class="nav-link menu_item" href="#">Services</a></li>
<li class="nav-item"><a class="nav-link menu_item" href="#">Api</a></li>
<li class="nav-item"><a class="nav-link menu_item" href="#">Blog</a></li>
<li class="nav-item"><a class="nav-link menu_item" href="#">Register</a></li>
"""

SAMPLES = {
    "[panel.name]": "GreenCube",
    "[panel.title]": "GreenCube",
    "[panel.last_order_id]": "1284530",
    "[panel.panel_icon]": LOGO,
    "[panel.main_nav_drop_down]": MENU,
    "[panel.module_key]": "signin",
    "[panel.page.class]": "unauthorized",
    "[panel.header]": "",
    "[panel.google-recaptcha-api]": "",
    "[login.form.username]": "Username",
    "[login.form.password]": "Password",
    "[login.form.remember_me_text]": "Remember me",
    "[login.form.wrong_enter]": "",
    "[login.form.csrf_protection]": '<input type="hidden" name="token" value="demo-csrf-token" />',
    "[login.form.submit_button]": "Sign in",
    "[login.form.reset_password_button]": "Forgot password?",
    "[login.form.signup_text]": "Do not have an account?",
    "[login.form.signup_button]": "Sign up",
    "[error_message]": "",
    "[content_login_2]": "",
    "[content_login_1]": "",
    "[content_footer]": "",
}


def fill(text: str) -> str:
    for token, value in SAMPLES.items():
        text = text.replace(token, value)
    # strip any leftover placeholder tokens so nothing raw leaks into the preview
    text = re.sub(r"\[[a-zA-Z0-9_.\-\[\]]+\]", "", text)
    return text


page = fill(PAGE)
nav = fill(NAV)

html = LAYOUT
html = html.replace("[template.panel.nav.with-login]", "")
html = html.replace("[template.panel.nav.without-login]", nav)
html = html.replace("[yield]", page)
html = fill(html)

OUT.write_text(html, encoding="utf-8")
print(f"wrote {OUT} ({len(html):,} bytes)")