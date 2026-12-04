# Dorsal

A free invoice maker that keeps your data private. Fill in the form, download a PDF. No account, no sign-up, no tracking, and nothing you type leaves your browser.

**Use it:** https://dsz0307.github.io/dorsal/

## What it does

- Invoices, estimates and quotes, downloaded as a PDF (or printed)
- Line items, tax, discount, your logo, notes and payment details
- Payment reminder messages in several tones, ready to copy, email or text
- Optional: keep a private history of your invoices and remember your details, only in your own browser
- Backup and restore as a file you control
- Works on a phone, tablet or computer

## Privacy

- The whole app is one file, `index.html`. It runs in your browser.
- It makes no network requests. The page's Content-Security-Policy tells the browser to block them.
- No accounts, no cookies, no analytics, no ads.
- Saved invoices and details (only if you switch them on) stay in your browser's storage, and are included in a backup only when you export one yourself.
- The WhatsApp reminder button opens WhatsApp's website with your message text (and the phone number, if you typed one). Email and Text open your own apps.

## Run it yourself

Download `index.html` and open it in a browser. That's all. You can also host it anywhere that serves static files (GitHub Pages, for example).

## Limits

- The PDF uses a standard font covering Western European letters. Other characters show as a question mark in the PDF. "Print instead" and Save as PDF keeps them.
- It does not create the official electronic invoices some countries require.
- Not tax, legal or accounting advice. Check every invoice before you send it.

## Tests

See [tests/README.md](tests/README.md).

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). The Inter typeface is embedded under the SIL Open Font License, see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and [OFL-Inter.txt](OFL-Inter.txt).
