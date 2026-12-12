/**
 * A sandbox that runs apps-script/Code.gs outside Google, with the Apps Script
 * services it uses replaced by stand-ins.
 *
 * Used by two things:
 *   tests/apps-script.test.js              unit tests of the handler logic
 *   tests/browser/mock-appsscript-server.js  a local server that serves the real
 *                                            Code.gs over HTTP, so the browser
 *                                            test exercises the actual script
 *
 * The simulation is deliberately faithful where it matters: appendRow appends,
 * getRange/getValues read back what was written, Script Properties persist per
 * sandbox, LockService reports whatever the test says, and Utilities computes a
 * deterministic digest. What it is not: Google. Quotas, permissions, CORS
 * behaviour on the real endpoint and the deployment itself can only be proven
 * against a real deployment.
 */
'use strict';

const fs = require('fs');
const path = require('path');
const vm = require('vm');

const CODE_PATH = path.join(__dirname, '..', '..', 'apps-script', 'Code.gs');

function makeSheet(existingRows) {
  const sheet = {
    name: 'Inquiries',
    rows: existingRows ? existingRows.slice() : [],
    widths: {},
    frozen: 0,
    numberFormats: [],
    conditionalRules: null,
    filter: null,
    header: null,
    getName() { return this.name; },
    getLastRow() { return this.rows.length + 1; },
    getLastColumn() { return 11; },
    getMaxRows() { return Math.max(1000, this.rows.length + 100); },
    appendRow(row) { this.rows.push(row.slice()); },
    getRange(row, col, numRows, numCols) {
      const self = this;
      const range = {
        setValues(values) { if (row === 1) self.header = values[0].slice(); return range; },
        setNumberFormat(fmt) { self.numberFormats.push([row, col, numRows, numCols, fmt]); return range; },
        setWrap(v) { self.wrap = v; return range; },
        setFontFamily() { return range; }, setFontWeight() { return range; }, setFontSize() { return range; },
        setBackground() { return range; }, setFontColor() { return range; },
        setVerticalAlignment() { return range; }, setHorizontalAlignment() { return range; },
        createFilter() { self.filter = true; return range; },
        getValues() {
          const out = [];
          for (let r = 0; r < numRows; r++) {
            const rowData = self.rows[row - 2 + r];
            out.push(rowData ? rowData.slice(col - 1, col - 1 + numCols) : new Array(numCols).fill(''));
          }
          return out;
        },
        getDisplayValues() { return range.getValues().map(r => r.map(String)); },
      };
      return range;
    },
    setRowHeight() {}, setFrozenRows(n) { this.frozen = n; },
    setColumnWidth(i, w) { this.widths[i] = w; },
    getFilter() { return this.filter ? {} : null; },
    getConditionalFormatRules() { return this.conditionalRules || []; },
    setConditionalFormatRules(rules) { this.conditionalRules = rules; },
  };
  return sheet;
}

/**
 * @param {object} [options]
 * @param {boolean} [options.openByIdThrows]  simulate a permissions failure
 * @param {boolean} [options.lockFails]       simulate lock contention
 * @param {Array}   [options.existingRows]    rows already in the sheet (col A..K)
 * @param {object}  [options.store]           {props, cache} to share between calls
 * @param {boolean} [options.driveHasSheet]   DriveApp finds the file by name
 * @param {boolean} [options.formatThrows]    setNumberFormat fails (locked range)
 */
function load(options) {
  const opts = options || {};
  const store = Object.assign({ props: { SPREADSHEET_ID: 'sheet-id-123' }, cache: {} },
    opts.store || {});

  const sheet = opts.sheet || makeSheet(opts.existingRows);

  /* Simulate a sheet that refuses number formatting (a locked range, or a
     permission the deploying account lacks). The write itself still succeeds,
     which is the case the handler has to survive. */
  if (opts.formatThrows) {
    const realGetRange = sheet.getRange.bind(sheet);
    sheet.getRange = function (r, c, nr, nc) {
      const range = realGetRange(r, c, nr, nc);
      range.setNumberFormat = function () { throw new Error('cannot set number format'); };
      return range;
    };
  }
  const spreadsheet = {
    getId: () => 'sheet-id-123',
    getUrl: () => 'https://docs.google.com/spreadsheets/d/sheet-id-123/edit',
    getSheetByName: (n) => (n === 'Inquiries' ? sheet : null),
    insertSheet: () => sheet,
    getSheets: () => [sheet],
    deleteSheet: () => {},
    setSpreadsheetTimeZone: (tz) => { spreadsheet.timeZone = tz; },
  };

  const logs = [];
  const env = {
    console: {
      log: (...a) => logs.push(a.join(' ')),
      warn: (...a) => logs.push('WARN ' + a.join(' ')),
      error: (...a) => logs.push('ERROR ' + a.join(' ')),
    },
    SpreadsheetApp: {
      open(file) { return spreadsheet; },
      openById() {
        if (opts.openByIdThrows) {
          throw new Error('You do not have permission to access the requested document.');
        }
        return spreadsheet;
      },
      create: () => spreadsheet,
      newConditionalFormatRule: () => {
        const rule = {
          whenTextEqualTo: () => rule, setFontColor: () => rule, setBackground: () => rule,
          setRanges: () => rule, build: () => ({}),
        };
        return rule;
      },
      getActiveSpreadsheet: () => spreadsheet,
    },
    DriveApp: {
      /* drive.file scope means this only ever sees files the app created, which
         is exactly why setup() must not rely on it alone. */
      getFilesByName(name) {
        const found = opts.driveHasSheet && name === 'Elite Bot Studios | Client Inquiries';
        let served = false;
        return {
          hasNext: () => found && !served,
          next: () => { served = true; return { getId: () => 'found-id' }; },
        };
      },
    },
    PropertiesService: {
      getScriptProperties: () => ({
        getProperty: (k) => (store.props[k] === undefined ? null : store.props[k]),
        setProperty: (k, v) => { store.props[k] = v; },
        deleteProperty: (k) => { delete store.props[k]; },
      }),
    },
    CacheService: {
      getScriptCache: () => ({
        get: (k) => (store.cache[k] === undefined ? null : store.cache[k]),
        put: (k, v) => { store.cache[k] = v; },
        remove: (k) => { delete store.cache[k]; },
      }),
    },
    LockService: {
      getScriptLock: () => ({
        tryLock: () => (opts.lockFails ? false : true),
        releaseLock: () => { env.__lockReleased = (env.__lockReleased || 0) + 1; },
      }),
    },
    Utilities: {
      DigestAlgorithm: { SHA_256: 'SHA_256' },
      Charset: { UTF_8: 'UTF_8' },
      computeDigest: (algo, text) => {
        /* deterministic stand-in for SHA-256: enough for keying behaviour */
        let h = 0;
        const s = String(text);
        for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
        const out = [];
        let x = Math.abs(h) || 1;
        for (let i = 0; i < 32; i++) { out.push((x >> (i % 24)) & 255); x = (x * 1103515245 + 12345) & 0x7fffffff; }
        return out;
      },
      formatDate: (date) => new Date(date).toISOString(),
    },
    ContentService: {
      MimeType: { JSON: 'application/json' },
      createTextOutput: (text) => ({
        text,
        mimeType: null,
        setMimeType(m) { this.mimeType = m; return this; },
        getContent() { return this.text; },
      }),
    },
  };

  const context = vm.createContext(env);
  vm.runInContext(fs.readFileSync(CODE_PATH, 'utf8'), context, { filename: 'Code.gs' });

  env.__store = store;
  env.__sheet = sheet;
  env.__spreadsheet = spreadsheet;
  env.__logs = logs;
  env.__context = context;
  env.__fn = (name) => vm.runInContext(name, context);

  /** Call doPost with an Apps Script–shaped event and parse the JSON answer. */
  env.postJson = function (body, postOptions) {
    const o = postOptions || {};
    const event = { postData: { contents: typeof body === 'string' ? body : JSON.stringify(body), type: 'text/plain' } };
    if (o.noPostData) delete event.postData;
    if (o.params) event.parameter = o.params;
    const out = env.__fn('doPost')(event);
    let json = null;
    try { json = JSON.parse(out.getContent()); } catch (err) { json = null; }
    return { status: 200, text: out.getContent(), json: json, mime: out.mimeType };
  };

  env.getJson = function () {
    const out = env.__fn('doGet')({});
    let json = null;
    try { json = JSON.parse(out.getContent()); } catch (err) { json = null; }
    return { text: out.getContent(), json: json };
  };

  return env;
}

module.exports = { load, makeSheet, CODE_PATH };
