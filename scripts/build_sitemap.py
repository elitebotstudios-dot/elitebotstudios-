#!/usr/bin/env python3
"""Rebuild sitemap.xml from the canonical URL declared by each generated page.

The canonical tag is the single source of truth: if a page declares a canonical
that is not on this site, or declares noindex, it is not listed.
"""
from html.parser import HTMLParser
from pathlib import Path
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://elitebotstudios.me'

CHANGEFREQ = {
    '/': ('weekly', '1.0'),
    '/services.html': ('monthly', '0.9'),
    '/solutions.html': ('monthly', '0.9'),
    '/work.html': ('weekly', '0.9'),
    '/book-call.html': ('monthly', '0.8'),
    '/contact.html': ('monthly', '0.8'),
    '/about.html': ('monthly', '0.7'),
    '/privacy.html': ('yearly', '0.3'),
    '/terms.html': ('yearly', '0.3'),
}


class CanonicalParser(HTMLParser):
    canonical = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')


urls = set()
for f in sorted(ROOT.rglob('*.html')):
    if any(part in ('.git', 'node_modules') for part in f.parts):
        continue
    raw = f.read_text(encoding='utf-8')
    if 'name="robots" content="noindex"' in raw:
        continue
    parser = CanonicalParser()
    parser.feed(raw)
    if parser.canonical and parser.canonical.startswith(SITE):
        urls.add(parser.canonical)

register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')
ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
root = Element(ns + 'urlset')
today = '2026-08-22'  # release date; update when content changes

for url in sorted(urls):
    entry = SubElement(root, ns + 'url')
    SubElement(entry, ns + 'loc').text = url
    SubElement(entry, ns + 'lastmod').text = today
    path = url[len(SITE):] or '/'
    freq, priority = CHANGEFREQ.get(path, ('monthly', '0.6'))
    SubElement(entry, ns + 'changefreq').text = freq
    SubElement(entry, ns + 'priority').text = priority

ElementTree(root).write(ROOT / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
print('Wrote sitemap.xml with %d canonical URLs' % len(urls))
