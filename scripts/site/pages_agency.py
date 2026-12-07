# -*- coding: utf-8 -*-
"""Page bodies: home, services, solutions.

Copy rules enforced here and checked by scripts/audit_site.py:
  * no invented clients, logos, testimonials, figures or certifications
  * no claim that something is live unless it is implemented and tested
  * plain business English: no "revolutionary / cutting-edge / next-generation /
    limitless / game-changing / seamless / unlock / supercharge"
  * every CTA describes what the visitor can actually do
"""
from build import page, EMAIL

# --------------------------------------------------------------------------- #
# Diagrams.
#
# Everything here is drawn as SVG in the page, not sourced as an image, so it
# stays sharp, prints, and can be read by a screen reader. Numbered badges
# correspond to the <ol class="notes"> list printed beside each figure.
# --------------------------------------------------------------------------- #

# Hero figure: the same enquiry handled two ways.
FIG_ENQUIRY = '''
<svg viewBox="0 0 400 304" role="img" aria-label="One enquiry handled manually, and handled by an automated pipeline">
  <desc>Two lanes. Today: the enquiry is read by hand, pasted into a spreadsheet, entered in the CRM, and the
  follow-up depends on someone remembering. With a system: a webhook fires, the lead is enriched and scored, written
  to the CRM with an owner assigned, and a reply is drafted for a person to approve.</desc>
  <defs>
    <marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#5F5B53"/>
    </marker>
    <marker id="arGold" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#C9A227"/>
    </marker>
  </defs>

  <text x="0" y="12" fill="#8E8A81" font-family="ui-monospace, Menlo, monospace" font-size="8.5" letter-spacing="1.2">TODAY | FIVE HAND-OFFS</text>

  <g stroke="#3A3A40" fill="#121213">
    <rect x="2" y="24" width="94" height="28"/>
    <rect x="100" y="24" width="94" height="28"/>
    <rect x="198" y="24" width="94" height="28"/>
    <rect x="296" y="24" width="94" height="28"/>
  </g>
  <g fill="#A8A39A" font-family="ui-monospace, Menlo, monospace" font-size="10" text-anchor="middle">
    <text x="49" y="42">enquiry</text>
    <text x="147" y="42">read by hand</text>
    <text x="245" y="42">sheet</text>
    <text x="343" y="42">CRM</text>
  </g>
  <g stroke="#5F5B53" stroke-width="1">
    <line x1="96" y1="38" x2="106" y2="38" marker-end="url(#ar)"/>
    <line x1="194" y1="38" x2="206" y2="38" marker-end="url(#ar)"/>
    <line x1="292" y1="38" x2="304" y2="38" marker-end="url(#ar)"/>
  </g>

  <path d="M343 58 Q343 78 245 78 Q49 78 49 58" fill="none" stroke="#5F5B53" stroke-width="1" stroke-dasharray="3 4" marker-end="url(#ar)"/>
  <text x="200" y="94" fill="#8E8A81" font-family="Georgia, serif" font-style="italic" font-size="10" text-anchor="middle">the follow-up, when somebody remembers</text>

  <text x="0" y="130" fill="#C9A227" font-family="ui-monospace, Menlo, monospace" font-size="8.5" letter-spacing="1.2">WITH A SYSTEM | ONE HAND-OFF</text>

  <g stroke="#4A4636" fill="#16160F">
    <rect x="2" y="142" width="94" height="28"/>
    <rect x="100" y="142" width="94" height="28"/>
    <rect x="198" y="142" width="94" height="28"/>
    <rect x="296" y="142" width="94" height="28"/>
  </g>
  <g fill="#F2EFE8" font-family="ui-monospace, Menlo, monospace" font-size="10" text-anchor="middle">
    <text x="49" y="160">webhook</text>
    <text x="147" y="160">enrich, score</text>
    <text x="245" y="160">CRM + owner</text>
    <text x="343" y="160">reply drafted</text>
  </g>
  <g stroke="#C9A227" stroke-width="1">
    <line x1="96" y1="156" x2="106" y2="156" marker-end="url(#arGold)"/>
    <line x1="194" y1="156" x2="206" y2="156" marker-end="url(#arGold)"/>
    <line x1="292" y1="156" x2="306" y2="156" marker-end="url(#arGold)"/>
  </g>

  <line x1="4" y1="52" x2="4" y2="142" stroke="#3A3A40" stroke-width="1" stroke-dasharray="3 4"/>
  <text x="200" y="192" fill="#8E8A81" font-family="Georgia, serif" font-style="italic" font-size="10" text-anchor="middle">the same enquiry, the same form, the same person approving</text>

  <line x1="0" y1="206" x2="400" y2="206" stroke="#26262B"/>
  <line x1="0" y1="268" x2="400" y2="268" stroke="#26262B"/>
  <g font-family="ui-monospace, Menlo, monospace" font-size="9.5">
    <text x="0" y="226" fill="#8E8A81">first reply</text>
    <text x="120" y="226" fill="#A8A39A">hours, or days</text>
    <text x="0" y="248" fill="#8E8A81">first reply</text>
    <text x="120" y="248" fill="#C9A227">seconds, still approved by a person</text>
    <text x="0" y="288" fill="#8E8A81">records created</text>
    <text x="120" y="288" fill="#A8A39A">one, if nobody forgets</text>
  </g>
</svg>
'''

# Services 02: the pipeline we build, with its failure branches drawn in.
FIG_PIPELINE = '''
<svg viewBox="0 0 520 400" role="img" aria-label="Lead intake pipeline with its failure branches">
  <desc>A lead arrives from a form, ad or portal. It is validated, enriched, matched against existing records,
  scored, written to the CRM with an owner, and a follow-up is scheduled. Invalid payloads and duplicates branch off
  to their own handling instead of being dropped.</desc>
  <defs>
    <marker id="par" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#5F5B53"/>
    </marker>
    <marker id="parGold" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#C9A227"/>
    </marker>
  </defs>

  <g fill="#121213" stroke="#3A3A40">
    <rect x="140" y="8" width="196" height="30"/>
    <rect x="140" y="66" width="196" height="30"/>
    <rect x="140" y="124" width="196" height="30"/>
    <rect x="140" y="182" width="196" height="30"/>
    <rect x="140" y="240" width="196" height="30"/>
    <rect x="140" y="298" width="196" height="30"/>
    <rect x="140" y="356" width="196" height="30"/>
  </g>
  <g fill="#F2EFE8" font-family="ui-monospace, Menlo, monospace" font-size="10">
    <text x="156" y="27">form · ad · portal</text>
    <text x="156" y="85">validate + normalise</text>
    <text x="156" y="143">enrich: company, source</text>
    <text x="156" y="201">match existing records</text>
    <text x="156" y="259">score against criteria</text>
    <text x="156" y="317">CRM record + owner</text>
    <text x="156" y="375">follow-up scheduled</text>
  </g>
  <g stroke="#C9A227" stroke-width="1">
    <line x1="238" y1="38" x2="238" y2="63" marker-end="url(#parGold)"/>
    <line x1="238" y1="96" x2="238" y2="121" marker-end="url(#parGold)"/>
    <line x1="238" y1="154" x2="238" y2="179" marker-end="url(#parGold)"/>
    <line x1="238" y1="212" x2="238" y2="237" marker-end="url(#parGold)"/>
    <line x1="238" y1="270" x2="238" y2="295" marker-end="url(#parGold)"/>
    <line x1="238" y1="328" x2="238" y2="353" marker-end="url(#parGold)"/>
  </g>

  <g stroke="#5F5B53" stroke-dasharray="3 4" fill="none">
    <path d="M336 81 H416" marker-end="url(#par)"/>
    <path d="M336 197 H416" marker-end="url(#par)"/>
  </g>
  <g fill="#8E8A81" font-family="ui-monospace, Menlo, monospace" font-size="8.5">
    <rect x="416" y="66" width="100" height="30" fill="#0E0E10" stroke="#3A3A40"/>
    <text x="424" y="84">reject + alert</text>
    <rect x="416" y="182" width="100" height="30" fill="#0E0E10" stroke="#3A3A40"/>
    <text x="424" y="200">merge, no re-add</text>
  </g>

  <g font-family="ui-monospace, Menlo, monospace" font-size="9" fill="#C9A227">
    <circle cx="126" cy="81" r="9" fill="none" stroke="#C9A227" stroke-opacity=".45"/>
    <text x="122.5" y="84.5">1</text>
    <circle cx="126" cy="197" r="9" fill="none" stroke="#C9A227" stroke-opacity=".45"/>
    <text x="122.5" y="200.5">2</text>
    <circle cx="126" cy="255" r="9" fill="none" stroke="#C9A227" stroke-opacity=".45"/>
    <text x="122.5" y="258.5">3</text>
    <circle cx="126" cy="371" r="9" fill="none" stroke="#C9A227" stroke-opacity=".45"/>
    <text x="122.5" y="374.5">4</text>
  </g>
</svg>
'''

# Services 01: what a single agent run looks like, including where a person stops it.
FIG_AGENT = '''
<svg viewBox="0 0 400 176" role="img" aria-label="One agent run, from job definition to a logged outcome">
  <desc>The job and its permitted sources are defined first. The agent retrieves from those sources, drafts or
  decides, and acts only within the limits set at the start. Anything above its confidence threshold is held for a
  person to approve before it acts. Every run is logged with the sources it used and whether a person approved it.</desc>
  <defs>
    <marker id="aar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#C9A227"/>
    </marker>
    <marker id="aarDim" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#5F5B53"/>
    </marker>
  </defs>

  <g fill="#121213" stroke="#3A3A40">
    <rect x="2" y="14" width="92" height="28"/>
    <rect x="106" y="14" width="88" height="28"/>
    <rect x="206" y="14" width="88" height="28"/>
    <rect x="306" y="14" width="92" height="28"/>
  </g>
  <g fill="#F2EFE8" font-family="ui-monospace, Menlo, monospace" font-size="9.5">
    <text x="12" y="32">job + sources</text>
    <text x="116" y="32">retrieve</text>
    <text x="216" y="32">draft, decide</text>
    <text x="316" y="32">act in limits</text>
  </g>
  <g stroke="#C9A227" stroke-width="1">
    <line x1="94" y1="28" x2="102" y2="28" marker-end="url(#aar)"/>
    <line x1="194" y1="28" x2="202" y2="28" marker-end="url(#aar)"/>
    <line x1="294" y1="28" x2="302" y2="28" marker-end="url(#aar)"/>
  </g>

  <path d="M250 42 V70" fill="none" stroke="#5F5B53" stroke-width="1" stroke-dasharray="3 4" marker-end="url(#aarDim)"/>
  <rect x="206" y="70" width="152" height="26" fill="#0E0E10" stroke="#3A3A40"/>
  <text x="218" y="87" fill="#A8A39A" font-family="ui-monospace, Menlo, monospace" font-size="9.5">held for a person</text>
  <path d="M358 83 H376 V44" fill="none" stroke="#5F5B53" stroke-width="1" stroke-dasharray="3 4" marker-end="url(#aarDim)"/>
  <text x="256" y="112" fill="#8E8A81" font-family="Georgia, serif" font-style="italic" font-size="9.5">above its threshold it stops and asks</text>

  <line x1="0" y1="130" x2="400" y2="130" stroke="#26262B"/>
  <text x="0" y="150" fill="#8E8A81" font-family="ui-monospace, Menlo, monospace" font-size="9">logged: input · sources used · output · who approved it</text>
  <text x="0" y="168" fill="#C9A227" font-family="ui-monospace, Menlo, monospace" font-size="9">read-only where read-only is enough</text>
</svg>
'''

ICONS = {}

SERVICE_CARDS = [
    ('agents', 'AI agent development'),
    ('workflows', 'Business workflow automation'),
    ('leads', 'Lead management automation'),
    ('support', 'AI customer support'),
    ('integrations', 'CRM and business integrations'),
]

PROBLEMS = [
    ('The second follow-up never gets sent.',
     'Most teams send the first reply reliably and the third one almost never. The pipeline looks healthy at the top '
     'and leaks quietly at the bottom, and nobody can say exactly where because there is no record of the attempt.',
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
     'Someone exports three CSVs on a Friday afternoon, pastes them together and fixes the formatting. It is out of '
     'date by Monday, and it stops completely when that person is away.',
     'Decisions made on numbers nobody quite trusts.'),
    ('The process lives in one person.',
     'The workflow only exists in the head of whoever set it up. When they take a fortnight off, the automation '
     'goes with them, and so does the workaround.',
     'A business that cannot run without one person present.'),
]

PROCESS = [
    ('Week 1', 'Map what happens today',
     'We watch the process run: the tools, the handoffs, the exceptions, and the parts that only work because '
     'somebody checks at the right moment.',
     'A written process map with every step and exception'),
    ('Week 1–2', 'Agree the scope',
     'You get a short document: what will be automated, what will stay manual and why, what it touches, how failures '
     'are handled, and a fixed price.',
     'A priced scope you can approve, reject or take elsewhere'),
    ('Week 2–4', 'Build and test it',
     'The system is built in your accounts, then run against real historical cases, including the awkward ones, '
     'before it touches live work.',
     'A working system plus the test cases used to check it'),
    ('Handover', 'Document and hand over',
     'A walkthrough, written documentation of every branch, and the workflow exported into an account you control. '
     'Defect fixes for 30 days after launch.',
     'Documentation, an export, and a recorded walkthrough')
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
     'fallback so the work still gets done. You also get 30 days of defect fixes after launch. If you want ongoing '
     'monitoring after that, it is a separate arrangement, not something bundled in quietly.'),
    ('Do you work outside the US, UK, Australia and Germany?',
     'Those are where most of our conversations happen because the time-zone overlap makes calls practical, but the '
     'work is remote and written by default. Enquiries from anywhere are answered the same way.'),
]


# --------------------------------------------------------------------------- #
# Shared fragments
# --------------------------------------------------------------------------- #
def cta_band(title='Which process is costing you the most hours?',
             text='Tell us how it runs today. We will tell you what is worth automating, what is not, and what it '
                  'would take.',
             primary=('/book-call.html', 'Request a discovery call'),
             secondary=('/contact.html', 'Send an enquiry')):
    return '''
    <section class="cta">
      <div class="wrap cta-inner">
        <div class="reveal">
          <h2>{title}</h2>
          <p>{text}</p>
        </div>
        <div class="cta-actions reveal">
          <a class="btn btn-gold btn-lg" href="{ph}">{pl}</a>
          <a class="btn btn-outline btn-lg" href="{sh}">{sl}</a>
        </div>
      </div>
    </section>'''.format(title=title, text=text, ph=primary[0], pl=primary[1], sh=secondary[0], sl=secondary[1])


def faq_block(items, idx='06', title='Questions worth asking before you automate anything.'):
    rows = ''.join(
        '<details{open_attr}><summary>{q}</summary><div class="faq-body">{a}</div></details>'.format(
            q=q, a=a, open_attr=' open' if i == 0 else '')
        for i, (q, a) in enumerate(items))
    return '''
      <p class="slabel">{idx} <span>{title}</span></p>
      <div class="faq reveal">{rows}</div>'''.format(idx=idx, title=title, rows=rows)


def faq_schema(items):
    import json
    return json.dumps({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q,
                        'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]
    }, indent=2)


# --------------------------------------------------------------------------- #
# Home
# --------------------------------------------------------------------------- #
def home():
    problems = ''.join(
        '<li><span class="n">0%d</span><div><h3>%s</h3><p>%s</p></div>'
        '<div class="aside-note"><b>What it costs</b>%s</div></li>' % (i + 1, h, p, cost)
        for i, (h, p, cost) in enumerate(PROBLEMS))

    index = ''.join(
        '<li><a href="/services.html#%s"><span class="n">0%d</span><span class="t">%s</span>'
        '<span class="d">%s</span><span class="a" aria-hidden="true">&rarr;</span></a></li>' % (anchor, i + 1, title, desc)
        for i, (anchor, title, desc) in enumerate([
            ('agents', 'AI agent development',
             'A defined job, the sources it needs, and limits on what it may do alone. Used for research, triage, '
             'drafting and lookups rather than as a chat widget.'),
            ('workflows', 'Business workflow automation',
             'The multi-step copying between your apps, rebuilt in n8n or Make with real error handling and a human '
             'fallback where the decision matters.'),
            ('leads', 'Lead management automation',
             'Enquiries captured from every channel, enriched, scored against criteria agreed with you, then routed '
             'with a follow-up schedule attached.'),
            ('support', 'AI customer support',
             'Inbound questions classified and answered from your own documentation, with escalation to a person the '
             'moment the answer stops being obvious.'),
            ('integrations', 'CRM and business integrations',
             'One system of record per entity, enforced by integration rather than by policy, with deduplication and '
             'a change log.'),
        ]))

    timeline = ''.join(
        '<div><p class="when">%s</p><h3>%s</h3><p>%s</p>'
        '<p class="deliverable"><b>You get</b><br />%s</p></div>' % row
        for row in PROCESS)

    body = '''
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <p class="hero-kicker">Elite Bot Studios &middot; Automation studio</p>
          <h1>The work that repeats itself should not need a person.</h1>
          <p class="hero-lede">We build automation for small and mid-sized companies: lead handling, follow-up,
          support replies, and the copying between your CRM, inbox and spreadsheets. We scope it, build it, test it
          against real cases, and hand it over in accounts you own.</p>
          <div class="hero-actions">
            <a class="btn btn-gold btn-lg" href="/book-call.html">Request a discovery call</a>
            <a class="btn btn-outline btn-lg" href="/services.html">Read how the systems work</a>
          </div>
          <div class="hero-facts">
            <div><b>Engagements</b>Fixed scope and a price, agreed before any build starts.</div>
            <div><b>Handover</b>Workflows, documentation and credentials in your accounts.</div>
            <div><b>Where</b>United States, United Kingdom, Australia, Germany. Remote by default.</div>
          </div>
        </div>
        <figure class="figure">
          <div class="figure-head">
            <span class="figure-title">One enquiry, two ways</span>
            <span class="figure-note">fig. 01</span>
          </div>
          {fig}
          <figcaption>The upper lane is what we usually find when a business describes its lead process. The lower
          lane is what we build. The form, the CRM and the person approving the reply do not change.</figcaption>
        </figure>
      </div>
    </section>

    <section class="section section--band">
      <div class="wrap">
        <p class="slabel">01 <span>Where the hours go</span></p>
        <div class="head">
          <h2>Five things we find in almost every business we talk to.</h2>
          <p>None of these are technology problems. They are process problems that happen to be fixable with
             technology, which is why the first part of any project is writing the process down.</p>
        </div>
        <ul class="ledger ledger--3col reveal">
          {problems}
        </ul>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <p class="slabel">02 <span>What we build</span></p>
        <div class="head">
          <h2>Five services, and nothing outside them.</h2>
          <p>We are not a web agency and we do not resell software. Each engagement is a system that captures,
             decides, routes or reports, built in the tools your team already opens every morning.</p>
        </div>
        <ul class="index reveal">{index}</ul>
      </div>
    </section>

    <section class="section section--band">
      <div class="wrap">
        <p class="slabel">03 <span>How a project runs</span></p>
        <div class="head">
          <h2>Four steps, and you can stop after any of them.</h2>
          <p>The first two steps exist so you can decide not to build anything. If the process is not worth
             automating, that is a cheaper answer and we will give it.</p>
        </div>
        <div class="timeline reveal">{timeline}</div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <p class="slabel">04 <span>What exists so far</span></p>
        <div class="detail-grid detail-grid--content">
          <div class="reveal">
            <h2>One system you can use right now. Four specifications you can read in full.</h2>
            <p style="color:var(--ink-dim);margin-top:14px">We are a new studio, so there is no client wall on this
               site and no testimonials we have not earned. What there is: a lead qualification engine that runs in
               your browser with its scoring weights printed on the page, and four written specifications for the
               systems we build most often: CRM lead management, support triage, follow-up and appointment booking.</p>
            <p style="color:var(--ink-dim)">Each one says plainly what is built, what is a demonstration, and what a
               real build would add.</p>
            <p style="margin-top:22px"><a class="arrow-link" href="/work.html">Open the demonstration <span
               aria-hidden="true">&rarr;</span></a></p>
          </div>
          <div class="note reveal">
            <h3>How we label things on this site</h3>
            <ul>
              <li><strong>Working:</strong> runs here, in your browser, today.</li>
              <li><strong>Specification:</strong> designed and published, not built, not sold.</li>
              <li><strong>Not claimed:</strong> anything we cannot show you evidence for.</li>
            </ul>
            <p style="margin-top:14px;color:var(--ink-faint);font-size:.85rem">When this page has client work on it,
               it will say so, and the client will have agreed to it.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section section--band">
      <div class="wrap">
        <p class="slabel">05 <span>Working with us</span></p>
        <div class="detail-grid detail-grid--content">
          <div class="reveal">
            <p class="pull">A studio this size is a deliberate choice: you talk to the person who scopes the work and
               the person who builds it.</p>
            <p style="color:var(--ink-dim);margin-top:22px">There is no account layer and no proposal written by
               somebody who will not be involved. The first call is twenty minutes and free. It exists to work out
               whether automation is the right answer for your case, including when it is not.</p>
          </div>
          <div class="reveal">
            <h3 style="font-family:var(--mono);font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-faint);font-weight:400;margin-bottom:14px">What every handover includes</h3>
            <ul class="bullets">
              <li>Written documentation of every branch, exception and failure path</li>
              <li>Credentials stored in your accounts, referenced as environment variables</li>
              <li>A recorded walkthrough of the live system</li>
              <li>The test cases we used, so you can re-run them after any change</li>
              <li>Thirty days of defect fixes after launch</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">{faq}</div>
    </section>
    '''.format(fig=FIG_ENQUIRY, problems=problems, index=index, timeline=timeline,
               faq=faq_block(FAQ_HOME)) + cta_band()

    page(
        title='Elite Bot Studios | Automation for small business',
        desc='An automation studio building AI agents, workflow automation, lead management, support automation '
             'and CRM integrations for small businesses.',
        path='/index.html',
        body=body,
        extra_head='<link rel="preload" href="/assets/logo-mark.webp" as="image" />',
        canonical='https://elitebotstudios.me/',
    )


# --------------------------------------------------------------------------- #
# Services
# --------------------------------------------------------------------------- #
SCORE_ROWS = [
    ('Budget signal', '30', 'Whether money has been discussed and approved. Strongest predictor of a real project.'),
    ('Timeline', '25', 'A date beats an interest level. "This month" and "next year" are different leads.'),
    ('Service fit', '25', 'Whether the request is one of the five things we build. Adjacent work gets a lower score, '
                          'not a rejection.'),
    ('Company size', '12', 'Enough people that a saved hour per week means something, without layers of approval.'),
    ('Source quality', '8', 'A referral is worth more attention than a cold list. It is weighted lowest because it '
                            'is the easiest signal to fake.'),
]

WOR_SECTIONS = [
    ('Enquiries', 'Lead · company · deal', 'The CRM. Nothing else is allowed to be the source of truth for a person '
                                           'or an opportunity.'),
    ('Money', 'Invoice · payment', 'Accounting, usually Xero or QuickBooks. The CRM records the value, not the '
                                   'invoice.'),
    ('Work in progress', 'Task · ticket', 'The project or helpdesk tool. Completion is never tracked in a sheet.'),
    ('Reporting', 'Read-only', 'Sheets or a dashboard, fed by the systems above and never typed into.'),
]

SERVICES = [
    {
        'anchor': 'agents', 'n': '01',
        'title': 'AI agent development',
        'short': 'Scoped agents that do one job with defined tools and limits.',
        'problem': 'Answering one customer question can mean five tabs: the CRM for the account, a shared drive for '
                   'the contract, email for the latest thread, a sheet for pricing, and a chat for status. The '
                   'information exists. Assembling it is the work.',
        'solution': 'An agent given one defined job, access to the sources that job needs, and explicit limits on what '
                    'it may do without a person. It gathers context, drafts or decides, and logs why.',
        'how': [
            'The job is written down first: research, triage, drafting, a lookup, or a single defined action.',
            'Sources are connected with the narrowest access that works: read-only where read-only is enough.',
            'Escalation rules are agreed before the build, so "when it is unsure" has a defined answer.',
            'Every run is logged: input, sources used, output, and whether a person approved it.',
        ],
        'benefits': [
            'Research and first drafts stop occupying the working day',
            'Answers cite the document they came from instead of sounding confident',
            'New team members can find the source, not just the answer',
            'A record exists of what the agent decided, and why',
        ],
        'integrations': ['OpenAI or Anthropic API', 'n8n', 'HubSpot', 'Google Drive', 'Notion', 'Slack', 'Internal APIs'],
        'status': 'Built to scope, per client. This is not a product you can buy off a shelf, and we do not sell it '
                  'as one.',
        'visual': ('agent', 'fig. 02 | one agent run',
                   'The step that matters is on the left: the job and the sources it may read are fixed before the '
                   'agent runs, not chosen by it. The second is the dashed branch: above its confidence threshold it '
                   'stops and asks, which is what makes it usable inside a real business.'),
    },
    {
        'anchor': 'workflows', 'n': '02',
        'title': 'Business workflow automation',
        'short': 'The multi-step process between your apps, rebuilt with real error handling.',
        'problem': 'A process that takes six manual steps across four apps, where step four is skipped whenever the '
                   'person who owns it is away. Nobody designed it. It accumulated.',
        'solution': 'The process is mapped step by step, then rebuilt in n8n or Make with explicit branches, retries, '
                    'and a named person notified when something needs a human.',
        'how': [
            'We document the current process, including the exceptions nobody wrote down.',
            'Every branch of the new pipeline is visible in the workflow tool, not hidden in code.',
            'Webhooks and API calls replace the copy-paste between systems.',
            'A failure retries, then alerts. It never stops silently.',
        ],
        'benefits': [
            'Hours returned each week, measured against the process you started with',
            'The same result whether one person is present or ten',
            'Errors surface when they happen, not at month end',
            'A diagram you can show a client, an auditor or a new hire',
        ],
        'integrations': ['n8n', 'Make', 'Webhooks', 'REST and GraphQL APIs', 'Google Workspace', 'Slack', 'Airtable'],
        'status': 'Delivered as a fixed scope. Simple two-step automations are usually cheaper to do yourself, and we '
                  'will say so.',
        'visual': ('pipeline', 'fig. 03 | the intake pipeline, with the branches that matter',
                   'This is the shape we build for most lead or order intake work. The two branches on the right are '
                   'the difference between a workflow that survives a bad payload and one that quietly loses a '
                   'customer.'),
        'notes': [
            'Validation happens before anything is enriched or written. A malformed payload is rejected and a person '
            'is told, rather than creating a half-record.',
            'Duplicate matching runs on email and domain before the CRM write, so a returning customer updates one '
            'record instead of creating a second.',
            'Scoring uses criteria agreed with you and records the reason for each score, which is what makes the '
            'prioritisation defensible later.',
            'Follow-up is scheduled by the system with a defined number of attempts, so the second and third touch '
            'actually happen.',
        ],
    },
    {
        'anchor': 'leads', 'n': '03',
        'title': 'Lead management automation',
        'short': 'Capture, enrichment, scoring and routing, with follow-up that runs on schedule.',
        'problem': 'Enquiries arrive through a form, a direct message, an email and a phone call. One is answered in '
                   'ten minutes, another in two days, a third never. At the top the pipeline looks healthy. At the '
                   'bottom it leaks.',
        'solution': 'Every enquiry lands in one place, is enriched and scored against criteria that predict a good '
                    'customer rather than a completed form, and is routed with a follow-up schedule that runs whether '
                    'or not anyone remembers.',
        'how': [
            'Capture from every channel into a single intake point.',
            'Automatic enrichment: company, source, size, and whatever else predicts fit for you.',
            'Scoring against agreed criteria, with the reason recorded on the record.',
            'Routing to an owner, a CRM stage and a follow-up sequence.',
            'Human handoff the moment the system is uncertain.',
        ],
        'benefits': [
            'First reply measured in minutes rather than days',
            'Sales attention spent on the leads that are worth it',
            'The third and fourth follow-up actually happen',
            'Every dropped lead has a recorded reason',
        ],
        'integrations': ['HubSpot', 'Pipedrive', 'Google Sheets', 'Gmail and Outlook', 'Calendly or Cal.com',
                         'Twilio', 'Web forms'],
        'status': 'The scoring model is running on this site and you can test it. The capture-to-CRM pipeline around '
                  'it is a build, not a download.',
        'visual': ('score', 'fig. 04 | the scoring model, in full', None),
    },
    {
        'anchor': 'support', 'n': '04',
        'title': 'AI customer support',
        'short': 'Classification, documentation-grounded replies, and a clean handoff to a person.',
        'problem': 'The support inbox grows with the customer base, so the answer to volume is always another hire, '
                   'and customers still wait overnight for an answer you have given a hundred times.',
        'solution': 'Inbound messages are classified, answered from your own documentation where the answer is clear, '
                    'and escalated with the full history where it is not. A person stays in charge of anything that '
                    'carries risk.',
        'how': [
            'Messages are classified by intent, product area and urgency on arrival.',
            'Answers are drafted strictly from your documentation, with the source attached.',
            'Only high-confidence, low-risk replies are sent without review.',
            'Anything else is queued for a person, with the thread attached.',
            'Unresolved threads escalate after a set interval instead of waiting.',
        ],
        'benefits': [
            'A first response within minutes, including outside office hours',
            'The team spends the day on conversations that need judgement',
            'Answers stay consistent with published policy',
            'An increase in volume does not automatically mean another hire',
        ],
        'integrations': ['Gmail and Outlook', 'Zendesk', 'Helpdesk APIs', 'Help-centre content', 'Slack', 'CRM records'],
        'status': 'Implemented per client against your own documentation. We do not claim an untested support bot is '
                  'ready to switch on.',
        'visual': ('ladder', 'fig. 05 | how a message is handled', None),
        'ladder': [
            ('Clear and low risk', 'The answer exists in the documentation and the consequence of being wrong is '
                                   'small. Drafted, and sent if you want it sent automatically.'),
            ('Clear but consequential', 'The answer is known, but the decision has money or a contract attached. '
                                        'Drafted, held for a person to approve.'),
            ('Ambiguous', 'Two documents disagree, or the question needs account context. Escalated immediately with '
                          'both sources attached.'),
            ('Outside the scope', 'Not a support question, or not something we can answer. Routed to the right queue '
                                  'instead of being guessed at.'),
        ],
    },
    {
        'anchor': 'integrations', 'n': '05',
        'title': 'CRM and business integrations',
        'short': 'One system of record per entity, enforced by integration rather than policy.',
        'problem': 'The CRM says one thing, the spreadsheet another, and the invoice a third. Every report starts '
                   'with an argument about which number is correct.',
        'solution': 'For each kind of record, one system is chosen as the owner. Everything else reads from it or '
                    'writes through it, and every change is logged.',
        'how': [
            'We audit where each record is created today and who believes they own it.',
            'One system of record is agreed per entity: contact, deal, invoice, ticket.',
            'Sync is bidirectional only where it must be, with conflict rules defined in advance.',
            'Deduplication and validation run on write, not in a monthly cleanup.',
        ],
        'benefits': [
            'Reports generated from one system rather than reconciled by hand',
            'No re-keying the same record into another tool',
            'Fewer duplicate and contradictory customer records',
            'A change log that answers "who changed this, and when"',
        ],
        'integrations': ['HubSpot', 'Google Sheets', 'Gmail', 'Airtable', 'Stripe', 'Xero and QuickBooks', 'Custom APIs'],
        'status': 'Delivered as a fixed scope. Field mapping and conflict rules are agreed before any data moves.',
        'visual': ('wor', 'fig. 06 | who owns which record', None),
    },
]


def _service_visual(s):
    v = s.get('visual')
    if not v:
        return ''
    kind = v[0]
    fig_no = v[1].split('|')[0].strip() if '|' in v[1] else 'fig.'
    if kind == 'agent':
        return '''
          <figure class="figure" style="margin-top:28px">
            <div class="figure-head"><span class="figure-title">One agent run</span><span class="figure-note">%s</span></div>
            %s
            <figcaption>%s</figcaption>
          </figure>''' % (fig_no, FIG_AGENT, v[2])
    if kind == 'pipeline':
        return '''
          <figure class="figure" style="margin-top:28px">
            <div class="figure-head"><span class="figure-title">The intake pipeline</span><span class="figure-note">%s</span></div>
            %s
            <figcaption>%s</figcaption>
          </figure>
          <ol class="notes" style="margin-top:22px">%s</ol>''' % (
            fig_no, FIG_PIPELINE, v[2],
            ''.join('<li>%s</li>' % n for n in s.get('notes', [])))
    if kind == 'score':
        rows = ''.join('<tr><td>%s</td><td class="mono">%s</td><td>%s</td></tr>' % r for r in SCORE_ROWS)
        return '''
          <div class="table-wrap" tabindex="0" style="margin-top:26px">
            <table class="spec">
              <caption>%s</caption>
              <thead><tr><th scope="col">Signal</th><th scope="col">Weight</th><th scope="col">Why it is weighted that way</th></tr></thead>
              <tbody>%s</tbody>
            </table>
          </div>
          <p style="margin-top:14px;font-size:.86rem;color:var(--ink-faint)">Total out of 100. The weights are
             published because a score nobody can inspect is a score nobody should act on. The live version is on the
             <a href="/work.html#leadDemo" style="color:var(--gold-soft)">work page</a>.</p>''' % (v[1], rows)
    if kind == 'ladder':
        rows = ''.join('<tr><td>%s</td><td>%s</td></tr>' % r for r in s['ladder'])
        return '''
          <div class="table-wrap" tabindex="0" style="margin-top:26px">
            <table class="spec">
              <caption>%s</caption>
              <thead><tr><th scope="col">Case</th><th scope="col">What happens</th></tr></thead>
              <tbody>%s</tbody>
            </table>
          </div>''' % (v[1], rows)
    if kind == 'wor':
        rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % r for r in WOR_SECTIONS)
        return '''
          <div class="table-wrap" tabindex="0" style="margin-top:26px">
            <table class="spec">
              <caption>%s</caption>
              <thead><tr><th scope="col">Record</th><th scope="col">Owns</th><th scope="col">Why</th></tr></thead>
              <tbody>%s</tbody>
            </table>
          </div>''' % (v[1], rows)
    return ''


def services():
    sections = []
    for s in SERVICES:
        sections.append('''
    <section class="detail" id="{anchor}">
      <div class="wrap detail-grid">
        <div class="detail-rail reveal">
          <span class="n">{n} | Service</span>
          <h2>{title}</h2>
          <p class="rail-note">{short}</p>
          <div class="status-line"><b>Delivery status</b>{status}</div>
          <p style="margin-top:20px"><a class="btn btn-gold btn-sm" href="/contact.html?service={anchor}">Ask about this</a></p>
        </div>
        <div class="detail-body reveal">
          <h3>The problem</h3>
          <p class="lede">{problem}</p>
          <h3>What we propose</h3>
          <p>{solution}</p>
          <h3>How it works</h3>
          <ul class="bullets">{how}</ul>
          <h3>What usually changes</h3>
          <ul class="bullets">{benefits}</ul>
          <h3>Integrations</h3>
          <ul class="chips">{integrations}</ul>
          {visual}
        </div>
      </div>
    </section>'''.format(
            anchor=s['anchor'], n=s['n'], title=s['title'], short=s['short'], status=s['status'],
            problem=s['problem'], solution=s['solution'],
            how=''.join('<li>%s</li>' % x for x in s['how']),
            benefits=''.join('<li>%s</li>' % x for x in s['benefits']),
            integrations=''.join('<li>%s</li>' % x for x in s['integrations']),
            visual=_service_visual(s)))

    body = '''
    <section class="section">
      <div class="wrap">
        <p class="slabel">Services <span>Five, and no others</span></p>
        <div class="head head--wide">
          <h1>What we build, and what a build actually involves.</h1>
          <p>Each service below is written the same way: the problem we find it solving, what we propose, how the
             automation is put together, what usually changes once it runs, and the tools involved. Where something
             is built to scope rather than available as a product, it says so.</p>
        </div>
        <div class="hero-actions">
          <a class="btn btn-gold" href="/book-call.html">Request a discovery call</a>
          <a class="btn btn-outline" href="/work.html">See the demonstration</a>
        </div>
      </div>
    </section>
    {sections}
    '''.format(sections=''.join(sections)) + cta_band(
        'Not sure which of these you need?',
        'Most people are not, and that is a reasonable place to start. Describe the process that annoys you most '
        'and we will tell you which service it falls under, or whether it needs one at all.',
        ('/contact.html', 'Describe your process'),
        ('/solutions.html', 'Browse by industry'))

    page(
        title='Automation, agents and integrations | Elite Bot Studios',
        desc='Five automation services: AI agents, n8n and Make workflows, lead management, support automation '
             'and CRM integrations, with what each involves and its build status.',
        path='/services.html',
        body=body,
        jsonld=SERVICE_SCHEMA,
    )


import json as _json  # noqa: E402

SERVICE_SCHEMA = _json.dumps({
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    'name': 'Automation services',
    'itemListElement': [
        {'@type': 'Service', 'position': i + 1, 'name': s['title'], 'serviceType': s['title'],
         'description': s['solution'], 'provider': {'@id': 'https://elitebotstudios.me/#organization'},
         'url': 'https://elitebotstudios.me/services.html#%s' % s['anchor'],
         'areaServed': ['US', 'GB', 'AU', 'DE']}
        for i, s in enumerate(SERVICES)
    ]
}, indent=2)


# --------------------------------------------------------------------------- #
# Solutions
# --------------------------------------------------------------------------- #
SOLUTIONS = [
    ('real-estate', 'Real estate',
     'An enquiry that arrives at twenty to ten on a Saturday night and is answered on Monday morning is usually an '
     'enquiry that has already spoken to another agent. The viewing schedule, meanwhile, lives in somebody\'s inbox '
     'and gets rebuilt by hand every week.',
     ['Website and portal enquiries captured into one pipeline within seconds, evenings included',
      'Budget, area, timeline and position qualified before an agent spends time on the phone',
      'Viewing requests matched against real calendar availability, with confirmation sent automatically',
      'Applicants who are not ready yet kept warm on a schedule instead of a note to self'],
     ['HubSpot', 'Google Calendar', 'Gmail', 'Web forms', 'Portal inboxes'],
     'It will not tell you whether a property is priced correctly, and it will not replace the conversation that '
     'closes a sale. It removes the administration around both.'),
    ('agencies', 'Marketing agencies',
     'Agency revenue and agency admin grow at the same rate. Onboarding, reporting and client requests all arrive '
     'faster as clients are added, which is why margin stays flat however many accounts you win.',
     ['Client onboarding from signed proposal to configured project board without re-typing anything',
      'Campaign reporting assembled on schedule from each ad and analytics platform',
      'Creative request intake, routing and approval status in one place',
      'Lead handling for your own pipeline, and for clients who hand it to you'],
     ['n8n', 'Make', 'Google Sheets', 'Slack', 'Meta and Google Ads APIs', 'HubSpot'],
     'It will not fix a reporting definition the client disagrees with. Agree what a lead is before automating the '
     'count.'),
    ('lead-generation', 'Lead generation',
     'The cost per lead gets measured carefully. What happens after the form is filled usually does not: response '
     'times, number of attempts, and how many leads were actually contacted are rarely recorded.',
     ['Multi-channel capture into one intake, with source attribution preserved to the CRM record',
      'Scoring against criteria that correlate with closed revenue rather than form completion',
      'Immediate routing to an owner with a follow-up cadence attached',
      'Deduplication and suppression so nobody receives the same sequence twice'],
     ['Webhooks', 'HubSpot', 'Pipedrive', 'Google Sheets', 'Twilio', 'Gmail'],
     'Automation improves response time and consistency. It does not create demand, and a slow offer will still be '
     'slow.'),
    ('support', 'Customer support',
     'Response time is what customers complain about, and it degrades exactly when volume spikes, which is also the '
     'moment a customer is most likely to leave.',
     ['Inbound tickets classified by intent, product area and urgency',
      'Replies drafted from your documentation with the source attached for review',
      'Automatic answers only where confidence is high and the consequence is small',
      'Escalation to a person with the full thread and history attached'],
     ['Gmail', 'Outlook', 'Zendesk', 'Help-centre content', 'Slack', 'CRM records'],
     'It cannot answer what is not written down. If your documentation is thin, the first deliverable is the '
     'documentation, not the bot.'),
    ('operations', 'Small business operations',
     'In a business under about thirty people, the owner is the integration layer. Quotes, invoices, scheduling and '
     'stock all pass through one desk, and the business pauses when that desk is empty.',
     ['Quotes and proposals generated from a template with the correct pricing applied',
      'Invoices raised from completed work and reconciled against payments received',
      'Scheduling, reminders and rescheduling handled without a phone call',
      'A weekly operating summary assembled and sent without anybody building it'],
     ['Google Workspace', 'Xero and QuickBooks', 'Stripe', 'Airtable', 'n8n', 'Calendly or Cal.com'],
     'It will not turn a business with no process into one with a process. If there is no consistent way of doing '
     'the work today, we write that down first.'),
]


def solutions():
    blocks = []
    for i, (anchor, title, story, builds, tools, limit) in enumerate(SOLUTIONS):
        band = ' section--band' if i % 2 else ''
        # Every other sector puts the rail on the right, so five similar blocks
        # do not read as one template repeated five times.
        alt = ' detail--alt' if i % 2 else ''
        blocks.append('''
    <section class="detail{band}{alt}" id="{anchor}">
      <div class="wrap detail-grid">
        <div class="detail-rail reveal">
          <span class="n">0{n} | Sector</span>
          <h2>{title}</h2>
          <p class="rail-note">Typical stack</p>
          <ul class="chips" style="margin-top:8px">{tools}</ul>
        </div>
        <div class="detail-body reveal">
          <p class="lede">{story}</p>
          <h3>What we automate here</h3>
          <ul class="bullets">{builds}</ul>
          <h3>What this does not fix</h3>
          <p style="color:var(--ink-faint);font-size:.92rem">{limit}</p>
          <p style="margin-top:22px"><a class="arrow-link" href="/contact.html">Talk about this workflow <span
             aria-hidden="true">&rarr;</span></a></p>
        </div>
      </div>
    </section>'''.format(
            band=band, alt=alt, anchor=anchor, n=i + 1, title=title, story=story, limit=limit,
            builds=''.join('<li>%s</li>' % b for b in builds),
            tools=''.join('<li>%s</li>' % t for t in tools)))

    body = '''
    <section class="section">
      <div class="wrap">
        <p class="slabel">Solutions <span>By kind of business</span></p>
        <div class="head head--wide">
          <h1>The technology does not change much between industries. What it costs to get wrong does.</h1>
          <p>What changes by sector is which process burns the most hours, who has to touch it, and what a mistake
             costs. Below is how the same five services look in the five kinds of business we speak to most.</p>
        </div>
      </div>
    </section>
    {blocks}
    '''.format(blocks=''.join(blocks)) + cta_band(
        'Your sector not listed?',
        'If the work is repetitive and follows rules, the principles carry over. Describe the process and we will '
        'tell you whether we have seen it before.',
        ('/contact.html', 'Send an enquiry'),
        ('/services.html', 'Read the services'))

    page(
        title='Solutions by industry | Elite Bot Studios',
        desc='How automation applies to real estate, marketing agencies, lead generation, customer support and '
             'small business operations, and what it will not fix.',
        path='/solutions.html',
        body=body,
    )


from pages_more import work, about, contact, book_call, privacy, terms, page_404, offline  # noqa: E402,F401
