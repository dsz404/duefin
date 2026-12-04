# Security policy

Duefin is a single-page tool that runs entirely in your browser. It has no server and sends no data anywhere, so the most useful reports are about things like script injection (XSS) through invoice fields, backup-file import, the PDF output, or anything that would make the page contact another site.

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Use GitHub's private reporting: go to the **Security** tab of this repository and click **Report a vulnerability**. If that is not available, open a normal issue that says only "I have a security report, please contact me" and no details.

You can expect an answer within 3 days and a fix or a clear plan within 14 days for anything serious. Reporters are credited in the release notes unless they prefer not to be.

## What is in scope
- The code in `index.html`
- Anything that breaks the promise in the README ("no network requests, nothing leaves your browser")

## What is out of scope
- Problems in your browser, operating system or hosting provider
- Someone with access to your unlocked device reading data saved in your browser
- Missing HTTP security headers on GitHub Pages (the host does not allow custom headers; the page sets a Content-Security-Policy in a meta tag instead)
