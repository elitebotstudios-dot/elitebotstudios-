# -*- coding: utf-8 -*-
"""Entry point: generates the complete Elite Bot Studios agency site.

    python3 scripts/build_site.py

Writes: index, services, solutions, work, about, contact, privacy,
terms, 404, offline. Then run scripts/build_sitemap.py for sitemap.xml.
"""
import sys

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'site'))

import pages_agency as P  # noqa: E402
import pages_more as M  # noqa: E402
from build import SITE_BUILD  # noqa: E402


def main():
    print('Elite Bot Studios — build %s' % SITE_BUILD)
    P.home()
    P.services()
    P.solutions()
    M.work()
    M.about()
    M.contact()
    M.privacy()
    M.terms()
    M.page_404()
    M.offline()
    print('\nDone. Now run: python3 scripts/build_sitemap.py')


if __name__ == '__main__':
    main()
