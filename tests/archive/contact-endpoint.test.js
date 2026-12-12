#!/usr/bin/env node
/**
 * ARCHIVED. These tests cover api/contact.js, the Resend-based delivery
 * endpoint that the site no longer posts to. The file is kept, unmerged into
 * production and unreferenced by the website, so that the retired implementation
 * stays verifiable rather than becoming a mystery. The live path is
 * tests/apps-script.test.js and tests/browser/contact-form-sheets.browser.js.
 *
 * Tests for api/contact.js, run with plain node — no framework, no network.
 *
 *   node tests/contact-endpoint.test.js
 *
 * The function is exercised through a fake request/response pair that records
 * the status code and JSON body it would have sent. Fetch is stubbed, so a
 * "delivered" result is a claim about the code path, not about a real email.
 */
'use strict';

const path = require('path');

const handler = require(path.join(__dirname, '..', '..', 'api', 'contact.js'));

let passed = 0;
const failures = [];

function check(ok, label, detail) {
  if (ok) { passed++; return; }
  failures.push(label + (detail ? ' — ' + detail : ''));
}

function fakeRes() {
  const res = {
    statusCode: 200,
    headers: {},
    body: null,
    setHeader(k, v) { this.headers[k.toLowerCase()] = v; },
    status(code) { this.statusCode = code; return this; },
    json(payload) { this.body = payload; return this; },
  };
  return res;
}

async function call(body, method = 'POST') {
  const res = fakeRes();
  await handler({ method, body }, res);
  return res;
}

const VALID = {
  name: 'Sarah Whitfield',
  email: 'sarah@northgate.example',
  company: 'Northgate Property Group',
  service: 'lead-management',
  budget: '5k-15k',
  message: 'We copy portal enquiries into a spreadsheet by hand and then into HubSpot. About four hours a week.',
};

(async () => {
  /* ---- 1. method guard ---- */
  let r = await call(undefined, 'GET');
  check(r.statusCode === 405, 'GET is rejected with 405', String(r.statusCode));
  check(r.headers.allow === 'POST', 'GET response advertises Allow: POST');
  check(r.headers['cache-control'] === 'no-store', 'responses are not cached');

  /* ---- 2. malformed body ---- */
  r = await call('not json');
  check(r.statusCode === 400, 'unparseable body is 400', String(r.statusCode));
  r = await call(null);
  check(r.statusCode === 400, 'null body is 400', String(r.statusCode));

  /* ---- 3. honeypot ---- */
  r = await call({ ...VALID, website: 'http://spam.example' });
  check(r.statusCode === 200 && r.body.ok === true && r.body.delivered === false,
    'honeypot is accepted silently and not delivered', JSON.stringify(r.body));

  /* ---- 4. validation ---- */
  r = await call({});
  check(r.statusCode === 422, 'empty submission is 422', String(r.statusCode));
  check(Object.keys(r.body.fields).sort().join(',') === 'email,message,name,service',
    'every empty field is reported', JSON.stringify(r.body.fields));

  r = await call({ ...VALID, service: 'not-a-real-service' });
  check(r.statusCode === 422 && r.body.fields.service, 'unknown service slug is rejected');

  r = await call({ ...VALID, budget: 'a-lot' });
  check(r.statusCode === 422 && r.body.fields.budget, 'unknown budget slug is rejected');

  r = await call({ ...VALID, email: 'sarah@northgate' });
  check(r.statusCode === 422 && r.body.fields.email, 'email without a TLD is rejected');

  r = await call({ ...VALID, message: 'too short' });
  check(r.statusCode === 422 && r.body.fields.message, 'a 9-character message is rejected');

  r = await call({ ...VALID, name: '   ' });
  check(r.statusCode === 422 && r.body.fields.name, 'a whitespace-only name is rejected');

  /* ---- 5. oversize input is truncated, not rejected ---- */
  r = await call({ ...VALID, message: 'x'.repeat(9000) });
  check(r.statusCode !== 422 || !r.body.fields.message,
    'a very long message is truncated rather than rejected', String(r.statusCode));

  /* ---- 6. unconfigured deployment says so ---- */
  const savedKey = process.env.RESEND_API_KEY;
  const savedTo = process.env.CONTACT_TO;
  delete process.env.RESEND_API_KEY;
  delete process.env.CONTACT_TO;
  r = await call({ ...VALID });
  check(r.statusCode === 503, 'without credentials the endpoint returns 503', String(r.statusCode));
  check(r.body.error === 'not_configured', 'the error is explicitly not_configured', JSON.stringify(r.body));
  check(r.body.delivered !== true, 'it never claims delivery without credentials');

  /* ---- 7. delivery path, with fetch stubbed ---- */
  process.env.RESEND_API_KEY = 'test-key-not-real';
  process.env.CONTACT_TO = 'contact@example.com';
  const calls = [];
  const realFetch = global.fetch;
  global.fetch = async (url, opts) => {
    calls.push({ url, opts });
    return { ok: true, status: 200 };
  };
  r = await call({ ...VALID });
  check(r.statusCode === 200 && r.body.delivered === true, 'configured endpoint reports delivery',
    JSON.stringify(r.body));
  check(calls.length === 1 && calls[0].url === 'https://api.resend.com/emails', 'exactly one provider call');
  const sent = JSON.parse(calls[0].opts.body);
  check(sent.reply_to === VALID.email, 'reply_to is the enquirer, so a reply reaches them');
  check(sent.text.includes('Lead management automation'), 'the email uses the human-readable service label');
  check(sent.text.includes('$5,000 – $15,000'), 'the email carries the chosen budget range');
  check(sent.text.includes('Northgate Property Group'), 'the email carries the company name');
  check(!/test-key-not-real/.test(JSON.stringify(sent)), 'the API key never appears in the payload');
  check(sent.subject.indexOf('Lead management automation') !== -1, 'the subject line is descriptive');

  /* ---- 8. provider failure is reported, not hidden ---- */
  global.fetch = async () => ({ ok: false, status: 429 });
  r = await call({ ...VALID });
  check(r.statusCode === 502 && r.body.error === 'provider_rejected',
    'a rejected provider call becomes 502 provider_rejected', JSON.stringify(r.body));
  check(r.body.delivered !== true, 'a rejected send is not reported as delivered');

  global.fetch = async () => { throw new Error('network down'); };
  r = await call({ ...VALID });
  check(r.statusCode === 502 && r.body.error === 'provider_unreachable',
    'a network failure becomes 502 provider_unreachable', JSON.stringify(r.body));

  global.fetch = realFetch;
  if (savedKey === undefined) delete process.env.RESEND_API_KEY; else process.env.RESEND_API_KEY = savedKey;
  if (savedTo === undefined) delete process.env.CONTACT_TO; else process.env.CONTACT_TO = savedTo;

  /* ---- result ---- */
  console.log('\ncontact endpoint: %d checks passed, %d failed', passed, failures.length);
  failures.forEach((f) => console.log('  FAIL  ' + f));
  process.exit(failures.length ? 1 : 0);
})();
