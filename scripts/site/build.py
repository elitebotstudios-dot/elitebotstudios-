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
SCHEMA_GRAPH = r'''{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://elitebotstudios.me/#organization",
      "name": "Elite Bot Studios",
      "url": "https://elitebotstudios.me/",
      "email": "contact@elitebotstudios.me",
      "logo": "https://elitebotstudios.me/assets/logo-512.png",
      "description": "Elite Bot Studios is an automation studio building AI agents, workflow automation, lead management, support automation and CRM integrations for small and mid-sized businesses.",
      "areaServed": [
        { "@type": "Country", "name": "United States" },
        { "@type": "Country", "name": "United Kingdom" },
        { "@type": "Country", "name": "Australia" },
        { "@type": "Country", "name": "Germany" }
      ],
      "knowsAbout": [
        "AI agent development", "workflow automation", "n8n", "Make", "lead qualification",
        "CRM integration", "HubSpot", "customer support automation", "API integration"
      ]
    },
    {
      "@type": "WebSite",
      "@id": "https://elitebotstudios.me/#website",
      "url": "https://elitebotstudios.me/",
      "name": "Elite Bot Studios",
      "publisher": { "@id": "https://elitebotstudios.me/#organization" },
      "inLanguage": "en"
    },
    {
      "@type": "ProfessionalService",
      "@id": "https://elitebotstudios.me/#service",
      "name": "Elite Bot Studios",
      "description": "AI automation agency: AI agents, business workflow automation, lead management, AI customer support and CRM integrations.",
      "url": "https://elitebotstudios.me/",
      "email": "contact@elitebotstudios.me",
      "areaServed": ["US", "GB", "AU", "DE"],
      "serviceType": [
        "AI agent development",
        "Business workflow automation",
        "Lead management automation",
        "AI customer support",
        "CRM and business integrations"
      ]
    }
  ]
}'''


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
    canon_tag = '<link rel="canonical" href="%s" />' % canon if path not in ('/404.html', '/offline.html') else '<meta name="robots" content="noindex" />'
    ogurl_tag = '<meta property="og:url" content="%s" />' % canon
    schema = jsonld or SCHEMA_GRAPH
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

  <link rel="preload" href="/assets/fonts/fraunces-latin.woff2" as="font" type="font/woff2" crossorigin />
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


def page(title, desc, path, body, jsonld=None, extra_head='', canonical=None):
    # <body> and </html> are explicit: the shell used to rely on the browser
    # inserting them, which also meant the header and footer sat outside any
    # marker that could protect them.
    #
    # Email addresses are published on purpose: this is an email-first business and
    # visitors without JavaScript still need to read the address in <noscript>.
    # Cloudflare's Scrape Shield would rewrite every visible address to
    # "[email protected]" and every mailto to /cdn-cgi/l/email-protection. These two
    # HTML comments are Cloudflare's documented opt-out; harmless anywhere else.
    shell = (head(title, desc, path, extra_head=extra_head, jsonld=jsonld, canonical=canonical)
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
