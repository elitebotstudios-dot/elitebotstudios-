#!/usr/bin/env node
/**
 * Unit tests for apps-script/Code.gs, run with plain node — no framework, no
 * network, no Google account.
 *
 *   node tests/apps-script.test.js
 *
 * Code.gs is loaded into a sandbox with mocks for the Apps Script services it
 * touches: SpreadsheetApp, DriveApp, PropertiesService, CacheService,
 * LockService, Utilities, ContentService and console. So the real handler code
 * runs — validation, escaping, dedupe, throttling, locking, row writing — and
 * only Google's own infrastructure is simulated.
 *
 * What this can prove: the logic is right.
 * What it cannot prove: that Google accepts the deployment, that the web app is
 * reachable from the website, or that permissions were granted. Those need the
 * one-time owner setup and are listed as outstanding in review/sheets/.
 */
'use strict';

const { load } = require('./lib/apps-script-harness');

let passed = 0;
const failures = [];

function check(ok, label, detail) {
  if (ok) { passed++; return; }
  failures.push(label + (detail ? ' — ' + detail : ''));
}

/* Every test builds its own sandbox: fresh sheet, fresh Script Properties,
   fresh cache. `makeEnv({...})` options are documented in the harness. */
const makeEnv = load;

/** Run doPost with a JSON body and return the parsed response. */
function post(env, body, opts) {
  const options = opts || {};
  return env.postJson(options.raw !== undefined ? options.raw : body, options);
}

const VALID = {
  name: 'Sarah Whitfield',
  email: 'sarah@northgate.example',
  company: 'Northgate Property Group',
  service: 'lead-management',
  budget: '5k-15k',
  message: 'We copy portal enquiries into a spreadsheet by hand and then into HubSpot. About four hours a week.',
  page: '/contact.html',
  startedAt: Date.now() - 12000,
};

/* ------------------------------------------------------------------- tests --- */

(function run() {
  /* ---- 1. reference format ---- */
  let env = makeEnv();
  const internals = (name) => env.__fn(name);
  const ref = internals('makeReference_')(new Date('2026-08-22T09:00:00Z'));
  check(/^EBS-260822-[2-9A-HJ-NP-Z]{4}$/.test(ref), 'reference is EBS-YYMMDD-XXXX', ref);
  const refs = new Set();
  for (let i = 0; i < 400; i++) refs.add(internals('makeReference_')(new Date('2026-08-22T00:00:00Z')));
  check(refs.size >= 396, 'references are effectively unique', String(refs.size));

  /* ---- 2. valid submission ---- */
  env = makeEnv();
  let r = post(env, VALID);
  check(r.json.ok === true && r.json.stored === true, 'a valid submission is stored', r.text);
  check(/^EBS-\d{6}-[2-9A-HJ-NP-Z]{4}$/.test(r.json.reference || ''), 'the response carries the reference', r.json.reference);
  check(env.__sheet.rows.length === 1, 'exactly one row was appended', String(env.__sheet.rows.length));
  const row = env.__sheet.rows[0];
  check(row.length === 11, 'the row has all eleven columns', String(row.length));
  check(row[1] === r.json.reference, 'column 2 is the reference');
  check(row[2] === VALID.name && row[3] === VALID.email && row[4] === VALID.company,
    'name, email and company are stored in order');
  check(row[5] === 'Lead management automation', 'the service is stored as its human label', row[5]);
  check(row[6] === '$5,000 – $15,000', 'the budget is stored as its human label', row[6]);
  check(row[7] === VALID.message, 'the description is stored verbatim');
  check(row[8] === 'implied-by-submission', 'consent is recorded server-side, not taken from the request', row[8]);
  check(row[9] === 'New', 'lead status defaults to New', row[9]);
  check(row[10] === '/contact.html', 'the source page is recorded', row[10]);
  /* the sandbox has its own Date realm, so duck-type rather than instanceof */
  check(Object.prototype.toString.call(row[0]) === '[object Date]',
    'the timestamp is a real Date for the sheet date format', Object.prototype.toString.call(row[0]));
  check(Math.abs(Date.now() - new Date(row[0]).getTime()) < 60000, 'the timestamp is the time of receipt');

  /* ---- 3. missing fields ---- */
  env = makeEnv();
  r = post(env, {});
  check(r.json.ok === false && r.json.error === 'validation', 'an empty submission is refused', r.text);
  check(Object.keys(r.json.fields).sort().join(',') === 'email,message,name,service',
    'each missing field is named', JSON.stringify(r.json.fields));
  check(env.__sheet.rows.length === 0, 'nothing is written for an invalid submission');

  /* ---- 4. invalid email ---- */
  for (const bad of ['sarah@northgate', 'sarah', 'a@b', 'sarah@north gate.example', 'a@b@c.example', 'x@y.z']) {
    env = makeEnv();
    r = post(env, Object.assign({}, VALID, { email: bad }));
    check(r.json.ok === false && r.json.fields && r.json.fields.email, 'invalid email refused: ' + bad, r.text);
    check(env.__sheet.rows.length === 0, 'no row written for ' + bad);
  }

  /* ---- 5. unknown service / budget ---- */
  env = makeEnv();
  r = post(env, Object.assign({}, VALID, { service: 'free-form-string' }));
  check(r.json.ok === false && r.json.fields.service, 'an unknown service slug is refused');
  r = post(env, Object.assign({}, VALID, { budget: 'a-lot' }));
  check(r.json.ok === false && r.json.fields.budget, 'an unknown budget slug is refused');
  r = post(env, Object.assign({}, VALID, { budget: '' }));
  check(r.json.ok === true, 'a blank budget is allowed', r.text);

  /* ---- 6. honeypot ---- */
  env = makeEnv();
  r = post(env, Object.assign({}, VALID, { website: 'https://spam.example' }));
  check(r.json.ok === true && r.json.stored === false && r.json.reason === 'filtered',
    'the honeypot answers as success but stores nothing', r.text);
  check(env.__sheet.rows.length === 0, 'the honeypot writes no row');

  /* ---- 7. oversized description ---- */
  env = makeEnv();
  r = post(env, Object.assign({}, VALID, { message: 'x'.repeat(9000), startedAt: Date.now() - 9000 }));
  check(r.json.ok === true, 'an oversized description is accepted after truncation', r.text);
  check(env.__sheet.rows[0][7].length === 4000, 'the stored description is capped at 4000 characters',
    String(env.__sheet.rows[0][7].length));

  /* ---- 8. formula injection ---- */
  env = makeEnv();
  r = post(env, Object.assign({}, VALID, {
    name: '=IMPORTXML("http://evil.example","//x")',
    company: '+1 555 0100',
    message: '@SUM(1,2) then we would like the invoices reconciled automatically please',
  }));
  check(r.json.ok === true, 'a formula-shaped submission is still accepted', r.text);
  const injected = env.__sheet.rows[0];
  check(injected[2].startsWith("'="), 'a leading = is neutralised with an apostrophe', injected[2]);
  check(injected[4].startsWith("'+"), 'a leading + is neutralised', injected[4]);
  check(injected[7].startsWith("'@"), 'a leading @ is neutralised', injected[7]);
  check(injected[2].includes('IMPORTXML'), 'the text is preserved, not discarded');

  /* ---- 9. duplicate submission ---- */
  env = makeEnv();
  r = post(env, VALID);
  check(r.json.ok === true && r.json.stored === true, 'first copy is stored');
  r = post(env, VALID);
  check(r.json.ok === true && r.json.duplicate === true && r.json.stored === false,
    'the second copy is recognised as a duplicate', r.text);
  check(env.__sheet.rows.length === 1, 'the duplicate writes no second row', String(env.__sheet.rows.length));

  /* the duplicate answer repeats the reference already on file, so the visitor
     is not left without one */
  env = makeEnv();
  const firstRef = post(env, VALID).json.reference;
  r = post(env, VALID);
  check(r.json.duplicate === true && r.json.reference === firstRef,
    'the duplicate answer quotes the original reference', r.text + ' vs ' + firstRef);

  /* a tampered or foreign reference is not echoed back to the browser */
  env = makeEnv({ existingRows: [[new Date(), 'NOT-A-REFERENCE', VALID.name, VALID.email, VALID.company,
    'Lead management automation', '', VALID.message, 'implied-by-submission', 'New', '/contact.html']] });
  r = post(env, VALID);
  check(r.json.duplicate === true && r.json.reference === '',
    'a reference that does not match the format is withheld', r.text);

  /* duplicate detected from the sheet even with a cold cache */
  env = makeEnv({ existingRows: [[new Date(), 'EBS-260822-AAAA', VALID.name, VALID.email, VALID.company,
    'Lead management automation', '$5,000 – $15,000', VALID.message, 'implied-by-submission', 'New', '/contact.html']] });
  r = post(env, VALID);
  check(r.json.duplicate === true, 'a duplicate is caught by scanning the sheet when the cache is empty', r.text);
  check(env.__sheet.rows.length === 1, 'no second row from the sheet-scan duplicate check');

  /* a different enquiry from the same person is not a duplicate */
  env = makeEnv();
  post(env, VALID);
  r = post(env, Object.assign({}, VALID, { message: 'A different enquiry about supplier invoice reconciliation, roughly 200 a month.' }));
  check(r.json.ok === true && r.json.stored === true && !r.json.duplicate,
    'a genuinely new enquiry from the same address is stored', r.text);
  check(env.__sheet.rows.length === 2, 'two distinct enquiries produce two rows');

  /* ---- 10. minimum submission time ---- */
  env = makeEnv();
  r = post(env, Object.assign({}, VALID, { startedAt: Date.now() - 200 }));
  check(r.json.ok === false && r.json.error === 'too_fast', 'an impossibly fast submission is refused', r.text);
  check(env.__sheet.rows.length === 0, 'the fast submission writes no row');
  r = post(env, Object.assign({}, VALID, { startedAt: 0 }));
  check(r.json.ok === true, 'a submission with no timing data is not blocked', r.text);

  /* ---- 11. throttling ---- */
  env = makeEnv();
  let stored = 0;
  for (let i = 0; i < 6; i++) {
    const out = post(env, Object.assign({}, VALID, {
      message: 'Enquiry number ' + i + ' about a different process each time, with enough text to pass.',
    }));
    if (out.json.stored) stored++;
    if (i === 4) {
      check(out.json.ok === false && out.json.error === 'throttled',
        'the fifth submission from one address in an hour is throttled', out.text);
    }
  }
  check(stored === 4, 'exactly four enquiries were stored before the throttle', String(stored));
  check(env.__sheet.rows.length === 4, 'the throttle stops further rows');

  env = makeEnv();
  env.__store.cache['th:global:' + Math.floor(Date.now() / 3600000)] = '60';
  r = post(env, VALID);
  check(r.json.ok === false && r.json.error === 'busy', 'the global ceiling refuses politely', r.text);

  /* ---- 12. invalid request bodies ---- */
  env = makeEnv();
  r = post(env, null, { raw: 'not json at all' });
  check(r.json.ok === false && r.json.error === 'invalid_body', 'unparseable body is refused', r.text);
  r = post(env, null, { raw: '[1,2,3]' });
  check(r.json.ok === false && r.json.error === 'invalid_body', 'an array body is refused', r.text);
  r = post(env, null, { raw: JSON.stringify(VALID) + 'x'.repeat(20000) });
  check(r.json.ok === false && r.json.error === 'invalid_body', 'an oversized body is refused', r.text);
  r = post(env, null, { noPostData: true });
  check(r.json.ok === false && r.json.error === 'invalid_body', 'a request with no body is refused', r.text);

  /* a plain HTML form post still works through e.parameter */
  env = makeEnv();
  r = post(env, null, { noPostData: true, params: Object.assign({}, VALID, { startedAt: String(Date.now() - 9000) }) });
  check(r.json.ok === true && r.json.stored === true, 'a form-encoded post without JavaScript is captured', r.text);

  /* ---- 13. spreadsheet failure ---- */
  env = makeEnv({ openByIdThrows: true });
  r = post(env, VALID);
  check(r.json.ok === false && r.json.error === 'storage_failed',
    'a spreadsheet permission failure is reported as storage_failed', r.text);
  check(r.json.error !== 'permission denied' && !r.text.includes('permission'),
    'the owner-side error is not leaked to the visitor', r.text);
  check(env.__logs.join(' ').includes('lead capture failed'), 'the failure is logged for the owner');
  check(!env.__logs.join(' ').includes(VALID.email), 'the failure log contains no email address');

  /* missing configuration */
  env = makeEnv({ store: { props: {} } });
  r = post(env, VALID);
  check(r.json.ok === false && r.json.error === 'storage_failed',
    'an unconfigured script fails safely rather than pretending', r.text);

  /* ---- 14. lock contention ---- */
  env = makeEnv({ lockFails: true });
  r = post(env, VALID);
  check(r.json.ok === false && r.json.error === 'busy', 'a busy lock answers busy, not success', r.text);
  check(env.__sheet.rows.length === 0, 'nothing is written when the lock cannot be taken');

  /* lock is released after a success and after a failure */
  env = makeEnv();
  post(env, VALID);
  check(env.__lockReleased === 1, 'the lock is released after a successful write', String(env.__lockReleased));
  env = makeEnv({ openByIdThrows: true });
  post(env, VALID);
  check(env.__lockReleased === 1, 'the lock is released after a failure', String(env.__lockReleased));

  /* ---- 15. concurrent submissions ---- */
  /* Code.gs serialises through LockService, which cannot be exercised in-process.
     What can be checked is that distinct simultaneous submissions each produce
     exactly one row and a distinct reference. */
  env = makeEnv();
  const refsSeen = new Set();
  for (let i = 0; i < 4; i++) {
    const out = post(env, Object.assign({}, VALID, {
      email: 'buyer' + i + '@example.com',
      message: 'Concurrent enquiry ' + i + ' describing a distinct process in enough detail to pass validation.',
    }));
    refsSeen.add(out.json.reference);
  }
  check(refsSeen.size === 4, 'four concurrent submissions get four distinct references', String(refsSeen.size));
  check(env.__sheet.rows.length === 4, 'four rows for four submissions', String(env.__sheet.rows.length));

  /* ---- 16. no read surface ---- */
  env = makeEnv({ existingRows: [[new Date(), 'EBS-260822-AAAA', 'Real Person', 'real@example.com',
    'Real Co', 'AI agent development', '', 'A real enquiry, stored.', 'implied-by-submission', 'New', '/contact.html']] });
  const getOut = env.getJson();
  const getJson = getOut.json;
  check(getJson.ok === true && getJson.read === false, 'doGet answers a health check only', getOut.text);
  check(!getOut.text.includes('real@example.com') && !getOut.text.includes('Real Person'),
    'doGet exposes no stored enquiry');
  check(!getOut.text.includes('sheet-id-123'), 'doGet exposes no spreadsheet id');

  /* ---- 17. setup() ---- */
  /* The sheet now exists in the owner's Drive, created outside the script. The
     important behaviour is that setup() adopts it and never makes a second one. */
  env = makeEnv({ store: { props: {}, cache: {} } });
  let setupError = null;
  try { env.__fn('setup')(); } catch (err) { setupError = String(err.message); }
  check(setupError !== null && /No spreadsheet found/.test(setupError),
    'setup() refuses to create a duplicate when no sheet is configured', setupError);
  check(/SPREADSHEET_ID/.test(setupError || '') && /second sheet/.test(setupError || ''),
    'the refusal says how to fix it and why it stopped', setupError);
  check(Object.keys(env.__sheet.rows).length === 0, 'the refused setup wrote no row');

  /* adopting an id from Script Properties is the normal path */
  env = makeEnv();
  const url = env.__fn('setup')();
  check(typeof url === 'string' && url.includes('docs.google.com'), 'setup returns the spreadsheet URL', String(url));
  check(env.__store.props.SPREADSHEET_ID === 'sheet-id-123', 'setup keeps the spreadsheet id in Script Properties');
  check(env.__spreadsheet.timeZone === 'Etc/UTC', 'setup pins the spreadsheet to UTC');
  check(env.__sheet.frozen === 1, 'the header row is frozen');
  check(Array.isArray(env.__sheet.header) && env.__sheet.header[0] === 'Submission Date (UTC)',
    'the header row is written', JSON.stringify(env.__sheet.header));
  check(env.__sheet.header.length === 11, 'eleven headers', String(env.__sheet.header.length));
  check(env.__sheet.filter === true, 'a filter is created on the header row');
  check(env.__sheet.widths[8] === 460, 'the description column is wide', String(env.__sheet.widths[8]));
  check(env.__sheet.numberFormats.some(f => f[4] === 'yyyy-mm-dd hh:mm:ss'), 'the timestamp column has a date format');
  check(env.__sheet.numberFormats.some(f => f[4] === '@'), 'the other columns are forced to plain text');
  check(Array.isArray(env.__sheet.conditionalRules) && env.__sheet.conditionalRules.length === 5,
    'conditional formatting covers the five status values', String((env.__sheet.conditionalRules || []).length));
  check(env.__logs.join(' ').includes('Spreadsheet:'), 'setup logs the spreadsheet URL for the owner');

  /* setup is idempotent: a second run does not create a second file */
  const idAfterFirst = env.__store.props.SPREADSHEET_ID;
  env.__fn('setup')();
  check(env.__store.props.SPREADSHEET_ID === idAfterFirst, 'running setup again reuses the same spreadsheet');

  /* adopting an id pasted into ADOPT_SPREADSHEET_ID, then leaving it in place */
  env = makeEnv({ store: { props: {}, cache: {} } });
  env.__fn("ADOPT_SPREADSHEET_ID = 'sheet-id-123'");
  env.__fn('setup')();
  check(env.__store.props.SPREADSHEET_ID === 'sheet-id-123',
    'an id pasted into ADOPT_SPREADSHEET_ID is adopted and then remembered');

  /* a stored id that cannot be opened stops rather than creating a duplicate */
  env = makeEnv({ openByIdThrows: true });
  let storedError = null;
  try { env.__fn('setup')(); } catch (err) { storedError = String(err.message); }
  check(storedError !== null && /could not be opened/.test(storedError),
    'a stored id that cannot be opened stops setup with the reason', storedError);

  /* creation is possible, but only when explicitly allowed */
  env = makeEnv({ store: { props: {}, cache: {} } });
  env.__fn('ALLOW_CREATE_IF_MISSING = true');
  env.__fn('setup')();
  check(env.__store.props.SPREADSHEET_ID === 'sheet-id-123',
    'creation happens only when ALLOW_CREATE_IF_MISSING is set');

  /* ---- 18. columns are exactly the eleven the owner asked for ---- */
  const headers = env.__sheet.header;
  const expected = ['Submission Date (UTC)', 'Inquiry Reference', 'Full Name', 'Business Email',
    'Company Name', 'Service Required', 'Budget Range', 'Project Description',
    'Communication Consent', 'Lead Status', 'Source Page'];
  check(JSON.stringify(headers) === JSON.stringify(expected), 'the headers match the specification exactly',
    JSON.stringify(headers));

  /* ---- 19. the appended row's timestamp is a real Date, formatted on write ---- */
  env = makeEnv();
  post(env, VALID);
  const stamped = env.__sheet.numberFormats.filter(f => f[1] === 1);
  /* instanceof does not survive the vm boundary, so the tag is compared instead */
  check(Object.prototype.toString.call(env.__sheet.rows[0][0]) === '[object Date]',
    'column A holds a real Date, not a string', Object.prototype.toString.call(env.__sheet.rows[0][0]));
  check(stamped.some(f => f[4] === 'yyyy-mm-dd hh:mm:ss'),
    'the ISO date format is applied to the appended row', JSON.stringify(stamped));
  check(stamped.some(f => f[0] === 2 && f[2] === 1 && f[3] === 1),
    'the format targets the row that was just written, not a fixed row', JSON.stringify(stamped));

  /* the row number follows getLastRow(), so the third enquiry is formatted too */
  const SECOND = Object.assign({}, VALID, {
    message: 'A different enquiry from the same person, about a second workflow entirely.',
  });
  post(env, SECOND);
  const secondRowFormats = env.__sheet.numberFormats.filter(f => f[0] === 3 && f[1] === 1);
  check(env.__sheet.rows.length === 2, 'two enquiries, two rows', String(env.__sheet.rows.length));
  check(secondRowFormats.some(f => f[4] === 'yyyy-mm-dd hh:mm:ss'),
    'the second appended row is formatted at its own row number', JSON.stringify(secondRowFormats));

  /* a formatting failure must never lose the lead */
  env = makeEnv({ formatThrows: true });
  const formatFail = post(env, VALID);
  check(formatFail.json && formatFail.json.ok === true,
    'a sheet that refuses formatting still stores the enquiry', JSON.stringify(formatFail.json));
  check(env.__sheet.rows.length === 1, 'the row is written even when formatting fails',
    String(env.__sheet.rows.length));
  check(env.__logs.join(' ').includes('timestamp_format_not_applied'),
    'the formatting failure is logged without any lead content', env.__logs.join(' '));

  /* ---- result ---- */
  console.log('\napps script: %d checks passed, %d failed', passed, failures.length);
  failures.forEach(f => console.log('  FAIL  ' + f));
  process.exit(failures.length ? 1 : 0);
})();
