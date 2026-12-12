#!/usr/bin/env python3
"""Validate the JSON-LD of every built page with schema.org's own validator.

    python3 scripts/validate_schema.py            # all pages
    python3 scripts/validate_schema.py index.html

This talks to https://validator.schema.org, so it needs network access and is not
part of the build. It reports the errors and warnings the validator returns for
the structured data that is actually published — the same check a reviewer would
run by hand at validator.schema.org — and exits non-zero if anything is flagged.

What it does not do: prove eligibility for a Google rich result. That is
decided by Google, per feature, and only Google Search Console can report it.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PAGES = ['index.html', 'services.html', 'solutions.html', 'work.html', 'about.html',
                 'contact.html', 'privacy.html', 'terms.html', '404.html', 'offline.html']


def _post(payload):
    body = urllib.parse.urlencode(payload).encode()
    req = urllib.request.Request(
        'https://validator.schema.org/validate', data=body,
        headers={'Content-Type': 'application/x-www-form-urlencoded',
                 'User-Agent': 'Mozilla/5.0 (compatible; elitebotstudios schema check)'})
    with urllib.request.urlopen(req, timeout=60) as res:
        raw = res.read().decode('utf-8', 'replace')
    return json.loads(re.sub(r'^\)\]\}\'\s*', '', raw.strip()))


def validate(html=None, url=None, attempts=4):
    """The validator answers 405/429 when it is being rate-limited; back off and retry.

    It accepts either pasted markup (html=) or a public URL (url=). Use url= against
    production once the branch is deployed — that validates exactly what is served.
    """
    payload = {'url': url} if url else {'html': html}
    last = None
    for i in range(attempts):
        try:
            return _post(payload)
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (405, 429, 503):
                time.sleep(5 * (i + 1))
                continue
            raise
        except urllib.error.URLError as exc:
            last = exc
            time.sleep(3)
    raise last


def walk(node, path='root'):
    """Yield every property and type entry so nothing is missed in the tree."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ('errors', 'warnings') and isinstance(value, list) and value:
                yield path, key, value
            elif key in ('properties', 'types'):
                for item in value or []:
                    yield from walk(item, path)
            else:
                yield from walk(value, path)
    elif isinstance(node, list):
        for item in node:
            yield from walk(item, path)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--url' in sys.argv:
        # Validate what production serves, page by page.
        import xml.etree.ElementTree as ET
        ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
        tree = ET.parse(ROOT / 'sitemap.xml')
        urls = [u.find(ns + 'loc').text for u in tree.findall(ns + 'url')]
        problems = unreachable = 0
        for url in urls:
            try:
                data = validate(url=url)
            except Exception as exc:  # noqa: BLE001
                print('  %-52s could not be checked: %s' % (url, exc))
                unreachable += 1
                continue
            errs = [str(e) for g in data.get('tripleGroups', []) for n in g.get('nodes', [])
                    for path, kind, items in walk(n) if kind == 'errors' for e in items]
            if errs:
                problems += 1
                print('  %-52s ERRORS %s' % (url, '; '.join(errs[:2])))
            else:
                print('  %-52s ok' % url)
        if unreachable:
            print('\n  %d URL(s) could not be checked (the validator rate-limits by IP). '
                  'That is not a validation result.' % unreachable)
        print('\n%s' % ('schema.org validator (live URLs): clean' if not problems else 'flagged'))
        return 1 if problems else (2 if unreachable else 0)
    pages = args or DEFAULT_PAGES
    problems = 0
    unreachable = 0
    for name in pages:
        html = (ROOT / name).read_text(encoding='utf-8')
        try:
            data = validate(html=html)
        except Exception as exc:  # noqa: BLE001 - network errors should be visible, not fatal
            print('  %-14s could not be checked: %s (not a validation failure)' % (name, exc))
            unreachable += 1
            continue
        types = sorted({n['typeGroup'] for g in data.get('tripleGroups', []) for n in g.get('nodes', [])
                        if n.get('typeGroup')})
        errs, warns = [], []
        for group in data.get('tripleGroups', []):
            for node in group.get('nodes', []):
                for path, kind, items in walk(node):
                    for item in items:
                        msg = item.get('message') or item.get('value') or str(item)
                        (errs if kind == 'errors' else warns).append(msg)
        for group in data.get('errors', []) or []:
            errs.append(str(group))
        if errs:
            problems += 1
            print('  %-14s ERRORS %d  %s' % (name, len(errs), '; '.join(errs[:3])))
        else:
            print('  %-14s ok   types: %s%s' % (name, ', '.join(types),
                                                ('  (%d warning(s))' % len(warns)) if warns else ''))
    if unreachable:
        print('\n  %d page(s) could not be sent to the validator (rate limit or network). '
              'Re-run later; this is not a validation result.' % unreachable)
    print('\n%s' % ('schema.org validator: all pages clean' if not problems
                    else 'schema.org validator: %d page(s) flagged' % problems))
    if problems:
        return 1
    return 2 if unreachable else 0


if __name__ == '__main__':
    sys.exit(main())
