# -*- coding: utf-8 -*-
"""Generates every page of elitebotstudios.me from one shell.

The shell, the navigation, the footer, the head and the structured data live
here so they can never drift apart between pages. Page bodies live in
pages_agency.py.

This replaces the engineering-portfolio generator. The previous site is
preserved in git at branch `archive/engineering-portfolio` and in
`elitebotstudios-engineering-portfolio-20261107.tar.gz`; nothing was destroyed.
"""
import hashlib
import json
import os
import re

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = str(ROOT)
SITE = 'https://elitebotstudios.me'
# The build marker in every page head is public: anyone can read it in the page
# source. It must never carry an internal drawing reference or a date that has
# not happened yet, so it is the publication date and nothing else.
SITE_BUILD = '2026.08.22'
# The date shown on the legal pages. Kept next to the build marker so the two
# cannot drift apart.
SITE_UPDATED = '22 August 2026'
EMAIL = 'contact@elitebotstudios.me'

BRAND = 'Elite Bot Studios'
TAGLINE = 'AI Automation Agency'
ONELINER = ('An automation studio for small and mid-sized businesses: lead handling, '
            'follow-up, support replies and the data entry between the systems you already run.')

# --------------------------------------------------------------------------- #
# Asset fingerprinting.
#
# Filenames are not content-hashed, and a CDN or browser that has already cached
# /assets/site.css would keep serving it long after the file changes. Appending
# ?v=<content hash> gives every revision its own URL.
# --------------------------------------------------------------------------- #
_hashes = {}


def asset(rel):
    rel = rel.lstrip('/')
    path = os.path.join(str(ROOT), rel)
    if rel not in _hashes:
        try:
            with open(path, 'rb') as fh:
                _hashes[rel] = hashlib.sha256(fh.read()).hexdigest()[:8]
        except OSError:
            _hashes[rel] = '0'
    return '/%s?v=%s' % (rel, _hashes[rel])


# --------------------------------------------------------------------------- #
# Navigation. One list, used by the header, the mobile menu and the footer.
# --------------------------------------------------------------------------- #
NAV = [
    ('Services', '/services.html'),
    ('Solutions', '/solutions.html'),
    ('Work', '/work.html'),
    ('About', '/about.html'),
    ('Contact', '/contact.html'),
]

FOOTER_COLUMNS = [
    ('Services', [
        ('AI agent development', '/services.html#agents'),
        ('Workflow automation', '/services.html#workflows'),
        ('Lead management', '/services.html#leads'),
        ('AI customer support', '/services.html#support'),
        ('CRM integrations', '/services.html#integrations'),
    ]),
    ('Solutions', [
        ('Real estate', '/solutions.html#real-estate'),
        ('Marketing agencies', '/solutions.html#agencies'),
        ('Lead generation', '/solutions.html#lead-generation'),
        ('Customer support', '/solutions.html#support'),
        ('Small business operations', '/solutions.html#operations'),
    ]),
    ('Studio', [
        ('About', '/about.html'),
        ('Work and demonstrations', '/work.html'),
        ('Email us', 'mailto:contact@elitebotstudios.me'),
        ('Contact', '/contact.html'),
    ]),
]

# --------------------------------------------------------------------------- #
# Structured data. One @graph emitted by every page so the organisation reads
# the same wherever it appears.
# --------------------------------------------------------------------------- #
# --------------------------------------------------------------------------- #
# Structured data.
#
# Two rules decide what is here. Every property must be true of the visible page,
# and nothing may imply a thing the studio cannot show: no address, no telephone
# number, no ratings, no reviews, no employee count, no certifications. That is
# why the graph carries Organization and Service rather than LocalBusiness or
# ProfessionalService — both of those are local-business types, and Google asks
# for a genuine physical location behind them. The studio works remotely and
# publishes no address, so it does not claim one.
#
# The homepage used to ship FAQPage instead of this graph, because passing a
# JSON-LD string to page() replaced the shell's schema rather than extending it.
# Page-level nodes are now merged into one @graph instead.
# --------------------------------------------------------------------------- #
SERVICES = [
    ('AI agent development', '/services.html#agents',
     'Scoped AI agents with defined tools, decision boundaries and an escalation path to a person.'),
    ('Business workflow automation', '/services.html#workflows',
     'Multi-step processes between existing apps, rebuilt with explicit branches, retries, idempotency and alerting.'),
    ('Lead management automation', '/services.html#leads',
     'Capture, enrichment, scoring, routing and scheduled follow-up, with the scoring weights published.'),
    ('AI customer support', '/services.html#support',
     'Classification, documentation-grounded reply drafting, confidence thresholds and handover to a person.'),
    ('CRM and business integrations', '/services.html#integrations',
     'One owning system per record, deduplication, conflict rules and API work between CRM, inbox, accounting and sheets.'),
]

# Trail labels for BreadcrumbList. Home is implied, so interior pages start at
# themselves.
BREADCRUMB_LABELS = {
    '/services.html': 'Services',
    '/solutions.html': 'Solutions',
    '/work.html': 'Work and demonstrations',
    '/about.html': 'About',
    '/contact.html': 'Contact',
    '/privacy.html': 'Privacy',
    '/terms.html': 'Terms',
}


def organization_node():
    return {
        '@type': 'Organization',
        '@id': SITE + '/#organization',
        'name': BRAND,
        'url': SITE + '/',
        'email': EMAIL,
        'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/logo-512.png',
                 'width': 512, 'height': 512},
        'description': ('Elite Bot Studios is an independent automation studio. It builds AI agents, workflow '
                        'automation, lead management, customer support automation and CRM integrations for small '
                        'and mid-sized businesses.'),
        'slogan': 'Automation built to order, handed over in accounts you own.',
        'areaServed': [
            {'@type': 'Country', 'name': 'United States'},
            {'@type': 'Country', 'name': 'United Kingdom'},
            {'@type': 'Country', 'name': 'Australia'},
            {'@type': 'Country', 'name': 'Germany'},
        ],
        'knowsAbout': [
            'AI agent development', 'workflow automation', 'n8n', 'Make', 'lead qualification',
            'lead scoring', 'CRM integration', 'HubSpot', 'customer support automation',
            'API integration', 'human in the loop approval',
        ],
        'contactPoint': [{
            '@type': 'ContactPoint',
            'contactType': 'business enquiries',
            'email': EMAIL,
            'availableLanguage': ['en'],
        }],
        'hasOfferCatalog': {
            '@type': 'OfferCatalog',
            'name': 'Automation services',
            'itemListElement': [
                {'@type': 'Offer', 'itemOffered': {'@type': 'Service', '@id': SITE + path, 'name': name}}
                for name, path, _desc in SERVICES
            ],
        },
    }


def website_node():
    return {
        '@type': 'WebSite',
        '@id': SITE + '/#website',
        'url': SITE + '/',
        'name': BRAND,
        'description': ONELINER,
        'publisher': {'@id': SITE + '/#organization'},
        'inLanguage': 'en',
    }


def service_nodes():
    return [{
        '@type': 'Service',
        '@id': SITE + path,
        'name': name,
        'description': desc,
        'serviceType': name,
        'url': SITE + path,
        'provider': {'@id': SITE + '/#organization'},
        'areaServed': [{'@type': 'Country', 'name': n} for n in
                       ('United States', 'United Kingdom', 'Australia', 'Germany')],
        'audience': {'@type': 'BusinessAudience',
                     'name': 'Small and mid-sized businesses, marketing agencies and lead generation teams'},
    } for name, path, desc in SERVICES]


def breadcrumb_node(path):
    label = BREADCRUMB_LABELS.get(path)
    if not label:
        return None
    return {
        '@type': 'BreadcrumbList',
        '@id': SITE + path + '#breadcrumb',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': label, 'item': SITE + path},
        ],
    }


def schema_document(path, extra=()):
    """One @graph per page: the shared identity, the trail, then page nodes."""
    graph = [organization_node(), website_node()] + service_nodes()
    crumb = breadcrumb_node(path)
    if crumb:
        graph.append(crumb)
    for node in extra:
        if node:
            graph.append(node)
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, indent=2)


def _nav_links(current, cls=''):
    out = []
    for label, href in NAV:
        active = ' aria-current="page"' if href == current else ''
        out.append('<a href="%s" class="%s"%s>%s</a>' % (href, cls, active, label))
    return ''.join(out)


def head(title, desc, path, extra_head='', og_image='/assets/social-preview.png',
         jsonld=None, canonical=None):
    """The <head> for every page. Title and description are required."""
    canon = canonical or (SITE + path)
    if path in ('/404.html', '/offline.html'):
        canon_tag = '<meta name="robots" content="noindex,follow" />'
    else:
        # max-image-preview:large is what lets large image previews, and therefore
        # much of the visual surface, be used in search results.
        canon_tag = ('<link rel="canonical" href="%s" />\n'
                     '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1" />' % canon)
    ogurl_tag = '<meta property="og:url" content="%s" />' % canon
    schema = jsonld or schema_document(path)
    return '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
{canon_tag}
{ogurl_tag}

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Elite Bot Studios" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:image" content="{site}{og}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="Elite Bot Studios | AI automation agency" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title}" />
  <meta name="twitter:description" content="{desc}" />
  <meta name="twitter:image" content="{site}{og}" />
  <meta name="twitter:image:alt" content="Elite Bot Studios | AI automation agency" />

  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="icon" href="{fav32}" sizes="32x32" />
  <link rel="icon" href="{fav16}" sizes="16x16" />
  <link rel="apple-touch-icon" href="{apple}" />
  <link rel="manifest" href="{manifest}" />
  <meta name="theme-color" content="#F2EEE4" />
  <meta name="ebs-build" content="{build_id}" />

  <link rel="alternate" type="text/plain" href="{site}/llms.txt" title="Machine-readable site summary" />
  <link rel="dns-prefetch" href="//www.googletagmanager.com" />

  <link rel="preload" href="/assets/fonts/fraunces-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="/assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="{css_href}" as="style" />
  <link rel="stylesheet" href="{css_href}" />
  {extra}
  <script type="application/ld+json">
{schema}
  </script>
</head>
'''.format(title=title, desc=desc, canon=canon, site=SITE, og=og_image, build_id=SITE_BUILD,
           fav32=asset('assets/favicon-32x32.png'), fav16=asset('assets/favicon-16x16.png'),
           apple=asset('assets/apple-touch-icon.png'), manifest=asset('site.webmanifest'),
           css_href=asset('assets/site.css'), extra=extra_head, schema=schema,
           canon_tag=canon_tag, ogurl_tag=ogurl_tag)


def header(current):
    """Site header: brand, primary navigation, one conversion route (email)."""
    return '''
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="nav" id="siteHeader">
    <div class="nav-inner">
      <a class="brand" href="/" aria-label="Elite Bot Studios, home page">
        <img class="brand-mark" src="{mark}" width="30" height="34" alt="" decoding="async" />
        <span class="brand-text">Elite Bot <b>Studios</b></span>
      </a>
      <nav class="nav-links" id="navLinks" aria-label="Primary">{links}</nav>
      <div class="nav-actions">
        <a class="btn btn-gold nav-cta" href="mailto:contact@elitebotstudios.me?subject=Project%20enquiry">Email us</a>
        <button class="nav-toggle" id="navToggle" aria-expanded="false" aria-controls="navLinks" aria-label="Open menu">
          <span></span><span></span><span></span>
        </button>
      </div>
    </div>
  </header>
'''.format(mark=asset('assets/logo-mark.webp'), links=_nav_links(current))


def footer():
    cols = []
    for title, links in FOOTER_COLUMNS:
        cols.append('<div class="foot-col"><h2>%s</h2><ul>%s</ul></div>' % (
            title, ''.join('<li><a href="%s">%s</a></li>' % (h, l) for l, h in links)))
    return '''
  <footer class="site-foot">
    <div class="foot-inner">
      <div class="foot-brand">
        <a class="brand" href="/" aria-label="Elite Bot Studios, home page">
          <img class="brand-mark" src="{mark}" width="26" height="30" alt="" decoding="async" loading="lazy" />
          <span class="brand-text">Elite Bot <b>Studios</b></span>
        </a>
        <p>{oneliner}</p>
        <a class="foot-mail" href="mailto:{email}">{email}</a>
      </div>
      {cols}
    </div>
    <div class="foot-base">
      <span>&copy; <span id="year">2026</span> Elite Bot Studios · Automation built to order</span>
      <span>Email first · written by default</span>
      <nav aria-label="Legal"><a href="/privacy.html">Privacy</a><a href="/terms.html">Terms</a><a href="/contact.html">Contact</a></nav>
    </div>
  </footer>
  <script src="{js}" defer></script>
  <script>
  /* Google Analytics 4: measurement ID preserved from the previous build
     (G-HLQ4G5HBMZ). Loading is deferred until the page is idle or the visitor
     interacts, so the measurement tag never competes with LCP. */
  (function () {{
    var GA_ID = 'G-HLQ4G5HBMZ';
    var loaded = false;
    function load() {{
      if (loaded) return;
      loaded = true;
      var s = document.createElement('script');
      s.async = true;
      s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
      document.head.appendChild(s);
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () {{ window.dataLayer.push(arguments); }};
      window.gtag('js', new Date());
      window.gtag('config', GA_ID, {{ anonymize_ip: true, send_page_view: true }});
    }}
    if ('requestIdleCallback' in window) requestIdleCallback(load, {{ timeout: 6000 }});
    else setTimeout(load, 6000);
    ['scroll', 'pointerdown', 'keydown'].forEach(function (evt) {{
      window.addEventListener(evt, load, {{ once: true, passive: true }});
    }});
  }})();
  </script>
'''.format(mark=asset('assets/logo-mark.webp'), oneliner=ONELINER, email=EMAIL,
           cols=''.join(cols), js=asset('assets/site.js'))


def page(title, desc, path, body, jsonld=None, extra_head='', canonical=None, nodes=()):
    # <body> and </html> are explicit: the shell used to rely on the browser
    # inserting them, which also meant the header and footer sat outside any
    # marker that could protect them.
    #
    # Email addresses are published on purpose: this is an email-first business and
    # visitors without JavaScript still need to read the address in <noscript>.
    # Cloudflare's Scrape Shield would rewrite every visible address to
    # "[email protected]" and every mailto to /cdn-cgi/l/email-protection. These two
    # HTML comments are Cloudflare's documented opt-out; harmless anywhere else.
    schema = jsonld or schema_document(path, nodes)
    shell = (head(title, desc, path, extra_head=extra_head, jsonld=schema, canonical=canonical)
             + '\n<body>\n<!--email_off-->'
             + header(path) + '\n  <main id="main">\n' + body + '\n  </main>\n'
             + footer() + '<!--/email_off-->\n</body>\n</html>\n')
    return write(path, shell)


def write(path, content):
    target = Path(OUT + path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding='utf-8')
    print('  wrote %-46s %6d bytes' % (path, len(content)))
    return content
