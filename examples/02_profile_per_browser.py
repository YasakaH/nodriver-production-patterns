"""
Avoid "Failed to connect to browser" when browsers share a profile folder.

Chrome locks a user data folder while it is running. If a second nodriver
browser is started on the same folder, it cannot take the lock and nodriver
reports "Failed to connect to browser", even though you are not root.

Fix: give every browser its own folder, derived from a job or account id.

Usage:
  python 02_profile_per_browser.py
"""
import asyncio
import os
from pathlib import Path

import nodriver as uc

BASE = Path("./profiles").resolve()
HEADLESS = os.environ.get("HEADLESS", "0") == "1"
URL = "http://127.0.0.1:8765/me" if os.environ.get("DEMO") == "1" else "https://example.com"


def profile_for(job_id: str) -> str:
    path = BASE / f"job-{job_id}"
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


def lock_owner_alive(profile_dir: str) -> bool:
    """True if another Chrome on this machine still holds the profile lock."""
    lock = Path(profile_dir) / "SingletonLock"
    if not lock.is_symlink():
        return False
    try:
        host, pid = os.readlink(lock).rsplit("-", 1)
        if host != os.uname().nodename:
            return True  # lock written on another machine: leave it alone
        os.kill(int(pid), 0)
        return True
    except (ValueError, ProcessLookupError):
        return False  # stale lock from a crashed run
    except PermissionError:
        return True


async def run_job(job_id: str):
    profile = profile_for(job_id)
    if lock_owner_alive(profile):
        raise RuntimeError(f"profile {profile} is still in use by another browser")
    browser = await uc.start(user_data_dir=profile, headless=HEADLESS)
    try:
        page = await browser.get(URL)
        title = await page.evaluate("document.title")
        print(f"job {job_id}: started with {profile} | title = {title!r}")
    finally:
        browser.stop()


async def main():
    # Two browsers at the same time, each with its own folder.
    await asyncio.gather(run_job("a"), run_job("b"))


if __name__ == "__main__":
    uc.loop().run_until_complete(main())
