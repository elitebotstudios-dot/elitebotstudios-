# -*- coding: utf-8 -*-
"""Entry point: generates the complete Elite Bot Studios agency site.

    python3 scripts/build_site.py

Writes: index, services, solutions, work, about, contact, book-call, privacy,
terms, 404, offline. Then run scripts/build_sitemap.py for sitemap.xml.
"""
import sys

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'site'))

import pages_agency as P  # noqa: E402
from build import SITE_BUILD  # noqa: E402


def main():
    print('Elite Bot Studios — build %s' % SITE_BUILD)
    P.home()
    P.services()
    P.solutions()
    P.work()
    P.about()
    P.contact()
    P.book_call()
    P.privacy()
    P.terms()
    P.page_404()
    P.offline()
    print('\nDone. Now run: python3 scripts/build_sitemap.py')


if __name__ == '__main__':
    main()
