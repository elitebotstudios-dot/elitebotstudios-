#!/usr/bin/env node
/**
 * Live integration test against the deployed Apps Script web app.
 *
 *   NODE_PATH=/tmp/qa/node_modules node tests/browser/live-deployment.browser.js
 *
 * There are no mocks in this file. It serves the real built site, unmodified, and
 * a real Chromium posts the real form to the real /exec URL. Whatever the sheet
 * receives is what this run put there.
 *
 * Ports:
 *   8097  the site as built, LEAD_ENDPOINT as committed
 *   8098  the same site with LEAD_ENDPOINT pointed at a deployment id that does
 *         not exist, to exercise the failure path against Google rather than a
 *         simulated error
 */
'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..', '..');
const SHOTS = path.join('/home/user', 'review', 'screenshots', 'sheets', 'live');
const CHROME = process.env.CHROME_PATH || '/tmp/qa/browsers/chromium-1148/chrome-linux/chrome';
const SITE_PORT = 8097;
const BROKEN_PORT = 8098;

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
  '.webmanifest': 'application/manifest+json', '.ico': 'image/x-icon',
  '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.png': 'image/png',
};

/* A real-looking deployment id that does not exist. Google answers it with an
   error, which is exactly the failure this test needs. */
const DEAD_ENDPOINT = 'https://script.google.com/macros/s/AKfycbxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx/exec';

let passed = 0;
const failures = [];
const notes = [];
function check(ok, label, detail) {
  if (ok) { passed++; return; }
  failures.push(label + (detail === undefined ? '' : ' — ' + String(detail).slice(0, 400)));
}

/* Deliberately synthetic, and unmistakably so in the sheet.
   The description carries a per-run nonce because the script treats an identical
   name + email + description as a duplicate — a fixed message would turn every
   run after the first into a duplicate test and never exercise a fresh store.
   Both submissions within one run share the nonce, so the duplicate check still
   gets something to detect. */
const RUN_NONCE = new Date().toISOString().replace(/[-:.TZ]/g, '').slice(0, 12);
const TEST = {
  name: 'SYNTHETIC TEST — Elite Bot Studios',
  /* A fresh address per run. The script allows four submissions per address per
     hour, so a fixed address makes a second run in the same hour a throttle test
     rather than a store test. Same nonce, so the duplicate check still works. */
  email: 'synthetic.test+' + RUN_NONCE + '@example.com',
  company: 'Synthetic Test Co (delete this row)',
  service: 'lead-management',
  budget: '5k-15k',
  message: 'Synthetic end-to-end test submitted by automation to verify the live form. ' +
    'Not a real enquiry; ignore and delete. Run ' + RUN_NONCE + '.',
};

function serve(port, transform) {
  return new Promise(resolve => {
    const server = http.createServer((req, res) => {
      const url = new URL(req.url, 'http://127.0.0.1');
      const file = url.pathname === '/' ? '/index.html' : url.pathname;
      const target = path.join(ROOT, path.normalize(file).replace(/^(\.\.[/\\])+/, ''));
      if (!target.startsWith(ROOT) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) {
        res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
        return res.end('not found');
      }
      let body = fs.readFileSync(target);
      if (url.pathname === '/assets/site.js' && transform) {
        body = Buffer.from(transform(String(body)));
      }
      res.writeHead(200, {
        'Content-Type': MIME[path.extname(target)] || 'application/octet-stream',
        'Cache-Control': 'no-store',
      });
      res.end(body);
    });
    server.listen(port, '0.0.0.0', () => resolve(server));
  });
}

async function fill(page, data) {
  await page.fill('#name', data.name);
  await page.fill('#email', data.email);
  await page.fill('#company', data.company || '');
  await page.selectOption('#service', data.service);
  await page.selectOption('#budget', data.budget || '');
  await page.fill('#message', data.message);
  /* the script refuses a submission that arrives under 1.5 s after page load */
  await page.waitForTimeout(1700);
}

async function submitAndWait(page, timeout) {
  await page.click('#contactForm button[type="submit"]');
  await page.waitForFunction(() => {
    const s = document.getElementById('formStatus');
    return s && s.classList.contains('is-shown');
  }, null, { timeout: timeout || 40000 });
  return page.evaluate(() => {
    const s = document.getElementById('formStatus');
    return { tone: s.getAttribute('data-tone'), text: s.innerText.trim(), role: s.getAttribute('role') };
  });
}

async function events(page) {
  return page.evaluate(() => {
    const out = [];
    (window.dataLayer || []).forEach(entry => {
      if (!entry || entry[0] !== 'event') return;
      let params = {};
      try { params = JSON.parse(JSON.stringify(entry[2] || {})); } catch (err) { params = {}; }
      out.push({ name: entry[1], params });
    });
    return out;
  });
}

async function values(page) {
  return page.evaluate(() => {
    const f = document.getElementById('contactForm');
    return { name: f.elements.name.value, email: f.elements.email.value, message: f.elements.message.value };
  });
}

(async () => {
  fs.mkdirSync(SHOTS, { recursive: true });

  const site = await serve(SITE_PORT, null);
  const broken = await serve(BROKEN_PORT, js =>
    js.replace(/var LEAD_ENDPOINT = '[^']*';/, "var LEAD_ENDPOINT = '" + DEAD_ENDPOINT + "';"));

  const browser = await chromium.launch({ executablePath: CHROME, args: ['--no-sandbox'] });

  async function open(port) {
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
    const page = await context.newPage();
    await page.route('**://*.googletagmanager.com/**', r => r.abort());
    await page.route('**://*.google-analytics.com/**', r => r.abort());
    await page.goto('http://127.0.0.1:' + port + '/contact.html', { waitUntil: 'load' });
    return { context, page };
  }

  const endpoint = await (async () => {
    const js = fs.readFileSync(path.join(ROOT, 'assets', 'site.js'), 'utf8');
    const m = js.match(/var LEAD_ENDPOINT = '([^']+)'/);
    return m ? m[1] : '';
  })();
  check(/^https:\/\/script\.google\.com\/macros\/s\/[A-Za-z0-9_-]+\/exec$/.test(endpoint),
    'site.js points at a real Apps Script deployment URL', endpoint.slice(0, 40) + '…');

  /* ------------------------------------------------------- 1. real submission -- */
  const first = await open(SITE_PORT);
  await fill(first.page, TEST);
  const status1 = await submitAndWait(first.page);
  const ref = (status1.text.match(/EBS-\d{6}-[2-9A-HJ-NP-Z]{4}/) || [''])[0];
  const evts1 = await events(first.page);
  const vals1 = await values(first.page);

  check(status1.tone === 'ok', 'the live deployment confirmed the submission', JSON.stringify(status1));
  check(/Enquiry received/.test(status1.text), 'the success message says the enquiry was received', status1.text);
  check(ref.length === 15, 'the reference came back from Google and is shown', ref || status1.text);
  check(vals1.name === '' && vals1.email === '' && vals1.message === '',
    'the form cleared only after that confirmation', JSON.stringify(vals1));
  check(evts1.filter(e => e.name === 'generate_lead').length === 1,
    'generate_lead fired exactly once', JSON.stringify(evts1));
  const lead1 = evts1.find(e => e.name === 'generate_lead') || { params: {} };
  check(lead1.params.delivery === 'stored_in_google_sheets',
    'generate_lead records storage, not intent', JSON.stringify(lead1.params));
  check(lead1.params.inquiry_ref === ref, 'generate_lead carries the same reference the visitor saw',
    lead1.params.inquiry_ref + ' vs ' + ref);
  check(evts1.filter(e => e.name === 'form_failed').length === 0, 'no failure event on a success');

  await first.page.screenshot({ path: path.join(SHOTS, 'L1-success-desktop.png') });
  await first.page.locator('#contactForm').locator('xpath=../..').screenshot({ path: path.join(SHOTS, 'L2-success-form.png') });

  /* --------------------------------------------------- 2. duplicate, same tab -- */
  await fill(first.page, TEST);
  const status2 = await submitAndWait(first.page);
  const evts2 = await events(first.page);

  check(status2.tone === 'ok', 'a duplicate is not reported as an error', JSON.stringify(status2));
  check(/already have this enquiry/i.test(status2.text), 'the duplicate message says it is already with us', status2.text);
  const ref2 = (status2.text.match(/EBS-\d{6}-[2-9A-HJ-NP-Z]{4}/) || [''])[0];
  check(ref2 === ref, 'the duplicate quotes the same reference as the original', ref2 + ' vs ' + ref);
  check(evts2.filter(e => e.name === 'generate_lead').length === 1,
    'the duplicate fired no second generate_lead', String(evts2.filter(e => e.name === 'generate_lead').length));
  check(evts2.filter(e => e.name === 'form_failed').length === 0, 'the duplicate is not logged as a failure');
  await first.page.locator('#contactForm').locator('xpath=../..').screenshot({ path: path.join(SHOTS, 'L3-duplicate-form.png') });
  note_result(notes, 'reference from the live deployment', ref);
  await first.context.close();

  /* ------------------------------------------- 3. client validation, no request -- */
  {
    const { context, page } = await open(SITE_PORT);
    await page.fill('#name', 'A');
    await page.fill('#email', 'not-an-email');
    await page.fill('#message', 'too short');
    await page.click('#contactForm button[type="submit"]');
    await page.waitForSelector('#formStatus.is-shown');
    const st = await page.evaluate(() => ({
      tone: document.getElementById('formStatus').getAttribute('data-tone'),
      text: document.getElementById('formStatus').innerText.trim(),
    }));
    const evts = await events(page);
    const marked = await page.locator('.field-error').count();
    check(st.tone === 'error', 'invalid input is reported as an error', JSON.stringify(st));
    check(marked >= 3, 'each invalid field is marked', marked);
    check(!/Enquiry received/.test(st.text), 'invalid input never claims success', st.text);
    check(evts.filter(e => e.name === 'generate_lead').length === 0,
      'invalid input fires no generate_lead', JSON.stringify(evts));
    await page.locator('#contactForm').locator('xpath=../..').screenshot({ path: path.join(SHOTS, 'L4-client-validation.png') });
    await context.close();
  }

  /* --------------------------------- 4. a deployment that does not exist (real) -- */
  {
    const { context, page } = await open(BROKEN_PORT);
    await fill(page, TEST);
    const st = await submitAndWait(page, 60000);
    const evts = await events(page);
    const vals = await values(page);
    check(st.tone === 'error', 'a broken endpoint is reported as an error', JSON.stringify(st));
    check(!/Enquiry received/.test(st.text), 'a broken endpoint never shows success', st.text);
    check(!/already have this enquiry/i.test(st.text), 'a broken endpoint is not mistaken for a duplicate');
    check(vals.message === TEST.message, 'the answers survive a broken endpoint', vals.message.length);
    check(evts.filter(e => e.name === 'generate_lead').length === 0,
      'a broken endpoint fires no generate_lead', JSON.stringify(evts));
    check(evts.some(e => e.name === 'form_failed'), 'the failure is measured', JSON.stringify(evts));
    check(!/AKfycb/.test(st.text), 'the endpoint URL is never shown to the visitor', st.text);
    await page.locator('#contactForm').locator('xpath=../..').screenshot({ path: path.join(SHOTS, 'L5-broken-endpoint.png') });
    await context.close();
  }

  /* ------------------------------------------ 5. offline: connection never made -- */
  {
    const { context, page } = await open(SITE_PORT);
    await page.route('**://script.google.com/**', r => r.abort());
    await fill(page, TEST);
    const st = await submitAndWait(page, 40000);
    const evts = await events(page);
    const vals = await values(page);
    check(st.tone === 'error', 'a blocked connection is reported as an error', JSON.stringify(st));
    check(/Network error/i.test(st.text), 'the visitor is told it was a network failure', st.text);
    check(vals.email === TEST.email, 'the answers survive a network failure', vals.email);
    check(evts.filter(e => e.name === 'generate_lead').length === 0,
      'a network failure fires no generate_lead', JSON.stringify(evts));
    check(evts.some(e => e.name === 'form_failed' && e.params.reason === 'network_error'),
      'the network failure is measured as one', JSON.stringify(evts));
    await page.locator('#contactForm').locator('xpath=../..').screenshot({ path: path.join(SHOTS, 'L6-network-failure.png') });
    await context.close();
  }

  /* ---------------------------------------------------------- 6. mobile width -- */
  {
    const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
    const page = await context.newPage();
    await page.route('**://*.googletagmanager.com/**', r => r.abort());
    await page.route('**://*.google-analytics.com/**', r => r.abort());
    await page.goto('http://127.0.0.1:' + SITE_PORT + '/contact.html', { waitUntil: 'load' });
    check(await page.evaluate(() => !document.body.innerText.includes('undefined')),
      'no template artefacts leaked into the page copy');
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    check(overflow <= 1, 'the contact page still fits a 390 px viewport', overflow);
    await page.screenshot({ path: path.join(SHOTS, 'L7-contact-mobile.png') });
    await context.close();
  }

  await browser.close();
  site.close();
  broken.close();

  console.log('\nlive deployment: %d checks passed, %d failed', passed, failures.length);
  failures.forEach(f => console.log('  FAIL  ' + f));
  notes.forEach(n => console.log('  NOTE  ' + n));
  process.exit(failures.length ? 1 : 0);
})().catch(err => {
  console.error(err);
  process.exit(1);
});

function note_result(notes, label, value) {
  notes.push(label + ': ' + value);
}
