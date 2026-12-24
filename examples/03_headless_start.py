"""
Start nodriver in headless mode.

  python 03_headless_start.py

If headless=True fails with
  TypeError: cannot unpack non-iterable NoneType object
in nodriver's _prepare_headless, that is a bug in some older nodriver
releases (seen in 0.38.post1 to 0.41). Upgrade first:
  pip install -U nodriver
On a Linux server without a screen, headless works, or run headed under Xvfb:
  xvfb-run -a python your_script.py

Note: headless Chrome sends "HeadlessChrome" in its user agent.
"""
import os

import nodriver as uc

URL = "http://127.0.0.1:8765/me" if os.environ.get("DEMO") == "1" else "https://example.com"


async def main():
    print("nodriver", getattr(uc, "__version__", "(version not exposed)"))
    try:
        import importlib.metadata as md
        print("nodriver version:", md.version("nodriver"))
    except Exception:
        pass
    browser = await uc.start(headless=True)
    try:
        page = await browser.get(URL)
        print("title:", await page.evaluate("document.title"))
        print("user agent:", await page.evaluate("navigator.userAgent"))
    finally:
        browser.stop()


if __name__ == "__main__":
    uc.loop().run_until_complete(main())
