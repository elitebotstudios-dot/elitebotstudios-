# tests/archive — the retired email delivery path

These tests cover `api/contact.js`, the Vercel serverless function that would
have sent enquiries as email through Resend. **The website no longer posts to it.**
The live path is:

| Path | Tests |
|---|---|
| Contact form → Apps Script → Sheet | `tests/apps-script.test.js` (unit), `tests/browser/contact-form-sheets.browser.js` (browser) |

Nothing here is deployed or called. `api/contact.js` is left in the repository
because deleting a delivery implementation that was reviewed and approved is a
decision for the owner, not for a branch. It cannot deliver anything: without
`RESEND_API_KEY` in the Vercel project it answers `503 not_configured` and sends
nothing. It is safe to delete in a later branch if the owner wants it gone.

Run it if you are ever tempted to revive it:

```
node tests/archive/contact-endpoint.test.js
```
