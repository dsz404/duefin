# Tests

`test_app.py` opens `index.html` in a real headless Chromium and checks the promises in the README: no outside requests, a strict Content-Security-Policy, no cookies, no console errors, and that the main features work (PDF download, saved invoices, backups, your own reminder wordings, the credit-line switch).

## Run it

    pip install playwright
    playwright install chromium
    python tests/test_app.py

Optional: set `CHROME_PATH` to use an installed Chrome instead of Playwright's.
