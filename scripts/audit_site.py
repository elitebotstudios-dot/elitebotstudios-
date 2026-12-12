#!/usr/bin/env python3
"""Static regression audit for the agency site.

The browser QA (visual-qa/agency-qa.js) checks rendering, interaction and
accessibility. This script checks the things a browser cannot see:

  * every required route exists, is non-trivial, and is not a stub
  * navigation is identical on every page
  * every internal link and asset reference resolves on disk
  * canonical URLs are correct and complete
  * titles and descriptions are within search-result limits
  * exactly one h1 per page, and the heading tree has no gaps
  * structured data parses
  * the retired engineering-portfolio vocabulary is gone
  * no unverifiable marketing claims (testimonials, awards, client logos, figures)
  * sitemap.xml matches the set of canonical URLs
  * sw.js only precaches files that exist
  * the GA4 measurement ID survives on every page
  * the form endpoint is the Apps Script web app, its slugs agree with
    apps-script/Code.gs, and success is only claimed on confirmed storage

Usage:  python3 scripts/audit_site.py
Exit code 1 on any failure.
"""
import json
import re
import sys

from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://elitebotstudios.me'
GA_ID = 'G-HLQ4G5HBMZ'

REQUIRED = [
    'index.html', 'services.html', 'solutions.html', 'work.html', 'about.html',
    'contact.html', 'privacy.html', 'terms.html', '404.html',
    'offline.html', 'sitemap.xml', 'robots.txt', 'site.webmanifest', 'sw.js',
    'vercel.json', 'assets/site.css', 'assets/site.js',
]

# Identity of the discontinued engineering portfolio. Any of these strings on a
# page means old content survived the repositioning.
RETIRED = [
    'energy monitor', 'dc-dc', 'kicad', 'shunt resistor', 'power stage',
    'project 01', 'lab note', 'engineering portfolio', 'firmware', 'netlist',
    'schematic', 'powerstage', 'trace width', 'buck converter',
]

# Claims we are not allowed to make yet.
# Marketing words the owner asked us to keep out. These are checked against the
# visible text of every page, not the code.
BUZZWORDS = [
    'revolutionary', 'cutting-edge', 'cutting edge', 'next-generation', 'next generation',
    'game-changing', 'game changing', 'limitless', 'seamless', 'supercharge', 'effortless',
    'best-in-class', 'world-class', 'industry-leading', 'synergy', 'empower', 'unlock',
    'leverage', 'transformative', 'disrupt', 'ai-powered', 'bleeding edge', 'turnkey',
]

# Only phrases that read as a claim. The site does say it has no testimonials
# yet, which is the opposite, so the bare words are not flagged.
FORBIDDEN_CLAIMS = [
    'our clients say', 'client testimonial', 'award-winning', 'iso certified',
    'years of experience', 'trusted by', '% increase', 'guaranteed results',
    'industry-leading', 'world-class',
]

errors = []
notes = []


def err(msg):
    errors.append(msg)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.assets = []
        self.headings = []
        self.canonical = None
        self.robots = None
        self.title = None
        self.description = None
        self.nav = []
        self.jsonld = []
        self._in = None
        self._buf = ''
        self._script_type = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link':
            if a.get('rel') == 'canonical':
                self.canonical = a.get('href')
            if a.get('href', '').startswith('/assets'):
                self.assets.append(a['href'].split('?')[0])
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'nav' and a.get('class') == 'nav-links':
            self._in = 'nav'
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            self.headings.append(int(tag[1]))
        if tag == 'meta':
            if 'description' == a.get('name'):
                self.description = a.get('content')
            if a.get('name') == 'robots':
                self.robots = a.get('content')
        if tag == 'title' and self.title is None:
            self._in = 'title'
            self._buf = ''
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self._in = 'ld'
            self._buf = ''

    def handle_endtag(self, tag):
        if tag == 'nav' and self._in == 'nav':
            self._in = None
        if tag == 'title' and self._in == 'title':
            self.title = self._buf.strip()
            self._in = None
        if tag == 'script' and self._in == 'ld':
            self.jsonld.append(self._buf.strip())
            self._in = None

    def handle_data(self, data):
        if self._in == 'title':
            self._buf += data
        elif self._in == 'ld':
            self._buf += data
        elif self._in == 'nav':
            label = data.strip()
            if label:
                self.nav.append(label)


def main():
    # ---------------------------------------------------------------- routes --
    for rel in REQUIRED:
        p = ROOT / rel
        if not p.exists():
            err('missing required file: %s' % rel)
        elif p.stat().st_size < 200:
            err('suspiciously small file: %s (%d bytes)' % (rel, p.stat().st_size))

    pages = {}
    html_files = sorted(f for f in ROOT.glob('*.html'))
    for f in html_files:
        raw = f.read_text(encoding='utf-8')
        parser = Page()
        parser.feed(raw)
        pages[f.name] = (parser, raw)

    nav_reference = None
    canonicals = {}
    for name, (p, raw) in pages.items():
        low = raw.lower()

        # nav consistency
        if nav_reference is None:
            nav_reference = (name, p.nav)
        elif p.nav != nav_reference[1]:
            err('%s nav differs from %s: %s vs %s' % (name, nav_reference[0], p.nav, nav_reference[1]))

        # metadata
        if not p.title:
            err('%s has no <title>' % name)
        elif len(p.title) > 68:
            notes.append('%s title is %d chars (search results truncate ~60)' % (name, len(p.title)))
        if not p.description:
            err('%s has no meta description' % name)
        elif not (60 <= len(p.description) <= 175):
            err('%s description is %d chars (target 60-175)' % (name, len(p.description)))

        # canonical
        noindex = 'noindex' in (p.robots or '')
        if noindex:
            if p.canonical:
                err('%s is noindex but declares a canonical' % name)
        else:
            expected = SITE + ('/' if name == 'index.html' else '/' + name)
            if p.canonical != expected:
                err('%s canonical is %r, expected %r' % (name, p.canonical, expected))
            canonicals[p.canonical] = name

        # headings
        h1s = p.headings.count(1)
        if h1s != 1:
            err('%s has %d h1 elements' % (name, h1s))
        for i in range(1, len(p.headings)):
            if p.headings[i] - p.headings[i - 1] > 1:
                err('%s skips a heading level (h%d -> h%d)' % (name, p.headings[i - 1], p.headings[i]))
                break

        # structured data
        for block in p.jsonld:
            try:
                json.loads(block)
            except Exception as exc:  # noqa: BLE001
                err('%s has invalid JSON-LD: %s' % (name, exc))

        # internal links + assets resolve
        for href in set(p.links):
            if href.startswith(('mailto:', 'tel:', '#', 'http')):
                continue
            target = href.split('?')[0].split('#')[0]
            if not target:
                continue
            if not (ROOT / target.lstrip('/')).exists():
                err('%s links to missing %s' % (name, href))
        for src in set(p.assets):
            path = ROOT / src.lstrip('/')
            if not path.exists():
                err('%s references missing asset %s' % (name, src))
            elif '?v=' not in ' '.join(p.assets) and False:
                pass

        # retired identity
        for word in RETIRED:
            if word in low:
                err('%s still contains retired engineering content: %r' % (name, word))

        # buzzwords, in visible text only
        visible = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', raw, flags=re.S | re.I)
        visible = re.sub(r'<[^>]+>', ' ', visible).lower()
        for word in BUZZWORDS:
            if word in visible:
                err('%s contains a marketing buzzword: %r' % (name, word))

        # unverifiable claims
        for phrase in FORBIDDEN_CLAIMS:
            if phrase in low:
                err('%s contains a claim we cannot support: %r' % (name, phrase))

        # analytics
        if GA_ID not in raw:
            err('%s is missing the GA4 measurement ID %s' % (name, GA_ID))

    # --------------------------------------------------------------- sitemap --
    sm = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
    listed = set(re.findall(r'<loc>([^<]+)</loc>', sm))
    missing = set(canonicals) - listed
    extra = listed - set(canonicals)
    if missing:
        err('sitemap is missing %d canonical URL(s): %s' % (len(missing), ', '.join(sorted(missing))))
    if extra:
        err('sitemap lists %d URL(s) that no page claims: %s' % (len(extra), ', '.join(sorted(extra))))
    if '404.html' in sm or 'offline.html' in sm:
        err('sitemap must not list the error/offline pages')

    # ------------------------------------------------- service worker precache --
    sw = (ROOT / 'sw.js').read_text(encoding='utf-8')
    for target in re.findall(r"'(/[^']*)'", sw.split('PRECACHE = [')[1].split('];')[0]):
        if target == '/':
            candidate = ROOT / 'index.html'
        else:
            candidate = ROOT / target.lstrip('/')
        if not candidate.exists():
            err('sw.js precaches missing file: %s' % target)

    # ------------------------------------------------ form and its endpoint --
    # The form submits to a Google Apps Script web app from assets/site.js. The
    # endpoint is public and lives in one constant there; the spreadsheet id and
    # every credential stay in Apps Script Script Properties, so they must never
    # appear anywhere in the published site.
    script = (ROOT / 'assets/site.js').read_text(encoding='utf-8')
    contact = pages['contact.html'][1]

    def select_values(html, name):
        block = html.split('name="%s"' % name, 1)
        if len(block) < 2:
            return set()
        return set(re.findall(r'<option value="([a-z-]*)"', block[1].split('</select>', 1)[0]))

    # The service and budget slugs the form offers must be the ones the Apps
    # Script accepts, or a valid choice comes back as a validation error.
    source = (ROOT / 'apps-script/Code.gs').read_text(encoding='utf-8')

    def script_keys(const):
        block = source.split('var %s = {' % const, 1)
        if len(block) < 2:
            return set()
        return set(re.findall(r"'([a-z0-9-]+)':", block[1].split('};', 1)[0]))

    form_services = {v for v in select_values(contact, 'service') if v}
    form_budgets = {v for v in select_values(contact, 'budget') if v}  # '' is the optional blank option
    if not form_services:
        err('contact form has no service options')
    script_services = script_keys('SERVICE_LABELS')
    script_budgets = script_keys('BUDGET_LABELS')
    if not script_services:
        err('apps-script/Code.gs has no SERVICE_LABELS')
    if not form_services <= script_services:
        err('contact form offers services the Apps Script rejects: %s'
            % ', '.join(sorted(form_services - script_services)))
    if not form_budgets <= script_budgets:
        err('contact form offers budgets the Apps Script rejects: %s'
            % ', '.join(sorted(form_budgets - script_budgets)))
    if "'' :" not in source.replace("'':", "'' :") and "'':" not in source:
        err('apps-script/Code.gs does not allow an empty budget')

    if 'LEAD_ENDPOINT' not in script:
        err('assets/site.js has no the LEAD_ENDPOINT constant for the Apps Script web app')
    if 'name="website"' not in contact:
        err('contact form has no honeypot field')
    if 'id="formStatus"' not in contact:
        err('contact form has no status region to report the outcome honestly')
    if 'action="/api/contact"' in contact or '/api/contact' in script:
        err('the retired /api/contact endpoint is still referenced by the site')

    # Success may only be claimed from the body of the answer, because Apps Script
    # returns HTTP 200 even for a rejected submission.
    if 'stored === true' not in script:
        err('assets/site.js does not require stored:true before claiming success')
    if re.search(r'mode\s*:\s*[\'"]no-cors', script):
        err('assets/site.js uses an opaque cross-origin mode; it cannot confirm storage')
    lead_call = script.find("track('generate_lead'")
    if lead_call < 0:
        err('assets/site.js never fires generate_lead')
    elif 'stored === true' not in script[max(0, lead_call - 500):lead_call]:
        err('generate_lead is not gated on confirmed storage')

    # The spreadsheet id must never be published. It is a 44-character base64-ish
    # string in Apps Script; nothing in the site may resemble one.
    for name, page_html in pages.items():
        if re.search(r'docs\.google\.com/spreadsheets', page_html[1]):
            err('%s links to a spreadsheet' % name)
    # A Google spreadsheet id is 44 characters mixing upper case, lower case and
    # digits, and must never be published. An Apps Script deployment URL is the one
    # long token that is allowed here, because the form has to know where to post
    # and the URL grants append-only access to one function. Strip the deployment
    # paths, then anything long that remains is a secret that leaked.
    scrubbed = re.sub(r'script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec', '', script)
    scrubbed = re.sub(r'script\.googleusercontent\.com[A-Za-z0-9_./-]*', '', scrubbed)
    if re.search(r'(?=[A-Za-z0-9_-]*[0-9])(?=[A-Za-z0-9_-]*[A-Za-z])[A-Za-z0-9_-]{43,}', scrubbed):
        err('assets/site.js contains a long opaque token; spreadsheet ids stay in Script Properties')
    if 'LEAD_ENDPOINT = \'\'' in script:
        err('LEAD_ENDPOINT is empty, so the deployed form would transmit nothing')

    # ------------------------------------------------- authenticity checks --
    def flat(html):
        return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).lower()

    work = flat(pages['work.html'][1])
    for phrase in ('illustrative', 'not an ai model', 'runs locally'):
        if phrase not in work:
            err('work.html must label the demonstration: missing %r' % phrase)
    if 'calendly' in work.lower() or 'cal.com' in work.lower():
        err('work.html names a scheduling tool')

    # -------------------------------------------------- email-first channel --
    # The studio sells and works by email. No page may offer, imply or link to a
    # booking system, and the retired booking URL must stay retired.
    BOOKING_PATTERNS = [
        r'\bbook a (call|demo|discovery|meeting|slot)',
        r'\brequest a (call|discovery)',
        r'\bdiscovery call\b',
        r'\bschedule a (meeting|call)',
        r'\bbooking (system|page|link|widget|calendar)',
        r'\bcalendly\b',
        r'\bcal\.com\b',
        r'\bbookingembed\b',
    ]
    for name, (p, raw) in pages.items():
        low = raw.lower()
        for pat in BOOKING_PATTERNS:
            for m in re.finditer(pat, low):
                # A sentence that denies booking ("there is no booking system",
                # "we do not invent a booking link") is the honest opposite of an
                # offer, so it is not a failure.
                before = low[max(0, m.start() - 26):m.start()]
                if re.search(r'\b(no|not|never|without)\b[^.]{0,20}$', before):
                    continue
                err('%s still carries booking language: %r' % (name, m.group(0)))
                break
        if 'book-call' in low:
            err('%s still links to the retired booking page' % name)
        if 'book_call_click' in low:
            err('%s still fires the retired booking analytics event' % name)

    if (ROOT / 'book-call.html').exists():
        err('book-call.html is still being built; it must be a redirect, not a page')
    vercel = (ROOT / 'vercel.json').read_text(encoding='utf-8')
    if '"/book-call.html"' not in vercel or '"/contact.html"' not in vercel:
        err('vercel.json does not redirect /book-call.html to /contact.html')
    if '/book-call.html' in (ROOT / 'sitemap.xml').read_text(encoding='utf-8'):
        err('the sitemap still lists the retired booking page')
    if '/book-call.html' in (ROOT / 'sw.js').read_text(encoding='utf-8'):
        err('the service worker still precaches the retired booking page')

    # The enquiry page carries the whole journey, in email.
    contact_all = flat(pages['contact.html'][1])
    for phrase in ('email is the reliable route', 'by email', 'within one working day'):
        if phrase not in contact_all:
            err('contact.html must present email as the channel: missing %r' % phrase)
    if 'no calendar' not in contact_all and 'no booking' not in contact_all:
        err('contact.html must state plainly that there is no booking and no calendar')
    if 'once a project is agreed' not in contact_all:
        err('contact.html must say calls come only after a project is agreed')
    for phrase in ('reply by email', 'proposal', 'agreement is confirmed', 'onboarding'):
        if phrase not in contact_all:
            err('contact.html journey is missing %r' % phrase)

    # The header CTA on every page has to be the email route.
    for name, (p, raw) in pages.items():
        m = re.search(r'<a class="btn btn-gold nav-cta" href="([^"]+)">([^<]+)</a>', raw)
        if not m:
            err('%s has no header CTA' % name); continue
        href, label = m.group(1), m.group(2).strip()
        if not href.startswith('mailto:contact@elitebotstudios.me'):
            err('%s header CTA does not open the mail client (%s)' % (name, href))
        if not re.search(r'email|enquir', label, re.I):
            err('%s header CTA wording is not email-first (%r)' % (name, label))

    # Contact: a hard fallback when the form cannot deliver.
    contact_html = pages['contact.html'][1]
    contact_flat = flat(contact_html)
    if '<noscript>' not in contact_html:
        err('contact.html has no <noscript> fallback')
    if contact_flat.count('contact@elitebotstudios.me') < 2:
        err('contact.html needs a mailto fallback visible next to the form')
    if 'not confirm that your enquiry was received' not in contact_flat:
        err('contact.html must say plainly when a submission was not received')

    # Legal pages must describe the integrations that actually exist.
    legal_required = {
        'privacy.html': ['G-HLQ4G5HBMZ', 'Vercel', 'Cloudflare', 'Google Analytics 4',
                         'Google Apps Script', 'Google Sheets', 'Last updated',
                         'Elite Bot Studios | Client Inquiries', 'deleted'],
        'terms.html': ['Last updated', 'illustrative', 'how enquiries work'],
    }
    for name, phrases in legal_required.items():
        raw = flat(pages[name][1])
        for phrase in phrases:
            if phrase.lower() not in raw:
                err('%s does not mention %r' % (name, phrase))

    # ---------------------------------------------------------------- robots --
    robots = (ROOT / 'robots.txt').read_text(encoding='utf-8')
    if 'Sitemap: %s/sitemap.xml' % SITE not in robots:
        err('robots.txt does not point at the sitemap')
    if re.search(r'^Disallow: /', robots, re.M):
        err('robots.txt disallows the whole site')

    # ----------------------------------------------------------- punctuation --
    # House style, checked on the built output: no em dashes, no spaced hyphens,
    # no double hyphens, and en dashes only inside numeric ranges. Pipes carry
    # short label separators and never appear in running prose. This exists so
    # the copy style cannot quietly regress in a later edit.
    for name, (p, raw) in pages.items():
        body = re.sub(r'<(script|style)\b.*?</\1>', ' ', raw, flags=re.S | re.I)
        text = re.sub(r'<[^>]+>', ' ', body)
        text = re.sub(r'&[a-z]+;', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        if '\u2014' in text:
            err('%s: em dash in visible copy' % name)
        for m in re.finditer('\u2013', text):
            before = text[m.start() - 1:m.start()]
            after = text[m.end():m.end() + 1]
            if not (before.isdigit() or before == '$') or not (after.isdigit() or after == '$'):
                err('%s: en dash outside a numeric range near %r'
                    % (name, text[max(0, m.start() - 24):m.end() + 24]))
        if re.search(r'(?<=\s)-(?=\s)', text):
            err('%s: spaced hyphen standing in for a dash' % name)
        if re.search(r'(?<!-)-{2,}(?!-)', text):
            err('%s: double hyphen in visible copy' % name)
        for m in re.finditer(r'<p(?:\s[^>]*)?>(.*?)</p>', body, re.S | re.I):
            inner = re.sub(r'<[^>]+>', ' ', m.group(1))
            if '|' in inner:
                err('%s: pipe inside a paragraph: %r'
                    % (name, re.sub(r'\s+', ' ', inner).strip()[:70]))
        for m in re.finditer(r'<meta[^>]+content="([^"]*)"', raw):
            if '\u2014' in m.group(1) or '\u2013' in m.group(1):
                err('%s: dash in a meta tag: %r' % (name, m.group(1)[:60]))

    # ---------------------------------------------------------------- report --
    print('Pages audited: %d' % len(pages))
    for note in notes:
        print('  note  %s' % note)
    if errors:
        print('\n%d problem(s):' % len(errors))
        for e in errors:
            print('  FAIL  %s' % e)
        return 1
    print('\nAll structural checks passed.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
