/**
 * Elite Bot Studios — enquiry capture for Google Sheets.
 *
 * A website visitor submits the contact form. The browser posts the enquiry to a
 * web app deployed from this script. The script validates it, and appends one row
 * to a private spreadsheet owned by the Google account that deployed it.
 *
 * There is no read endpoint. Nothing in this file lets a caller see a stored
 * enquiry, the spreadsheet id, or any other lead. The only thing a caller can do
 * is attempt to submit a new enquiry.
 *
 * Install: see README.md. Run setup() once, deploy as a web app, paste the /exec
 * URL into assets/site.js on the website.
 *
 * Design notes worth knowing before editing:
 *
 *   1. A web app deployment answers HTTP 200 even when this code decides the
 *      submission failed. Success is therefore signalled by the JSON body — the
 *      website checks `ok === true`, never the HTTP status.
 *   2. Apps Script has no access to the caller's IP address. Throttling is
 *      therefore keyed on the submitted email and on a global cap, not on origin.
 *      This is stated plainly in the README rather than dressed up as more.
 *   3. Every user value is written as text, with a leading apostrophe escaped,
 *      because a cell value beginning with = + - or @ is a formula in Sheets.
 */
'use strict';

// --------------------------------------------------------------------- config --

/** Column headers, in order. Column count is fixed; the writer depends on it. */
var COLUMNS = [
  'Submission Date (UTC)',
  'Inquiry Reference',
  'Full Name',
  'Business Email',
  'Company Name',
  'Service Required',
  'Budget Range',
  'Project Description',
  'Communication Consent',
  'Lead Status',
  'Source Page'
];

var SPREADSHEET_NAME = 'Elite Bot Studios | Client Inquiries';
var SHEET_NAME = 'Inquiries';
var PROP_SHEET_ID = 'SPREADSHEET_ID';

/** Field caps. A value longer than this is truncated, not rejected. */
var MAX = {
  name: 100,
  email: 254,
  company: 120,
  service: 40,
  budget: 40,
  message: 4000,
  page: 200,
  website: 200
};

/** Exactly the slugs the website's form submits. Anything else is refused. */
var SERVICE_LABELS = {
  'ai-agents': 'AI agent development',
  'workflow-automation': 'Business workflow automation',
  'lead-management': 'Lead management automation',
  'customer-support': 'AI customer support',
  'crm-integrations': 'CRM and business integrations',
  'not-sure': 'Not sure yet'
};

var BUDGET_LABELS = {
  '': '',
  'under-2k': 'Under $2,000',
  '2k-5k': '$2,000 – $5,000',
  '5k-15k': '$5,000 – $15,000',
  '15k-plus': '$15,000+',
  'retainer': 'Ongoing retainer'
};

/**
 * Consent is not asked for with a checkbox, because the form is unchanged and its
 * copy states what a submission means. The value below records that: the enquiry
 * is kept so it can be answered, and nothing else is sent. See README.md.
 */
var CONSENT_VALUE = 'implied-by-submission';

var DEFAULT_STATUS = 'New';

/**
 * How column A is displayed: unambiguous, sortable, and readable in any locale.
 *
 * This is a display format only. The cell keeps a real Date value, so date
 * filtering, sorting and formulas behave normally. It exists as a constant
 * because it is applied in two places: to the whole column by setup(), and to
 * each newly appended row (see doPost) — a row appended into a sheet still
 * carrying Google's default format can display as 12/12/2026 rather than
 * 2026-12-12, so the format is stamped on the row we just wrote.
 */
var TIMESTAMP_FORMAT = 'yyyy-mm-dd hh:mm:ss';

/** A human takes at least this long to fill the form in. */
var MIN_ELAPSED_MS = 1500;

/** Duplicate protection window, in seconds. Script cache allows at most 21600. */
var DEDUPE_WINDOW_SECONDS = 21600;

/** How many recent rows to compare against, in addition to the cache. */
var DEDUPE_SCAN_ROWS = 200;

/**
 * Where the sheet lives, and how to find it without ever creating a second one.
 *
 * The spreadsheet for this project already exists in the owner's Drive, created
 * and formatted once outside this script. A script that blindly "creates it if
 * missing" would produce a duplicate on its first run, so setup() looks for an
 * existing file in this order:
 *
 *   1. SPREADSHEET_ID in Script Properties  (the normal case after step 1)
 *   2. ADOPT_SPREADSHEET_ID below           (paste an id once, then remove it)
 *   3. a file this script created, found by name
 *   4. create a new one — only if ALLOW_CREATE_IF_MISSING is set to true
 *
 * With the default ALLOW_CREATE_IF_MISSING = false, a missing sheet is an error
 * with instructions, not a silent second file.
 */
var ADOPT_SPREADSHEET_ID = '';
var ALLOW_CREATE_IF_MISSING = false;

/** Throttling. Keyed on the submitted address, plus a global ceiling. */
var THROTTLE = { perEmailPerHour: 4, globalPerHour: 60 };

var REF_ALPHABET = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ'; // no 0/O/1/I
/**
 * Bumped on every change the owner deploys, so the health check can prove which
 * version the /exec URL is actually serving.
 *
 *   2026-08-22.1  first deployment: validate, dedupe, append, throttle
 *   2026-08-22.2  stamp yyyy-mm-dd hh:mm:ss onto each row as it is appended
 */
var VERSION = '2026-08-22.2';

// ----------------------------------------------------------------- utilities --

function json_(payload) {
  return ContentService.createTextOutput(JSON.stringify(payload))
    .setMimeType(ContentService.MimeType.JSON);
}

function ok_(payload) {
  var out = { ok: true, stored: true };
  for (var k in payload) out[k] = payload[k];
  return json_(out);
}

/** A refusal the visitor is allowed to know about, phrased for a person. */
function fail_(error, extra) {
  var out = { ok: false, stored: false, error: error };
  if (extra) for (var k in extra) out[k] = extra[k];
  return json_(out);
}

/** Strip control characters, normalise whitespace, cap the length. */
function clean_(value, limit) {
  return String(value === null || value === undefined ? '' : value)
    .replace(/\r\n/g, '\n')
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, ' ')
    .replace(/\u200b|\u200c|\u200d|\ufeff/g, '')
    .trim()
    .slice(0, limit);
}

function validEmail_(value) {
  return /^[^\s@,;:<>()[\]\\]+@[^\s@,;:<>()[\]\\]+\.[^\s@,;:<>()[\]\\]{2,}$/.test(value) &&
    value.length <= MAX.email;
}

/**
 * Neutralise a value that Sheets would treat as a formula. A leading apostrophe
 * makes the cell text; it is a formatting marker, not part of the value, so the
 * owner still sees exactly what the visitor typed.
 */
function safeCell_(value) {
  var text = String(value === null || value === undefined ? '' : value);
  if (/^[=+\-@\t\r]/.test(text)) return "'" + text;
  return text;
}

/** Every reference the script issues matches this, so one read from the sheet can
 *  be checked before it is echoed back to a browser. */
var REFERENCE_PATTERN = /^EBS-\d{6}-[2-9A-HJ-NP-Z]{4}$/;

/** UTC reference: EBS-YYMMDD-XXXX, four unambiguous base-32 characters. */
function makeReference_(when) {
  var d = when || new Date();
  var stamp = String(d.getUTCFullYear()).slice(2) +
    ('0' + (d.getUTCMonth() + 1)).slice(-2) +
    ('0' + d.getUTCDate()).slice(-2);
  var tail = '';
  for (var i = 0; i < 4; i++) {
    tail += REF_ALPHABET.charAt(Math.floor(Math.random() * REF_ALPHABET.length));
  }
  return 'EBS-' + stamp + '-' + tail;
}

/** A short, non-reversible digest used for duplicate and throttle keys. */
function digest_(text) {
  var bytes = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, text, Utilities.Charset.UTF_8);
  var out = '';
  for (var i = 0; i < bytes.length; i++) {
    var b = (bytes[i] < 0 ? bytes[i] + 256 : bytes[i]).toString(16);
    out += b.length === 1 ? '0' + b : b;
  }
  return out;
}

// -------------------------------------------------------------------- parsing --

/**
 * Read the submission. The website sends JSON as text/plain so the browser makes
 * a simple CORS request; a plain HTML form post arrives as e.parameter instead.
 */
function readBody_(e) {
  if (e && e.postData && e.postData.contents) {
    var raw = e.postData.contents;
    if (raw.length > 20000) return { error: 'invalid_body' };
    try {
      var parsed = JSON.parse(raw);
      if (!parsed || typeof parsed !== 'object' || parsed instanceof Array) return { error: 'invalid_body' };
      return { data: parsed };
    } catch (err) {
      return { error: 'invalid_body' };
    }
  }
  if (e && e.parameter && e.parameter.name) return { data: e.parameter };
  return { error: 'invalid_body' };
}

function sanitise_(raw) {
  return {
    name: clean_(raw.name, MAX.name),
    email: clean_(raw.email, MAX.email),
    company: clean_(raw.company, MAX.company),
    service: clean_(raw.service, MAX.service),
    budget: clean_(raw.budget, MAX.budget),
    message: clean_(raw.message, MAX.message),
    page: clean_(raw.page, MAX.page),
    website: clean_(raw.website, MAX.website),
    startedAt: Number(raw.startedAt) || 0
  };
}

function validate_(form) {
  var errors = {};
  if (form.name.length < 2) errors.name = 'Enter your name.';
  if (!validEmail_(form.email)) errors.email = 'Enter a valid business email address.';
  if (!SERVICE_LABELS.hasOwnProperty(form.service)) errors.service = 'Choose the service you need.';
  if (form.message.length < 20) errors.message = 'Describe the process in at least 20 characters.';
  if (!BUDGET_LABELS.hasOwnProperty(form.budget)) errors.budget = 'Choose a budget range from the list, or leave it blank.';
  return errors;
}

// ------------------------------------------------------------------- storage --

function spreadsheetId_() {
  var id = PropertiesService.getScriptProperties().getProperty(PROP_SHEET_ID);
  if (!id) throw new Error('spreadsheet_not_configured');
  return id;
}

function openSheet_() {
  var ss = SpreadsheetApp.openById(spreadsheetId_());
  var sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) throw new Error('worksheet_missing');
  return sheet;
}

/**
 * Has this enquiry already arrived?
 *
 * Identity is name + email + description and nothing else. The cache key and the
 * sheet scan therefore agree on what a duplicate is: a resubmission of the same
 * message is caught, while a second, different enquiry from the same person is
 * captured as a new lead. Including company or service in one check but not the
 * other would have made the two disagree.
 *
 * Returns the existing reference when the scan finds one (so the visitor can be
 * shown it again), an empty string when only the cache remembers it, and null
 * when this is a new enquiry.
 */
function fingerprint_(form) {
  return 'dup:' + digest_([form.name, form.email.toLowerCase(), form.message].join('\u0000'));
}

function duplicateReference_(sheet, form) {
  // Scan first, cache second. The scan can return the reference we already
  // issued; the cache can only say "seen before". Scanning every submission
  // costs one bounded read of at most DEDUPE_SCAN_ROWS rows.
  var lastRow = sheet.getLastRow();
  var firstRow = Math.max(2, lastRow - DEDUPE_SCAN_ROWS + 1);
  if (lastRow >= firstRow) {
    var rows = sheet.getRange(firstRow, 1, lastRow - firstRow + 1, COLUMNS.length).getValues();
    for (var i = 0; i < rows.length; i++) {
      var rowName = String(rows[i][2] || '').trim();
      var rowEmail = String(rows[i][3] || '').trim().toLowerCase();
      var rowMessage = String(rows[i][7] || '').trim();
      if (rowName === form.name && rowEmail === form.email.toLowerCase() && rowMessage === form.message) {
        return String(rows[i][1] || '');
      }
    }
  }
  // Older than the scan window but still inside the dedupe window: the cache
  // remembers it, without a reference to quote.
  if (CacheService.getScriptCache().get(fingerprint_(form))) return '';
  return null;
}

function rememberFingerprint_(form) {
  CacheService.getScriptCache().put(fingerprint_(form), '1', DEDUPE_WINDOW_SECONDS);
}

/**
 * Throttling. Apps Script cannot see the caller's address, so this is keyed on the
 * submitted email plus a global ceiling. Stated as a limitation in the README.
 */
function isThrottled_(email) {
  var cache = CacheService.getScriptCache();
  var bucket = Math.floor(Date.now() / 3600000);
  var emailKey = 'th:' + digest_(email.toLowerCase()) + ':' + bucket;
  var globalKey = 'th:global:' + bucket;

  var perEmail = Number(cache.get(emailKey) || 0);
  var global = Number(cache.get(globalKey) || 0);
  if (perEmail >= THROTTLE.perEmailPerHour) return 'throttled';
  if (global >= THROTTLE.globalPerHour) return 'busy';

  cache.put(emailKey, String(perEmail + 1), 3600);
  cache.put(globalKey, String(global + 1), 3600);
  return null;
}

function buildRow_(form, reference, now) {
  return [
    now,                                        // real Date, display format set in setup()
    safeCell_(reference),
    safeCell_(form.name),
    safeCell_(form.email),
    safeCell_(form.company),
    safeCell_(SERVICE_LABELS[form.service]),
    safeCell_(BUDGET_LABELS[form.budget] || ''),
    safeCell_(form.message),
    safeCell_(CONSENT_VALUE),
    safeCell_(DEFAULT_STATUS),
    safeCell_(form.page)
  ];
}

// -------------------------------------------------------------------- handler --

/**
 * The only entry point a visitor can reach. Everything it can do is: append one
 * validated row, or explain why it did not.
 */
function doPost(e) {
  var lock = LockService.getScriptLock();
  var locked = false;
  var reference = '';
  try {
    var body = readBody_(e);
    if (body.error) return fail_('invalid_body');

    var form = sanitise_(body.data);

    // Honeypot: a field no person sees, filled in only by a script. Answer as if
    // it worked, so an automated submitter learns nothing, but store nothing.
    if (form.website) return json_({ ok: true, stored: false, reason: 'filtered' });

    var errors = validate_(form);
    if (Object.keys(errors).length) return fail_('validation', { fields: errors });

    // Filled in impossibly fast. Refused rather than silently accepted, so a real
    // person who pasted everything at once is asked to send again instead of being
    // told an enquiry was recorded when it was not.
    var elapsed = form.startedAt ? Date.now() - form.startedAt : -1;
    if (form.startedAt && elapsed >= 0 && elapsed < MIN_ELAPSED_MS) {
      return fail_('too_fast');
    }

    var throttled = isThrottled_(form.email);
    if (throttled === 'throttled') return fail_('throttled');
    if (throttled === 'busy') return fail_('busy');

    if (!locked) {
      locked = lock.tryLock(30000);
      if (!locked) return fail_('busy');
    }

    var sheet = openSheet_();
    var existing = duplicateReference_(sheet, form);
    if (existing !== null) {
      // Not an error for the visitor: their enquiry is already with us. The site
      // shows the original reference again and counts no second conversion. Any
      // reference read back out of the sheet follows the same format, but it is
      // re-validated before it is echoed to a browser.
      return json_({
        ok: true, stored: false, duplicate: true, reason: 'duplicate',
        reference: REFERENCE_PATTERN.test(existing) ? existing : ''
      });
    }

    var now = new Date();
    reference = makeReference_(now);
    var row = buildRow_(form, reference, now);
    sheet.appendRow(row);

    // Stamp the display format onto the row that was just written. The value
    // stays a real Date; without this a row can inherit the spreadsheet's
    // default date format (12/12/2026) instead of the ISO pattern set by
    // setup(), because appendRow can bring a row in outside the pre-formatted
    // range. Formatting is cosmetic: if it ever fails, the enquiry is still
    // stored, so it must not turn a stored lead into an error.
    try {
      sheet.getRange(sheet.getLastRow(), 1, 1, 1).setNumberFormat(TIMESTAMP_FORMAT);
    } catch (formatError) {
      // Deliberately swallowed, and logged without any lead content.
      console.warn('timestamp_format_not_applied');
    }

    rememberFingerprint_(form);

    return ok_({ reference: reference, receivedAt: now.toISOString() });
  } catch (error) {
    // Deliberately generic. The message goes to the owner's execution log; the
    // visitor is told only that it did not work. No email address, no description.
    console.error('lead capture failed: ' + (error && error.message ? error.message : 'unknown') +
      (reference ? ' reference=' + reference : ''));
    return fail_('storage_failed');
  } finally {
    if (locked) {
      try { lock.releaseLock(); } catch (ignored) {}
    }
  }
}

/**
 * A health check, and the only thing a GET is allowed to reach. It exposes a
 * version and nothing else: no records, no counts, no spreadsheet id.
 */
function doGet() {
  return json_({ ok: true, service: 'ebs-lead-capture', version: VERSION, read: false });
}

// ---------------------------------------------------------------------- setup --

/**
 * Run this once, from the Apps Script editor.
 *
 * Finds the existing spreadsheet (never creating a duplicate), makes sure the
 * worksheet exists and is formatted, stores the id in Script Properties, and
 * logs the URL.
 */
function setup() {
  var props = PropertiesService.getScriptProperties();
  var stored = props.getProperty(PROP_SHEET_ID);
  var ss = null;
  var how = '';

  if (stored) {
    try {
      ss = SpreadsheetApp.openById(stored);
      how = 'the id already in Script Properties';
    } catch (err) {
      // A stored id that cannot be opened is a permission or deletion problem.
      // Creating another sheet would hide it, so this stops instead.
      throw new Error('The spreadsheet id in Script Properties (' + stored +
        ') could not be opened. Check that this account still has access to it, ' +
        'or replace the property with the current id. setup() will not create a duplicate.');
    }
  }

  if (!ss && ADOPT_SPREADSHEET_ID) {
    ss = SpreadsheetApp.openById(ADOPT_SPREADSHEET_ID);
    how = 'ADOPT_SPREADSHEET_ID';
  }

  if (!ss) {
    var found = DriveApp.getFilesByName(SPREADSHEET_NAME);
    if (found.hasNext()) {
      ss = SpreadsheetApp.open(found.next());
      how = 'a file of that name created by this script';
    }
  }

  if (!ss) {
    if (!ALLOW_CREATE_IF_MISSING) {
      throw new Error('No spreadsheet found. Set the script property ' + PROP_SHEET_ID +
        ' to the spreadsheet id (the long string in its URL), then run setup() again. ' +
        'This script does not create a second sheet automatically.');
    }
    ss = SpreadsheetApp.create(SPREADSHEET_NAME);
    how = 'created by setup(), because ALLOW_CREATE_IF_MISSING is true';
  }

  props.setProperty(PROP_SHEET_ID, ss.getId());
  ss.setSpreadsheetTimeZone('Etc/UTC');

  var sheet = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  formatSheet_(sheet);
  removeDefaultSheet_(ss);

  console.log('Using ' + how + '.');
  console.log('Spreadsheet: ' + ss.getUrl());
  console.log('Spreadsheet id stored in Script Properties as ' + PROP_SHEET_ID);
  console.log('Next: Deploy → New deployment → Web app, execute as yourself, access: anyone.');
  return ss.getUrl();
}

function formatSheet_(sheet) {
  sheet.getRange(1, 1, 1, COLUMNS.length).setValues([COLUMNS]);

  var header = sheet.getRange(1, 1, 1, COLUMNS.length);
  header.setFontFamily('Inter').setFontWeight('bold').setFontSize(10)
    .setBackground('#14140F').setFontColor('#F2EEE4')
    .setVerticalAlignment('middle');
  sheet.setRowHeight(1, 34);
  sheet.setFrozenRows(1);

  // Widths are set per column so a row is readable without horizontal scrolling.
  var widths = [168, 152, 168, 226, 190, 210, 150, 460, 168, 110, 200];
  for (var i = 0; i < widths.length; i++) sheet.setColumnWidth(i + 1, widths[i]);

  // Every column is plain text except the timestamp, so nothing a visitor types
  // can be interpreted as a formula, a date or a number.
  sheet.getRange(2, 1, sheet.getMaxRows() - 1, COLUMNS.length).setNumberFormat('@');
  sheet.getRange(2, 1, sheet.getMaxRows() - 1, 1).setNumberFormat(TIMESTAMP_FORMAT);
  sheet.getRange(2, 8, sheet.getMaxRows() - 1, 1).setWrap(true);
  sheet.getRange(2, 2, sheet.getMaxRows() - 1, COLUMNS.length)
    .setVerticalAlignment('top').setFontFamily('Inter').setFontSize(10);

  if (!sheet.getFilter()) sheet.getRange(1, 1, 1, COLUMNS.length).createFilter();

  // Lead status: readable at a glance, and only for the status column.
  var statusRange = sheet.getRange(2, 10, sheet.getMaxRows() - 1, 1);
  var rules = [
    ['New', '#14140F', '#E8E3D6'],
    ['Replied', '#3C6A4C', '#E4EFE7'],
    ['Quoted', '#7E5C12', '#F4EBD6'],
    ['Won', '#1F5133', '#D7EBDD'],
    ['Closed', '#57543F', '#EDEAE0']
  ];
  var fresh = [];
  for (var r = 0; r < rules.length; r++) {
    fresh.push(SpreadsheetApp.newConditionalFormatRule()
      .whenTextEqualTo(rules[r][0])
      .setFontColor(rules[r][1])
      .setBackground(rules[r][2])
      .setRanges([statusRange])
      .build());
  }
  sheet.setConditionalFormatRules(fresh);
  return sheet;
}

/** Google gives a new spreadsheet a sheet called Sheet1. Remove it if unused. */
function removeDefaultSheet_(ss) {
  var sheets = ss.getSheets();
  for (var i = 0; i < sheets.length; i++) {
    var s = sheets[i];
    if (s.getName() !== SHEET_NAME && s.getLastRow() <= 1 && s.getLastColumn() <= 1) {
      ss.deleteSheet(s);
    }
  }
}
