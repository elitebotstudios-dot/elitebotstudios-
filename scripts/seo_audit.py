# -*- coding: utf-8 -*-
"""Search-visibility checks for elitebotstudios.me.

Run after every build:  python3 scripts/seo_audit.py

It reads the built HTML, robots.txt, sitemap.xml and llms.txt and asserts the
mechanical parts of SEO/AEO/GEO that are easy to break by accident: one title per
page, one description per page, no duplicated metadata, a self-referencing
canonical, a single H1, parseable JSON-LD with no fabricated local-business or
review markup, a sitemap that matches the canonical URLs exactly, and a robots
file that does not lock out search or answer engines.

Exit code is 1 if anything fails, so it can gate a release.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://elitebotstudios.me'
PAGES = {
    'index.html': '/',
    'services.html': '/services.html',
    'solutions.html': '/solutions.html',
    'work.html': '/work.html',
    'about.html': '/about.html',
    'contact.html': '/contact.html',
    'privacy.html': '/privacy.html',
    'terms.html': '/terms.html',
}
UNINDEXED = {'404.html': '/404.html', 'offline.html': '/offline.html'}

# Markup types that would claim something the studio cannot prove.
FORBIDDEN_TYPES = {'LocalBusiness', 'ProfessionalService', 'Review', 'AggregateRating',
                   'Rating', 'QAPage', 'Address', 'GeoCoordinates', 'OpeningHoursSpecification'}

failures = []
notes = []


def fail(page, check, detail):
    failures.append((page, check, detail))


def text(html):
    stripped = re.sub(r'<(script|style)\b.*?</\1>', ' ', html, flags=re.S | re.I)
    return ' '.join(re.sub(r'<[^>]+>', ' ', stripped).split())


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def check_page(name, path):
    html = read(name)
    body = text(html)

    # ---- title -----------------------------------------------------------
    titles = re.findall(r'<title>(.*?)</title>', html, re.S)
    if len(titles) != 1:
        fail(name, 'title', 'expected exactly one <title>, found %d' % len(titles))
        title = ''
    else:
        title = titles[0].strip()
        n = len(title)
        if not 25 <= n <= 68:
            fail(name, 'title length', '%d characters: %s' % (n, title))
    # ---- description -----------------------------------------------------
    descs = re.findall(r'<meta name="description" content="([^"]*)"', html)
    if len(descs) != 1:
        fail(name, 'description', 'expected exactly one meta description, found %d' % len(descs))
        desc = ''
    else:
        desc = descs[0]
        n = len(desc)
        if name not in UNINDEXED and not 110 <= n <= 175:
            fail(name, 'description length', '%d characters' % n)
    # ---- H1 --------------------------------------------------------------
    h1s = re.findall(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    if len(h1s) != 1:
        fail(name, 'h1', 'expected exactly one <h1>, found %d' % len(h1s))
    # ---- canonical / robots ---------------------------------------------
    canon = re.findall(r'<link rel="canonical" href="([^"]+)"', html)
    robots = re.findall(r'<meta name="robots" content="([^"]*)"', html)
    if name in UNINDEXED:
        if not robots or 'noindex' not in robots[0]:
            fail(name, 'noindex', 'the 404 and offline pages must stay out of the index')
    else:
        if len(canon) != 1:
            fail(name, 'canonical', 'expected exactly one canonical, found %d' % len(canon))
        elif canon[0] != SITE + path:
            fail(name, 'canonical target', '%s should be %s' % (canon[0], SITE + path))
        if robots and 'noindex' in robots[0]:
            fail(name, 'robots meta', 'an indexable page carries noindex')
    # ---- lang, viewport, social -----------------------------------------
    if '<html lang="en"' not in html:
        fail(name, 'lang', '<html lang="en"> missing')
    for prop in ('og:title', 'og:description', 'og:image', 'og:url', 'twitter:card'):
        if prop not in html:
            fail(name, 'social', '%s missing' % prop)
    # ---- structured data -------------------------------------------------
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    if not blocks:
        fail(name, 'json-ld', 'no structured data')
    types = set()
    for block in blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError as exc:
            fail(name, 'json-ld parse', str(exc))
            continue
        for node in data.get('@graph', [data]):
            t = node.get('@type')
            if isinstance(t, list):
                types.update(t)
            elif t:
                types.add(t)
    # FAQ markup is only honest where the same questions are visible on the page.
    visible_q = len(re.findall(r'<summary[^>]*>', html))
    for block in blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        for node in data.get('@graph', [data]):
            if node.get('@type') == 'FAQPage':
                marked = len(node.get('mainEntity') or [])
                if marked > visible_q:
                    fail(name, 'faq markup', '%d questions marked up, %d visible on the page' % (marked, visible_q))
    bad = types & FORBIDDEN_TYPES
    if bad:
        fail(name, 'json-ld types', 'claims markup the studio cannot support: %s' % ', '.join(sorted(bad)))
    # ---- images ----------------------------------------------------------
    imgs = re.findall(r'<img\b[^>]*>', html)
    for img in imgs:
        if 'alt=' not in img:
            fail(name, 'image alt', img[:90])
        if 'width=' not in img or 'height=' not in img:
            fail(name, 'image size', 'no intrinsic width/height, costs CLS: %s' % img[:90])
    # ---- internal links --------------------------------------------------
    hrefs = re.findall(r'<a\b[^>]*href="([^"]+)"', html)
    internal = [h for h in hrefs if h.startswith('/') and not h.startswith('//')]
    if len(internal) < 12:
        fail(name, 'internal links', 'only %d internal links' % len(internal))
    for h in internal:
        target = h.split('#')[0].split('?')[0]
        fragment = h.split('#')[1] if '#' in h else ''
        if target not in ('', '/'):
            if not (ROOT / target.lstrip('/')).exists():
                fail(name, 'internal link target', '%s does not exist' % h)
                continue
        # A link that points at a fragment nobody defined is a link that goes
        # nowhere: it silently lands at the top of the page.
        if fragment:
            target_file = ROOT / (target.lstrip('/') or 'index.html')
            if target_file.suffix != '.html':
                continue
            ids = set(re.findall(r'id="([^"]+)"', target_file.read_text(encoding='utf-8')))
            if fragment not in ids and fragment != 'main':
                fail(name, 'broken fragment', '%s — no id="%s" in %s' % (h, fragment, target_file.name))
    # ---- content depth ---------------------------------------------------
    words = len(body.split())
    if words < 350 and name not in UNINDEXED:
        fail(name, 'content depth', 'only %d words of visible text' % words)
    notes.append((name, title, len(desc), len(h1s), words, len(internal)))
    return title, desc


def check_unique(meta):
    seen_t, seen_d = {}, {}
    for name, (title, desc) in meta.items():
        if title in seen_t:
            fail(name, 'duplicate title', 'same as %s' % seen_t[title])
        seen_t[title] = name
        if desc in seen_d:
            fail(name, 'duplicate description', 'same as %s' % seen_d[desc])
        seen_d[desc] = name


def check_sitemap():
    raw = read('sitemap.xml')
    try:
        tree = ET.fromstring(raw)
    except ET.ParseError as exc:
        fail('sitemap.xml', 'parse', str(exc))
        return
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    locs = [(u.find(ns + 'loc').text or '').strip() for u in tree.findall(ns + 'url')]
    if len(locs) != len(set(locs)):
        fail('sitemap.xml', 'duplicates', 'the same URL appears twice')
    expected = {SITE + p for p in PAGES.values()}
    missing = expected - set(locs)
    extra = set(locs) - expected
    if missing:
        fail('sitemap.xml', 'missing urls', ', '.join(sorted(missing)))
    if extra:
        fail('sitemap.xml', 'unexpected urls', ', '.join(sorted(extra)))
    today = date.today()
    for url in tree.findall(ns + 'url'):
        loc = url.find(ns + 'loc').text
        lm = url.find(ns + 'lastmod')
        if lm is None or not lm.text:
            fail('sitemap.xml', 'lastmod', '%s has no lastmod' % loc)
            continue
        try:
            when = date.fromisoformat(lm.text.strip())
        except ValueError:
            fail('sitemap.xml', 'lastmod format', '%s: %r' % (loc, lm.text))
            continue
        if when > today:
            fail('sitemap.xml', 'lastmod future', '%s claims %s' % (loc, when))
    return locs


def check_robots():
    raw = read('robots.txt')
    if 'Sitemap: %s/sitemap.xml' % SITE not in raw:
        fail('robots.txt', 'sitemap directive', 'missing or wrong host')
    for agent in ('Googlebot', 'Bingbot', 'OAI-SearchBot', 'PerplexityBot', 'ClaudeBot', 'GPTBot'):
        if 'User-agent: %s' % agent not in raw:
            fail('robots.txt', 'crawler', '%s is not mentioned' % agent)
    for block in re.split(r'\n(?=User-agent:)', raw):
        if re.search(r'^Disallow:\s*/\s*$', block, re.M):
            fail('robots.txt', 'blocking rule', block.splitlines()[0])


def check_llms():
    raw = read('llms.txt')
    for needle in ('https://elitebotstudios.me', 'contact@elitebotstudios.me'):
        if needle not in raw:
            fail('llms.txt', 'identity', 'missing %s' % needle)
    for line in raw.splitlines():
        m = re.match(r'^- (/[a-z0-9./-]*)\s', line)
        if m:
            target = m.group(1).lstrip('/')
            if target and not (ROOT / target).exists():
                fail('llms.txt', 'page reference', '%s is not a file on this site' % m.group(1))


def main():
    print('SEO / AEO / GEO checks — %d indexable pages, %d unindexed' % (len(PAGES), len(UNINDEXED)))
    meta = {}
    for name, path in list(PAGES.items()) + list(UNINDEXED.items()):
        meta[name] = check_page(name, path)
    check_unique({k: v for k, v in meta.items() if k in PAGES})
    check_sitemap()
    check_robots()
    check_llms()

    print('\n  %-14s %-52s %4s %3s %6s %4s' % ('page', 'title', 'desc', 'h1', 'words', 'in' + 't'))
    for name, title, dlen, h1s, words, links in notes:
        print('  %-14s %-52s %4d %3d %6d %4d' % (name, title[:52], dlen, h1s, words, links))

    if failures:
        print('\n  %d problem(s):' % len(failures))
        for page, check, detail in failures:
            print('    [%s] %s — %s' % (page, check, detail))
        return 1
    print('\n  All SEO/AEO/GEO checks passed.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
