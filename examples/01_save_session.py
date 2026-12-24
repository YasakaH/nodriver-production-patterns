"""
Keep a login between nodriver runs.

Two ways:
  1. Persistent profile: pass the same user_data_dir every run.
     This keeps cookies and local storage, but a restart can still lose a login
     if Chrome has not written the profile yet.
     Chrome keeps cookies, local storage and cache in that folder.
  2. Cookie file: save cookies after login, load them in a later run.
     Only cookies come back, not local storage.

Usage:
  python 01_save_session.py profile      # run twice: the second run is still logged in
  python 01_save_session.py cookies      # login + save, then load in a fresh browser

Set LOGIN_URL / CHECK_URL to your own site. The demo uses a local test server
(see examples/README snippet) only if DEMO=1.
"""
import asyncio
import os
import sys
from pathlib import Path

import nodriver as uc


async def close_browser(browser) -> None:
    """Ask Chrome to close itself so it writes the profile, then wait for exit."""
    proc = getattr(browser, "_process", None)
    try:
        # Make sure cookies reach the Cookies database before Chrome exits.
        await browser.send(uc.cdp.storage.get_cookies())
        await asyncio.sleep(2)
        await browser.send(uc.cdp.browser.close())
    except Exception:
        pass
    for _ in range(50):
        if proc is None or proc.returncode is not None:
            break
        await asyncio.sleep(0.2)
    if proc is not None and proc.returncode is None:
        browser.stop()  # fallback if Chrome did not exit on its own
        await asyncio.sleep(1)


PROFILE_DIR = Path("./profiles/account-1").resolve()
COOKIE_FILE = Path("./session.dat").resolve()

if os.environ.get("DEMO") == "1":
    LOGIN_URL = "http://127.0.0.1:8765/login"
    CHECK_URL = "http://127.0.0.1:8765/me"
else:
    LOGIN_URL = "https://example.com/login"
    CHECK_URL = "https://example.com/account"

HEADLESS = os.environ.get("HEADLESS", "0") == "1"


async def page_text(page) -> str:
    return await page.evaluate("document.body ? document.body.innerText : ''")


async def with_profile():
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    browser = await uc.start(user_data_dir=str(PROFILE_DIR), headless=HEADLESS)
    try:
        page = await browser.get(CHECK_URL)
        await page.sleep(1)
        text = await page_text(page)
        print(f"Checked {CHECK_URL} with profile {PROFILE_DIR}")
        print("Page says:", text[:200].replace("\n", " "))
        if os.environ.get("DEMO") != "1":
            print("If you are logged out, log in once in this window, then run again.")
            # Replace this pause with your own login steps.
            await page.sleep(1)
        else:
            # Demo: the login URL sets the session cookie on the first run.
            page = await browser.get(LOGIN_URL)
            await page.sleep(3)  # give Chrome time to commit the session cookie
            print("After login:", (await page_text(page))[:200])
    finally:
        await close_browser(browser)


async def with_cookie_file():
    if COOKIE_FILE.exists():
        browser = await uc.start(headless=HEADLESS)
        try:
            await browser.cookies.load(str(COOKIE_FILE))
            page = await browser.get(CHECK_URL)
            await page.sleep(1)
            print("Loaded cookies. Page says:", (await page_text(page))[:200])
        finally:
            await close_browser(browser)
        return

    browser = await uc.start(headless=HEADLESS)
    try:
        page = await browser.get(LOGIN_URL)
        await page.sleep(1)
        if os.environ.get("DEMO") != "1":
            print("Log in now (replace this pause with your login steps).")
        await page.sleep(2)
        await browser.cookies.save(str(COOKIE_FILE))
        print(f"Saved cookies to {COOKIE_FILE}. Run again to load them.")
    finally:
        await close_browser(browser)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "profile"
    if mode == "profile":
        uc.loop().run_until_complete(with_profile())
    elif mode == "cookies":
        uc.loop().run_until_complete(with_cookie_file())
    else:
        sys.exit("usage: python 01_save_session.py [profile|cookies]")
