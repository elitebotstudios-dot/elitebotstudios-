#!/usr/bin/env python3
"""Submit changed URLs to IndexNow (Bing, Yandex, Seznam and others).

Not run by the build. Run it by hand after a deploy, for URLs whose content
actually changed — see sitemap.xml for lastmod dates:

    python3 scripts/indexnow.py            # submits the pages in sitemap.xml
    python3 scripts/indexnow.py /services.html /work.html

IndexNow does not replace Google Search Console: it is a Bing-family push
channel. Google discovers changes through the sitemap and through crawling.
"""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://elitebotstudios.me'
KEY = '002646eabcee7b3b9c8ebf0e5f559216'

def sitemap_urls():
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    tree = ET.parse(ROOT / 'sitemap.xml')
    return [u.find(ns + 'loc').text for u in tree.findall(ns + 'url')]

def main():
    args = [a for a in sys.argv[1:] if a.startswith('/')]
    urls = [SITE + a for a in args] if args else sitemap_urls()
    payload = {'host': 'elitebotstudios.me', 'key': KEY,
               'keyLocation': SITE + '/' + KEY + '.txt', 'urlList': urls}
    req = urllib.request.Request('https://api.indexnow.org/indexnow',
                                 data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json; charset=utf-8'})
    with urllib.request.urlopen(req, timeout=30) as res:
        print('IndexNow: %s %s for %d url(s)' % (res.status, res.reason, len(urls)))

if __name__ == '__main__':
    main()
