#!/usr/bin/env python3
"""Build a static preview of signin.rental rendered inside layout.rental.

The navbar is embedded BYTE-IDENTICAL from
protected_area/template.panel.nav.without-login — only its two DB-driven
placeholders are filled with stand-in data:

  [panel.panel_icon]        -> <img> logo (the layout styles a.navbar-brand img)
  [panel.main_nav_drop_down]-> menu items generated from the real
                               protected_area/template.main_nav.wrapper
                               (+ template.main_nav.menu_item.icon)

Usage:  python3 demo/build_preview.py
Output: demo/index.html  (served as the demo site root)
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "demo" / "index.html"

LAYOUT = (ROOT / "layout.rental").read_text(encoding="utf-8")
PAGE = (ROOT / "signin.rental").read_text(encoding="utf-8")
NAV = (ROOT / "protected_area" / "template.panel.nav.without-login").read_text(encoding="utf-8")
MENU_WRAPPER = (ROOT / "protected_area" / "template.main_nav.wrapper").read_text(encoding="utf-8")

# ---- stand-in panel logo (rendered exactly like the real <img> brand) ----
LOGO_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='196' height='46' viewBox='0 0 196 46'>"
    "<rect x='1' y='5' width='36' height='36' rx='9' fill='#087825'/>"
    "<path d='M19 11l11 6.2v12.4L19 35.8 8 29.6V17.2L19 11z' fill='none' stroke='#fff' stroke-width='2' stroke-linejoin='round'/>"
    "<path d='M19 11v12.4m0 0l11-6.2M19 23.4L8 17.2' stroke='#fff' stroke-width='1.4' opacity='.7' fill='none'/>"
    "<text x='48' y='30' font-family='Poppins,Arial,sans-serif' font-size='19' font-weight='700' fill='#10251a'>GreenCube</text>"
    "</svg>"
)
LOGO = "<img src=\"data:image/svg+xml," + LOGO_SVG.replace("#", "%23").replace("<", "%3C").replace(">", "%3E") + "\" alt=\"GreenCube\" />"

# ---- sample menu, generated from the REAL wrapper template ----
MENU_ITEMS = [
    # (id, active_class, url, icon_class, name)
    (1, "active",           "/",          "fas fa-home",       "Home"),
    (2, "",                 "/services",  "fas fa-th-list",    "Services"),
    (3, "",                 "/api_docs",  "fas fa-code",       "API"),
    (4, "",                 "/blog",      "fas fa-pen-nib",    "Blog"),
]


def build_menu() -> str:
    items = []
    for item_id, active, url, icon_class, name in MENU_ITEMS:
        li = MENU_WRAPPER
        li = li.replace("[menu.menu_item.active_class]", active)
        li = li.replace("[menu.menu_item.id]", str(item_id))
        li = li.replace("[menu.menu_item.url]", url)
        li = li.replace("[menu.menu_item.icon]", '<i class="%s"></i>' % icon_class)
        li = li.replace("[menu.menu_item.name]", name)
        li = li.replace("[menu.menu_item.counter]", "")
        items.append(li)
    # Register button — the layout ships .btn_signup_nav / .signup_btn_nav styles for it
    items.append(
        '<li class="nav-item" id="menu_item_signup">'
        '<a class="nav-link menu_item btn_signup_nav" href="signup">Register</a></li>'
    )
    return "\n".join(items)


MENU = build_menu()

# ---- preview-only fix: the public navbar has no layout rule that keeps the
# wrapper template's .menu_icon / .menu_name divs on one line (that rule only
# exists for .sidebar_menu). Scoped here so the preview matches reality.
PREVIEW_CSS = """
.navbar .menu_item { display: inline-flex; align-items: center; gap: 8px; }
.navbar .menu_item .menu_icon { display: flex; align-items: center; font-size: 14px; }
.navbar .menu_item .menu_icon:empty { display: none; }
.navbar .menu_item .menu_name { line-height: 1.2; }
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

# inject the preview-only navbar CSS just before </head>
html = html.replace("</head>", "<style>" + PREVIEW_CSS + "</style>\n</head>", 1)

OUT.write_text(html, encoding="utf-8")
print(f"wrote {OUT} ({len(html):,} bytes)")