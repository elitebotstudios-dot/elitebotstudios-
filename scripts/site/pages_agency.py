# -*- coding: utf-8 -*-
"""Page bodies: home, services, solutions.

Refusals enforced here and checked by scripts/audit_site.py:
  * no invented clients, logos, testimonials, figures or certifications
  * no claim that something is live unless it is implemented and tested
  * plain business English: no "revolutionary / cutting-edge / seamless /
    unlock / supercharge"
  * every CTA describes what the visitor can actually do, and every route is
    email first: no booking, no calendar, no discovery-call button

The visual language is a drawing sheet: paper ground, ink rules, a margin rail
with folio numbers, figures drawn as real SVG. Every diagram below is inline
SVG so it stays sharp, prints, and can be read aloud by a screen reader.
"""
from build import page, EMAIL

# Palette, written out here so the SVG matches the stylesheet exactly.
INK = '#14140F'
INK2 = '#2C2B22'
GRAPH = '#57543F'
FAINT = '#6E6B58'
GOLD = '#A87F26'
GOLDD = '#7E5C12'
GOLDL = '#D6B25C'
OXIDE = '#9A3A22'
SIGNAL = '#3C6A4C'
PAPER = '#F2EEE4'
CREAM = '#EFEAE0'
RULE = 'rgba(20,20,15,.34)'
RULE_STRONG = 'rgba(20,20,15,.52)'


# --------------------------------------------------------------------------- #
# Shared fragments
# --------------------------------------------------------------------------- #
def fig(right, svg, notes=None, draw=False, aria='', w=420):
    """A figure with a drafting caption. Notes are numbered like a drawing's."""
    note_list = ''
    if notes:
        note_list = '<ol class="fig-notes">%s</ol>' % ''.join(
            '<li><b>%s</b> %s</li>' % (i + 1, n) for i, n in enumerate(notes))
    return '''
        <figure class="figure{draw}{reveal}">
          <figcaption class="fig-cap"><span>{left}</span><span>{right} <i class="fig-hint">· swipe the drawing</i></span></figcaption>
          <div class="fig-body" style="--figw:{w}px">{svg}</div>
          {notes}
        </figure>'''.format(draw=' figure--draw' if draw else '', left=aria, right=right, svg=svg,
                               notes=note_list, w=w, reveal='' if draw else ' reveal')


def sheet_head(kicker, title, lede, extra=''):
    return '''
      <div class="sheet-head">
        <p class="kicker">{kicker}</p>
        <h1 class="display">{title}</h1>
        <p class="lede">{lede}</p>
        {extra}
      </div>'''.format(kicker=kicker, title=title, lede=lede, extra=extra)


def cta_band(title='Which process is costing you the most hours?',
             text='Tell us how it runs today. We will tell you what is worth automating, what is not, and what it '
                  'would take.',
             primary=('/contact.html', 'Send an enquiry'),
             secondary=('mailto:contact@elitebotstudios.me', 'Email us directly'),
             idx='—', rail='A written reply, usually within one working day. No sequence, no newsletter.'):
    """The closing plate: one question, two ways to answer it, nothing to book."""
    return '''
    <section class="plate-ink close-plate">
      <div class="sect">
        <div class="rail">
          <span class="rail-num">{idx}</span>
          <p class="rail-note">{rail}</p>
        </div>
        <div class="close-inner">
          <div>
            <h2 class="display">{title}</h2>
            <p class="lede" style="margin-top:20px">{text}</p>
          </div>
          <div>
            <div class="cta-row">
              <a class="btn btn--lg" href="{ph}">{pl} <span class="arw" aria-hidden="true">→</span></a>
              <a class="btn btn--line btn--lg" href="{sh}">{sl}</a>
            </div>
            <p class="mono email" style="margin-top:18px;color:var(--gold-lit)">{email}</p>
          </div>
        </div>
      </div>
    </section>'''.format(idx=idx, rail=rail, title=title, text=text, ph=primary[0], pl=primary[1],
                        sh=secondary[0], sl=secondary[1], email=EMAIL)


def faq_block(items, idx='06', title='Questions worth asking before you automate anything.'):
    rows = ''.join(
        '<details><summary>{q}</summary><div class="faq-body">{a}</div></details>'.format(q=q, a=a)
        for q, a in items)
    return '''
      <div class="sect" id="questions">
        <div class="rail">
          <span class="rail-num">{idx}</span>
          <p class="rail-note">{title}</p>
        </div>
        <div>
          <h2 class="h2" style="margin-bottom:26px">{title}</h2>
          <div class="faq">{rows}</div>
        </div>
      </div>'''.format(idx=idx, title=title, rows=rows)


def faq_node(items):
    """FAQPage as a node for the page graph.

    It is only ever attached to a page whose visible copy contains those exact
    questions and answers. Google restricted FAQ rich results in 2023 to a small
    set of authoritative sites, so no rich result is expected here; the markup is
    kept because it states plainly, in machine-readable form, what the page
    answers, and other engines read it.
    """
    return {
        '@type': 'FAQPage',
        '@id': None,
        'mainEntity': [{'@type': 'Question', 'name': q,
                        'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items],
    }


# --------------------------------------------------------------------------- #
# Figures
# --------------------------------------------------------------------------- #
# FIG. 01 — one enquiry, end to end. The hero drawing.
FIG_ONE_ENQUIRY = '''
<svg viewBox="0 0 420 268" role="img" aria-label="Drawing of one enquiry: it arrives, is scored on five published weights, a fit decision is made, a written reply is drafted and a fixed-price proposal follows. A person approves before anything is sent.">
  <desc>Intake from a form, an ad or an email feeds a scoring step. A fit decision branches: yes continues to a
  written reply and a fixed-price proposal, no is said plainly in writing. A person approves before anything leaves.</desc>
  <defs>
    <marker id="f1a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#14140F"/></marker>
    <marker id="f1g" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto">
      <path d="M0 0 L9 4.5 L0 9 z" fill="#A87F26"/></marker>
  </defs>

  <line x1="28" y1="12" x2="392" y2="12" stroke="#A87F26" stroke-width=".9" class="draw"
        marker-start="url(#f1g)" marker-end="url(#f1g)"/>
  <text x="210" y="5" text-anchor="middle" font-family="Plex Mono, monospace" font-size="7.6" fill="#7E5C12" letter-spacing="1.4" class="fade">RESPONSE TIME · MINUTES, NOT DAYS</text>

  <g font-family="Plex Mono, monospace" font-size="8.6" fill="#57543F" letter-spacing=".9">
    <circle cx="18" cy="58" r="7.4" fill="none" stroke="#8A8574" stroke-width=".8"/>
    <text x="18" y="61" text-anchor="middle" font-size="7.4" fill="#8A8574">1</text>
    <rect x="34" y="43" width="104" height="30" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="86" y="62" text-anchor="middle" fill="#14140F">INTAKE</text>
    <text x="86" y="86" text-anchor="middle" font-size="7.4">form · ad · email</text>

    <rect x="176" y="43" width="104" height="30" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="228" y="62" text-anchor="middle" fill="#14140F">SCORE</text>
    <text x="228" y="86" text-anchor="middle" font-size="7.4">five weights</text>
    <circle cx="192" cy="100" r="7.4" fill="none" stroke="#8A8574" stroke-width=".8"/>
    <text x="192" y="103" text-anchor="middle" font-size="7.4" fill="#8A8574">2</text>

    <path d="M362 32 L390 58 L362 84 L334 58 Z" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="362" y="61" text-anchor="middle" font-size="7.4" fill="#14140F">FIT?</text>

    <line x1="140" y1="58" x2="172" y2="58" stroke="#14140F" stroke-width="1" marker-end="url(#f1a)" class="draw"/>
    <line x1="282" y1="58" x2="330" y2="58" stroke="#14140F" stroke-width="1" marker-end="url(#f1a)" class="draw"/>

    <line x1="362" y1="31" x2="362" y2="19" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3" class="draw"/>
    <text x="352" y="26" text-anchor="end" font-size="7.4" fill="#9A3A22">NO · SAID IN WRITING</text>

    <line x1="362" y1="86" x2="362" y2="108" stroke="#14140F" stroke-width="1" marker-end="url(#f1a)" class="draw"/>
    <text x="368" y="101" font-size="7.2" fill="#3C6A4C">YES</text>

    <circle cx="272" cy="123" r="7.4" fill="none" stroke="#8A8574" stroke-width=".8"/>
    <text x="272" y="126" text-anchor="middle" font-size="7.4" fill="#8A8574">3</text>
    <rect x="286" y="110" width="104" height="28" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="338" y="128" text-anchor="middle" fill="#14140F">WRITTEN REPLY</text>

    <line x1="362" y1="140" x2="362" y2="160" stroke="#14140F" stroke-width="1" marker-end="url(#f1a)" class="draw"/>
    <rect x="286" y="163" width="104" height="26" fill="none" stroke="#A87F26" stroke-width="1.1" class="draw"/>
    <text x="338" y="180" text-anchor="middle" font-size="7.4" fill="#7E5C12">PROPOSAL · FIXED PRICE</text>

    <line x1="28" y1="228" x2="392" y2="228" stroke="#14140F" stroke-width=".8" class="draw"/>
    <text x="28" y="243" font-size="7.2">AUTOMATED, LEFT TO RIGHT</text>
    <text x="392" y="243" text-anchor="end" font-size="7.2" fill="#7E5C12">A PERSON APPROVES BEFORE ANYTHING LEAVES</text>
  </g>
</svg>
'''

# FIG. 02 — the same enquiry, twice. Drawn for an ink plate.
FIG_TWO_LANES = '''
<svg viewBox="0 0 620 300" role="img" aria-label="Two lanes. Today the enquiry is read by hand, pasted into a spreadsheet and typed into the CRM, and the follow-up depends on someone remembering. With a system it is captured, enriched, scored, written to the CRM with an owner, and a reply is drafted for a person to approve.">
  <defs>
    <marker id="f2a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#9A957F"/></marker>
    <marker id="f2g" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#D6B25C"/></marker>
  </defs>

  <g font-family="Plex Mono, monospace" font-size="8.6" letter-spacing="1.5">
    <line x1="0" y1="20" x2="620" y2="20" stroke="rgba(242,238,228,.22)"/>
    <text x="0" y="13" fill="#9A957F">TODAY · FIVE HAND-OFFS, NONE RECORDED</text>
  </g>
  <g stroke="#9A957F" fill="none" stroke-width="1">
    <rect x="0" y="32" width="140" height="34"/>
    <rect x="158" y="32" width="140" height="34"/>
    <rect x="316" y="32" width="140" height="34"/>
    <rect x="474" y="32" width="146" height="34"/>
  </g>
  <g fill="#CFC9BA" font-family="Plex Mono, monospace" font-size="9.4" text-anchor="middle">
    <text x="70" y="53">enquiry arrives</text>
    <text x="228" y="53">read by hand</text>
    <text x="386" y="53">pasted into a sheet</text>
    <text x="547" y="53">re-typed in the CRM</text>
  </g>
  <g stroke="#9A957F" stroke-width="1">
    <line x1="140" y1="49" x2="154" y2="49" marker-end="url(#f2a)" class="draw"/>
    <line x1="298" y1="49" x2="312" y2="49" marker-end="url(#f2a)" class="draw"/>
    <line x1="456" y1="49" x2="470" y2="49" marker-end="url(#f2a)" class="draw"/>
  </g>
  <path d="M547 70 Q547 96 386 96 Q70 96 70 70" fill="none" stroke="#9A3A22" stroke-width="1" stroke-dasharray="4 4" marker-end="url(#f2a)" class="draw"/>
  <text x="308" y="112" fill="#9A3A22" font-family="Plex Mono, monospace" font-size="8.4" text-anchor="middle" letter-spacing="1">THE THIRD FOLLOW-UP, IF ANYBODY REMEMBERS</text>

  <g font-family="Plex Mono, monospace" font-size="8.6" letter-spacing="1.5">
    <line x1="0" y1="152" x2="620" y2="152" stroke="rgba(242,238,228,.22)"/>
    <text x="0" y="145" fill="#D6B25C">WITH A SYSTEM · ONE HAND-OFF, RECORDED</text>
  </g>
  <g stroke="#D6B25C" fill="none" stroke-width="1">
    <rect x="0" y="164" width="140" height="34"/>
    <rect x="158" y="164" width="140" height="34"/>
    <rect x="316" y="164" width="140" height="34"/>
    <rect x="474" y="164" width="146" height="34"/>
  </g>
  <g fill="#F1ECE0" font-family="Plex Mono, monospace" font-size="9.4" text-anchor="middle">
    <text x="70" y="185">captured</text>
    <text x="228" y="185">enriched, scored</text>
    <text x="386" y="185">CRM record, owner</text>
    <text x="547" y="185">reply drafted</text>
  </g>
  <g stroke="#D6B25C" stroke-width="1">
    <line x1="140" y1="181" x2="154" y2="181" marker-end="url(#f2g)" class="draw"/>
    <line x1="298" y1="181" x2="312" y2="181" marker-end="url(#f2g)" class="draw"/>
    <line x1="456" y1="181" x2="470" y2="181" marker-end="url(#f2g)" class="draw"/>
  </g>
  <text x="547" y="220" fill="#D6B25C" font-family="Plex Mono, monospace" font-size="8.4" text-anchor="middle" letter-spacing="1">AND A PERSON APPROVES IT</text>
  <line x1="510" y1="198" x2="510" y2="208" stroke="#D6B25C" stroke-width="1" stroke-dasharray="3 3"/>

  <g font-family="Plex Mono, monospace" font-size="9" fill="#9A957F">
    <line x1="0" y1="252" x2="620" y2="252" stroke="rgba(242,238,228,.22)"/>
    <text x="0" y="270">FIRST REPLY</text>
    <text x="120" y="270" fill="#CFC9BA">hours, or days</text>
    <text x="0" y="290">RECORD OF THE ATTEMPT</text>
    <text x="200" y="290" fill="#CFC9BA">none</text>
    <text x="330" y="270" fill="#D6B25C">FIRST REPLY</text>
    <text x="440" y="270" fill="#EFEAE0">minutes</text>
    <text x="330" y="290" fill="#D6B25C">RECORD OF THE ATTEMPT</text>
    <text x="560" y="290" fill="#EFEAE0">every one</text>
  </g>
</svg>
'''

# FIG. 03 — one agent run: the ladder.
FIG_AGENT_RUN = '''
<svg viewBox="0 0 360 330" role="img" aria-label="One agent run drawn as a ladder: the job is fixed before the run, the sources it may read are the narrowest that work, a confidence gate stops it and asks a person, and every run is logged.">
  <defs>
    <marker id="f3a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#14140F"/></marker>
  </defs>
  <g font-family="Plex Mono, monospace" font-size="8.4" fill="#57543F" letter-spacing=".8">
    <text x="0" y="8" fill="#6E6B58" font-size="7.6" letter-spacing="1.4">FIXED BEFORE THE RUN</text>
    <rect x="0" y="16" width="206" height="30" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="14" y="35" fill="#14140F">01 · THE JOB, WRITTEN DOWN</text>
    <line x1="103" y1="46" x2="103" y2="64" stroke="#14140F" stroke-width="1" marker-end="url(#f3a)" class="draw"/>

    <rect x="0" y="66" width="206" height="30" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="14" y="85" fill="#14140F">02 · SOURCES IT MAY READ</text>
    <text x="0" y="110" font-size="7.6" letter-spacing="0">read-only where read-only is enough</text>
    <circle cx="10" cy="121" r="3" fill="#3C6A4C"/>
    <text x="20" y="124" font-size="7.6" letter-spacing="0">CRM record · contract · pricing sheet</text>
    <circle cx="10" cy="134" r="3" fill="none" stroke="#9A3A22" stroke-width="1"/>
    <text x="20" y="137" font-size="7.6" letter-spacing="0">anything outside that list</text>
    <line x1="103" y1="148" x2="103" y2="166" stroke="#14140F" stroke-width="1" marker-end="url(#f3a)" class="draw"/>

    <rect x="0" y="168" width="206" height="30" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="14" y="187" fill="#14140F">03 · CONFIDENCE GATE</text>
    <text x="0" y="212" font-size="7.6" letter-spacing="0">agreed before the build</text>

    <line x1="206" y1="183" x2="228" y2="183" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3" class="draw"/>
    <rect x="230" y="156" width="130" height="54" fill="none" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3" class="draw"/>
    <text x="240" y="172" fill="#9A3A22" font-size="7.8" letter-spacing=".5">BELOW THE GATE</text>
    <text x="240" y="186" fill="#9A3A22" font-size="7.8" letter-spacing="0">it stops and asks</text>
    <text x="240" y="197" fill="#9A3A22" font-size="7.8" letter-spacing="0">a person, and shows</text>
    <text x="240" y="205" fill="#9A3A22" font-size="7.8" letter-spacing="0">what it read</text>

    <line x1="103" y1="214" x2="103" y2="232" stroke="#14140F" stroke-width="1" marker-end="url(#f3a)" class="draw"/>
    <rect x="0" y="234" width="206" height="30" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="14" y="253" fill="#14140F">04 · DRAFTS, OR DOES NOTHING</text>

    <line x1="103" y1="264" x2="103" y2="282" stroke="#14140F" stroke-width="1" marker-end="url(#f3a)" class="draw"/>
    <rect x="0" y="284" width="206" height="30" fill="none" stroke="#A87F26" stroke-width="1.1" class="draw"/>
    <text x="14" y="303" fill="#7E5C12" letter-spacing=".3">05 · LOGGED: IN, SOURCES, OUT</text>
  </g>
</svg>
'''

# FIG. 04 — the intake pipeline, full width.
FIG_PIPELINE = '''
<svg viewBox="0 0 900 210" role="img" aria-label="Intake pipeline: a form, an ad or a portal feeds validation, enrichment, duplicate matching, scoring, a CRM write with an owner, and a scheduled follow-up. Invalid payloads and duplicates branch to their own handling instead of being dropped.">
  <defs>
    <marker id="f4a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#14140F"/></marker>
    <marker id="f4o" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#9A3A22"/></marker>
  </defs>
  <g font-family="Plex Mono, monospace" font-size="9" fill="#14140F" letter-spacing=".15">
    <text x="0" y="12" font-size="7.8" fill="#6E6B58" letter-spacing="1.4">INTAKE · AUTHORED ONCE, RUN FOREVER</text>

    <rect x="0" y="28" width="112" height="32" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="12" y="48">form/ad/portal</text>
    <line x1="112" y1="44" x2="136" y2="44" stroke="#14140F" stroke-width="1" marker-end="url(#f4a)" class="draw"/>

    <rect x="138" y="28" width="112" height="32" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="150" y="48">validate</text>
    <line x1="250" y1="44" x2="274" y2="44" stroke="#14140F" stroke-width="1" marker-end="url(#f4a)" class="draw"/>

    <rect x="276" y="28" width="112" height="32" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="288" y="48">enrich</text>
    <line x1="388" y1="44" x2="412" y2="44" stroke="#14140F" stroke-width="1" marker-end="url(#f4a)" class="draw"/>

    <rect x="414" y="28" width="112" height="32" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="426" y="48">match, dedupe</text>
    <line x1="526" y1="44" x2="550" y2="44" stroke="#14140F" stroke-width="1" marker-end="url(#f4a)" class="draw"/>

    <rect x="552" y="28" width="112" height="32" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="564" y="48">score</text>
    <line x1="664" y1="44" x2="688" y2="44" stroke="#14140F" stroke-width="1" marker-end="url(#f4a)" class="draw"/>

    <rect x="690" y="28" width="112" height="32" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="702" y="48">CRM + owner</text>
    <line x1="802" y1="44" x2="826" y2="44" stroke="#14140F" stroke-width="1" marker-end="url(#f4a)" class="draw"/>

    <rect x="828" y="28" width="72" height="32" fill="none" stroke="#A87F26" stroke-width="1.1" class="draw"/>
    <text x="836" y="48" fill="#7E5C12" font-size="8.4">follow-up</text>

    <line x1="194" y1="60" x2="194" y2="96" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3" class="draw"/>
    <line x1="194" y1="96" x2="330" y2="96" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3"/>
    <line x1="330" y1="96" x2="330" y2="124" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3" marker-end="url(#f4o)" class="draw"/>
    <text x="204" y="90" font-size="8" fill="#9A3A22">A MALFORMED PAYLOAD IS REJECTED, NOT HALF-WRITTEN</text>

    <line x1="470" y1="60" x2="470" y2="128" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3" marker-end="url(#f4o)" class="draw"/>
    <text x="480" y="106" font-size="8" fill="#9A3A22">A RETURNING CUSTOMER UPDATES ONE RECORD</text>

    <line x1="0" y1="150" x2="900" y2="150" stroke="rgba(20,20,15,.34)" stroke-width=".8" class="draw"/>
    <text x="0" y="168" font-size="7.8" fill="#6E6B58" letter-spacing="1.2">THE HAPPY PATH, LEFT TO RIGHT</text>
    <text x="900" y="168" text-anchor="end" font-size="7.8" fill="#9A3A22" letter-spacing="1.2">THE TWO FAILURE BRANCHES, DRAWN IN</text>
    <text x="0" y="192" font-size="9" fill="#57543F" letter-spacing=".2">Every branch is visible in the workflow tool. Nothing is hidden in a script somebody has to remember.</text>
  </g>
</svg>
'''

# FIG. 05 — support: how a message is handled.
FIG_SUPPORT = '''
<svg viewBox="0 0 380 300" role="img" aria-label="Decision tree for a support message: it is classified, and then either answered from documentation when it is clear and low risk, held for a person when the answer carries money or a contract, escalated when two documents disagree, or routed out of the queue when it is not a support question.">
  <defs>
    <marker id="f5a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#14140F"/></marker>
  </defs>
  <g font-family="Plex Mono, monospace" font-size="8.2" fill="#57543F" letter-spacing=".15">
    <rect x="0" y="10" width="150" height="28" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="12" y="28" fill="#14140F">MESSAGE ARRIVES</text>
    <line x1="75" y1="38" x2="75" y2="56" stroke="#14140F" stroke-width="1" marker-end="url(#f5a)" class="draw"/>
    <rect x="0" y="58" width="150" height="28" fill="none" stroke="#14140F" stroke-width="1.1" class="draw"/>
    <text x="12" y="76" fill="#14140F">CLASSIFIED BY INTENT</text>

    <path d="M150 72 L176 72" stroke="#14140F" stroke-width="1" class="draw"/>
    <path d="M176 72 L176 190" stroke="#57543F" stroke-width="1" class="draw"/>

    <line x1="176" y1="40" x2="196" y2="40" stroke="#3C6A4C" stroke-width="1" marker-end="url(#f5a)" class="draw"/>
    <text x="182" y="34" font-size="7.4" fill="#3C6A4C">CLEAR, LOW RISK</text>
    <rect x="198" y="26" width="164" height="28" fill="none" stroke="#3C6A4C" stroke-width="1" class="draw"/>
    <text x="208" y="44" fill="#3C6A4C" font-size="7.6" letter-spacing=".4">ANSWERED FROM DOCS</text>

    <line x1="176" y1="96" x2="196" y2="96" stroke="#A87F26" stroke-width="1" marker-end="url(#f5a)" class="draw"/>
    <text x="182" y="90" font-size="6.8" letter-spacing=".2" fill="#7E5C12">KNOWN, CONSEQUENTIAL</text>
    <rect x="198" y="82" width="164" height="28" fill="none" stroke="#A87F26" stroke-width="1" class="draw"/>
    <text x="208" y="100" fill="#7E5C12" font-size="7.6" letter-spacing=".4">DRAFTED, HELD FOR REVIEW</text>

    <line x1="176" y1="130" x2="196" y2="130" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3" marker-end="url(#f5a)" class="draw"/>
    <text x="182" y="124" font-size="7.4" fill="#9A3A22">TWO DOCS DISAGREE</text>
    <rect x="198" y="116" width="164" height="28" fill="none" stroke="#9A3A22" stroke-width="1" stroke-dasharray="3 3" class="draw"/>
    <text x="208" y="134" fill="#9A3A22" font-size="7.6" letter-spacing=".4">ESCALATED WITH SOURCES</text>

    <line x1="176" y1="164" x2="196" y2="164" stroke="#57543F" stroke-width="1" marker-end="url(#f5a)" class="draw"/>
    <text x="182" y="158" font-size="7.4">NOT A SUPPORT QUESTION</text>
    <rect x="198" y="150" width="164" height="28" fill="none" stroke="#57543F" stroke-width="1" class="draw"/>
    <text x="208" y="168" font-size="7.6" letter-spacing=".4">ROUTED TO THE RIGHT QUEUE</text>

    <line x1="0" y1="212" x2="362" y2="212" stroke="rgba(20,20,15,.34)" stroke-width=".8" class="draw"/>
    <text x="0" y="228" font-size="7.6" fill="#6E6B58" letter-spacing="1.2">A PERSON IS IN CHARGE OF ANYTHING THAT CARRIES RISK</text>
    <text x="0" y="248" font-size="8.6" fill="#57543F">Only the top branch may run without review, and only if you</text>
    <text x="0" y="260" font-size="8.6" fill="#57543F">ask for it. The other three always end at somebody's desk.</text>
    <line x1="0" y1="276" x2="362" y2="276" stroke="rgba(20,20,15,.18)" stroke-width=".8"/>
    <text x="0" y="291" font-size="7.6" fill="#6E6B58" letter-spacing="1">UNRESOLVED THREADS ESCALATE AFTER A SET INTERVAL</text>
  </g>
</svg>
'''

# FIG. 06 — CRM: who owns which record.
FIG_HUB = '''
<svg viewBox="0 0 620 250" role="img" aria-label="Hub diagram: forms, ad platforms, inbox, helpdesk, accounting and a reporting sheet all write through one system of record per entity, and everything else reads from it.">
  <defs>
    <marker id="f6a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#57543F"/></marker>
  </defs>
  <g font-family="Plex Mono, monospace" font-size="8.6" fill="#57543F" letter-spacing=".8">
    <circle cx="310" cy="125" r="66" fill="none" stroke="#14140F" stroke-width="1.2" class="draw"/>
    <text x="310" y="118" text-anchor="middle" fill="#14140F">ONE SYSTEM</text>
    <text x="310" y="131" text-anchor="middle" fill="#14140F">OF RECORD</text>
    <text x="310" y="146" text-anchor="middle" font-size="7.4" fill="#7E5C12">PER ENTITY</text>

    <g stroke="#57543F" stroke-width=".9">
      <line x1="150" y1="50" x2="256" y2="92" marker-end="url(#f6a)" class="draw"/>
      <line x1="150" y1="125" x2="240" y2="125" marker-end="url(#f6a)" class="draw"/>
      <line x1="150" y1="200" x2="256" y2="158" marker-end="url(#f6a)" class="draw"/>
      <line x1="470" y1="50" x2="364" y2="92" marker-end="url(#f6a)" marker-start="url(#f6a)" class="draw"/>
      <line x1="470" y1="125" x2="380" y2="125" marker-end="url(#f6a)" marker-start="url(#f6a)" class="draw"/>
      <line x1="470" y1="200" x2="364" y2="158" marker-end="url(#f6a)" marker-start="url(#f6a)" class="draw"/>
    </g>

    <g text-anchor="end">
      <text x="144" y="46">WEB FORMS</text>
      <text x="144" y="121">AD PLATFORMS</text>
      <text x="144" y="196">INBOX</text>
    </g>
    <g text-anchor="start">
      <text x="476" y="46">HELPDESK</text>
      <text x="476" y="121">ACCOUNTING</text>
      <text x="476" y="196">SHEETS</text>
    </g>

    <line x1="0" y1="228" x2="620" y2="228" stroke="rgba(20,20,15,.34)" stroke-width=".8" class="draw"/>
    <text x="0" y="243" font-size="7.6" fill="#6E6B58" letter-spacing="1.2">WRITES THROUGH ONE OWNER · EVERYTHING ELSE READS · EVERY CHANGE LOGGED</text>
  </g>
</svg>
'''


# --------------------------------------------------------------------------- #
# Home
# --------------------------------------------------------------------------- #
PROBLEMS = [
    ('The second follow-up never gets sent.',
     'Most teams send the first reply reliably and the third one almost never. The pipeline looks healthy at the '
     'top and leaks quietly at the bottom, and nobody can say exactly where because there is no record of the '
     'attempt.',
     'Enquiries that were one conversation away from being a customer.'),
    ('The same record lives in four places.',
     'A form, a spreadsheet, the CRM and an inbox all hold a version of the same customer. Every copy is typed by '
     'somebody, and every typing is a chance to spell the company name differently.',
     'Reporting takes a morning to agree on, every time.'),
    ('The same six questions arrive every day.',
     'Opening hours, delivery times, pricing, availability, returns, invoices. The answers do not change, but a '
     'person still retypes them, and the queue grows while they sleep.',
     'Support capacity that grows with every new customer.'),
    ('The weekly report is built by hand.',
     'Someone exports three CSVs on a Friday afternoon, pastes them together and fixes the formatting. It is out '
     'of date by Monday, and it stops completely when that person is away.',
     'Decisions made on numbers nobody quite trusts.'),
    ('The process lives in one person.',
     'The workflow only exists in the head of whoever set it up. When they take a fortnight off, the automation '
     'goes with them, and so does the workaround.',
     'A business that cannot run without one person present.'),
]

SERVICES_INDEX = [
    ('AI agent development', 'A defined job, the sources it needs, and limits on what it may do alone.', '/services.html#agents'),
    ('Business workflow automation', 'The multi-step copying between your apps, rebuilt with real error handling.', '/services.html#workflows'),
    ('Lead management automation', 'Enquiries captured, enriched, scored and routed with a follow-up schedule attached.', '/services.html#leads'),
    ('AI customer support', 'Answers from your own documentation, with escalation the moment it stops being obvious.', '/services.html#support'),
    ('CRM and business integrations', 'One system of record per entity, enforced by integration rather than policy.', '/services.html#integrations'),
]

STEPS = [
    ('Week 1', 'Map what happens today',
     'We watch the process run: the tools, the handoffs, the exceptions, and the parts that only work because '
     'somebody checks at the right moment. You get a written process map with every step and exception.'),
    ('Week 1–2', 'Agree the scope',
     'A short document: what will be automated, what will stay manual and why, what it touches, how failures are '
     'handled, and a fixed price. You can approve it, reject it, or take it elsewhere.'),
    ('Week 2–4', 'Build and test it',
     'The system is built in your accounts, then run against real historical cases, including the awkward ones, '
     'before it touches live work. You get the test cases as well as the system.'),
    ('Handover', 'Document and hand over',
     'A walkthrough, written documentation of every branch, and the workflow exported into an account you control. '
     'Defect fixes for thirty days after launch.'),
]

FAQ_HOME = [
    ('What do you actually build?',
     'Automation that sits between the tools a business already uses. Practically: a lead arrives and is scored and '
     'routed without anyone touching it; a support email is answered from your own documentation or escalated with '
     'the history attached; a customer is written into the CRM once instead of four times; a report is assembled on '
     'a schedule instead of by hand. The build is usually n8n or Make for the workflow, plus a small service of our '
     'own where the logic does not fit a no-code step.'),
    ('How is this different from doing it ourselves in Zapier?',
     'If the process is two steps and never changes, do it yourself. It will be cheaper, and you will not need us. '
     'The work we take on is where a workflow has decisions, exceptions, several systems, a need for error handling, '
     'and a business cost when it silently stops. That is the part that usually fails when it is built in an '
     'afternoon.'),
    ('Do you need access to our accounts?',
     'Yes, the minimum needed to build: usually a workflow tool, the CRM, and the inbox or helpdesk involved. Where '
     'the platform supports it we work in your own account rather than ours, so the system is yours from the first '
     'day and nothing stops working if you stop working with us.'),
    ('How long does a project take?',
     'A single workflow is measured in days to a couple of weeks. A multi-system build with an agent and a CRM '
     'integration is measured in weeks. You get the estimate with the scope, before any build starts, and the '
     'estimate is what we hold ourselves to.'),
    ('What happens when something breaks?',
     'Every workflow we build has an explicit failure path: retries, then an alert to a named person, and a human '
     'fallback so the work still gets done. You also get thirty days of defect fixes after launch. If you want '
     'ongoing monitoring after that, it is a separate arrangement, not something bundled in quietly.'),
    ('Do you work outside the US, UK, Australia and Germany?',
     'Those are where most of our work happens because the working-day overlap makes email straightforward, but the '
     'work is remote and written by default. Enquiries from anywhere are answered the same way.'),
    ('How do we start?',
     'One email describing the process as it runs today. There is no form to book, no call to schedule, and no '
     'discovery sequence. You write, we reply with a straight answer, and if it is worth building the next document '
     'is a scope and a price.'),
]


# --------------------------------------------------------------------------- #
# AEO: the questions these pages answer
#
# Every answer below is a claim this site already makes elsewhere, written out
# in the form a person actually asks it. Nothing here promises a result, a
# timescale or a ranking: the answers describe how the work is built, what it
# needs from the client, and where the limits are. Each block is attached to the
# page whose visible copy it summarises, and the FAQPage node is generated from
# the same list, so the structured data cannot drift from the text.
# --------------------------------------------------------------------------- #
FAQ_SERVICES = [
    ('What does an AI automation agency actually do?',
     'It builds the software that moves work between the systems a business already owns: taking an enquiry from a '
     'form or an inbox into the CRM, scoring it, routing it, scheduling the follow-up, drafting a support reply from '
     'your own documentation, and keeping two systems\' records in agreement. Elite Bot Studios does that as a fixed '
     'scope and hands over the workflows, the documentation and the credentials at the end. What it does not do is '
     'sell a platform subscription or a monthly service you cannot inspect.'),
    ('What business processes can n8n automate?',
     'n8n is a workflow tool, so the honest answer is: anything you can describe as steps with a trigger, where the '
     'steps are deterministic. In practice that means intake pipelines (form, enrichment, deduplication, scoring, '
     'routing), recurring reporting, document generation from templates, invoice and purchase-order matching between '
     'accounting and a sheet, support triage, and internal approval chains. It is a poor fit for work where every '
     'case needs judgement, for anything with a sub-second response requirement, and for a customer-facing interface '
     'of its own. <a href="/services.html#workflows">How a workflow is built</a>.'),
    ('How does AI lead qualification work?',
     'Enquiries from every channel land in one intake point, are enriched with company and source data, and are '
     'scored against criteria agreed with you before the build. The score is arithmetic over named signals, not a '
     'model\'s opinion, and the reason for each score is written onto the record. Routing and follow-up follow the '
     'score. We publish the five weights we use because a score nobody can inspect is a score nobody should act on; '
     'you can <a href="/work.html">run that model in your browser</a> before talking to us.'),
    ('What is the difference between workflow automation and an AI agent?',
     'A workflow takes the same path every time it is given the same input: if this, then that, with explicit '
     'branches and a defined failure path. An agent is given a job and chooses its steps, so its value is handling '
     'cases a fixed path cannot, and its cost is that the same input may not produce the same route twice. Most '
     'business processes want the workflow. An agent is worth it where the input is unstructured and the task is '
     'research, drafting or classification, with a person approving anything that leaves the building.'),
    ('How does human approval work inside an automated workflow?',
     'Approval is a step in the workflow, not a policy in a document. Where it sits is agreed per process: before '
     'anything is sent to a customer, or only above a value or risk threshold. The approver is named, the request '
     'arrives where they already work, and the decision is logged against the record. If nobody approves, the action '
     'does not happen and the item stays visibly waiting, because automation must never quietly proceed because a '
     'person was away.'),
    ('What do you need from us before a build starts?',
     'Four things: the process written as it runs today, including the workarounds; access to the tools involved, in '
     'a test account where one exists; a named person who can answer questions about the process during the build; '
     'and a sample of real cases, including the awkward ones. The first two are the ones that stall projects, and '
     'without access to a sandbox a build cannot start, however clear the description.'),
    ('How is an automation project priced?',
     'Per scope, after the process is written down and the branches are known. The proposal states what is built, '
     'what stays manual, how failures are handled and one fixed price for that scope, so a change of scope is a '
     'conversation rather than a surprise invoice. There is no published rate card because the scope is what decides '
     'the work.'),
]

FAQ_SOLUTIONS = [
    ('How can a marketing agency automate client onboarding?',
     'Onboarding is a fixed sequence that usually lives in somebody\'s head: contract signed, access requested, '
     'brand assets collected, accounts created, kickoff scheduled, reporting set up. Built as a workflow, the signed '
     'contract is the trigger, the checklist becomes the workflow\'s branch logic, blocked steps notify the account '
     'owner, and the client sees one message listing what is still outstanding rather than five separate requests. '
     'What it will not fix is a checklist nobody agrees on, which is why writing it down is the first step. '
     '<a href="/services.html#workflows">Workflow automation</a>.'),
    ('What can be automated in a real estate business?',
     'The recurring parts: enquiries from portals, adverts and email landing in one place and being routed to the '
     'right agent, first follow-up going out within minutes whether or not anyone is free, document collection from '
     'a buyer or tenant chased on a schedule, and the CRM agreeing with the accounting system about who has paid. '
     'The judgement parts stay with people: pricing, negotiation and anything that commits the business. '
     '<a href="/services.html#leads">Lead management automation</a>.'),
    ('How do lead generation businesses automate qualification and delivery?',
     'Enquiries are scored against criteria that predict a good customer rather than a completed form, deduplicated '
     'on email and domain before anything is written, and routed to the buyer or the client with the reason for the '
     'score attached. Follow-up runs on a schedule with a defined number of attempts, so the third and fourth '
     'attempt actually happen. Disputes are easier to settle because the scoring reason and the delivery event are '
     'both on the record. <a href="/services.html#leads">The scoring model</a>.'),
    ('Can customer support be automated without damaging the experience?',
     'Yes, if the automation knows what it does not know. Messages are classified, answered from your own '
     'documentation only where the answer is unambiguous, and escalated with the full history where it is not, with '
     'a confidence threshold agreed before launch. The failure mode to avoid is a system that guesses confidently, '
     'which is why the threshold and the handoff are part of the scope rather than settings someone can loosen later '
     'without telling you. <a href="/services.html#support">AI customer support</a>.'),
]

FAQ_ABOUT = [
    ('Where do you work, and does location matter?',
     'Elite Bot Studios works remotely with companies in the United States, United Kingdom, Australia and Germany, '
     'and elsewhere when the work fits. There are no offices to visit in those countries and none are implied: the '
     'work is delivered in writing and in the tools you already use, so a different time zone costs a day in '
     'correspondence rather than a project. If overlap matters for your case, say so in the enquiry and the reply '
     'will account for it.'),
    ('How is access to our systems handled?',
     'With the narrowest access that works, inside accounts you own. Read-only where read-only is enough, scoped API '
     'credentials rather than shared passwords, and secrets held as environment variables rather than pasted into a '
     'workflow. At handover the documentation, the workflows and the credentials are yours, and the studio\'s access '
     'is removed, which is one of the four rules this studio does not bend.'),
    ('What will you not do?',
     'Four things. We will not automate a process that should be simplified or deleted instead. We will not build the '
     'larger system when the smallest one works. We will not let a failure be invisible or noisy. And we will not '
     'leave you dependent on us to run something you paid for. Everything else is a question of scope and price.'),
]


def home():
    body = render_home()
    page('AI automation agency for small business | Elite Bot Studios',
         'AI agents, workflow automation, lead management, support and CRM integrations for small and mid-sized '
         'businesses. Email first, fixed scope, handed over in accounts you own.',
         '/index.html', body, nodes=[faq_node(FAQ_HOME)], canonical='https://elitebotstudios.me/')


def render_home():
    problems = ''.join('''
          <li class="entry">
            <span class="n">%02d</span>
            <div>
              <h3 class="t">%s</h3>
              <p class="d">%s</p>
            </div>
            <p class="cost"><b>What it costs</b>%s</p>
          </li>''' % (i + 1, t, d, c) for i, (t, d, c) in enumerate(PROBLEMS))

    services = ''.join('''
          <li class="entry">
            <span class="n">%02d</span>
            <div>
              <h3 class="t"><a href="%s" style="text-decoration:none">%s</a></h3>
              <p class="d">%s</p>
            </div>
            <p class="cost"><b>Specification</b><a href="%s" style="color:inherit">Read the full entry →</a></p>
          </li>''' % (i + 1, href, name, desc, href) for i, (name, desc, href) in enumerate(SERVICES_INDEX))

    steps = ''.join('''
          <div class="thread-step">
            <span class="n">%s</span>
            <div>
              <h3 class="t">%s</h3>
              <p class="d">%s</p>
            </div>
          </div>''' % (when, title, text) for when, title, text in STEPS)

    return '''
    <section class="hero">
      <div class="hero-grid">
        <div>
          <p class="kicker">AI automation agency <span class="sep">·</span> US / UK / AU / DE</p>
          <h1 class="display">The work that repeats itself should not need a <em>person</em>.</h1>
          <p class="lede">We build automation for small and mid-sized companies: lead handling, follow-up, support
            replies, and the copying between your CRM, inbox and spreadsheets. We scope it, build it, test it against
            real cases, and hand it over in accounts you own.</p>
          <div class="hero-actions">
            <a class="btn btn--lg" href="/contact.html">Send an enquiry <span class="arw" aria-hidden="true">→</span></a>
            <a class="btn btn--line btn--lg" href="#what-we-build">See what we build</a>
          </div>
          <p class="hero-sub"><span>Email first, calls after an agreement</span><span>Fixed scope before any build</span></p>
        </div>
        <div class="hero-side">
          %s
        </div>
      </div>
      <dl class="titleblock">
        <div><dt>Engagements</dt><dd>Fixed scope and a price, agreed before any build starts</dd></div>
        <div><dt>Handover</dt><dd>Workflows, documentation and credentials in your accounts</dd></div>
        <div><dt>Written by default</dt><dd>Email first. A call only once a project is agreed</dd></div>
        <div><dt>Where</dt><dd>United States, United Kingdom, Australia, Germany. Remote by default</dd></div>
      </dl>
    </section>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">01 · Where the hours go</span>
        <p class="rail-note">None of these are technology problems. They are process problems that happen to be
          fixable with technology, which is why the first part of any project is writing the process down.</p>
      </div>
      <div>
        <div class="sect-head">
          <h2 class="h2">Five things we find in almost every business we talk to.</h2>
          <p class="lede">You will recognise at least two of them. They are also the five that pay for themselves
            fastest.</p>
        </div>
        <ol class="entries reveal">%s</ol>
      </div>
    </section>

    <section class="plate-ink">
      <div class="sect">
        <div class="rail">
          <span class="rail-num">02 · One enquiry, two ways</span>
          <p class="rail-note">The upper lane is what we usually find when a business describes its lead process. The
            lower lane is what we build. The form, the CRM and the person approving the reply do not change.</p>
        </div>
        <div>
          <h2 class="display" style="max-width:24ch;margin-bottom:30px">Same enquiry. Same team. Two different
            <em>weeks</em>.</h2>
          %s
        </div>
      </div>
    </section>

    <section class="sect" id="what-we-build">
      <div class="rail">
        <span class="rail-num">03 · What we build</span>
        <p class="rail-note">We are not a web agency and we do not resell software. Each engagement is a system that
          captures, decides, routes or reports, built in the tools your team already opens every morning.</p>
      </div>
      <div>
        <div class="sect-head">
          <h2 class="h2">Five services, and nothing outside them.</h2>
          <p class="lede">Each one is drawn and specified in full on the services page, including the parts that stay
            manual and the reasons why.</p>
        </div>
        <ul class="entries reveal">%s</ul>
      </div>
    </section>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">04 · How a project runs</span>
        <p class="rail-note">The first two steps exist so you can decide not to build anything. If the process is not
          worth automating, that is a cheaper answer and we will give it.</p>
      </div>
      <div>
        <div class="sect-head">
          <h2 class="h2">Four steps, and you can stop after any of them.</h2>
        </div>
        <div class="thread reveal">%s</div>
      </div>
    </section>

    <section class="plate-hatch">
      <div class="sect">
        <div class="rail">
          <span class="rail-num">05 · What exists so far</span>
          <p class="rail-note">There is no client wall on this site and no testimonial we have not earned. What there
            is: one system you can use in your browser today, and four written specifications.</p>
        </div>
        <div class="split split--12">
          <div>
            <h2 class="h2" style="margin-bottom:16px">One system that runs. Four that are still drawings.</h2>
            <p class="body">The lead qualification engine on the work page runs here, in your browser, with its
              scoring weights printed on the page and nothing sent to a server. The other four systems are published
              as specifications, written the way we would scope them for a client.</p>
            <p class="body">Each one says plainly what is built, what is a demonstration, and what a real build would
              add.</p>
            <div class="cta-row" style="margin-top:26px">
              <a class="btn" href="/work.html">Open the demonstration <span class="arw" aria-hidden="true">→</span></a>
            </div>
          </div>
          <div>
            <p class="stack-head">How we label things</p>
            <ul class="stacklist" style="list-style:none;padding:0;margin:0">
              <li><span class="state state--built">Working</span> &nbsp;Runs here, in your browser, today</li>
              <li><span class="state state--spec">Specification</span> &nbsp;Designed and published, not built</li>
              <li><span class="state state--none">Not claimed</span> &nbsp;Anything we cannot show evidence for</li>
            </ul>
            <p class="small" style="margin-top:16px">When this page has client work on it, it will say so, and the
              client will have agreed to it.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">06 · Working with us</span>
        <p class="rail-note">A studio this size is a deliberate choice: you talk to the person who scopes the work and
          the person who builds it.</p>
      </div>
      <div class="split split--wide-left">
        <div>
          <h2 class="h2" style="margin-bottom:18px">No account layer. No proposal written by somebody who will not
            be involved.</h2>
          <p class="body">Everything starts with one email, and the reply is a straight answer: whether automation is
            the right answer for your case, including when it is not. There is no calendar to pick from and no
            discovery call to sit through before anybody tells you anything useful.</p>
          <p class="body">If the answer is yes, the next document is a scope with a fixed price: what gets built, what
            stays manual, how failures are handled, and what you receive at handover.</p>
        </div>
        <div>
          <p class="stack-head">What every handover includes</p>
          <ul class="tick">
            <li>Written documentation of every branch, exception and failure path</li>
            <li>Credentials stored in your accounts, referenced as environment variables</li>
            <li>A recorded walkthrough of the live system</li>
            <li>The test cases we used, so you can re-run them after any change</li>
            <li>Thirty days of defect fixes after launch</li>
          </ul>
        </div>
      </div>
    </section>
''' % (fig('One enquiry, end to end',
             FIG_ONE_ENQUIRY,
             notes=['Anything can start the chain: a form, an advertisement, an email.',
                    'Five weights, published on this site, not hidden inside a model.',
                    'A person approves before anything leaves the building.'],
             draw=True,
             aria='Fig. 01'),
         problems, fig('The same enquiry, handled two ways', FIG_TWO_LANES, aria='Fig. 02', w=620),
         services, steps) + faq_block(FAQ_HOME, '07') + cta_band(idx='08 · Start here')


# --------------------------------------------------------------------------- #
# Services
# --------------------------------------------------------------------------- #
def _svc_rows(rows):
    return '<dl class="svc-rows">%s</dl>' % ''.join(
        '<div class="svc-row"><dt>%s</dt><dd>%s</dd></div>' % (k, v) for k, v in rows)


def _ticks(items):
    return '<ul class="tick">%s</ul>' % ''.join('<li>%s</li>' % i for i in items)


def _badges(items):
    return '<div class="badge-row">%s</div>' % ''.join('<span class="badge">%s</span>' % i for i in items)


def services():
    body = render_services()
    page('AI automation services: agents, n8n workflows, leads, CRM',
         'Five AI automation services, each documented the same way: the problem, how the build works, the systems it '
         'connects and the limits. n8n, Make, HubSpot and API work.',
         '/services.html', body, nodes=[faq_node(FAQ_SERVICES)])


def render_services():
    agent = '''
    <section class="svc" id="agents">
      <div class="svc-top">
        <span class="n">01 · Service</span>
        <span class="state state--spec">Built to scope, per client</span>
      </div>
      <div class="split split--12">
        <div>
          <h2 class="svc-title">AI agent development</h2>
          <p class="svc-lede">Scoped agents that do one job with defined tools and limits. Not a product, and we do
            not sell it as one.</p>
          %s
        </div>
        <div>
          %s
          <p class="small" style="margin-top:16px">The step that matters is at the top: the job and the sources it may
            read are fixed before the agent runs, not chosen by it. The dashed branch is the one that makes it usable
            inside a real business: below its confidence threshold it stops and asks.</p>
        </div>
      </div>
    </section>''' % (
        _svc_rows([
            ('The problem', 'Answering one customer question can mean five tabs: the CRM for the account, a shared '
                            'drive for the contract, email for the latest thread, a sheet for pricing, and a chat for '
                            'status. The information exists. Assembling it is the work.'),
            ('What we propose', 'An agent given one defined job, access to the sources that job needs, and explicit '
                                'limits on what it may do without a person. It gathers context, drafts or decides, and '
                                'logs why.'),
            ('How it works', 'The job is written down first. Sources are connected with the narrowest access that '
                             'works, read-only where read-only is enough. Escalation rules are agreed before the '
                             'build, so "when it is unsure" has a defined answer. Every run is logged: input, sources '
                             'used, output, and whether a person approved it.'),
            ('What changes', 'Research and first drafts stop occupying the working day. Answers cite the document '
                             'they came from instead of sounding confident. A record exists of what the agent decided, '
                             'and why.'),
            ('Tools', 'OpenAI or Anthropic API · n8n · HubSpot · Google Drive · Notion · Slack · internal APIs'),
            ('Related', 'Used most by <a href="/solutions.html#agencies">marketing agencies</a> and '
                        '<a href="/solutions.html#support">support teams</a> · see the '
                        '<a href="/work.html">the working demonstration</a>'),
        ]),
        fig('One agent run', FIG_AGENT_RUN, aria='Fig. 03', w=366))

    workflow = '''
    <section class="svc" id="workflows">
      <div class="svc-top">
        <span class="n">02 · Service</span>
        <span class="state state--spec">Delivered as a fixed scope</span>
      </div>
      <h2 class="svc-title" style="max-width:24ch">Business workflow automation</h2>
      <p class="svc-lede" style="max-width:56ch;margin-bottom:30px">The multi-step process between your apps,
        rebuilt with real error handling. Simple two-step automations are usually cheaper to do yourself, and we will
        say so.</p>
      %s
      <div class="split split--even" style="margin-top:32px">
        <div>%s</div>
        <div>%s</div>
      </div>
    </section>''' % (
        fig('The intake pipeline', FIG_PIPELINE, w=900,
            notes=['A malformed payload is rejected and a person is told, rather than creating a half-record.',
                   'Duplicate matching runs on email and domain before the CRM write.',
                   'Scoring uses criteria agreed with you, and records the reason for each score.',
                   'Follow-up is scheduled by the system with a defined number of attempts.'],
            aria='Fig. 04'),
        _svc_rows([
            ('The problem', 'A process that takes six manual steps across four apps, where step four is skipped '
                            'whenever the person who owns it is away. Nobody designed it. It accumulated.'),
            ('What we propose', 'The process is mapped step by step, then rebuilt in n8n or Make with explicit '
                                'branches, retries, and a named person notified when something needs a human.'),
        ]),
        _svc_rows([
            ('What changes', 'Hours returned each week, measured against the process you started with. The same '
                             'result whether one person is present or ten. Errors surface when they happen, not at '
                             'month end.'),
            ('Tools', 'n8n · Make · webhooks · REST and GraphQL APIs · Google Workspace · Slack · Airtable'),
            ('Related', 'Underpins <a href="/solutions.html#agencies">agency onboarding</a> and '
                        '<a href="/solutions.html#operations">small business operations</a> · '
                        '<a href="/work.html#spec-automated-follow-up">follow-up specification</a>'),
        ]))

    leads = '''
    <section class="svc" id="leads">
      <div class="svc-top">
        <span class="n">03 · Service</span>
        <span class="state state--built">Scoring model runs on this site</span>
      </div>
      <div class="split split--21">
        <div>
          <h2 class="svc-title">Lead management automation</h2>
          <p class="svc-lede">Capture, enrichment, scoring and routing, with follow-up that runs on schedule. The
            scoring model is live and you can test it. The capture-to-CRM pipeline around it is a build, not a
            download.</p>
        </div>
        <div>
          <p class="mono mono--faint">Test it</p>
          <p class="small" style="margin-top:6px">The same five weights are running on the work page. Change an input
            and the route changes with it.</p>
          <a class="btn btn--line btn--mono" style="margin-top:12px" href="/work.html">Open the demonstration</a>
        </div>
      </div>

      <div class="split split--even" style="margin-top:34px">
        <div>
          %s
          %s
        </div>
        <div>
          <p class="stack-head">Fig. 05 · the scoring model, in full</p>
          <div class="table-wrap">
            <table class="spec spec--plain spec--stack">
              <thead><tr><th scope="col">Signal</th><th scope="col">Weight</th><th scope="col">Why it is weighted that way</th></tr></thead>
              <tbody>
                <tr><th scope="row">Budget signal</th><td class="num" data-label="Weight">30</td><td data-label="Why">Whether money has been discussed and approved. Strongest predictor of a real project.</td></tr>
                <tr><th scope="row">Timeline</th><td class="num" data-label="Weight">25</td><td data-label="Why">A date beats an interest level. “This month” and “next year” are different leads.</td></tr>
                <tr><th scope="row">Service fit</th><td class="num" data-label="Weight">25</td><td data-label="Why">Whether the request is one of the five things we build. Adjacent work scores lower; it is not rejected.</td></tr>
                <tr><th scope="row">Company size</th><td class="num" data-label="Weight">12</td><td data-label="Why">Enough people that a saved hour a week means something, without layers of approval.</td></tr>
                <tr><th scope="row">Source quality</th><td class="num" data-label="Weight">8</td><td data-label="Why">A referral is worth more attention than a cold list. Weighted lowest because it is the easiest signal to fake.</td></tr>
                <tr><th scope="row">Total</th><td class="num num--total">100</td><td data-label="Why">The weights are published because a score nobody can inspect is a score nobody should act on.</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>''' % (
        _svc_rows([
            ('The problem', 'Enquiries arrive through a form, a direct message, an email and a phone call. One is '
                            'answered in ten minutes, another in two days, a third never. At the top the pipeline '
                            'looks healthy. At the bottom it leaks.'),
            ('What we propose', 'Every enquiry lands in one place, is enriched and scored against criteria that '
                                'predict a good customer rather than a completed form, and is routed with a follow-up '
                                'schedule that runs whether or not anyone remembers.'),
        ]),
        _svc_rows([
            ('How it works', 'Capture from every channel into a single intake point. Automatic enrichment: company, '
                             'source, size. Scoring against agreed criteria with the reason recorded on the record. '
                             'Routing to an owner, a CRM stage and a follow-up sequence. Human handoff the moment the '
                             'system is uncertain.'),
            ('What changes', 'First reply measured in minutes rather than days. Sales attention spent on the leads '
                             'that are worth it. The third and fourth follow-up actually happen.'),
            ('Tools', 'HubSpot · Pipedrive · Google Sheets · Gmail and Outlook · Twilio · web forms'),
            ('Related', 'Written for <a href="/solutions.html#real-estate">real estate</a> and '
                        '<a href="/solutions.html#lead-generation">lead generation</a> teams · '
                        '<a href="/work.html#spec-crm-lead-management">CRM lead specification</a>'),
        ]))

    support = '''
    <section class="svc" id="support">
      <div class="svc-top">
        <span class="n">04 · Service</span>
        <span class="state state--spec">Implemented per client</span>
      </div>
      <div class="split split--12">
        <div>
          %s
        </div>
        <div>
          <h2 class="svc-title">AI customer support</h2>
          <p class="svc-lede">Classification, documentation-grounded replies, and a clean handoff to a person. We do
            not claim an untested support bot is ready to switch on.</p>
          %s
        </div>
      </div>
    </section>''' % (
        fig('How a message is handled', FIG_SUPPORT, w=380, aria='Fig. 06'),
        _svc_rows([
            ('The problem', 'The support inbox grows with the customer base, so the answer to volume is always '
                            'another hire, and customers still wait overnight for an answer you have given a hundred '
                            'times.'),
            ('What we propose', 'Inbound messages are classified, answered from your own documentation where the '
                                'answer is clear, and escalated with the full history where it is not. A person stays '
                                'in charge of anything that carries risk.'),
            ('What changes', 'A first response within minutes, including outside office hours. The team spends the '
                             'day on conversations that need judgement. An increase in volume does not automatically '
                             'mean another hire.'),
            ('Tools', 'Gmail and Outlook · Zendesk · helpdesk APIs · help-centre content · Slack · CRM records'),
            ('Related', 'Built for <a href="/solutions.html#support">support desks</a> and '
                        '<a href="/solutions.html#operations">operations teams</a> · '
                        '<a href="/work.html#spec-support-triage-assistant">triage specification</a>'),
        ]))

    integrations = '''
    <section class="svc" id="integrations">
      <div class="svc-top">
        <span class="n">05 · Service</span>
        <span class="state state--spec">Delivered as a fixed scope</span>
      </div>
      <h2 class="svc-title" style="max-width:26ch">CRM and business integrations</h2>
      <p class="svc-lede" style="max-width:58ch">One system of record per entity, enforced by integration rather than
        by policy. Field mapping and conflict rules are agreed before any data moves.</p>
      <div style="margin-top:30px">%s</div>
      <div class="split split--even" style="margin-top:30px">
        <div>%s</div>
        <div>
          <p class="stack-head">Fig. 07 · who owns which record</p>
          <div class="table-wrap">
            <table class="spec spec--plain spec--stack">
              <thead><tr><th scope="col">Record</th><th scope="col">Owns</th><th scope="col">Why</th></tr></thead>
              <tbody>
                <tr><th scope="row">Enquiries</th><td data-label="Owns">Lead, company, deal</td><td data-label="Why">The CRM. Nothing else is the source of truth for a person or an opportunity.</td></tr>
                <tr><th scope="row">Money</th><td data-label="Owns">Invoice, payment</td><td data-label="Why">Accounting, usually Xero or QuickBooks. The CRM records the value, not the invoice.</td></tr>
                <tr><th scope="row">Work in progress</th><td data-label="Owns">Task, ticket</td><td data-label="Why">The project or helpdesk tool. Completion is never tracked in a sheet.</td></tr>
                <tr><th scope="row">Reporting</th><td data-label="Owns">Read-only</td><td data-label="Why">Sheets or a dashboard, fed by the systems above and never typed into.</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>''' % (
        fig('The hub, drawn', FIG_HUB, w=620, aria='Fig. 08'),
        _svc_rows([
            ('The problem', 'The CRM says one thing, the spreadsheet another, and the invoice a third. Every report '
                            'starts with an argument about which number is correct.'),
            ('What we propose', 'For each kind of record, one system is chosen as the owner. Everything else reads '
                                'from it or writes through it, and every change is logged.'),
            ('How it works', 'We audit where each record is created today and who believes they own it. One system of '
                             'record is agreed per entity. Sync is bidirectional only where it must be, with conflict '
                             'rules defined in advance. Deduplication and validation run on write, not in a monthly '
                             'cleanup.'),
            ('Tools', 'HubSpot · Google Sheets · Gmail · Airtable · Stripe · Xero and QuickBooks · custom APIs'),
            ('Related', 'Usually scoped with <a href="/services.html#leads">lead management</a> · '
                        '<a href="/solutions.html#real-estate">real estate</a> and '
                        '<a href="/solutions.html#operations">operations</a> · '
                        '<a href="/work.html#spec-invoice-reconciliation">reconciliation specification</a>'),
        ]))

    head = '''
    <div class="sheet-head">
      <p class="kicker">AI automation services <span class="sep">·</span> five, and no others</p>
      <h1 class="display">What we build, and what a build actually <em>involves</em>.</h1>
      <p class="lede">Each service below is written the same way: the problem we find it solving, what we propose, how
        the automation is put together, what usually changes once it runs, and the tools involved. Where something is
        built to scope rather than available as a product, it says so.</p>
      <div class="cta-row" style="margin-top:26px">
        <a class="btn" href="/contact.html">Send an enquiry <span class="arw" aria-hidden="true">→</span></a>
        <a class="btn btn--line" href="/work.html">See the demonstration</a>
      </div>
    </div>
    <div class="index-strip">
      <div class="sect sect--tight">
        <div class="rail"><span class="rail-num">Index</span></div>
        <ol class="index">
          <li><span class="n">01</span><a href="#agents" style="text-decoration:none">AI agent development</a><span class="m">Built to scope</span></li>
          <li><span class="n">02</span><a href="#workflows" style="text-decoration:none">Business workflow automation</a><span class="m">Fixed scope</span></li>
          <li><span class="n">03</span><a href="#leads" style="text-decoration:none">Lead management automation</a><span class="m">Model running</span></li>
          <li><span class="n">04</span><a href="#support" style="text-decoration:none">AI customer support</a><span class="m">Per client</span></li>
          <li><span class="n">05</span><a href="#integrations" style="text-decoration:none">CRM and business integrations</a><span class="m">Fixed scope</span></li>
        </ol>
      </div>
    </div>'''

    close = cta_band(
        title='Not sure which of these you need?',
        text='Most people are not, and that is a reasonable place to start. Describe the process that annoys you most '
             'and we will tell you which service it falls under, or whether it needs one at all.',
        primary=('/contact.html', 'Describe your process'),
        secondary=('/solutions.html', 'Browse by industry'),
        idx='08 · Next')

    return (head + agent + workflow + leads + support + integrations
            + faq_block(FAQ_SERVICES, '07', 'Questions about how a build actually works.')
            + close)


# --------------------------------------------------------------------------- #
# Solutions
# --------------------------------------------------------------------------- #
SECTORS = [
    ('Real estate', '#real-estate',
     ['HubSpot', 'Google Calendar', 'Gmail', 'Web forms', 'Portal inboxes'],
     'An enquiry that arrives at twenty to ten on a Saturday night and is answered on Monday morning is usually an '
     'enquiry that has already spoken to another agent. The viewing schedule, meanwhile, lives in somebody\'s inbox '
     'and gets rebuilt by hand every week.',
     [('Enquiry', 'Portal or website'), ('Qualify', 'Budget, area, timeline'), ('Match', 'Against real availability'),
      ('Confirm', 'Sent automatically'), ('Follow up', 'Scheduled, not remembered')],
     ['Website and portal enquiries captured into one pipeline within seconds, evenings included',
      'Budget, area, timeline and position qualified before an agent spends time on the phone',
      'Viewing requests matched against real availability, with confirmation sent automatically',
      'Applicants who are not ready yet kept warm on a schedule instead of a note to self'],
     'It will not tell you whether a property is priced correctly, and it will not replace the conversation that '
     'closes a sale. It removes the administration around both.'),
    ('Marketing agencies', '#agencies',
     ['n8n', 'Make', 'Google Sheets', 'Slack', 'Meta and Google Ads APIs', 'HubSpot'],
     'Agency revenue and agency admin grow at the same rate. Onboarding, reporting and client requests all arrive '
     'faster as clients are added, which is why margin stays flat however many accounts you win.',
     [('Proposal', 'Signed'), ('Kick-off', 'Board configured'), ('Reporting', 'Assembled on schedule'),
      ('Requests', 'One intake'), ('Approvals', 'Status visible')],
     ['Client onboarding from signed proposal to configured project board without re-typing anything',
      'Campaign reporting assembled on schedule from each ad and analytics platform',
      'Creative request intake, routing and approval status in one place',
      'Lead handling for your own pipeline, and for clients who hand it to you'],
     'It will not fix a reporting definition the client disagrees with. Agree what a lead is before automating the '
     'count.'),
    ('Lead generation', '#lead-generation',
     ['Webhooks', 'HubSpot', 'Pipedrive', 'Google Sheets', 'Twilio', 'Gmail'],
     'The cost per lead gets measured carefully. What happens after the form is filled usually does not: response '
     'times, number of attempts, and how many leads were actually contacted are rarely recorded.',
     [('Capture', 'Every channel'), ('Attribute', 'Source kept'), ('Score', 'Published weights'),
      ('Route', 'Owner + cadence'), ('Suppress', 'No double contact')],
     ['Multi-channel capture into one intake, with source attribution preserved to the CRM record',
      'Scoring against criteria that correlate with closed revenue rather than form completion',
      'Immediate routing to an owner with a follow-up cadence attached',
      'Deduplication and suppression so nobody receives the same sequence twice'],
     'Automation improves response time and consistency. It does not create demand, and a slow offer will still be '
     'slow.'),
    ('Customer support', '#support',
     ['Gmail', 'Outlook', 'Zendesk', 'Help-centre content', 'Slack', 'CRM records'],
     'Response time is what customers complain about, and it degrades exactly when volume spikes, which is also the '
     'moment a customer is most likely to leave.',
     [('Arrive', 'Any channel'), ('Classify', 'Intent, urgency'), ('Answer', 'From your docs'),
      ('Hold', 'If consequential'), ('Escalate', 'With history')],
     ['Inbound tickets classified by intent, product area and urgency',
      'Replies drafted from your documentation with the source attached for review',
      'Automatic answers only where confidence is high and the consequence is small',
      'Escalation to a person with the full thread and history attached'],
     'It cannot answer what is not written down. If your documentation is thin, the first deliverable is the '
     'documentation, not the bot.'),
    ('Small business operations', '#operations',
     ['Google Workspace', 'Xero and QuickBooks', 'Stripe', 'Airtable', 'n8n', 'Outlook Calendar'],
     'In a business under about thirty people, the owner is the integration layer. Quotes, invoices, scheduling and '
     'stock all pass through one desk, and the business pauses when that desk is empty.',
     [('Quote', 'From a template'), ('Invoice', 'On completion'), ('Reconcile', 'Against payments'),
      ('Remind', 'Without a phone call'), ('Report', 'Weekly, assembled')],
     ['Quotes and proposals generated from a template with the correct pricing applied',
      'Invoices raised from completed work and reconciled against payments received',
      'Scheduling, reminders and rescheduling handled without anybody phoning',
      'A weekly operating summary assembled and sent without anybody building it'],
     'It will not turn a business with no process into one with a process. If there is no consistent way of doing the '
     'work today, we write that down first.'),
]


def solutions():
    body = render_solutions()
    page('Automation by industry: agencies, real estate, lead gen',
         'How the five services apply to marketing agencies, real estate, lead generation and small business '
         'operations, and the process that burns the most hours in each.',
         '/solutions.html', body, nodes=[faq_node(FAQ_SOLUTIONS)])


def render_solutions():
    blocks = []
    for i, (name, anchor, stack, lede, flow, automate, limit) in enumerate(SECTORS):
        flow_strip = '<div class="flow reveal"><ol>%s</ol></div>' % ''.join(
            '<li><b>%02d</b>%s</li>' % (j + 1, '%s<br><span style="color:var(--faint);font-family:var(--mono);'
                                                 'font-size:10px;letter-spacing:.1em;text-transform:uppercase">%s</span>'
                                        % (step, sub)) for j, (step, sub) in enumerate(flow)
            if True)
        # Alternate the composition so no two sectors are laid out the same way.
        if i == 0:
            layout = '''
      <div style="margin-top:24px">%s</div>
      <div class="split split--even" style="margin-top:24px">
        <div><p class="stack-head">What we automate here</p>%s</div>
        <div><p class="stack-head">Typical stack</p><ul class="stacklist">%s</ul></div>
      </div>''' % (flow_strip, _ticks(automate), ''.join('<li>%s</li>' % s for s in stack))
        elif i == 1:
            layout = '''
      <div class="split split--even" style="margin-top:24px">
        <div><p class="stack-head">What we automate here</p>%s</div>
        <div><p class="stack-head">Typical stack</p><ul class="stacklist">%s</ul></div>
      </div>
      <p class="stack-head" style="margin-top:26px">The workflow, left to right</p>
      <div style="margin-top:8px">%s</div>''' % (_ticks(automate), ''.join('<li>%s</li>' % s for s in stack), flow_strip)
        elif i == 2:
            layout = '''
      <div style="margin-top:26px">%s</div>
      <div class="split split--even" style="margin-top:24px">
        <div><p class="stack-head">What we automate here</p>%s</div>
        <div><p class="stack-head">Typical stack</p><ul class="stacklist">%s</ul></div>
      </div>''' % (flow_strip, _ticks(automate), ''.join('<li>%s</li>' % s for s in stack))
        elif i == 3:
            layout = '''
      <div style="margin-top:24px">%s</div>
      <div class="split split--21" style="margin-top:24px">
        <div><p class="stack-head">What we automate here</p>%s</div>
        <div><p class="stack-head">Typical stack</p><ul class="stacklist">%s</ul></div>
      </div>''' % (flow_strip, _ticks(automate), ''.join('<li>%s</li>' % s for s in stack))
        else:
            layout = '''
      <div style="margin-top:24px"><p class="stack-head">What we automate here</p>
        <div class="split split--even"><div>%s</div><div>%s</div></div></div>
      <div style="margin-top:24px">%s</div>
      <p class="stack-head" style="margin-top:22px">Typical stack</p>
      <ul class="stacklist" style="columns:2;column-gap:32px">%s</ul>''' % (
                _ticks(automate[:2]), _ticks(automate[2:]), flow_strip,
                ''.join('<li>%s</li>' % s for s in stack))

        blocks.append('''
    <section class="sector" id="%s">
      <div class="sector-top"><span class="n">%02d · Sector</span></div>
      <h2 class="sector-title">%s</h2>
      <p class="sector-lede">%s</p>
      %s
      <p class="limit"><b>What this does not fix</b>%s</p>
      <a class="link-arrow" href="/contact.html">Talk about this workflow <span aria-hidden="true">→</span></a>
    </section>''' % (anchor.lstrip('#'), i + 1, name, lede, layout, limit))

    head = '''
    <div class="sheet-head">
      <p class="kicker">Solutions <span class="sep">·</span> by kind of business</p>
      <h1 class="display">The technology does not change much between industries. What it costs to get wrong
        <em>does</em>.</h1>
      <p class="lede">What changes by sector is which process burns the most hours, who has to touch it, and what a
        mistake costs. Below is how the same five services look in the five kinds of business we speak to most.</p>
    </div>''' + ''.join(blocks) + faq_block(FAQ_SOLUTIONS, '06', 'Questions by kind of business.') + cta_band(
        title='Your sector not listed?',
        text='If the work is repetitive and follows rules, the principles carry over. Describe the process and we will '
             'tell you whether we have seen it before.',
        primary=('/contact.html', 'Send an enquiry'),
        secondary=('/services.html', 'Read the services'),
        idx='07 · Next')
    return head
