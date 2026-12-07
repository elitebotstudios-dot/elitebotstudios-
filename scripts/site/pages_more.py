# -*- coding: utf-8 -*-
"""Page bodies: work, about, contact, book-call, legal, 404, offline.

The work page carries the one genuinely interactive demonstration. Everything
that is not built is labelled `badge-spec` and described as a specification, not
as a product.
"""
import json

from build import page, write, EMAIL, SITE_BUILD
from pages_agency import cta_band, faq_block, faq_schema, ICONS

# --------------------------------------------------------------------------- #
# Work — five demonstrations
# --------------------------------------------------------------------------- #
DEMOS = [
    {
        'anchor': 'lead-qualification', 'live': True,
        'title': 'AI lead qualification',
        'summary': 'Reads an incoming lead, scores it against five weighted signals, decides the route, and drafts the '
                   'first reply. Fully interactive on this page.',
        'how': ['Five inputs: budget signal, timeline, service fit, company size and source quality.',
                'Each input maps to a weighted score, out of a visible maximum.',
                'The total places the lead in one of three routes: priority call, nurture sequence, or no sales contact.',
                'The route determines the reply that gets drafted — the tone and the ask change with the verdict.'],
        'honest': 'The version below is a deterministic rules engine running in your browser. In a production build the '
                  'same logic runs server-side with enrichment data, writes to the CRM, and logs the decision. We are '
                  'not presenting this as a trained model, because it is not one.',
    },
    {
        'anchor': 'crm-management', 'live': False,
        'title': 'Automated CRM lead management',
        'summary': 'The pipeline wrapped around the scorer: capture, enrich, deduplicate, write to the CRM, notify the '
                   'right person, and schedule the follow-up.',
        'how': ['A form, ad platform or portal posts a webhook to the intake endpoint.',
                'The payload is validated and normalised, then enriched with company and source data.',
                'Duplicates are matched on email and domain before anything is created.',
                'The qualification score is computed and attached to the record.',
                'A CRM deal is created or updated, an activity is logged, and the owner is notified in Slack or email.',
                'Failures retry with backoff, then raise an alert — the lead is never silently lost.'],
        'honest': 'Not built as a live demo: it requires a CRM account, credentials and a delivery endpoint, which we do '
                  'not create for a public demonstration. The specification above is the build we would implement, and '
                  'it is what the scoping document for this service is based on.',
    },
    {
        'anchor': 'support-assistant', 'live': False,
        'title': 'AI customer support assistant',
        'summary': 'Classifies inbound messages, answers from your own documentation, and hands off to a person with '
                   'full context when the answer is not clear.',
        'how': ['Inbound email or helpdesk message is classified by intent, product area and urgency.',
                'Relevant passages are retrieved from your documentation and attached to the draft.',
                'Confidence and risk are evaluated: clear, low-risk questions can be answered automatically.',
                'Everything else is queued for a person with the source passage and history attached.',
                'Unresolved threads escalate after a defined interval rather than waiting indefinitely.'],
        'honest': 'Not built as a live demo: an honest version needs a real documentation set and a real mailbox, and a '
                  'generic bot answering invented questions would prove nothing. This is a specification.',
    },
    {
        'anchor': 'email-followup', 'live': False,
        'title': 'Automated email follow-up',
        'summary': 'A follow-up sequence that runs on schedule, stops when someone replies, and escalates when a contact '
                   'goes quiet at the wrong moment.',
        'how': ['Contacts enter a sequence based on the qualification route, not a manual decision.',
                'Each step has a defined delay, template and success condition.',
                'Replies are detected and the sequence stops immediately — nobody receives step four after answering.',
                'Non-opens and non-replies trigger a different branch, not just another identical email.',
                'Bounced and unsubscribed addresses are suppressed across every sequence.'],
        'honest': 'Not built as a live demo: it sends real email and therefore needs a verified sending domain and a real '
                  'audience. This is a specification.',
    },
    {
        'anchor': 'appointment-booking', 'live': False,
        'title': 'Appointment booking',
        'summary': 'Availability checked, slot offered, booking confirmed, reminders sent, and the CRM updated — without '
                   'a single manual step.',
        'how': ['A request to book arrives from a form, a link or an email reply.',
                'Availability is read from the calendar, respecting buffers and time zones.',
                'Two or three slots are offered and the booking is written on confirmation.',
                'Confirmation and reminders are sent automatically, with a reschedule path.',
                'The CRM record is updated and the meeting owner notified with context.'],
        'honest': 'Not built as a live demo: it depends on a calendar account, and we do not invent a booking link. The '
                  'booking integration for this site itself is pending a scheduling tool being chosen — see the '
                  'book-a-call page.',
    },
]


def _demo_card(d):
    badge = ('<span class="badge badge-live">Working demonstration</span>' if d['live']
             else '<span class="badge badge-spec">Specification — not built</span>')
    steps = ''.join('<li>%s</li>' % s for s in d['how'])
    cta = ('<a class="card-link" href="#leadDemo">Try the live demo <span aria-hidden="true">→</span></a>'
           if d['live'] else '')
    return '''
    <section class="detail" id="{anchor}">
      <div class="wrap detail-grid">
        <div class="reveal">
          <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-bottom:16px">{badge}</div>
          <h2>{title}</h2>
          <p style="margin-top:14px;font-size:1.05rem;color:var(--text)">{summary}</p>
          <h3>How the system works</h3>
          <ul class="outcome-list">{steps}</ul>
        </div>
        <aside class="detail-aside reveal">
          <h3>What is actually here</h3>
          <p style="font-size:.88rem">{honest}</p>
          {cta}
          <h3>Build this for your business</h3>
          <p style="font-size:.88rem;margin-bottom:16px">The scope, the integrations and the price are agreed before any '
             build starts.</p>
          <a class="btn btn-primary btn-sm" style="width:100%" href="/contact.html">Start a conversation</a>
        </aside>
      </div>
    </section>'''.format(badge=badge, anchor=d['anchor'], title=d['title'], summary=d['summary'],
                         steps=steps, honest=d['honest'], cta=cta)


DEMO_HTML = '''
    <div class="demo-shell" id="leadDemo">
      <div class="demo-head">
        <h2>Live demonstration — lead qualification engine</h2>
        <span class="badge badge-live">Runs in your browser</span>
      </div>
      <div class="demo-body">
        <div class="demo-form">
          <label class="field">
            <span>Lead name</span>
            <input type="text" name="leadName" value="Sarah Whitfield" autocomplete="off" />
          </label>
          <label class="field">
            <span>Company <span class="hint">(optional)</span></span>
            <input type="text" name="leadCompany" value="Northgate Property Group" autocomplete="off" />
          </label>
          <label class="field">
            <span>Budget signal</span>
            <select name="budget">
              <option value="high">Budget confirmed and approved</option>
              <option value="mid" selected>Budget exists, needs sign-off</option>
              <option value="low">Small budget, price sensitive</option>
              <option value="none">No budget discussed yet</option>
            </select>
          </label>
          <label class="field">
            <span>Timeline</span>
            <select name="timeline">
              <option value="urgent">Needs this live this month</option>
              <option value="month" selected>Next 1–2 months</option>
              <option value="quarter">This quarter or later</option>
              <option value="browsing">Just researching</option>
            </select>
          </label>
          <label class="field">
            <span>Service fit</span>
            <select name="fit">
              <option value="core" selected>Directly one of our five services</option>
              <option value="adjacent">Related but vague</option>
              <option value="unclear">Not clear yet</option>
            </select>
          </label>
          <label class="field">
            <span>Company size</span>
            <select name="size">
              <option value="large">50+ people</option>
              <option value="mid" selected>11–50 people</option>
              <option value="small">2–10 people</option>
              <option value="solo">Solo operator</option>
            </select>
          </label>
          <label class="field">
            <span>Source</span>
            <select name="channel">
              <option value="referral">Referral</option>
              <option value="search" selected>Organic search</option>
              <option value="social">Social / DM</option>
              <option value="cold">Cold outreach</option>
            </select>
          </label>
          <p class="demo-note">Change any value — the score, the route and the drafted reply update immediately.</p>
        </div>
        <div class="demo-out">
          <div class="demo-score">
            <b data-out="score">0</b>
            <span>/ 100 fit score</span>
            <span class="demo-verdict" data-out="verdict" data-v="warm">—</span>
          </div>
          <div class="demo-bars" data-out="bars" aria-live="polite"></div>
          <div>
            <h3 style="font-size:.78rem;letter-spacing:.15em;text-transform:uppercase;color:var(--faint);margin-bottom:8px">Routing decision</h3>
            <p data-out="route" style="font-size:.9rem;color:var(--muted);margin:0"></p>
          </div>
          <div>
            <h3 style="font-size:.78rem;letter-spacing:.15em;text-transform:uppercase;color:var(--faint);margin-bottom:8px">Next action</h3>
            <p data-out="action" style="font-size:.9rem;color:var(--muted);margin:0"></p>
          </div>
          <div>
            <h3 style="font-size:.78rem;letter-spacing:.15em;text-transform:uppercase;color:var(--faint);margin-bottom:8px">Drafted reply</h3>
            <div class="demo-mail" data-out="mail"></div>
          </div>
        </div>
      </div>
    </div>'''


def work():
    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">Work &amp; demonstrations</p>
        <h1>Five automation systems, shown with their status attached.</h1>
        <p class="lede">Nothing on this page is client work. These are demonstrations we built to show how we design
           systems — one of them runs live on this page, the rest are specifications we are willing to publish in full
           before you commission anything.</p>
        <p class="lede" style="margin-top:14px;font-size:.92rem;color:var(--faint)">We do not publish client names,
           logos or testimonials we have not earned. When this page has real work on it, it will say so.</p>
      </div>
    </section>

    <section class="section" style="padding-top:clamp(20px,3vw,36px)">
      <div class="wrap">{demo}</div>
    </section>

    {cards}
    '''.format(demo=DEMO_HTML, cards=''.join(_demo_card(d) for d in DEMOS)) + cta_band(
        'Want one of these built for your business?',
        'Pick the closest demonstration, tell us how your version differs, and we will scope it from there.',
        ('/book-call.html', 'Book a discovery call'),
        ('/contact.html', 'Send an enquiry'))

    page(
        title='Automation Demonstrations & Specifications | Elite Bot Studios',
        desc='Five automation systems shown honestly: a live lead qualification demo, plus specifications for '
             'CRM management, AI support, follow-up and booking.',
        path='/work.html',
        body=body,
    )


# --------------------------------------------------------------------------- #
# About
# --------------------------------------------------------------------------- #
def about():
    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">About</p>
        <h1>An automation studio built around one belief: the work should speak first.</h1>
        <p class="lede">Elite Bot Studios designs and builds AI automation systems for small and medium-sized businesses —
           the kind where a saved hour is a real hour, and a broken workflow is a real cost.</p>
      </div>
    </section>

    <section class="section" style="padding-top:clamp(24px,3vw,40px)">
      <div class="wrap feature-split">
        <div class="reveal">
          <h2 style="margin-bottom:18px">Mission</h2>
          <p style="color:var(--muted)">Most businesses do not fail to grow because they lack software. They stall
             because the work between the software — the copying, chasing, checking and reminding — consumes the hours
             that should go into customers.</p>
          <p style="color:var(--muted)">Our job is to remove that work. Not with a demo, and not with another dashboard,
             but with systems that run quietly in the background: capturing leads, routing enquiries, answering the same
             question for the hundredth time, and keeping records consistent.</p>
          <p style="color:var(--muted)">The measure of success is simple. A process that took eight manual steps now takes
             one, and the person who used to own it is doing something more valuable.</p>
        </div>
        <div class="reveal">
          <div class="flow-card" style="padding:24px">
            <div class="flow-head"><span class="flow-title">What we do not claim</span></div>
            <ul class="outcome-list">
              <li>No client logos or testimonials until clients have agreed to them</li>
              <li>No invented team page, history or certification badges</li>
              <li>No claim that a service is production-ready before it has been built and tested</li>
              <li>No case study numbers we cannot show the working for</li>
            </ul>
            <p class="demo-note" style="margin-top:16px">This is deliberate. A studio's first asset is whether what it
               says can be checked.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap">
        <div class="section-head reveal">
          <p class="eyebrow">Technical capability</p>
          <h2>What we can actually build.</h2>
          <p>These are the areas we work in directly — not a list of everything the internet runs on.</p>
        </div>
        <div class="grid grid-3">
          <article class="card reveal">
            <div class="card-icon">{i_agent}</div>
            <h3>Agent and LLM engineering</h3>
            <p>Scoped agents with defined tools, decision boundaries and escalation paths. Prompt and tool design,
               retrieval over your own documents, structured outputs, and run logs that show what happened.</p>
            <div class="card-tags"><span class="tag">Agent design</span><span class="tag">Retrieval</span><span class="tag">Structured output</span></div>
          </article>
          <article class="card reveal">
            <div class="card-icon">{i_workflow}</div>
            <h3>Workflow engineering</h3>
            <p>n8n and Make builds with explicit branching, retries, idempotency and alerting. Where the no-code layer
               cannot express the logic, we write the service ourselves.</p>
            <div class="card-tags"><span class="tag">n8n</span><span class="tag">Make</span><span class="tag">Error handling</span></div>
          </article>
          <article class="card reveal">
            <div class="card-icon">{i_crm}</div>
            <h3>Integration and data</h3>
            <p>REST and GraphQL APIs, webhooks, OAuth flows, field mapping, deduplication and conflict handling across
               CRMs, spreadsheets and internal systems.</p>
            <div class="card-tags"><span class="tag">REST / GraphQL</span><span class="tag">Webhooks</span><span class="tag">CRMs</span></div>
          </article>
          <article class="card reveal">
            <div class="card-icon">{i_support}</div>
            <h3>Support automation</h3>
            <p>Classification, retrieval-grounded reply drafting, confidence thresholds and human handoff — designed so
               the bot stays inside the cases it can actually handle.</p>
            <div class="card-tags"><span class="tag">Classification</span><span class="tag">Grounding</span><span class="tag">Handoff</span></div>
          </article>
          <article class="card reveal">
            <div class="card-icon">{i_shield}</div>
            <h3>Security and access</h3>
            <p>Least-privilege access, credentials in environment variables rather than code, data retention agreed in
               writing, and audit trails on anything that changes a record.</p>
            <div class="card-tags"><span class="tag">Least privilege</span><span class="tag">Env vars</span><span class="tag">Audit logs</span></div>
          </article>
          <article class="card reveal">
            <div class="card-icon">{i_chart}</div>
            <h3>Measurement</h3>
            <p>A system that cannot be measured cannot be justified. Every build carries a defined success metric —
               response time, hours saved, error rate — recorded before launch.</p>
            <div class="card-tags"><span class="tag">Baselines</span><span class="tag">Instrumentation</span><span class="tag">Reporting</span></div>
          </article>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head reveal">
          <p class="eyebrow">Approach</p>
          <h2>Four working rules that shape every engagement.</h2>
        </div>
        <div class="grid grid-2">
          <article class="card reveal">
            <h3>Understand before automating</h3>
            <p>Some of the work we are asked to automate should not be automated — it should be simplified, or given to
               a different person, or deleted. Saying so early saves everyone money.</p>
          </article>
          <article class="card reveal">
            <h3>Build the smallest system that works</h3>
            <p>Fewer moving parts, fewer things to break. The second version can always add the branch nobody needed
               on day one.</p>
          </article>
          <article class="card reveal">
            <h3>Make failure visible and boring</h3>
            <p>Any workflow will fail eventually. The difference between a resilient system and a fragile one is whether
               you find out from an alert or from a customer.</p>
          </article>
          <article class="card reveal">
            <h3>Leave the client independent</h3>
            <p>Documentation, exported workflows and credentials in your accounts. If you ever want to take the work
               elsewhere, nothing we built should stop you.</p>
          </article>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="wrap feature-split">
        <div class="reveal">
          <h2 style="margin-bottom:16px">Who you are talking to</h2>
          <p style="color:var(--muted)">Enquiries come to one address and are answered by the person who would scope and
             build the system. There is no account layer, no proposal template written by a sales team, and no
             subcontracting of the technical decisions.</p>
          <p style="color:var(--muted)">The first conversation is 20 minutes and free. It exists to work out whether
             automation is the right answer — including the case where it is not.</p>
          <div class="hero-actions" style="margin-top:24px">
            <a class="btn btn-primary" href="/book-call.html">Book a discovery call</a>
            <a class="btn btn-ghost" href="/contact.html">Send an enquiry</a>
          </div>
        </div>
        <aside class="detail-aside reveal">
          <h3>Working with clients in</h3>
          <ul class="integration-list">
            <li>United States</li><li>United Kingdom</li><li>Australia</li><li>Germany</li><li>Worldwide (async)</li>
          </ul>
          <h3>Delivered remotely</h3>
          <p style="font-size:.9rem">All work is delivered remotely, in writing, with calls scheduled to overlap your
             working day where time zones allow.</p>
          <h3>Contact</h3>
          <p style="font-size:.9rem"><a href="mailto:{email}" style="color:var(--blue)">{email}</a></p>
        </aside>
      </div>
    </section>
    '''.format(email=EMAIL, i_agent=ICONS['agent'], i_workflow=ICONS['workflow'], i_crm=ICONS['crm'],
               i_support=ICONS['support'], i_shield=ICONS['shield'], i_chart=ICONS['chart']) + cta_band()

    page(
        title='About Elite Bot Studios — AI Automation Studio',
        desc='Elite Bot Studios builds AI automation systems for small businesses: agents, workflow automation, '
             'lead management, support and CRM integrations.',
        path='/about.html',
        body=body,
    )


# --------------------------------------------------------------------------- #
# Contact
# --------------------------------------------------------------------------- #
SERVICE_OPTIONS = [
    ('ai-agents', 'AI agent development'),
    ('workflow-automation', 'Business workflow automation'),
    ('lead-management', 'Lead management automation'),
    ('customer-support', 'AI customer support'),
    ('crm-integrations', 'CRM & business integrations'),
    ('not-sure', 'Not sure yet — help me decide'),
]
BUDGET_OPTIONS = [
    ('', 'Prefer not to say'),
    ('under-2k', 'Under $2,000'),
    ('2k-5k', '$2,000 – $5,000'),
    ('5k-15k', '$5,000 – $15,000'),
    ('15k-plus', '$15,000+'),
    ('retainer', 'Ongoing retainer'),
]


def _contact_form(show_budget=True):
    service_opts = ''.join('<option value="%s">%s</option>' % (v, l) for v, l in SERVICE_OPTIONS)
    budget_field = ''
    if show_budget:
        budget_field = '''
            <label class="field">
              <span>Budget range <span class="hint">(optional)</span></span>
              <select name="budget">{opts}</select>
            </label>'''.format(opts=''.join('<option value="%s">%s</option>' % (v, l) for v, l in BUDGET_OPTIONS))
    return '''
      <form id="contactForm" action="/api/contact" method="POST" novalidate>
        <div class="form-grid">
          <div class="form-row">
            <label class="field">
              <span>Your name</span>
              <input type="text" name="name" autocomplete="name" required placeholder="Full name" />
            </label>
            <label class="field">
              <span>Business email</span>
              <input type="email" name="email" autocomplete="email" required placeholder="you@company.com" />
            </label>
          </div>
          <div class="form-row">
            <label class="field">
              <span>Company <span class="hint">(optional)</span></span>
              <input type="text" name="company" autocomplete="organization" placeholder="Company name" />
            </label>
            <label class="field">
              <span>Service required</span>
              <select name="service" required>
                <option value="">Select a service</option>
                {service_opts}
              </select>
            </label>
          </div>
          <label class="field">
            <span>The process you want automated</span>
            <textarea name="message" required placeholder="What happens today, which tools are involved, roughly how many hours a week it takes."></textarea>
            <span class="hint">The more specific you are, the more useful the first reply will be.</span>
          </label>
          {budget_field}
          <div class="honeypot" aria-hidden="true">
            <label>Website<input type="text" name="website" tabindex="-1" autocomplete="off" /></label>
          </div>
          <div class="form-status" id="formStatus" aria-live="polite"></div>
          <div>
            <button class="btn btn-primary btn-lg" type="submit">Send enquiry</button>
            <p class="hint" style="margin-top:12px">We reply to business enquiries within one working day.
               No newsletters, no automated drip.</p>
          </div>
        </div>
      </form>'''.format(service_opts=service_opts, budget_field=budget_field)


def contact():
    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">Contact</p>
        <h1>Describe the process. We will tell you what is worth automating.</h1>
        <p class="lede">One form, one reply, from the person who would do the work. If you would rather talk it through
           first, book a 20-minute discovery call instead.</p>
      </div>
    </section>

    <section class="section" style="padding-top:clamp(16px,2.5vw,28px)">
      <div class="wrap detail-grid">
        <div class="reveal">{form}</div>
        <aside class="detail-aside reveal">
          <h2>Direct email</h2>
          <p style="font-size:.92rem"><a href="mailto:{email}" style="color:var(--blue)">{email}</a></p>
          <h2>Response time</h2>
          <p style="font-size:.92rem">Business enquiries are answered within one working day, Monday to Friday.</p>
          <h2>What happens next</h2>
          <ul class="outcome-list">
            <li>We read your description and reply with a straight answer: whether automation fits, and which service it falls under.</li>
            <li>If it fits, we offer a 20-minute discovery call to map the workflow.</li>
            <li>If it does not, we say why — and what we would do instead.</li>
          </ul>
          <h2>Before you send</h2>
          <p style="font-size:.9rem">Helpful details: the tools involved, how often the process runs, roughly how long it
             takes each time, and who owns it today.</p>
        </aside>
      </div>
    </section>
    '''.format(form=_contact_form(), email=EMAIL)

    page(
        title='Contact Elite Bot Studios — AI Automation Enquiries',
        desc='Tell us which business process is costing you the most hours. We reply to AI automation enquiries within '
             'one working day.',
        path='/contact.html',
        body=body,
    )


# --------------------------------------------------------------------------- #
# Book a call
#
# There is deliberately NO booking URL in this page. No Calendly (or equivalent)
# account has been created or authorised for this site, and inventing a link
# would send prospects to a page that does not exist. Instead the page describes
# the call honestly and routes to the enquiry form, which is fully working.
# To route this to a real scheduler later, insert the embed into
# <div id="bookingEmbed"> and replace the fallback panel below it.
# --------------------------------------------------------------------------- #
def book_call():
    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">Discovery call</p>
        <h1>Twenty minutes, no pitch deck, no obligation.</h1>
        <p class="lede">The call exists to work out whether automation is the right answer for the process you have in
           mind. If it is not, you will hear that on the call rather than in a proposal three weeks later.</p>
      </div>
    </section>

    <section class="section" style="padding-top:clamp(16px,2.5vw,28px)">
      <div class="wrap detail-grid">
        <div class="reveal">
          <h2 style="margin-bottom:18px">What happens on the call</h2>
          <ul class="outcome-list" style="font-size:1rem;gap:14px">
            <li><strong>Minutes 0–5.</strong> You describe the process that is costing the most time. No preparation needed.</li>
            <li><strong>Minutes 5–12.</strong> We map it out live — the tools, the steps, the exceptions, and where the manual work actually sits.</li>
            <li><strong>Minutes 12–18.</strong> We say whether it is worth automating, what the smallest useful build would be, and what it would involve.</li>
            <li><strong>Minutes 18–20.</strong> If it is a fit, we agree the next step. If it is not, we tell you what we would do instead.</li>
          </ul>

          <h2 style="margin:34px 0 12px">How to request a slot</h2>
          <p style="color:var(--muted);max-width:62ch">Send the enquiry form with a short description of the process and
             the hours that suit you. We reply within one working day with two or three times, and one of them will be
             made to work.</p>
          <p style="color:var(--muted);max-width:62ch">If you would rather email directly, write to
             <a href="mailto:{email}" style="color:var(--blue)">{email}</a> with “discovery call” in the subject line.</p>

          <div class="hero-actions" style="margin-top:26px">
            <a class="btn btn-primary btn-lg" href="/contact.html?service=not-sure">Request a discovery call</a>
            <a class="btn btn-ghost btn-lg" href="mailto:{email}?subject=Discovery%20call">Email instead</a>
          </div>

          <div class="demo-note" style="margin-top:26px;max-width:62ch">
            Scheduling is currently arranged by reply rather than through an online calendar. This page is the
            integration point for a scheduling tool — when one is connected, the times will appear here directly and
            this note will be removed.
          </div>
        </div>

        <aside class="detail-aside reveal">
          <div id="bookingEmbed" aria-live="polite"></div>
          <h3>Useful to bring</h3>
          <ul class="outcome-list">
            <li>The tools involved today (CRM, spreadsheets, inbox, scheduling)</li>
            <li>Roughly how often the process runs and how long it takes</li>
            <li>Who owns it now, and what happens when they are away</li>
            <li>What you would want to be true six months from now</li>
          </ul>
          <h3>Who the call is with</h3>
          <p style="font-size:.9rem">The person who would scope and build the system — not a sales representative.</p>
          <h3>Time zones</h3>
          <p style="font-size:.9rem">Calls are scheduled to overlap your working day across the US, UK, Australia and
             Germany. Async written detail works just as well if a call is awkward.</p>
        </aside>
      </div>
    </section>
    '''.format(email=EMAIL) + cta_band(
        'Prefer to send the detail first in writing?',
        'The enquiry form is the other route in — and often the faster one, because the detail is already there when we '
        'reply.',
        ('/contact.html', 'Send an enquiry'),
        ('/work.html', 'See the demonstrations'))

    page(
        title='Book a Discovery Call — Elite Bot Studios',
        desc='A free 20-minute call to work out whether your business process is worth automating, what the smallest '
             'useful build would be, and what it would involve.',
        path='/book-call.html',
        body=body,
    )


# --------------------------------------------------------------------------- #
# Legal
# --------------------------------------------------------------------------- #
def privacy():
    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">Legal</p>
        <h1>Privacy notice</h1>
        <p class="lede">Last updated 22 August 2026. This notice explains what this website collects and why.</p>
      </div>
    </section>
    <section class="section" style="padding-top:clamp(12px,2vw,24px)">
      <div class="wrap" style="max-width:820px">
        <div class="detail" style="border:0;padding:0">
          <h2 style="margin-bottom:12px">What we collect</h2>
          <p style="color:var(--muted)">If you submit the enquiry form, we receive the name, email address, company name,
             service selection, budget range (optional) and project description you provide. Nothing else is collected by
             the form.</p>
          <h3>Analytics</h3>
          <p style="color:var(--muted)">This site uses Google Analytics 4 to measure aggregate traffic — pages viewed,
             referral source and approximate region. Analytics is loaded after the page renders and is not used to
             identify individuals.</p>
          <h3>Cookies</h3>
          <p style="color:var(--muted)">No advertising or profiling cookies are set. Analytics cookies are set by Google
             Analytics as described above. Your browser settings can block them without affecting the site.</p>
          <h3>How enquiries are used</h3>
          <p style="color:var(--muted)">Enquiry details are used to reply to you and, if we work together, to deliver the
             project. They are not sold, rented or added to a marketing list you did not ask for.</p>
          <h3>Retention</h3>
          <p style="color:var(--muted)">Enquiries are kept for as long as needed to deal with the request and any resulting
             engagement, then deleted on request.</p>
          <h3>Your rights</h3>
          <p style="color:var(--muted)">You can ask what personal data we hold about you, ask for it to be corrected, or
             ask for it to be deleted. Write to
             <a href="mailto:{email}" style="color:var(--blue)">{email}</a>.</p>
          <h3>Third parties</h3>
          <p style="color:var(--muted)">The site is hosted by Vercel. Form submissions are delivered by email using a
             transactional email provider. Analytics is provided by Google. No other third party receives enquiry data.</p>
        </div>
      </div>
    </section>'''.format(email=EMAIL)

    page('Privacy Notice | Elite Bot Studios',
         'What the Elite Bot Studios website collects, why, and how to have it removed.',
         '/privacy.html', body)


def terms():
    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">Legal</p>
        <h1>Terms of use</h1>
        <p class="lede">Last updated 22 August 2026.</p>
      </div>
    </section>
    <section class="section" style="padding-top:clamp(12px,2vw,24px)">
      <div class="wrap" style="max-width:820px">
        <div class="detail" style="border:0;padding:0">
          <h2 style="margin-bottom:12px">Website content</h2>
          <p style="color:var(--muted)">The material on this site is provided for information. Descriptions of services
             describe the work we offer to scope and build; they are not a guarantee of a specific outcome for a specific
             business. Client engagements are governed by a separate written agreement.</p>
          <h3>Demonstrations</h3>
          <p style="color:var(--muted)">Interactive features on this site are demonstrations. The lead qualification tool
             runs entirely in your browser, sends nothing anywhere, and is a rules-based illustration of a workflow we
             would implement — not a trained model and not a client deliverable.</p>
          <h3>No client relationship</h3>
          <p style="color:var(--muted)">Submitting an enquiry does not create a contract. Work begins only under a signed
             agreement with a defined scope.</p>
          <h3>Intellectual property</h3>
          <p style="color:var(--muted)">Site content, design and code are the property of Elite Bot Studios. Systems built
             for a client are handed over as agreed in that client's contract.</p>
          <h3>Liability</h3>
          <p style="color:var(--muted)">The site is provided as is. We take reasonable care to keep it accurate and
             available, but we do not warrant uninterrupted access.</p>
          <h3>Contact</h3>
          <p style="color:var(--muted)">Questions about these terms: <a href="mailto:{email}" style="color:var(--blue)">{email}</a></p>
        </div>
      </div>
    </section>'''.format(email=EMAIL)

    page('Terms of Use | Elite Bot Studios',
         'Terms covering use of the Elite Bot Studios website and the demonstrations published on it.',
         '/terms.html', body)


def page_404():
    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">404</p>
        <h1>That page does not exist.</h1>
        <p class="lede">The link may be out of date, or the page may have been part of the previous version of this site.
           Everything below is current.</p>
        <div class="hero-actions" style="margin-top:26px">
          <a class="btn btn-primary" href="/">Back to the homepage</a>
          <a class="btn btn-ghost" href="/services.html">See the services</a>
        </div>
      </div>
    </section>'''
    page('Page not found | Elite Bot Studios',
         'That page could not be found. Browse the services, solutions and demonstrations instead.',
         '/404.html', body)


def offline():
    body = '''
    <section class="page-head">
      <div class="wrap">
        <p class="eyebrow">Offline</p>
        <h1>You are offline.</h1>
        <p class="lede">This page was cached so you would see something useful rather than a browser error. Reconnect and
           the site will load normally.</p>
        <div class="hero-actions" style="margin-top:26px">
          <a class="btn btn-primary" href="/">Try the homepage</a>
        </div>
      </div>
    </section>'''
    page('Offline | Elite Bot Studios',
         'You are offline, so this cached page is all that is available right now. Reconnect to load the full site.',
         '/offline.html', body)
