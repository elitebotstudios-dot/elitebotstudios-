#!/usr/bin/env node
/**
 * A local stand-in for the two moving parts of this integration, so the whole
 * browser path can be tested without a Google account:
 *
 *   site  http://127.0.0.1:8095  the built site, with assets/site.js served with
 *                                LEAD_ENDPOINT pointed at the mock web app
 *   api   http://127.0.0.1:8096  a web app that runs the real apps-script/Code.gs
 *                                through tests/lib/apps-script-harness.js
 *
 * The two are on different ports on purpose: the browser therefore makes a real
 * cross-origin request, which is the part most likely to break in real life.
 *
 * The API answers with `Access-Control-Allow-Origin: *` — a simple request with
 * a text/plain body needs no preflight. Any OPTIONS request that arrives is
 * recorded, so the test can assert that none did.
 *
 * Scenarios (chosen by the `scenario` query parameter on the endpoint URL, which
 * the site server injects from a cookie):
 *
 *   real           the real Code.gs, unchanged
 *   duplicate      a matching row is seeded first, so Code.gs reports a duplicate
 *   honeypot       the real Code.gs, with the bot field filled in
 *   redirect       real Code.gs behind a 302, as Google does for /exec
 *   validation     a forced validation failure (the client's own checks normally
 *                  make this unreachable, so the response is simulated)
 *   throttled      forced
 *   busy           forced
 *   storage_failed forced
 *   html500        a 500 with an HTML body, as a broken deployment would return
 *   drop           the connection is destroyed, as a network failure does
 *   unset          no endpoint at all; the site must transmit nothing
 */
'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');
const { load } = require('../lib/apps-script-harness');

const ROOT = path.join(__dirname, '..', '..');
const SITE_PORT = Number(process.env.SITE_PORT || 8095);
const API_PORT = Number(process.env.API_PORT || 8096);

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.webmanifest': 'application/manifest+json',
  '.ico': 'image/x-icon',
  '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2',
  '.png': 'image/png',
};

function start(options) {
  const opts = options || {};
  const sitePort = opts.sitePort || SITE_PORT;
  const apiPort = opts.apiPort || API_PORT;
  const apiOrigin = 'http://127.0.0.1:' + apiPort;

  /* One sandbox, shared across requests, so the "sheet" accumulates rows exactly
     as a real spreadsheet would across submissions. */
  const env = load();
  env.__fn('setup')(); /* creates and formats the worksheet, stores the id */

  const pending = new Map(); /* token -> stored result, emulating Google's /exec redirect */
  const requests = [];   /* every request the API receives */
  const preflights = []; /* OPTIONS requests, which should stay empty */

  /* --------------------------------------------------------------- the API -- */
  const api = http.createServer((req, res) => {
    const url = new URL(req.url, apiOrigin);
    const cors = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
      'Access-Control-Max-Age': '600',
    };

    if (req.method === 'OPTIONS') {
      preflights.push({ url: req.url, headers: req.headers });
      res.writeHead(204, cors);
      return res.end();
    }

    if (url.pathname === '/__log') {
      res.writeHead(200, Object.assign({ 'Content-Type': 'application/json' }, cors));
      return res.end(JSON.stringify({
        requests: requests,
        preflights: preflights.map(p => p.url),
        rows: env.__sheet.rows,
        logs: env.__logs,
      }));
    }

    if (url.pathname === '/__reset') {
      requests.length = 0;
      preflights.length = 0;
      env.__sheet.rows.length = 0;
      env.__logs.length = 0;
      env.__store.cache = {};
      res.writeHead(200, Object.assign({ 'Content-Type': 'application/json' }, cors));
      return res.end('{"ok":true}');
    }

    const scenario = url.searchParams.get('scenario') || 'real';

    if (url.pathname === '/macros/s/echo' || url.pathname === '/macros/echo') {
      /* The second hop of a real /exec call: Google answers the POST with a 302,
         the browser turns that into a GET, and the GET returns the stored result.
         Emulated here so the client's redirect handling is genuinely exercised. */
      requests.push({ scenario: 'redirect-final', method: req.method, headers: req.headers, body: '' });
      const stored = pending.get(url.searchParams.get('token'));
      res.writeHead(stored ? 200 : 404, Object.assign({ 'Content-Type': 'application/json; charset=utf-8' }, cors));
      return res.end(stored || '{"ok":false,"error":"expired"}');
    }

    if (url.pathname !== '/exec') {
      res.writeHead(404, cors);
      return res.end('not found');
    }

    if (scenario === 'drop') {
      requests.push({ scenario, method: req.method, headers: req.headers, body: '' });
      return req.socket.destroy();
    }

    if (scenario === 'html500') {
      requests.push({ scenario, method: req.method, headers: req.headers, body: '' });
      res.writeHead(500, Object.assign({ 'Content-Type': 'text/html; charset=utf-8' }, cors));
      return res.end('<!doctype html><h1>Server error</h1>');
    }

    if (['validation', 'throttled', 'busy', 'storage_failed'].indexOf(scenario) >= 0) {
      const bodies = {
        validation: { ok: false, stored: false, error: 'validation', fields: { email: 'That address was refused.' } },
        throttled: { ok: false, stored: false, error: 'throttled' },
        busy: { ok: false, stored: false, error: 'busy' },
        storage_failed: { ok: false, stored: false, error: 'storage_failed' },
      };
      return readBody(req, body => {
        requests.push({ scenario, method: req.method, headers: req.headers, body });
        res.writeHead(200, Object.assign({ 'Content-Type': 'application/json; charset=utf-8' }, cors));
        res.end(JSON.stringify(bodies[scenario]));
      });
    }

    if (scenario === 'redirect') {
      return readBody(req, body => {
        requests.push({ scenario, method: req.method, headers: req.headers, body });
        const out = runReal(env, body, req);
        const token = 'tok' + Math.random().toString(36).slice(2, 10);
        pending.set(token, out.text);
        res.writeHead(302, Object.assign({ Location: apiOrigin + '/macros/s/echo?token=' + token }, cors));
        res.end();
      });
    }

    if (scenario === 'duplicate') {
      return readBody(req, body => {
        requests.push({ scenario, method: req.method, headers: req.headers, body });
        seedDuplicate(env, body);
        const out = runReal(env, body, req);
        res.writeHead(200, Object.assign({ 'Content-Type': 'application/json; charset=utf-8' }, cors));
        res.end(out.text);
      });
    }

    readBody(req, body => {
      requests.push({ scenario, method: req.method, headers: req.headers, body });
      const out = runReal(env, body, req);
      res.writeHead(200, Object.assign({ 'Content-Type': 'application/json; charset=utf-8' }, cors));
      res.end(out.text);
    });
  });

  /* -------------------------------------------------------------- the site -- */
  const site = http.createServer((req, res) => {
    const url = new URL(req.url, 'http://127.0.0.1');
    const scenario = readCookie(req, 'scenario') || 'real';
    let file = url.pathname === '/' ? '/index.html' : url.pathname;
    const target = path.join(ROOT, path.normalize(file).replace(/^(\.\.[/\\])+/, ''));

    if (!target.startsWith(ROOT) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) {
      res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
      return res.end('not found');
    }

    let body = fs.readFileSync(target);

    /* Point the one constant at the mock endpoint — the only difference between
       this and the real site, and the only edit the owner makes in production. */
    if (url.pathname === '/assets/site.js') {
      const endpoint = scenario === 'unset' ? '' : apiOrigin + '/exec?scenario=' + scenario;
      const source = String(body);
      const pattern = /var LEAD_ENDPOINT = '[^']*';/;
      /* Refuse to serve a page still pointing at the real deployment. A silent
         miss here would send test enquiries to production, which is exactly the
         mistake this guard exists to prevent. */
      if (!pattern.test(source)) {
        throw new Error('site.js no longer contains a LEAD_ENDPOINT assignment; ' +
          'the mock cannot redirect it, so the test would post to the live endpoint.');
      }
      body = Buffer.from(source.replace(
        pattern, "var LEAD_ENDPOINT = '" + endpoint + "';"));
    }

    res.writeHead(200, {
      'Content-Type': MIME[path.extname(target)] || 'application/octet-stream',
      'Cache-Control': 'no-store',
    });
    res.end(body);
  });

  return new Promise(resolve => {
    api.listen(apiPort, '0.0.0.0', () => {
      site.listen(sitePort, '0.0.0.0', () => {
        resolve({
          siteUrl: 'http://127.0.0.1:' + sitePort,
          apiUrl: apiOrigin,
          env,
          requests,
          preflights,
          async stats() {
            const out = await new Promise((ok, fail) => {
              http.get(apiOrigin + '/__log', r => {
                let d = '';
                r.on('data', c => { d += c; });
                r.on('end', () => ok(JSON.parse(d)));
              }).on('error', fail);
            });
            return out;
          },
          async reset() {
            await new Promise((ok, fail) => {
              http.get(apiOrigin + '/__reset', r => { r.resume(); r.on('end', ok); }).on('error', fail);
            });
          },
          close() {
            site.close();
            api.close();
          },
        });
      });
    });
  });
}

/* --------------------------------------------------------------- helpers -- */

function readBody(req, done) {
  let body = '';
  req.on('data', chunk => { body += chunk; });
  req.on('end', () => done(body));
}

function readCookie(req, name) {
  const header = req.headers.cookie || '';
  const found = header.split(';').map(s => s.trim()).find(s => s.startsWith(name + '='));
  return found ? decodeURIComponent(found.split('=').slice(1).join('=')) : null;
}

/** The real handler, reached the way the browser reaches it. */
function runReal(env, body, req) {
  if ((req.headers['content-type'] || '').indexOf('application/x-www-form-urlencoded') >= 0 ||
      (req.headers['content-type'] || '').indexOf('multipart/form-data') >= 0) {
    /* a plain HTML form post: Apps Script exposes it as e.parameter */
    const params = {};
    new URLSearchParams(body).forEach((v, k) => { params[k] = v; });
    return env.postJson(null, { noPostData: true, params: params });
  }
  return env.postJson(body);
}

/**
 * Put a row in the sheet that matches what is about to be sent, so the real
 * duplicate check finds it. The message and email are normalised the same way
 * the script normalises them, or the comparison would not match.
 */
function seedDuplicate(env, body) {
  let data;
  try { data = JSON.parse(body); } catch (err) { return; }
  const form = env.__fn('sanitise_')(data);
  env.__sheet.rows.push([
    new Date(), 'EBS-260822-AAAA', form.name, form.email, form.company,
    'Lead management automation', '', form.message, 'implied-by-submission',
    'New', '/contact.html',
  ]);
}

if (require.main === module) {
  start().then(s => {
    console.log('site  ' + s.siteUrl);
    console.log('api   ' + s.apiUrl + '/exec');
  });
}

module.exports = { start };
