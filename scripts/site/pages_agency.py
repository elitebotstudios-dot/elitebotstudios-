# -*- coding: utf-8 -*-
"""Page bodies: home, services, solutions.

Copy rules for this file (enforced by hand, checked by scripts/audit_site.py):
  * no invented client names, logos, testimonials or performance figures
  * no claim that a service is live unless it is implemented and tested
  * every demonstration is labelled as a demonstration
"""
from build import page, write, EMAIL

# --------------------------------------------------------------------------- #
# Shared fragments
# --------------------------------------------------------------------------- #
ICONS = {
    'agent': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="7" width="16" height="12" rx="3"/>'
             '<path d="M12 3v4M8.5 12.5h.01M15.5 12.5h.01M9 16h6"/></svg>',
    'workflow': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="6" height="6" rx="1.5"/>'
                '<rect x="15" y="15" width="6" height="6" rx="1.5"/><path d="M9 6h6a3 3 0 0 1 3 3v6"/><path d="M6 9v6a3 3 0 0 0 3 3h3"/></svg>',
    'leads': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18l-7 8v6l-4 2v-8z"/></svg>',
    'support': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12a8 8 0 1 0-3.2 6.4L21 20l-.9-3A7.9 7.9 0 0 0 21 12z"/>'
               '<path d="M9 11h6M9 14.5h4"/></svg>',
    'crm': '<svg viewBox="0 0 24 24" aria-hidden="true"><ellipse cx="12" cy="6" rx="8" ry="3"/>'
           '<path d="M4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/></svg>',
    'clock': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg>',
    'shield': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l7 3v6c0 4.4-3 8-7 9-4-1-7-4.6-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg>',
    'chart': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>',
    'plug': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 3v6M15 3v6M6 9h12v3a6 6 0 0 1-6 6 6 6 0 0 1-6-6z"/><path d="M12 18v3"/></svg>',
}

# The hero visual: a real workflow shape, drawn rather than screenshotted.
HERO_FLOW = '''
<svg class="flow-svg" viewBox="0 0 460 344" role="img" aria-label="Automation flow diagram: a form submission is enriched, scored by an AI agent, written to the CRM, and a reply is drafted for human approval.">
  <defs>
    <linearGradient id="flowLine" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#7C5CFF" stop-opacity=".9"/>
      <stop offset="100%" stop-color="#3B9EFF" stop-opacity=".5"/>
    </linearGradient>
    <linearGradient id="flowFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#161A23"/>
      <stop offset="100%" stop-color="#10131A"/>
    </linearGradient>
  </defs>

  <path d="M96 46 V62 H230 V82" fill="none" stroke="url(#flowLine)" stroke-width="1.5"/>
  <path d="M230 126 V150 H122 V176" fill="none" stroke="url(#flowLine)" stroke-width="1.5"/>
  <path d="M230 150 H338 V176" fill="none" stroke="url(#flowLine)" stroke-width="1.5"/>
  <path d="M122 210 V234 H230 V250" fill="none" stroke="url(#flowLine)" stroke-width="1.5"/>
  <path d="M338 210 V234 H230" fill="none" stroke="url(#flowLine)" stroke-width="1.5"/>

  <g>
    <rect x="26" y="18" width="140" height="28" rx="7" fill="url(#flowFill)" stroke="#2A3240"/>
    <circle cx="42" cy="32" r="4" fill="#7C5CFF"/>
    <text x="54" y="36" fill="#A4AFBF" font-family="ui-monospace, Menlo, monospace" font-size="10.5">form.submitted</text>
  </g>

  <g>
    <rect x="152" y="82" width="156" height="44" rx="8" fill="url(#flowFill)" stroke="#3A4660"/>
    <text x="168" y="101" fill="#F5F7FA" font-family="Inter, sans-serif" font-size="11.5" font-weight="600">Enrich lead</text>
    <text x="168" y="116" fill="#8895A8" font-family="ui-monospace, Menlo, monospace" font-size="9">company · source</text>
  </g>

  <g>
    <rect x="48" y="176" width="148" height="34" rx="8" fill="url(#flowFill)" stroke="#3A4660"/>
    <text x="64" y="198" fill="#F5F7FA" font-family="Inter, sans-serif" font-size="11.5" font-weight="600">AI agent scores fit</text>
  </g>

  <g>
    <rect x="266" y="176" width="144" height="34" rx="8" fill="url(#flowFill)" stroke="#3A4660"/>
    <text x="282" y="198" fill="#F5F7FA" font-family="Inter, sans-serif" font-size="11.5" font-weight="600">Write to CRM</text>
  </g>

  <g>
    <rect x="152" y="250" width="156" height="44" rx="8" fill="url(#flowFill)" stroke="#7C5CFF" stroke-opacity=".55"/>
    <text x="168" y="269" fill="#F5F7FA" font-family="Inter, sans-serif" font-size="11.5" font-weight="600">Reply drafted</text>
    <text x="168" y="284" fill="#8895A8" font-family="ui-monospace, Menlo, monospace" font-size="9">human approves</text>
  </g>

  <g opacity=".6">
    <text x="26" y="322" fill="#6F7C90" font-family="ui-monospace, Menlo, monospace" font-size="9.5">n8n · webhook → agent → HubSpot → Gmail</text>
  </g>
</svg>
'''

SERVICE_CARDS = [
    ('agents', 'AI Agent Development', 'agent',
     'Custom agents that read context, make decisions and take action inside the tools you already use — '
     'not a chat window bolted onto your website.',
     ['Custom agents', 'Knowledge assistants', 'Internal ops agents']),
    ('workflows', 'Business Workflow Automation', 'workflow',
     'The repetitive multi-step work between your apps, rebuilt as a reliable automated pipeline with '
     'error handling and a human in the loop where it matters.',
     ['n8n', 'Make', 'Webhooks', 'API integrations']),
    ('leads', 'Lead Management Automation', 'leads',
     'Every enquiry captured, enriched, scored and routed — with follow-up that happens on time, '
     'every time, instead of when someone remembers.',
     ['Capture', 'Qualification', 'Routing', 'Follow-up']),
    ('support', 'AI Customer Support', 'support',
     'Inbound questions classified, answered from your own documentation, and escalated to a person '
     'the moment the answer stops being obvious.',
     ['Classification', 'Draft replies', 'Human handoff']),
    ('integrations', 'CRM & Business Integrations', 'crm',
     'One source of truth. We connect HubSpot, Google Workspace, your CRM and third-party APIs so data '
     'stops being copied between tabs.',
     ['HubSpot', 'Google Workspace', 'REST APIs', 'Custom sync']),
]

PROBLEMS = [
    ('Enquiries answered hours later',
     'A lead that waits until tomorrow is usually a lead that has already spoken to somebody else.'),
    ('Data copied between tabs',
     'The same information typed into a form, a spreadsheet, the CRM and an invoice. Every copy is a chance to get it wrong.'),
    ('Follow-up that depends on memory',
     'Without an owner and a trigger, the third touch never happens and the pipeline quietly leaks.'),
    ('Support inbox that scales with headcount',
     'Every new customer adds more messages, so the answer is always another hire.'),
    ('Reporting assembled by hand',
     'Numbers pulled together the week before a meeting, out of date the moment they are printed.'),
    ('Automation nobody can maintain',
     'A workflow built once, in an account nobody owns, that breaks the day one API changes.'),
]

PROCESS = [
    ('Map the workflow',
     'We look at what actually happens today — the tools, the handoffs, the exceptions — and write it down before we change anything.'),
    ('Design the system',
     'You get a scope: what gets automated, what stays manual, what it touches, how failures are handled, and what it costs.'),
    ('Build and test',
     'We implement, then run it against real cases — including the awkward ones — before it goes anywhere near live data.'),
    ('Hand over and support',
     'Documentation, walkthrough, and the workflow exported into an account you own. No black boxes, no lock-in.'),
]

FAQ_HOME = [
    ('What exactly does an AI automation agency do?',
     'We find the repetitive, rule-heavy work inside a business — lead handling, follow-up, support replies, data entry '
     'between systems — and replace it with automated systems that run the same way every time. The output is a workflow '
     'that saves hours each week and a decision trail you can audit, not a chatbot on a landing page.'),
    ('How is this different from hiring a developer or using Zapier ourselves?',
     'A developer builds what you describe; we start by working out what should be automated and what should not. Off-the-shelf '
     'tools handle simple two-step automations well. The work we do sits where a workflow has decisions, exceptions, several '
     'systems and a need for error handling — the part that usually breaks when it is built ad hoc.'),
    ('Do you work with tools we already use?',
     'Yes. The most common stack we build on is n8n, Make, HubSpot, Google Workspace (Sheets, Gmail), Slack and plain REST APIs. '
     'If a tool has an API, it can usually be connected. If it does not, we will tell you before you pay for anything.'),
    ('How do you handle data privacy and access?',
     'We work with the minimum access needed to build the system, use environment variables for credentials rather than hard-coded '
     'keys, and keep credentials in the client’s own accounts wherever possible. Data handling and retention are agreed in writing '
     'before the build starts.'),
    ('What does a project cost and how long does it take?',
     'Scope decides both. A single automation is typically a short engagement; a multi-system setup with an AI agent takes longer. '
     'After the discovery call you get a fixed scope with a price and a delivery window — not an open-ended hourly estimate.'),
    ('What happens after launch?',
     'You get documentation, a walkthrough and the exported workflows in an account you control. If you want ongoing monitoring '
     'and changes, we offer that as a separate arrangement rather than bundling it in silently.'),
]


def cta_band(title='Tell us which process is costing you the most hours.',
             text='A 20-minute discovery call is enough to work out whether automation is the right answer — '
                  'and if it is not, we will say so.',
             primary=('/book-call.html', 'Book a discovery call'),
             secondary=('/contact.html', 'Send an enquiry')):
    return '''
    <section class="cta-band">
      <div class="wrap cta-inner reveal">
        <h2>{title}</h2>
        <p>{text}</p>
        <div class="cta-actions">
          <a class="btn btn-primary btn-lg" href="{ph}">{pl}</a>
          <a class="btn btn-ghost btn-lg" href="{sh}">{sl}</a>
        </div>
      </div>
    </section>'''.format(title=title, text=text, ph=primary[0], pl=primary[1], sh=secondary[0], sl=secondary[1])


def faq_block(items, heading='Questions we get asked before a project starts.'):
    rows = ''.join(
        '<details{open_attr}><summary>{q}</summary><div class="faq-body">{a}</div></details>'.format(
            q=q, a=a, open_attr=' open' if i == 0 else '')
        for i, (q, a) in enumerate(items))
    return '''
    <div class="section-head reveal">
      <h2>{heading}</h2>
    </div>
    <div class="faq reveal">
      {rows}
    </div>'''.format(heading=heading, rows=rows)


def faq_schema(items):
    import json
    return json.dumps({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q,
                        'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]
    }, indent=2)


def _service_cards():
    cards = []
    for anchor, title, icon, desc, tags in SERVICE_CARDS:
        cards.append('''
        <article class="card reveal">
          <div class="card-icon">{icon}</div>
          <h3>{title}</h3>
          <p>{desc}</p>
          <div class="card-tags">{tags}</div>
          <a class="card-link" href="/services.html#{anchor}">How it works <span aria-hidden="true">→</span></a>
        </article>'''.format(icon=ICONS[icon], title=title, desc=desc,
                              tags=''.join('<span class="tag">%s</span>' % t for t in tags), anchor=anchor))
    return ''.join(cards)


# --------------------------------------------------------------------------- #
# Home
# --------------------------------------------------------------------------- #
def home():
    body = '''
    <section class="hero">
      <div class="wrap hero-grid">
        <div class="hero-copy">
          <p class="eyebrow">AI automation agency · US · UK · AU · DE</p>
          <h1>Automate smarter.<br />Operate faster.<br /><em>Scale without limits.</em></h1>
          <p class="hero-lede">We build intelligent automation systems that help businesses save time, reduce repetitive
          work, capture more leads and scale operations — without hiring for every new process.</p>
          <div class="hero-actions">
            <a class="btn btn-primary btn-lg" href="/book-call.html">Book a discovery call</a>
            <a class="btn btn-ghost btn-lg" href="/services.html">Explore our solutions</a>
          </div>
          <p class="hero-note">
            <span>Fixed scope before you commit</span>
            <span>You own the systems we build</span>
            <span>No lock-in</span>
          </p>
        </div>
        <div class="hero-visual">
          <div class="flow-card">
            <div class="flow-head">
              <span class="flow-title">Example pipeline</span>
              <span class="flow-live">running</span>
            </div>
            {flow}
          </div>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head reveal">
          <p class="eyebrow">Where the hours go</p>
          <h2>Most businesses do not have a growth problem. They have an operations problem.</h2>
          <p>Before anything is built, we look for the work that is repeated every week, follows rules, and still
             depends on a person remembering to do it.</p>
        </div>
        <div class="problems">
          {problems}
        </div>
      </div>
    </section>

    <section class="section" id="services-preview">
      <div class="wrap">
        <div class="section-head reveal">
          <p class="eyebrow">Core services</p>
          <h2>Five things we build, and nothing outside them.</h2>
          <p>We are not a general web agency. Every engagement is a system that captures, decides, routes or
             reports — implemented in the tools your team already opens each morning.</p>
        </div>
        <div class="grid grid-3">
          {cards}
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head reveal">
          <p class="eyebrow">Process</p>
          <h2>Four steps from “we do this by hand” to a system that runs itself.</h2>
        </div>
        <div class="process">
          {process}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head reveal">
          <p class="eyebrow">Featured demonstrations</p>
          <h2>See the logic before you commission the build.</h2>
          <p>These are demonstrations we built to show how we think — clearly labelled, and honest about what is
             running versus what is specified. None of them is presented as client work.</p>
        </div>
        <div class="grid grid-2">
          <article class="card reveal">
            <span class="badge badge-live">Working demonstration</span>
            <h3 style="margin-top:16px">AI lead qualification engine</h3>
            <p>A scoring model that reads a lead’s budget, timeline, fit, size and source, then decides whether to
               route to a call, a nurture sequence, or nothing at all. The weights are visible on the page — try it.</p>
            <div class="card-tags"><span class="tag">Lead scoring</span><span class="tag">Routing rules</span><span class="tag">Reply drafting</span></div>
            <a class="card-link" href="/work.html#lead-qualification">Open the demo <span aria-hidden="true">→</span></a>
          </article>
          <article class="card reveal">
            <span class="badge badge-spec">Specification</span>
            <h3 style="margin-top:16px">Automated CRM lead management</h3>
            <p>The full pipeline around the scorer: capture from any form, enrich, deduplicate, write to HubSpot or
               Sheets, then trigger the follow-up sequence and the internal notification.</p>
            <div class="card-tags"><span class="tag">HubSpot</span><span class="tag">Webhooks</span><span class="tag">Google Sheets</span></div>
            <a class="card-link" href="/work.html#crm-management">Read the specification <span aria-hidden="true">→</span></a>
          </article>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap feature-split">
        <div class="reveal">
          <p class="eyebrow">Why Elite Bot Studios</p>
          <h2 style="margin-bottom:18px">A small studio that would rather build the right system than a big one.</h2>
          <p style="color:var(--muted);margin-bottom:26px">There is no sales team here and no template stack we sell
             to everyone. The work starts with your process, and the measure of success is whether the hours you were
             losing each week are actually gone.</p>
          <ul class="checklist">
            <li><span><strong>Scope before code.</strong> You approve what will be automated, what will not, and what it costs before a build starts.</span></li>
            <li><span><strong>Systems you own.</strong> Workflows are exported into accounts you control, with documentation you can hand to any developer.</span></li>
            <li><span><strong>Failure handling is part of the build.</strong> Retries, alerts and a human fallback are designed in, not bolted on after the first outage.</span></li>
            <li><span><strong>Plain answers.</strong> If a request is better served by a cheaper tool, a different approach, or simply not automating it, we say so.</span></li>
          </ul>
        </div>
        <div class="reveal">
          <div class="flow-card" style="padding:22px">
            <div class="flow-head"><span class="flow-title">What a handover includes</span></div>
            <ul class="outcome-list" style="margin-top:4px">
              <li>Workflow documentation with every branch and exception written down</li>
              <li>Credentials stored in your accounts, referenced as environment variables</li>
              <li>A recorded walkthrough of the live system</li>
              <li>Test cases you can re-run after any change</li>
              <li>30 days of defect fixes after launch</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">{faq}</div>
    </section>
    '''.format(
        flow=HERO_FLOW,
        problems=''.join('<div class="problem reveal"><h3>%s</h3><p>%s</p></div>' % (h, p) for h, p in PROBLEMS),
        cards=_service_cards(),
        process=''.join('<div class="step reveal"><h3>%s</h3><p>%s</p></div>' % (h, p) for h, p in PROCESS),
        faq=faq_block(FAQ_HOME, 'Questions worth asking before you automate anything.'),
    ) + cta_band()

    page(
        title='Elite Bot Studios — AI Automation Agency for Business Systems',
        desc='AI automation agency building AI agents, workflow automation, lead management systems and '
             'CRM integrations for growing businesses.',
        path='/index.html',
        body=body,
        jsonld=None,
        extra_head='<link rel="preload" href="/assets/logo-mark.webp" as="image" />',
        canonical='https://elitebotstudios.me/',
    )


# --------------------------------------------------------------------------- #
# Services
# --------------------------------------------------------------------------- #
SERVICES = [
    {
        'anchor': 'agents', 'icon': 'agent',
        'title': 'AI agent development',
        'problem': 'Your team opens five tabs to answer one question: the CRM for the account, a shared drive for the '
                   'contract, email for the latest thread, a spreadsheet for pricing, and a chat for the status. The '
                   'information exists; assembling it is the work.',
        'solution': 'A custom agent that is given a defined job, access to the sources that job needs, and clear '
                    'boundaries on what it may and may not do on its own. It gathers context, drafts or decides, and '
                    'leaves a record of why.',
        'how': ['The agent is scoped to one job — research, triage, drafting, data lookup, or a defined action.',
                'It is connected to specific data sources with read-only access where read-only is enough.',
                'Decision rules and escalation conditions are written down before the build, not discovered later.',
                'Every run is logged: input, sources used, output, and whether a human approved it.'],
        'benefits': ['Repetitive research and drafting removed from the working day',
                     'Answers that cite the source document instead of a confident guess',
                     'New team members reach a working answer in minutes, not weeks',
                     'A visible log of what the agent decided and why'],
        'integrations': ['OpenAI / Anthropic APIs', 'n8n', 'HubSpot', 'Google Drive', 'Notion', 'Slack', 'Internal REST APIs'],
        'status': 'Built to scope. Agent builds are custom engagements — nothing here is sold as an off-the-shelf product.',
    },
    {
        'anchor': 'workflows', 'icon': 'workflow',
        'title': 'Business workflow automation',
        'problem': 'A process that takes six manual steps across four apps, where step four is often skipped when the '
                   'person who does it is on holiday. Nobody designed it; it accumulated.',
        'solution': 'The process is mapped end to end, then rebuilt as an automated pipeline in n8n or Make with '
                    'explicit error handling, retries, and a notification when something needs a human.',
        'how': ['We document the current process, including the exceptions nobody wrote down.',
                'The pipeline is built in n8n or Make, with every branch visible.',
                'Webhooks and API calls replace the copy-paste between systems.',
                'Failures trigger a retry, then an alert — never a silent stop.'],
        'benefits': ['Hours returned each week, measured against the process you started with',
                     'Processes that run identically whether one person is present or ten',
                     'Errors surfaced at the moment they happen',
                     'A workflow diagram you can actually show a client or an auditor'],
        'integrations': ['n8n', 'Make', 'Webhooks', 'REST & GraphQL APIs', 'Google Workspace', 'Slack', 'Airtable'],
        'status': 'Delivered as a fixed-scope build. Simple two-step automations are usually better done in-house — we will tell you.',
    },
    {
        'anchor': 'leads', 'icon': 'leads',
        'title': 'Lead management automation',
        'problem': 'Enquiries arrive through a form, a DM, an email and a phone call. One gets answered in ten minutes, '
                   'another in two days, a third never. The pipeline looks healthy at the top and leaks at the bottom.',
        'solution': 'Every enquiry lands in one place, is enriched and scored against the criteria that actually predict '
                    'a good customer, and is routed with a follow-up schedule that runs whether or not anyone remembers.',
        'how': ['Capture from every channel into one intake point.',
                'Automatic enrichment — company, source, size, and whatever else predicts fit.',
                'Scoring against criteria agreed with you, with the reason for each score recorded.',
                'Routing to the right person, CRM stage and follow-up sequence.',
                'Human handoff the moment the system is uncertain.'],
        'benefits': ['Response time measured in minutes rather than days',
                     'Sales attention spent on the leads that are worth it',
                     'Follow-up that reaches its third and fourth touch',
                     'A record of why every lead was prioritised or dropped'],
        'integrations': ['HubSpot', 'Pipedrive', 'Google Sheets', 'Gmail / Outlook', 'Calendly-style schedulers', 'Twilio', 'Web forms'],
        'status': 'A working version of the scoring logic is on the site. The full capture-to-CRM pipeline is a build, not a download.',
    },
    {
        'anchor': 'support', 'icon': 'support',
        'title': 'AI customer support',
        'problem': 'The support inbox grows with the customer base, so the answer to volume is always another hire — and '
                   'customers still wait overnight for a reply to a question you have answered a hundred times.',
        'solution': 'Inbound messages are classified, answered from your own documentation when the answer is clear, and '
                    'escalated with full context when it is not. A person stays in charge of anything that matters.',
        'how': ['Messages are classified by intent and urgency on arrival.',
                'Answers are drafted strictly from your documentation, with the source attached.',
                'High-confidence, low-risk replies can be sent automatically; everything else waits for approval.',
                'Unresolved threads escalate to a person with the whole history attached.'],
        'benefits': ['First response within minutes, including outside office hours',
                     'Your team spends its day on the conversations that need judgement',
                     'Answers that stay consistent with your published policy',
                     'Volume handled without a proportional increase in headcount'],
        'integrations': ['Gmail / Outlook', 'Zendesk', 'Intercom-style helpdesks', 'Help-centre content', 'Slack', 'CRM records'],
        'status': 'Implemented per client, using your documentation. We do not claim an untested support bot is ready to go live.',
    },
    {
        'anchor': 'integrations', 'icon': 'crm',
        'title': 'CRM & business integrations',
        'problem': 'The CRM says one thing, the spreadsheet another, and the invoice a third. Every report starts with an '
                   'argument about which number is correct.',
        'solution': 'One source of truth, enforced by integration rather than by policy. Records are created, updated and '
                    'reconciled automatically, with a log of every change.',
        'how': ['We audit where each record is created and who owns it.',
                'A single system of record is chosen for each entity — contact, deal, invoice, ticket.',
                'Bidirectional sync is built with conflict rules, so two edits cannot silently overwrite each other.',
                'Deduplication and validation run on write, not in a monthly cleanup.'],
        'benefits': ['Reports generated from one system instead of reconciled by hand',
                     'No re-keying of the same record into another tool',
                     'Fewer duplicate and contradictory customer records',
                     'A change log that answers “who changed this, and when”'],
        'integrations': ['HubSpot', 'Google Sheets', 'Gmail', 'Airtable', 'Stripe', 'Xero / QuickBooks', 'Custom REST APIs'],
        'status': 'Delivered as a fixed-scope integration. Field mapping and conflict rules are agreed before any data moves.',
    },
]


def services():
    sections = []
    for s in SERVICES:
        sections.append('''
    <section class="detail" id="{anchor}">
      <div class="wrap detail-grid">
        <div class="reveal">
          <div class="card-icon">{icon}</div>
          <h2>{title}</h2>
          <h3>The business problem</h3>
          <p>{problem}</p>
          <h3>Our proposed solution</h3>
          <p>{solution}</p>
          <h3>How the automation works</h3>
          <ul class="outcome-list">{how}</ul>
          <h3>Expected benefits</h3>
          <ul class="outcome-list">{benefits}</ul>
        </div>
        <aside class="detail-aside reveal">
          <h3>Integrations</h3>
          <ul class="integration-list">{integrations}</ul>
          <h3>Delivery status</h3>
          <p style="font-size:.88rem">{status}</p>
          <h3>Next step</h3>
          <p style="font-size:.88rem;margin-bottom:16px">Tell us how this process runs today. We will tell you what is
             worth automating and what is not.</p>
          <a class="btn btn-primary" style="width:100%" href="/contact.html?service={anchor}">Discuss this service</a>
        </aside>
      </div>
    </section>'''.format(
            anchor=s['anchor'], icon=ICONS[s['icon']], title=s['title'], problem=s['problem'],
            solution=s['solution'],
            how=''.join('<li>%s</li>' % x for x in s['how']),
            benefits=''.join('<li>%s</li>' % x for x in s['benefits']),
            integrations=''.join('<li>%s</li>' % x for x in s['integrations']),
            status=s['status']))

    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">Services</p>
        <h1>Five automation services. One purpose: remove the work that should not need a person.</h1>
        <p class="lede">Each service below is written the same way — the business problem, what we propose to build, how
           it actually works, what it touches, and what you should reasonably expect from it. Where something is built
           to scope rather than available off the shelf, the page says so.</p>
        <div class="hero-actions" style="margin-top:28px">
          <a class="btn btn-primary" href="/book-call.html">Book a discovery call</a>
          <a class="btn btn-ghost" href="/work.html">See the demonstrations</a>
        </div>
      </div>
    </section>
    {sections}
    '''.format(sections=''.join(sections)) + cta_band(
        'Not sure which of these you need?',
        'That is the normal state of things. Describe the process that annoys you most and we will tell you which of '
        'the five it falls under — or whether it needs any of them.',
        ('/contact.html', 'Describe your process'),
        ('/solutions.html', 'Browse by industry'))

    page(
        title='AI Automation Services — Agents & Workflows | Elite Bot Studios',
        desc='AI agent development, workflow automation with n8n and Make, lead management, AI customer support and '
             'CRM integrations — with honest delivery status for each.',
        path='/services.html',
        body=body,
        jsonld=SERVICE_SCHEMA,
    )


import json as _json  # noqa: E402

SERVICE_SCHEMA = _json.dumps({
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    'name': 'AI automation services',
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
     'Enquiries arrive at 21:40 on a Saturday and the first agent to reply usually wins the instruction. Meanwhile '
     'the viewing schedule lives in someone’s inbox.',
     ['Website and portal enquiries captured into one pipeline within seconds',
      'Automatic qualification — budget, area, timeline, mortgage status — before an agent spends time',
      'Viewing requests matched against calendar availability with confirmation sent automatically',
      'Every applicant kept warm with scheduled follow-ups until they are ready'],
     ['Instant first response, including evenings and weekends',
      'Agents spend their day with qualified applicants, not tyre-kickers',
      'A single record of every enquiry instead of four inboxes',
      'Viewing no-shows reduced by automatic reminders'],
     ['HubSpot', 'Google Calendar', 'Gmail', 'Web forms', 'Portal inboxes']),
    ('agencies', 'Marketing agencies',
     'Agency growth adds reporting, onboarding and client requests at the same rate as revenue — so the margin stays '
     'flat however many clients sign.',
     ['Client onboarding from signed proposal to configured project board, without re-typing',
      'Campaign reporting assembled on schedule from each ad and analytics platform',
      'Creative request intake, routing and approval status in one place',
      'Lead handling for your own pipeline, and for clients who outsource it to you'],
     ['Hours of monthly reporting returned to billable work',
      'New clients onboarded in hours rather than a fortnight',
      'Consistent delivery regardless of which account manager is on leave',
      'A reporting layer clients can read without a call'],
     ['n8n', 'Make', 'Google Sheets', 'Slack', 'Meta & Google Ads APIs', 'HubSpot']),
    ('lead-generation', 'Lead generation',
     'The cost per lead is known. What happens after the form is filled usually is not — response times, contact '
     'attempts and hand-raises all happen inconsistently.',
     ['Multi-channel capture into one intake with source attribution preserved',
      'Scoring against criteria that correlate with closed revenue, not just form completion',
      'Immediate routing to the right owner with a follow-up cadence attached',
      'Deduplication and suppression so nobody gets the same email twice'],
     ['Response time measured in minutes',
      'Sales effort concentrated on leads with real intent',
      'Attribution that survives all the way to the CRM record',
      'A documented reason for every lead that was dropped'],
     ['Webhooks', 'HubSpot', 'Pipedrive', 'Google Sheets', 'Twilio', 'Gmail']),
    ('support', 'Customer support',
     'Response time is the thing customers complain about, and it degrades exactly when volume spikes — which is also '
     'when customers are most likely to leave.',
     ['Inbound tickets classified by intent, product area and urgency',
      'Replies drafted from your own documentation, with the source attached for review',
      'Automatic answers only where confidence is high and the risk is low',
      'Escalation to a person with the full thread and history attached'],
     ['First response in minutes, day or night',
      'Repeat questions handled without human time',
      'Consistent answers that match published policy',
      'Support capacity that grows without a hire for every increase in volume'],
     ['Gmail', 'Outlook', 'Zendesk', 'Help-centre content', 'Slack', 'CRM records']),
    ('operations', 'Small business operations',
     'The owner is the integration layer. Quotes, invoices, scheduling and stock all pass through one person, and the '
     'business stops when they take a week off.',
     ['Quotes and proposals generated from a template with the correct pricing applied',
      'Invoices raised from completed work and reconciled against payments received',
      'Scheduling, reminders and rescheduling handled without a phone call',
      'A weekly operating summary assembled and sent automatically'],
     ['Owner time returned to the work that actually grows the business',
      'Fewer invoicing errors and less chasing for payment',
      'Processes that keep running while the owner is away',
      'A weekly view of the business that does not need to be built by hand'],
     ['Google Workspace', 'Xero / QuickBooks', 'Stripe', 'Airtable', 'n8n', 'Calendly-style schedulers']),
]


def solutions():
    blocks = []
    for anchor, title, problem, builds, outcomes, tools in SOLUTIONS:
        blocks.append('''
    <section class="detail" id="{anchor}">
      <div class="wrap detail-grid">
        <div class="reveal">
          <h2>{title}</h2>
          <p style="font-size:1.05rem;color:var(--text);margin-top:14px">{problem}</p>
          <h3>What we automate</h3>
          <ul class="outcome-list">{builds}</ul>
        </div>
        <aside class="detail-aside reveal">
          <h3>What changes</h3>
          <ul class="checklist" style="gap:11px;font-size:.92rem">{outcomes}</ul>
          <h3>Typical stack</h3>
          <ul class="integration-list">{tools}</ul>
          <a class="btn btn-ghost btn-sm" style="margin-top:20px" href="/contact.html">Talk about this workflow</a>
        </aside>
      </div>
    </section>'''.format(
            anchor=anchor, title=title, problem=problem,
            builds=''.join('<li>%s</li>' % b for b in builds),
            outcomes=''.join('<li><span>%s</span></li>' % o for o in outcomes),
            tools=''.join('<li>%s</li>' % t for t in tools)))

    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">Solutions</p>
        <h1>The same automation principles, applied to five kinds of business.</h1>
        <p class="lede">The technology does not change much between industries. What changes is which process costs the
           most, who has to touch it, and what a mistake costs. These are the patterns we build most often.</p>
      </div>
    </section>
    {blocks}
    '''.format(blocks=''.join(blocks)) + cta_band(
        'Your industry not listed?',
        'If the work is repetitive and rule-based, the principles carry over. Tell us how the process runs and we will '
        'map it against what we know.',
        ('/contact.html', 'Send an enquiry'),
        ('/services.html', 'See the services'))

    page(
        title='Automation Solutions by Industry | Elite Bot Studios',
        desc='AI automation for real estate, marketing agencies, lead generation, customer support and small '
             'business operations — what we automate and what changes.',
        path='/solutions.html',
        body=body,
    )


# Re-exported so build_site.py can call every page from one module.
from pages_more import work, about, contact, book_call, privacy, terms, page_404, offline  # noqa: E402,F401
