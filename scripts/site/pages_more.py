# -*- coding: utf-8 -*-
"""Page bodies: work, about, contact, request-a-call, legal, 404, offline.

The work page carries the one genuinely interactive system on the site. Anything
not built is presented as a written specification, in a table, with its status
in the same row — never as a product.
"""
from build import page, EMAIL, SITE_BUILD, SITE_UPDATED
from pages_agency import cta_band, faq_block, faq_schema

# --------------------------------------------------------------------------- #
# Work
# --------------------------------------------------------------------------- #
SPECS = [
    ('CRM lead management', 'Capture from any form, ad platform or portal; enrich; match duplicates; score; write to '
                            'HubSpot or Sheets; notify the owner; schedule the follow-up.',
     'Specification',
     'Needs a CRM account and a delivery endpoint, which we do not create for a public page. The written design is '
     'the same document used to scope a client build.'),
    ('Support triage assistant', 'Classify inbound email or helpdesk messages, retrieve the relevant documentation, '
                                 'draft a grounded reply, and escalate with sources attached when confidence drops.',
     'Specification',
     'A generic bot answering invented questions would demonstrate nothing. An honest version needs your '
     'documentation and your mailbox.'),
    ('Automated follow-up', 'Sequence steps with defined delays and success conditions, reply detection that stops '
                            'the sequence immediately, different branches for non-opens, and suppression across '
                            'every sequence.',
     'Specification',
     'It sends real email, so it needs a verified sending domain and a real audience before it can be shown.'),
    ('Appointment booking', 'Read calendar availability, offer two or three slots, write the booking on confirmation, '
                            'send reminders with a reschedule path, and update the CRM record.',
     'Specification',
     'Depends on a calendar account belonging to a client. We do not invent a booking link to make the demo look '
     'finished — see the note on the request-a-call page.'),
]

DEMO_NOTES = [
    ('The five inputs', 'Budget, timeline, service fit, company size and source. Each is a field a salesperson '
                        'already judges on a call; the model just applies the judgement the same way every time.'),
    ('The weights', 'Printed on the page and on the services page. You can disagree with them and change them — that '
                    'is the point of a model whose reasoning is visible.'),
    ('The route', 'Three outcomes, not two: priority call, nurture sequence, or no sales contact at all. Being able '
                  'to say "not now" without a human spending twenty minutes is worth as much as the fast routing.'),
    ('The reply', 'Drafted to match the route. The priority version asks for a specific slot; the cold version says '
                  'plainly that the timing looks wrong and closes the loop politely.'),
]


def work():
    spec_rows = ''.join(
        '<tr><td>%s</td><td>%s</td><td class="mono" style="white-space:nowrap;color:var(--gold-soft)">%s</td>'
        '<td>%s</td></tr>' % row for row in SPECS)

    notes = ''.join('<li><strong>%s.</strong> %s</li>' % n for n in DEMO_NOTES)

    body = '''
    <section class="section">
      <div class="wrap">
        <p class="slabel">Work <span>What exists, and what does not</span></p>
        <div class="head head--wide">
          <h1>One system that runs. Four that are still drawings.</h1>
          <p>Nothing on this page is client work, because we have not published any client work yet. What follows is a
             qualification engine that runs in your browser with its scoring weights printed on the page, and four
             specifications for the systems we build most often. Each is labelled for what it is.</p>
        </div>
      </div>
    </section>

    <section class="section section--tight">
      <div class="wrap">
        <div class="demo" id="leadDemo">
          <div class="demo-bar">
            <h2>Working demonstration — lead qualification</h2>
            <span class="figure-note">illustrative data &middot; rules-based, not an AI model &middot; runs locally,
              sends nothing</span>
          </div>
          <div class="demo-grid">
            <div class="demo-inputs">
              <p class="demo-caption" style="padding-bottom:12px;border-bottom:1px solid var(--rule)">
                The record below is illustrative: the name, the company and every value are examples, not a real
                enquiry. Edit any field to see the rules work.
              </p>
              <div class="field">
                <label for="d-name">Lead name</label>
                <input id="d-name" type="text" name="leadName" value="Sarah Whitfield" autocomplete="off" />
              </div>
              <div class="field">
                <label for="d-co">Company <span class="hint">(optional)</span></label>
                <input id="d-co" type="text" name="leadCompany" value="Northgate Property Group" autocomplete="off" />
              </div>
              <div class="field">
                <label for="d-budget">Budget signal</label>
                <select id="d-budget" name="budget">
                  <option value="high">Discussed and approved</option>
                  <option value="mid" selected>Exists, needs sign-off</option>
                  <option value="low">Small, price sensitive</option>
                  <option value="none">Not discussed yet</option>
                </select>
              </div>
              <div class="field">
                <label for="d-time">Timeline</label>
                <select id="d-time" name="timeline">
                  <option value="urgent">Live this month</option>
                  <option value="month" selected>Next one to two months</option>
                  <option value="quarter">This quarter or later</option>
                  <option value="browsing">Researching only</option>
                </select>
              </div>
              <div class="field">
                <label for="d-fit">Service fit</label>
                <select id="d-fit" name="fit">
                  <option value="core" selected>One of our five services</option>
                  <option value="adjacent">Related but vague</option>
                  <option value="unclear">Not clear yet</option>
                </select>
              </div>
              <div class="field">
                <label for="d-size">Company size</label>
                <select id="d-size" name="size">
                  <option value="large">50 or more people</option>
                  <option value="mid" selected>11 to 50 people</option>
                  <option value="small">2 to 10 people</option>
                  <option value="solo">Solo operator</option>
                </select>
              </div>
              <div class="field">
                <label for="d-src">Source</label>
                <select id="d-src" name="channel">
                  <option value="referral">Referral</option>
                  <option value="search" selected>Organic search</option>
                  <option value="social">Social or direct message</option>
                  <option value="cold">Cold outreach</option>
                </select>
              </div>
              <p class="demo-caption">Change anything on the left. The score, the routing decision and the drafted
                 reply update immediately.</p>
            </div>
            <div class="demo-output">
              <div class="score-row">
                <b data-out="score">0</b>
                <span>out of 100</span>
                <span class="verdict" data-out="verdict" data-v="warm">&mdash;</span>
              </div>
              <div class="bars" data-out="bars" aria-live="polite"></div>
              <div>
                <h3 style="font-family:var(--mono);font-size:.68rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-faint);font-weight:400;margin-bottom:8px">Routing decision</h3>
                <p data-out="route" style="font-size:.9rem;color:var(--ink-dim);margin:0"></p>
              </div>
              <div>
                <h3 style="font-family:var(--mono);font-size:.68rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-faint);font-weight:400;margin-bottom:8px">Next action</h3>
                <p data-out="action" style="font-size:.9rem;color:var(--ink-dim);margin:0"></p>
              </div>
              <div>
                <h3 style="font-family:var(--mono);font-size:.68rem;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-faint);font-weight:400;margin-bottom:8px">Drafted reply</h3>
                <div class="mail-out" data-out="mail"></div>
              </div>
            </div>
          </div>
        </div>

        <div class="detail-grid detail-grid--content" style="margin-top:34px">
          <div class="reveal">
            <h2 style="font-size:1.35rem">What you are looking at</h2>
            <p style="color:var(--ink-dim);margin-top:12px;font-size:.94rem">This is a rules engine, not an AI
               model. There is no language model behind it, no training data, and no request to any server: the page
               applies five fixed weights in your browser and prints the result. That is deliberate. A qualification
               model nobody can inspect is one nobody should act on, and most of the value in lead routing comes from
               applying the same judgement every time rather than from cleverness.</p>
            <p style="color:var(--ink-dim);margin-top:12px;font-size:.94rem">Everything you see on the right — the
               score, the route, the drafted email — is generated from the sample record above. None of it describes a
               real person or a real business.</p>
          </div>
          <div class="reveal"><ol class="notes">{notes}</ol></div>
        </div>
      </div>
    </section>

    <section class="section section--band">
      <div class="wrap">
        <p class="slabel">Specifications <span>Designed, published, not built</span></p>
        <div class="head">
          <h2>The other four, in full.</h2>
          <p>Written the way we would scope them for a client. If you want one of these built, the conversation
             starts from this document rather than a blank page.</p>
        </div>
        <div class="table-wrap reveal">
          <table class="spec">
            <caption>The four systems we are most often asked for</caption>
            <thead>
              <tr><th scope="col">System</th><th scope="col">What it does</th><th scope="col">Status</th>
                  <th scope="col">Why it is not a live demo</th></tr>
            </thead>
            <tbody>{spec_rows}</tbody>
          </table>
        </div>
      </div>
    </section>
    '''.format(notes=notes, spec_rows=spec_rows) + cta_band(
        'Want one of these built for your business?',
        'Pick the closest one, tell us how your version differs, and we will scope it from there.',
        ('/book-call.html', 'Request a discovery call'),
        ('/contact.html', 'Send an enquiry'))

    page(
        title='Automation work and demonstrations | Elite Bot Studios',
        desc='A lead qualification demonstration you can test, plus written specifications for CRM management, '
             'support triage, follow-up and booking. Every status labelled.',
        path='/work.html',
        body=body,
    )


# --------------------------------------------------------------------------- #
# About
# --------------------------------------------------------------------------- #
CAPABILITY = [
    ('Agents and language models',
     'Agents with a defined job, defined tools and written escalation rules. Retrieval over your own documents, '
     'structured outputs, and run logs that record what was retrieved and what was decided.'),
    ('Workflow engineering',
     'n8n and Make builds with explicit branching, idempotency, retries and alerting. Where the no-code layer cannot '
     'express the logic, we write the small service ourselves rather than bend the tool.'),
    ('Integration and data',
     'REST and GraphQL APIs, webhooks, OAuth, field mapping, deduplication and conflict rules across CRMs, accounting '
     'tools, spreadsheets and internal systems.'),
    ('Support automation',
     'Classification, retrieval-grounded drafting, confidence thresholds and handoff design — so the system stays '
     'inside the cases it can actually handle.'),
    ('Security and access',
     'Least-privilege access, credentials in environment variables rather than code, retention agreed in writing, and '
     'an audit trail on anything that changes a record.'),
    ('Measurement',
     'Every build carries a baseline taken before work starts — response time, hours per week, error rate — because a '
     'system nobody measured cannot be defended at renewal.'),
]

RULES = [
    ('Understand the process before automating it',
     'Some of the work we are asked to automate should be simplified, moved, or deleted. Finding that in week one '
     'costs you nothing. Finding it in week six costs you the build.'),
    ('Build the smallest system that works',
     'Fewer moving parts, fewer things to break, easier to hand over. The second version can add the branch nobody '
     'needed on day one.'),
    ('Make failure visible and dull',
     'Any workflow fails eventually. The difference between a resilient system and a fragile one is whether you hear '
     'about it from an alert or from an angry customer.'),
    ('Leave you independent',
     'Documentation, workflows and credentials in your accounts. Nothing we build should be the reason you cannot '
     'take the work elsewhere.'),
]


def about():
    capability = ''.join(
        '<li><span class="n">0%d</span><div><h3>%s</h3><p>%s</p></div></li>' % (i + 1, h, p)
        for i, (h, p) in enumerate(CAPABILITY))
    rules = ''.join(
        '<li><span class="n">0%d</span><div><h3>%s</h3><p>%s</p></div></li>' % (i + 1, h, p)
        for i, (h, p) in enumerate(RULES))

    body = '''
    <section class="section">
      <div class="wrap">
        <p class="slabel">About <span>How this studio works</span></p>
        <div class="head head--wide">
          <h1>We take the repetitive work out of the business, and leave the judgement with the people.</h1>
        </div>
        <div class="detail-grid detail-grid--content" style="margin-top:8px">
          <div class="reveal">
            <p style="color:var(--ink-dim)">Elite Bot Studios is an automation studio working with
               small and mid-sized companies in the US, UK, Australia and Germany. That usually means an owner or an
               operations lead who has built the business on spreadsheets, a CRM half in use, and a lot of personal
               follow-up.</p>
            <p style="color:var(--ink-dim)">Our work is to write that process down, decide which parts a system should
               own, build those parts, and hand them over with documentation. It is not complicated work when it is
               done in that order. It is expensive when it is done in the opposite one.</p>
          </div>
          <div class="reveal">
            <div class="note">
              <h2>What this page does not claim</h2>
              <ul>
                <li>No client logos, testimonials or case studies until a client has agreed to be named</li>
                <li>No invented team page, founding story or certification badges</li>
                <li>No service described as production-ready before it has been built and tested</li>
                <li>No performance figures we could not show you the working for</li>
              </ul>
              <p style="margin-top:14px;color:var(--ink-faint);font-size:.85rem">A studio's first asset is whether
                 what it says can be checked. This list is here so you can hold us to it.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section--band">
      <div class="wrap">
        <p class="slabel">01 <span>What we can build</span></p>
        <div class="head">
          <h2>Six areas of work, described without adjectives.</h2>
          <p>This is not a list of everything the internet runs on. It is the work we do directly, and the work we
             would staff rather than improvise.</p>
        </div>
        <ul class="ledger reveal">{capability}</ul>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <p class="slabel">02 <span>Four rules we work by</span></p>
        <div class="detail-grid detail-grid--content">
          <div class="reveal">
            <p class="pull">If a project can be finished with less than we proposed, it should be.</p>
          </div>
          <div class="reveal"><ul class="ledger" style="border-top:0">{rules}</ul></div>
        </div>
      </div>
    </section>

    <section class="section section--band">
      <div class="wrap">
        <p class="slabel">03 <span>Practicalities</span></p>
        <div class="detail-grid detail-grid--content">
          <div class="reveal">
            <h2>Who you speak to, and when.</h2>
            <p style="color:var(--ink-dim);margin-top:14px">Enquiries reach one inbox and are answered by the person
               who would scope and build the system. There is no account layer and no proposal written by somebody
               who will not be involved in the work. The first call is twenty minutes and free; it exists to work out
               whether automation is the right answer, including when it is not.</p>
            <div class="hero-actions" style="margin-top:24px">
              <a class="btn btn-gold" href="/book-call.html">Request a discovery call</a>
              <a class="btn btn-outline" href="/contact.html">Send an enquiry</a>
            </div>
          </div>
          <div class="reveal">
            <div class="table-wrap" tabindex="0">
              <table class="spec">
                <caption>Working arrangements</caption>
                <tbody>
                  <tr><td>Where</td><td>United States, United Kingdom, Australia, Germany. Remote worldwide where the time difference allows.</td></tr>
                  <tr><td>Delivery</td><td>Remote, written by default, with calls scheduled to overlap your working day.</td></tr>
                  <tr><td>Access</td><td>Least privilege, in your accounts wherever the platform allows it.</td></tr>
                  <tr><td>Email</td><td><a href="mailto:{email}" style="color:var(--gold-soft)">{email}</a></td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>
    '''.format(capability=capability, rules=rules, email=EMAIL) + cta_band()

    page(
        title='About the studio | Elite Bot Studios',
        desc='An automation studio for small businesses: what we build, four working rules, working '
             'arrangements, and the claims this site does not make.',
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
    ('crm-integrations', 'CRM and business integrations'),
    ('not-sure', 'Not sure yet — help me decide'),
]
BUDGET_OPTIONS = [
    ('', 'Prefer not to say'),
    ('under-2k', 'Under $2,000'),
    ('2k-5k', '$2,000 – $5,000'),
    ('5k-15k', '$5,000 – $15,000'),
    ('15k-plus', '$15,000+'),
    ('retainer', 'Ongoing arrangement'),
]


def _contact_form():
    return '''
      <form id="contactForm" action="/api/contact" method="POST" novalidate>
        <div class="form-grid">
          <div class="form-row">
            <div class="field">
              <label for="c-name">Your name</label>
              <input id="c-name" type="text" name="name" autocomplete="name" required placeholder="Full name" />
            </div>
            <div class="field">
              <label for="c-email">Business email</label>
              <input id="c-email" type="email" name="email" autocomplete="email" required placeholder="you@company.com" />
            </div>
          </div>
          <div class="form-row">
            <div class="field">
              <label for="c-company">Company <span class="hint">(optional)</span></label>
              <input id="c-company" type="text" name="company" autocomplete="organization" placeholder="Company name" />
            </div>
            <div class="field">
              <label for="c-service">Service required</label>
              <select id="c-service" name="service" required>
                <option value="">Select a service</option>
                {service_opts}
              </select>
            </div>
          </div>
          <div class="field">
            <label for="c-message">The process you want automated</label>
            <textarea id="c-message" name="message" required placeholder="What happens today, which tools are involved, roughly how many hours a week it takes, and who owns it."></textarea>
            <span class="hint">Specifics make the first reply useful. A paragraph is plenty.</span>
          </div>
          <div class="field">
            <label for="c-budget">Budget range <span class="hint">(optional)</span></label>
            <select id="c-budget" name="budget">{budget_opts}</select>
          </div>
          <div class="honeypot" aria-hidden="true">
            <label>Website<input type="text" name="website" tabindex="-1" autocomplete="off" /></label>
          </div>
          <div class="form-status" id="formStatus" aria-live="polite"></div>
          <div>
            <button class="btn btn-gold btn-lg" type="submit">Send enquiry</button>
            <p class="hint" style="margin-top:12px">Business enquiries are answered within one working day.
               No newsletter, no sequence.</p>
            <p class="hint" style="margin-top:10px">If the form does not confirm that your message was delivered, it
               was not delivered. Email
               <a href="mailto:contact@elitebotstudios.me" style="color:var(--gold-soft)">contact@elitebotstudios.me</a>
               instead — it reaches the same inbox.</p>
            <noscript>
              <p class="hint" style="margin-top:10px;color:var(--gold-soft)">This form needs JavaScript to send
                 safely. Please email
                 <a href="mailto:contact@elitebotstudios.me" style="color:var(--gold-soft)">contact@elitebotstudios.me</a>
                 with a short description of the process and we will reply within one working day.</p>
            </noscript>
          </div>
        </div>
      </form>'''.format(
        service_opts=''.join('<option value="%s">%s</option>' % o for o in SERVICE_OPTIONS),
        budget_opts=''.join('<option value="%s">%s</option>' % o for o in BUDGET_OPTIONS))


def contact():
    body = '''
    <section class="section">
      <div class="wrap">
        <p class="slabel">Contact <span>One form, one reply</span></p>
        <div class="detail-grid detail-grid--content">
          <div class="reveal">
            <h1 style="max-width:20ch">Tell us what happens today.</h1>
            <p style="color:var(--ink-dim);margin:16px 0 28px;max-width:54ch">The most useful first message describes
               the process as it runs now — the tools, the handoffs, roughly how many hours a week it costs, and who
               owns it. You do not need a specification. That is the part we do.</p>
            {form}
          </div>
          <div class="reveal">
            <div class="note">
              <h2>What happens next</h2>
              <ul>
                <li>We read it and reply with a straight answer: whether automation fits, and which of the five
                    services it falls under.</li>
                <li>If it fits, we offer a twenty-minute call to map the workflow properly.</li>
                <li>If it does not, we say why and what we would do instead.</li>
              </ul>
            </div>
            <div style="margin-top:22px">
              <p class="rail-note" style="font-family:var(--mono);font-size:.68rem;letter-spacing:.11em;text-transform:uppercase;color:var(--ink-faint);margin-bottom:8px">Direct email</p>
              <p><a href="mailto:{email}" style="color:var(--gold-soft);text-decoration:none">{email}</a></p>
              <p class="rail-note" style="font-family:var(--mono);font-size:.68rem;letter-spacing:.11em;text-transform:uppercase;color:var(--ink-faint);margin:22px 0 8px">Response time</p>
              <p style="color:var(--ink-dim);font-size:.92rem">Within one working day, Monday to Friday.</p>
              <p class="rail-note" style="font-family:var(--mono);font-size:.68rem;letter-spacing:.11em;text-transform:uppercase;color:var(--ink-faint);margin:22px 0 8px">Useful to include</p>
              <ul class="bullets">
                <li>The tools involved today</li>
                <li>How often the process runs, and how long it takes</li>
                <li>Who owns it now, and what happens when they are away</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>
    '''.format(form=_contact_form(), email=EMAIL)

    page(
        title='Contact — tell us what happens today | Elite Bot Studios',
        desc='Tell us how the process runs today. We reply to automation enquiries within one working day with '
             'a straight answer about what is worth building.',
        path='/contact.html',
        body=body,
    )


# --------------------------------------------------------------------------- #
# Request a call
#
# There is deliberately no booking widget and no Calendly URL: no scheduling
# account has been authorised for this site, and pointing at a link that does
# not exist would be worse than asking for a reply. The page describes what the
# call is and routes to the form. When a scheduler is connected, replace the
# #bookingEmbed block below.
# --------------------------------------------------------------------------- #
def book_call():
    body = '''
    <section class="section">
      <div class="wrap">
        <p class="slabel">Discovery call <span>Twenty minutes</span></p>
        <div class="head head--wide">
          <h1>What the call is, and what it is not.</h1>
          <p>It is a working conversation about one process: how it runs now, where the manual work sits, and whether
             a system should own any of it. It is not a demonstration, a pitch, or a proposal meeting. There is no
             deck.</p>
        </div>

        <h2 class="sr-only">How the twenty minutes are spent</h2>
        <div class="timeline reveal">
          <div><p class="when">0 – 5 min</p><h3>You describe the process</h3><p>No preparation needed. Just how it
            works today and where it hurts.</p></div>
          <div><p class="when">5 – 12 min</p><h3>We map it live</h3><p>The tools, the steps, the exceptions, and the
            points where somebody has to check.</p></div>
          <div><p class="when">12 – 18 min</p><h3>An honest assessment</h3><p>Whether it is worth automating, what the
            smallest useful build is, and what that would involve.</p></div>
          <div><p class="when">18 – 20 min</p><h3>Next step or no step</h3><p>If it fits, we agree what happens next.
            If not, we tell you what we would do instead.</p></div>
        </div>

        <div class="detail-grid detail-grid--content" style="margin-top:44px">
          <div class="reveal">
            <h2 style="font-size:1.4rem;margin-bottom:12px">How to request a slot</h2>
            <p style="color:var(--ink-dim);max-width:56ch">There is no online booking on this site: we have not
               connected a scheduling tool, and we would rather say that than show a calendar that goes nowhere.
               Nothing here displays availability. Send the enquiry form with a short description of the process and
               the hours that suit you. We reply within one working day with two or three times, and one of them will
               be made to work.</p>
            <p style="color:var(--ink-dim);max-width:56ch">If you would rather write directly, email
               <a href="mailto:{email}?subject=Discovery%20call" style="color:var(--gold-soft)">{email}</a> with
               &ldquo;discovery call&rdquo; in the subject line.</p>
            <div class="hero-actions" style="margin-top:26px">
              <a class="btn btn-gold btn-lg" href="/contact.html?service=not-sure">Request a call</a>
              <a class="btn btn-outline btn-lg" href="mailto:{email}?subject=Discovery%20call">Email instead</a>
            </div>
            <div id="bookingEmbed" aria-live="polite"></div>
          </div>
          <div class="reveal">
            <div class="note">
              <h2>Useful to have to hand</h2>
              <ul>
                <li>The tools involved today: CRM, spreadsheets, inbox, scheduling</li>
                <li>How often the process runs and roughly how long it takes</li>
                <li>Who owns it now, and what happens when they are away</li>
                <li>What you would want to be true six months from now</li>
              </ul>
            </div>
            <div class="table-wrap" tabindex="0" style="margin-top:22px">
              <table class="spec">
                <caption>The practical bits</caption>
                <tbody>
                  <tr><td>Cost</td><td>Nothing. No obligation, no follow-up sequence if you say no.</td></tr>
                  <tr><td>Who</td><td>The person who would scope and build the system, not a sales representative.</td></tr>
                  <tr><td>Time zones</td><td>Scheduled to overlap your working day across the US, UK, Australia and Germany.</td></tr>
                  <tr><td>Async</td><td>Written detail works just as well if a call is awkward. Plenty of projects start that way.</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>
    '''.format(email=EMAIL) + cta_band(
        'Prefer to send the detail first?',
        'The enquiry form is the other way in, and often the faster one — the detail is already written down by the '
        'time we reply.',
        ('/contact.html', 'Send an enquiry'),
        ('/work.html', 'See the demonstration'))

    page(
        title='Request a discovery call — Elite Bot Studios',
        desc='A free twenty-minute call about one process: how it runs now, what the smallest useful build would be, '
             'and whether it is worth doing at all.',
        path='/book-call.html',
        body=body,
    )


# --------------------------------------------------------------------------- #
# Legal
# --------------------------------------------------------------------------- #
def privacy():
    body = '''
    <section class="section">
      <div class="wrap wrap-narrow">
        <p class="slabel">Legal <span>Privacy notice</span></p>
        <h1>Privacy notice</h1>
        <p style="color:var(--ink-faint);margin-top:12px;font-size:.9rem">Last updated {updated}. This notice
           describes what this website does today, not what it might do later.</p>

        <h2 style="font-size:1.3rem;margin:32px 0 10px">Who we are</h2>
        <p style="color:var(--ink-dim)">Elite Bot Studios. The only contact address for data questions is
           <a href="mailto:{email}" style="color:var(--gold-soft)">{email}</a>.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">What the enquiry form collects</h2>
        <p style="color:var(--ink-dim)">Your name, business email address, company name (optional), the service you
           select, a budget range (optional), and the description you write. There is also a hidden field that only a
           bot fills in; if it is filled, the submission is discarded. Nothing else is collected, and there is no
           tracking of individual keystrokes or session recording.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Where a submission goes</h2>
        <p style="color:var(--ink-dim)">The form posts to a serverless function on Vercel, which validates the fields
           and sends the enquiry to us as an email through Resend. There is no database and no CRM record: the enquiry
           exists only as an email in our inbox.</p>
        <p style="color:var(--ink-dim)"><strong style="color:var(--ink)">Delivery is not configured at the moment of
           writing.</strong> Until it is, the function refuses the submission (HTTP 503), nothing is transmitted to
           Resend, and nothing is stored anywhere. The page tells you so at the time rather than after the fact, and
           asks you to email instead.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Analytics</h2>
        <p style="color:var(--ink-dim)">The site uses Google Analytics 4 (measurement ID G-HLQ4G5HBMZ) for aggregate
           traffic figures: pages viewed, referral source and approximate region. IP anonymisation is on. Advertising
           features and Google Signals are not enabled, and no data from this site is used for ad targeting.</p>
        <p style="color:var(--ink-dim)">The tag loads only after the page has rendered, or on your first interaction,
           so it never delays the page. It sets the usual Google Analytics cookies (<span class="mono">_ga</span> and
           <span class="mono">_ga_*</span>). Blocking them has no effect on how the site works.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">The demonstration on the work page</h2>
        <p style="color:var(--ink-dim)">The lead qualification tool runs entirely in your browser. It sends no data
           anywhere, calls no server, and stores nothing. The record it starts with is illustrative.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Third parties that receive data</h2>
        <div class="table-wrap" tabindex="0" style="margin-top:12px">
          <table class="spec">
            <caption>Who processes what</caption>
            <thead><tr><th scope="col">Provider</th><th scope="col">What it does</th><th scope="col">What it receives</th></tr></thead>
            <tbody>
              <tr><td>Vercel</td><td>Hosts the site and runs the form endpoint</td><td>Standard request data: IP address, user agent, requested URL</td></tr>
              <tr><td>Google Analytics 4</td><td>Aggregate traffic measurement</td><td>Page views, referrer, approximate location, cookie identifiers</td></tr>
              <tr><td>Resend</td><td>Sends the enquiry email — once delivery is configured</td><td>The contents of the form you submitted</td></tr>
              <tr><td>Cloudflare</td><td>DNS and proxy for the domain</td><td>Standard request data</td></tr>
            </tbody>
          </table>
        </div>
        <p style="color:var(--ink-dim);margin-top:12px">No other third party receives enquiry data. We do not sell,
           rent or share it, and we do not add you to a marketing list you did not ask for.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">How long enquiries are kept</h2>
        <p style="color:var(--ink-dim)">For as long as needed to answer you and, if we work together, to deliver the
           project. Ask us to delete an enquiry and it is deleted, subject to any record we are required to keep.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Your rights</h2>
        <p style="color:var(--ink-dim)">You can ask what personal data we hold about you, ask for it to be corrected,
           ask for a copy, or ask for it to be deleted. Write to
           <a href="mailto:{email}" style="color:var(--gold-soft)">{email}</a> and we will answer within a reasonable
           time.</p>
      </div>
    </section>'''.format(email=EMAIL, updated=SITE_UPDATED)

    page('Privacy notice | Elite Bot Studios',
         'What this website collects through its enquiry form and analytics, which providers receive it, and how to '
         'have your data removed.',
         '/privacy.html', body)


def terms():
    body = '''
    <section class="section">
      <div class="wrap wrap-narrow">
        <p class="slabel">Legal <span>Terms of use</span></p>
        <h1>Terms of use</h1>
        <p style="color:var(--ink-faint);margin-top:12px;font-size:.9rem">Last updated {updated}.</p>

        <h2 style="font-size:1.3rem;margin:32px 0 10px">This website</h2>
        <p style="color:var(--ink-dim)">The material here is provided for information. Descriptions of services
           describe work we offer to scope and build; they are not a guarantee of a particular outcome for a particular
           business. Client work is governed by a separate signed agreement, and where that agreement conflicts with
           anything on this page, the agreement wins.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Demonstrations and specifications</h2>
        <p style="color:var(--ink-dim)">The lead qualification tool on the work page is a rules-based demonstration
           that runs in your browser. It is not an AI model, not trained on any data, not connected to a server, and
           not a client deliverable. The record it starts with is illustrative — the name, company and values are
           examples. Systems described as specifications have not been built; they are written designs.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">No client work is published yet</h2>
        <p style="color:var(--ink-dim)">This site contains no client names, logos, testimonials or case studies,
           because none have been agreed with a client for publication. When that changes, the page will say so.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Call requests</h2>
        <p style="color:var(--ink-dim)">There is no online booking system connected to this site. Requesting a call
           sends us a message; no appointment exists until we confirm one in writing by email. Nothing on this site
           displays live calendar availability.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">No client relationship</h2>
        <p style="color:var(--ink-dim)">Sending an enquiry does not create a contract. Work begins only under a signed
           agreement with a defined scope, price and delivery window.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Intellectual property</h2>
        <p style="color:var(--ink-dim)">The design, copy and code of this site belong to Elite Bot Studios. Systems
           built for a client are handed over as set out in that client's agreement; the client's own systems and data
           remain theirs throughout.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Liability</h2>
        <p style="color:var(--ink-dim)">The site is provided as is. We take reasonable care to keep it accurate and
           available, but we do not warrant uninterrupted access, and we are not liable for decisions taken on the
           basis of a demonstration. Liability for client work is set out in the relevant agreement.</p>

        <h2 style="font-size:1.3rem;margin:28px 0 10px">Contact</h2>
        <p style="color:var(--ink-dim)">Questions about these terms:
           <a href="mailto:{email}" style="color:var(--gold-soft)">{email}</a></p>
      </div>
    </section>'''.format(email=EMAIL, updated=SITE_UPDATED)

    page('Terms of use | Elite Bot Studios',
         'Terms covering use of this website, its demonstrations, the specifications published on the work page, and '
         'how call requests work.',
         '/terms.html', body)


def page_404():
    body = '''
    <section class="section">
      <div class="wrap">
        <p class="slabel">404 <span>Not found</span></p>
        <h1>That page does not exist.</h1>
        <p style="color:var(--ink-dim);margin-top:16px;max-width:52ch">The link may be out of date, or it may point at
           a page from the previous version of this site. The current pages are below.</p>
        <div class="hero-actions" style="margin-top:28px">
          <a class="btn btn-gold" href="/">Home</a>
          <a class="btn btn-outline" href="/services.html">Services</a>
          <a class="btn btn-outline" href="/work.html">Work</a>
          <a class="btn btn-outline" href="/contact.html">Contact</a>
        </div>
      </div>
    </section>'''
    page('Page not found | Elite Bot Studios',
         'That page could not be found. The services, solutions, demonstrations and contact pages are all one click '
         'away.',
         '/404.html', body)


def offline():
    body = '''
    <section class="section">
      <div class="wrap">
        <p class="slabel">Offline <span>Cached page</span></p>
        <h1>You are offline.</h1>
        <p style="color:var(--ink-dim);margin-top:16px;max-width:52ch">This page was cached so you would see a
           explanation rather than a browser error. Reconnect and the site will load normally.</p>
        <div class="hero-actions" style="margin-top:28px">
          <a class="btn btn-gold" href="/">Try the homepage</a>
        </div>
      </div>
    </section>'''
    page('Offline | Elite Bot Studios',
         'You are offline, so only this cached page is available. Reconnect to load the full site, including the '
         'services and the working demonstration.',
         '/offline.html', body)
