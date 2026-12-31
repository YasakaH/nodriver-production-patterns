# nodriver Production Patterns

A collection of patterns for building reliable Python browser automation with [nodriver](https://github.com/ultrafunkamsterdam/nodriver).

Covers:

- ✓ persistent browser profiles
- ✓ session validation
- ✓ retry strategies
- ✓ browser recovery
- ✓ profile isolation

## Want to learn more about nodriver?

- Free 4-page sample: https://haniniverse74.gumroad.com/l/nodriver-free-sample
- Python Browser Automation Cookbook (30 recipes): https://versatilesparks.qzz.io/books/cookbook/
- Browser Automation Playbook (58 recipes and 5 case studies): https://versatilesparks.qzz.io/books/playbook/

Free nodriver tools from the same author:

- [nodriver-ai-rules](https://github.com/YasakaH/nodriver-ai-rules): guardrails that help AI coding assistants write correct async nodriver code
- [selenium-to-nodriver](https://github.com/YasakaH/selenium-to-nodriver): scans a Selenium script and prints a line-by-line migration report
- [nodriver-compat](https://github.com/YasakaH/nodriver-compat): weekly check of the latest nodriver with stable Chrome

## Structure

```
patterns/
├── browser-profile-management.md
├── session-health-check.md
├── retry-with-backoff.md

checklists/
└── production-readiness.md
```

## Getting started

```python
import nodriver

browser = await nodriver.start(user_data_dir="./profiles/job-1")
```

## Articles

Full explanations of the patterns behind the failures these recipes prevent:

- Why browser profiles break (and how to fix them):
  https://versatilesparks.qzz.io/blog/why-browser-profiles-break/
- 5 mistakes new nodriver users make (and how to avoid them):
  https://versatilesparks.qzz.io/blog/5-mistakes-nodriver-beginners/

## Examples

Small, complete scripts you can run as they are:

```
examples/
├── 01_save_session.py          # keep a login between runs (profile folder or cookie file)
├── 02_profile_per_browser.py   # avoid "Failed to connect to browser" from a shared profile folder
└── 03_headless_start.py        # start headless, and what to do if it fails on older nodriver versions
```

```bash
pip install nodriver
python examples/01_save_session.py profile   # run twice with the same ./profiles/account-1
python examples/01_save_session.py cookies   # first run saves session.dat, second run loads it
python examples/02_profile_per_browser.py
python examples/03_headless_start.py
```

Set `HEADLESS=1` to run the first two without a window. Replace the placeholder URLs in `01_save_session.py` with your own login and account pages.

These examples go with the patterns in [`patterns/browser-profile-management.md`](patterns/browser-profile-management.md) and [`patterns/session-health-check.md`](patterns/session-health-check.md).

## License

MIT

## Related

The complete production implementation is available in:

Python Browser Automation Cookbook (30 production recipes)
https://haniniverse74.gumroad.com/l/python-browser-automation-cookbook?ref=github-patterns

For running many browsers in production (queues, crash recovery, proxy pools, change detection):

Browser Automation Playbook (58 recipes + 5 production case studies)
https://haniniverse74.gumroad.com/l/browser-automation-playbook?ref=github-patterns
