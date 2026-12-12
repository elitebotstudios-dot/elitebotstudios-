# -*- coding: utf-8 -*-
"""Page bodies: work, about, contact, legal, 404, offline.

The work page carries the one genuinely interactive system on the site. Anything
not built is presented as a written specification, with its status in the same
row — never as a product.
"""
import re

from build import page, EMAIL, SITE_UPDATED
from pages_agency import FAQ_ABOUT, cta_band, faq_block, faq_node

# --------------------------------------------------------------------------- #
# Work
# --------------------------------------------------------------------------- #
SPECS = [
    ('CRM lead management',
     'Capture from any form, ad platform or portal; enrich; match duplicates; score; write to HubSpot or Sheets; '
     'notify the owner; schedule the follow-up.',
     'Specification',
     'Needs a CRM account and a delivery endpoint, which we do not create for a public page. The written design is '
     'the same document used to scope a client build.'),
    ('Support triage assistant',
     'Classify inbound email or helpdesk messages, retrieve the relevant documentation, draft a grounded reply, and '
     'escalate with sources attached when confidence drops.',
     'Specification',
     'A generic bot answering invented questions would demonstrate nothing. An honest version needs your '
     'documentation and your mailbox.'),
    ('Automated follow-up',
     'Sequence steps with defined delays and success conditions, reply detection that stops the sequence '
     'immediately, different branches for non-opens, and suppression across every sequence.',
     'Specification',
     'It sends real email, so it needs a verified sending domain and a real audience before it can be shown.'),
    ('Invoice reconciliation',
     'Read completed work from the project tool, raise the invoice from a template, match incoming payments, and '
     'flag anything unpaid after an agreed interval.',
     'Specification',
     'Needs live accounting and banking data belonging to a client. A demonstration on invented numbers would prove '
     'only that arithmetic works.'),
]


def work():
    specs = ''.join('''
              <tr id="%s">
                <th scope="row">%s</th>
                <td data-label="What it does">%s</td>
                <td data-label="Status"><span class="state %s">%s</span></td>
                <td data-label="Why it is not a live demo">%s</td>
              </tr>''' % ('spec-' + re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-'), name, does, 'state--spec',
                          status, why) for name, does, status, why in SPECS)

    body = '''
    <div class="sheet-head">
      <p class="kicker">Work <span class="sep">·</span> what exists, and what does not</p>
      <h1 class="display">One system that runs. Four that are still <em>drawings</em>.</h1>
      <p class="lede">Nothing on this page is client work, because we have not published any client work yet. What
        follows is a qualification engine that runs in your browser with its scoring weights printed on the page, and
        four specifications for the systems we build most often. Each is labelled for what it is.</p>
    </div>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">01 · Working demonstration</span>
        <p class="rail-note">Illustrative data. Rules-based, not an AI model. Runs locally and sends nothing.</p>
      </div>
      <div>
        <div class="sect-head">
          <h2 class="h2">Lead qualification, with the reasoning visible.</h2>
          <p class="lede">The record below is illustrative: the name, the company and every value are examples, not a
            real enquiry. Edit any field to see the rules work.</p>
        </div>

        <div class="demo reveal" id="leadDemo">
          <div class="demo-in">
            <h3>The record</h3>
            <div class="field">
              <label for="leadName">Lead name</label>
              <input id="leadName" name="leadName" type="text" value="Dana Whitfield" autocomplete="off" />
            </div>
            <div class="field">
              <label for="leadCompany">Company (optional)</label>
              <input id="leadCompany" name="leadCompany" type="text" value="Northline Freight" autocomplete="off" />
            </div>
            <div class="field">
              <label for="budget">Budget signal</label>
              <select id="budget" name="budget">
                <option value="high">Discussed and approved</option>
                <option value="mid">Exists, needs sign-off</option>
                <option value="low">Small, price sensitive</option>
                <option value="none">Not discussed yet</option>
              </select>
            </div>
            <div class="field">
              <label for="timeline">Timeline</label>
              <select id="timeline" name="timeline">
                <option value="month">Live this month</option>
                <option value="quarter" selected>Next one to two months</option>
                <option value="browsing">Researching only</option>
                <option value="urgent">This week, something is broken</option>
              </select>
            </div>
            <div class="field">
              <label for="fit">Service fit</label>
              <select id="fit" name="fit">
                <option value="core" selected>One of our five services</option>
                <option value="adjacent">Related but vague</option>
                <option value="unclear">Not clear yet</option>
              </select>
            </div>
            <div class="field">
              <label for="size">Company size</label>
              <select id="size" name="size">
                <option value="mid" selected>11 to 50 people</option>
                <option value="large">50 or more people</option>
                <option value="small">2 to 10 people</option>
                <option value="solo">Solo operator</option>
              </select>
            </div>
            <div class="field">
              <label for="channel">Source</label>
              <select id="channel" name="channel">
                <option value="referral" selected>Referral</option>
                <option value="search">Organic search</option>
                <option value="social">Social or direct message</option>
                <option value="cold">Cold outreach</option>
              </select>
            </div>
          </div>
          <div class="demo-out">
            <h3>The decision</h3>
            <div class="demo-score">
              <b data-out="score">0</b><span>out of 100</span>
              <span class="demo-verdict" data-out="verdict" data-v="warm" style="margin-left:auto"></span>
            </div>
            <div class="bars" data-out="bars"></div>
            <p class="mono mono--faint" style="margin-bottom:4px">Routing decision</p>
            <p class="demo-route" data-out="route"></p>
            <p class="mono mono--faint" style="margin-bottom:4px">Next action</p>
            <p class="demo-route" data-out="action"></p>
            <p class="mono mono--faint" style="margin-bottom:6px">Drafted reply</p>
            <pre class="demo-mail" data-out="mail"></pre>
          </div>
        </div>

        <noscript>
          <div class="callout" style="margin-top:20px">
            <span class="mono">The demonstration needs JavaScript</span>
            Nothing here runs without it. The score, the route and the drafted reply are computed in your browser, so
            with scripts off the panel above stays empty. The written logic and the weights follow below, and the
            specifications are further down the page.
          </div>
        </noscript>
        <div class="split split--even" style="margin-top:32px">
          <div>
            <h3 class="h3" style="margin-bottom:12px">What you are looking at</h3>
            <p class="body">This is a rules engine, not an AI model. There is no language model behind it, no training
              data, and no request to any server: the page applies five fixed weights in your browser and prints the
              result.</p>
            <p class="body">That is deliberate. A qualification model nobody can inspect is one nobody should act on,
              and most of the value in lead routing comes from applying the same judgement every time rather than from
              cleverness.</p>
            <p class="body">Everything on the right is generated from the sample record on the left. None of it
              describes a real person or a real business.</p>
          </div>
          <div>
            <p class="stack-head">Four things to notice</p>
            <ul class="notes">
              <li><b>The five inputs.</b> Budget, timeline, service fit, company size and source. Each is a field a
                salesperson already judges on a first read; the model applies that judgement the same way every
                time.</li>
              <li><b>The weights.</b> Printed here and on the services page. You can disagree with them and change
                them. That is the point of a model whose reasoning is visible.</li>
              <li><b>The route.</b> Three outcomes, not two: a reply from a person, a nurture sequence, or no sales
                contact at all. Being able to say “not now” without a human spending twenty minutes is worth as much
                as the fast routing.</li>
              <li><b>The reply.</b> Drafted to match the route. The priority version asks for the two details needed to
                scope the work; the cold version says plainly that the timing looks wrong and closes the loop.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">02 · Specifications</span>
        <p class="rail-note">Designed and published, not built. Written the way we would scope them for a client, so
          the conversation starts from a document rather than a blank page.</p>
      </div>
      <div>
        <div class="sect-head">
          <h2 class="h2">The four systems we are most often asked for.</h2>
          <p class="lede">If you want one of these built, the specification below is the starting document. It says
            what the system does, and why it is not a live demonstration on a public page.</p>
        </div>
        <div class="table-wrap">
          <table class="spec spec--plain spec--stack">
            <thead>
              <tr><th scope="col">System</th><th scope="col">What it does</th><th scope="col">Status</th><th scope="col">Why it is not a live demo</th></tr>
            </thead>
            <tbody>%s</tbody>
          </table>
        </div>
        <p class="small" style="margin-top:16px">Last reviewed %s. Every label on this page is checked against what is
          actually implemented before a change is published.</p>
      </div>
    </section>
''' % (specs, SITE_UPDATED) + cta_band(
        title='Want one of these built for your business?',
        text='Pick the closest one, tell us how your version differs, and we will scope it from there.',
        idx='03 · Next')

    page('Work: a lead qualification demo and four specifications',
         'One lead qualification engine you can run in your browser, with its scoring weights on the page, and four '
         'written specifications for the systems we build most often.',
         '/work.html', body)


# --------------------------------------------------------------------------- #
# About
# --------------------------------------------------------------------------- #
AREAS = [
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
     'Classification, retrieval-grounded drafting, confidence thresholds and handoff design, so the system stays '
     'inside the cases it can actually handle.'),
    ('Security and access',
     'Least-privilege access, credentials in environment variables rather than in code, retention agreed in writing, '
     'and an audit trail on anything that changes a record.'),
    ('Measurement',
     'Every build carries a baseline taken before work starts: response time, hours a week, error rate. A system '
     'nobody measured cannot be defended at renewal.'),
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
    areas = ''.join('''
          <li class="entry">
            <span class="n">%02d</span>
            <div><h3 class="t">%s</h3><p class="d">%s</p></div>
          </li>''' % (i + 1, t, d) for i, (t, d) in enumerate(AREAS))

    rules = ''.join('''
          <div class="thread-step">
            <span class="n">%02d</span>
            <div><h3 class="t">%s</h3><p class="d">%s</p></div>
          </div>''' % (i + 1, t, d) for i, (t, d) in enumerate(RULES))

    body = '''
    <div class="sheet-head">
      <p class="kicker">About <span class="sep">·</span> how this studio works</p>
      <h1 class="display">We take the repetitive work out of the business, and leave the judgement with the
        <em>people</em>.</h1>
      <p class="lede">Elite Bot Studios is an automation studio working with small and mid-sized companies in the
        United States, United Kingdom, Australia and Germany.</p>
    </div>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">01 · Why it exists</span>
        <p class="rail-note">A studio this size is a deliberate choice, not a stage we are passing through on the way
          to an agency with account managers.</p>
      </div>
      <div class="split split--wide-left">
        <div>
          <p class="body" style="font-size:19px;color:var(--ink)">The businesses we work with usually have an owner or
            an operations lead who has built the company on spreadsheets, a CRM half in use, and a lot of personal
            follow-up. The process works because somebody is paying attention to it every day.</p>
          <p class="body">Our work is to write that process down, decide which parts a system should own, build those
            parts, and hand them over with documentation. It is not complicated work when it is done in that order.
            It is expensive when it is done in the opposite one.</p>
          <p class="body">You talk to the person who scopes the work and the person who builds it, because they are
            the same person. There is no account layer, no handover to a delivery team, and no proposal written by
            somebody who will not be involved.</p>
        </div>
        <div>
          <p class="stack-head">What this page does not claim</p>
          <ul class="notes">
            <li>No client logos, testimonials or case studies until a client has agreed to be named</li>
            <li>No invented team page, founding story or certification badges</li>
            <li>No service described as production-ready before it has been built and tested</li>
            <li>No performance figures we could not show you the working for</li>
          </ul>
          <p class="small" style="margin-top:14px">A studio's first asset is whether what it says can be checked. This
            list is here so you can hold us to it.</p>
        </div>
      </div>
    </section>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">02 · What we can build</span>
        <p class="rail-note">Not a list of everything the internet runs on. The work we do directly, and the work we
          would staff rather than improvise.</p>
      </div>
      <div>
        <div class="sect-head">
          <h2 class="h2">Six areas of work, described without adjectives.</h2>
        </div>
        <ol class="entries">%s</ol>
      </div>
    </section>

    <section class="plate-ink">
      <div class="sect">
        <div class="rail">
          <span class="rail-num">03 · Four rules</span>
          <p class="rail-note">If a project can be finished with less than we proposed, it should be.</p>
        </div>
        <div>
          <h2 class="h2" style="margin-bottom:26px">The four we do not bend.</h2>
          <div class="thread reveal">%s</div>
        </div>
      </div>
    </section>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">04 · Practicalities</span>
        <p class="rail-note">Enquiries reach one inbox and are answered by the person who would scope and build the
          system.</p>
      </div>
      <div class="split split--12">
        <div>
          <h2 class="h2" style="margin-bottom:18px">Who you speak to, and when.</h2>
          <p class="body">The proposal comes from the same person who answers your first email, not from an account
            manager you have never met. It starts with one email and a written reply that says whether automation is
            the right answer, including when it is not.</p>
          <p class="body">There is no calendar on this site and nothing to book. If a call would help once a project is
            agreed, we arrange it by email, privately, on both sides' terms.</p>
          <div class="cta-row" style="margin-top:24px">
            <a class="btn" href="/contact.html">Send an enquiry <span class="arw" aria-hidden="true">→</span></a>
            <a class="btn btn--line" href="mailto:contact@elitebotstudios.me">Email us directly</a>
          </div>
        </div>
        <div>
          <p class="stack-head">Working arrangements</p>
          <dl class="svc-rows" style="margin-top:0">
            <div class="svc-row"><dt>Where</dt><dd>United States, United Kingdom, Australia, Germany. Remote
              worldwide where the time difference allows.</dd></div>
            <div class="svc-row"><dt>Delivery</dt><dd>Remote and written by default. If a call would help once a
              project is agreed, we arrange it by email.</dd></div>
            <div class="svc-row"><dt>Access</dt><dd>Least privilege, in your accounts wherever the platform allows
              it.</dd></div>
            <div class="svc-row"><dt>Email</dt><dd><a href="mailto:%s" style="color:var(--gold-deep)">%s</a></dd></div>
          </dl>
        </div>
      </div>
    </section>
''' % (areas, rules, EMAIL, EMAIL) + international_block() + faq_block(
        FAQ_ABOUT, '06', 'Questions about working together.') + cta_band(idx='07 · Start here')

    page('About Elite Bot Studios: an independent automation studio',
         'Who builds the work, how an engagement runs, the four rules this studio does not bend, and how it works '
         'across the US, UK, Australia and Germany.',
         '/about.html', body, nodes=[faq_node(FAQ_ABOUT)])


# --------------------------------------------------------------------------- #
# International positioning.
#
# The studio sells into four countries and works from none of their cities. That
# is stated plainly here: what an international client actually needs to know
# (language, time zones, where data goes, how the first reply works) without a
# claim of local presence, without a fabricated address, and without a country
# page for every market. There is no hreflang on this site because there is one
# language version, and inventing translated duplicates would be worse than the
# problem it pretends to solve.
# --------------------------------------------------------------------------- #
def international_block():
    return '''
    <section class="sect" id="where-we-work">
      <div class="rail">
        <span class="rail-num">05 · Across borders</span>
        <p class="rail-note">An international client deserves a straight answer about where the work happens and who
          they are dealing with, so here it is, including the part where there is no office.</p>
      </div>
      <div>
        <div class="sect-head">
          <h2 class="h2">No offices in those countries. The work still gets done in them.</h2>
          <p class="lede">Elite Bot Studios is a remote studio. Most of the companies we talk to are in the United
            States, the United Kingdom, Australia and Germany, and none of them have ever needed us to have a desk
            nearby.</p>
        </div>
        <dl class="svc-rows">
          <div class="svc-row"><dt>Where the work happens</dt><dd>Remotely, in written form and inside the tools you
            already run. There is no office to visit in any market we serve, and none is implied anywhere on this
            site.</dd></div>
          <div class="svc-row"><dt>Language</dt><dd>English, written. Proposals, documentation and handover notes are
            all in the same language, and written so somebody who joins the business later can follow them.</dd></div>
          <div class="svc-row"><dt>Time zones</dt><dd>Business enquiries are answered within one working day. Where a
            build needs live questions and answers, overlap is arranged around your working hours rather than
            ours.</dd></div>
          <div class="svc-row"><dt>Data and processors</dt><dd>The systems handling this website are listed in the
            <a href="/privacy.html">privacy notice</a>, including where they are based. Client systems stay in client
            accounts, and access is granted to the studio and removed at handover.</dd></div>
          <div class="svc-row"><dt>What is not claimed</dt><dd>No local presence, no regional case studies and no
            country-specific certifications. When there is client work to publish, it will be published with the
            client\'s agreement, and it will say where that client is.</dd></div>
        </dl>
        <p class="small" style="margin-top:18px">Reading this from somewhere else entirely? The process matters more
          than the postcode. <a href="/contact.html">Describe it in an email</a> and the reply will say whether it is
          a fit.</p>
      </div>
    </section>'''


# --------------------------------------------------------------------------- #
# Contact
# --------------------------------------------------------------------------- #
def _contact_form():
    return '''
        <!-- The submit path is JavaScript: assets/site.js posts to a Google Apps
             Script web app. The action is a mailto so that, with scripting off,
             the button still does something honest rather than posting to an
             endpoint that is no longer there. See apps-script/README.md. -->
        <form id="contactForm" action="mailto:%s" method="post" enctype="text/plain" novalidate>
          <div class="form-grid">
            <div class="field">
              <label for="name">Your name</label>
              <input id="name" name="name" type="text" autocomplete="name" required />
            </div>
            <div class="field">
              <label for="email">Business email</label>
              <input id="email" name="email" type="email" autocomplete="email" required />
            </div>
            <div class="field">
              <label for="company">Company (optional)</label>
              <input id="company" name="company" type="text" autocomplete="organization" />
            </div>
            <div class="field">
              <label for="service">Service required</label>
              <select id="service" name="service" required>
                <option value="">Select a service</option>
                <option value="ai-agents">AI agent development</option>
                <option value="workflow-automation">Business workflow automation</option>
                <option value="lead-management">Lead management automation</option>
                <option value="customer-support">AI customer support</option>
                <option value="crm-integrations">CRM and business integrations</option>
                <option value="not-sure">Not sure yet, help me decide</option>
              </select>
            </div>
            <div class="field field--full">
              <label for="message">The process you want automated</label>
              <textarea id="message" name="message" required></textarea>
              <span class="hint">Specifics make the first reply useful. A paragraph is plenty.</span>
            </div>
            <div class="field field--full">
              <label for="budget">Budget range (optional)</label>
              <select id="budget" name="budget">
                <option value="">Prefer not to say</option>
                <option value="under-2k">Under $2,000</option>
                <option value="2k-5k">$2,000–$5,000</option>
                <option value="5k-15k">$5,000–$15,000</option>
                <option value="15k-plus">$15,000+</option>
                <option value="retainer">Ongoing arrangement</option>
              </select>
            </div>
            <div class="field field--trap" aria-hidden="true">
              <label for="website">Website</label>
              <input id="website" name="website" type="text" tabindex="-1" autocomplete="off" />
            </div>
          </div>
          <div style="margin-top:22px;display:flex;flex-wrap:wrap;gap:14px;align-items:center">
            <button class="btn btn--lg" type="submit">Send enquiry</button>
            <span class="small" style="max-width:34ch">Business enquiries are answered within one working day. No
              newsletter, no sequence.</span>
          </div>
          <div class="form-status" id="formStatus" aria-live="polite"></div>
          <p class="small" style="margin-top:14px">If the form does not confirm that your enquiry was received, it was
            not received: the page only says so once the enquiry is stored. Email <a href="mailto:contact@elitebotstudios.me" style="color:var(--gold-deep);font-weight:600">contact@elitebotstudios.me</a>
            instead; it reaches the same inbox.</p>
          <noscript>
            <div class="callout callout--oxide" style="margin-top:18px">
              <span class="mono">This form needs JavaScript</span>
              Please email <a href="mailto:%s">%s</a> with a short description of the process and we will reply
              within one working day. With scripting off, this form hands the details to
              your own mail app rather than sending anything from the page.
            </div>
          </noscript>
        </form>''' % (EMAIL, EMAIL, EMAIL)


JOURNEY = [
    ('You describe the process', 'The tools, the handoffs, roughly how many hours a week it costs, and who owns it now. '
                                 'You do not need a specification.'),
    ('We reply by email', 'Usually within one working day, with a straight answer about whether automation fits.'),
    ('A written proposal', 'What gets built, what stays manual, how failures are handled, and one fixed price.'),
    ('Agreement, then onboarding', 'Nothing starts before an agreement is confirmed. Then access, build, test and handover.'),
]


def contact():
    journey = ''.join('''
          <div class="thread-step">
            <span class="n">%02d</span>
            <div><h3 class="t">%s</h3><p class="d">%s</p></div>
          </div>''' % (i + 1, t, d) for i, (t, d) in enumerate(JOURNEY))

    body = '''
    <div class="sheet-head">
      <p class="kicker">Contact <span class="sep">·</span> email first</p>
      <h1 class="display">Tell us what happens <em>today</em>.</h1>
      <p class="lede">The most useful first message describes the process as it runs now: the tools, the handoffs,
        roughly how many hours a week it costs, and who owns it. You do not need a specification. That is the part we
        do.</p>
    </div>

    <section class="sect">
      <div class="rail">
        <span class="rail-num">01 · Write to us</span>
        <p class="rail-note">Email is the reliable route, and always will be. The form below writes your enquiry
          straight into the studio's own records and shows you a reference once it is stored. If it cannot confirm
          that, it says so and keeps your answers, so email stays the fallback.</p>
      </div>
      <div class="split split--12">
        <div>
          %s
        </div>
        <div>
          <div class="callout">
            <span class="mono">Direct email</span>
            <a href="mailto:%s" style="color:var(--gold-deep);font-weight:600;word-break:break-word">%s</a>
            <p class="small" style="margin-top:10px">Reaches the person who would scope and build the work.</p>
          </div>
          <dl class="svc-rows" style="margin-top:22px">
            <div class="svc-row"><dt>Response time</dt><dd>Within one working day, Monday to Friday.</dd></div>
            <div class="svc-row"><dt>No calendar</dt><dd>There is nothing to book here. Scope and price are agreed in
              writing first.</dd></div>
          </dl>
          <p class="stack-head" style="margin-top:22px">Useful to include</p>
          <ul class="notes">
            <li>The tools involved today</li>
            <li>How often the process runs, and how long it takes</li>
            <li>Who owns it now, and what happens when they are away</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="sect sect--tight" style="padding-bottom:clamp(34px,3.6vw,56px)">
      <div class="rail">
        <span class="rail-num">02 · Start to finish</span>
        <p class="rail-note">Four steps, all in writing. There is no calendar to pick from; once a
          project is agreed, a call can be arranged privately by email.</p>
      </div>
      <div>
        <div class="sect-head">
          <h2 class="h2" style="margin-bottom:18px">How this works, end to end.</h2>
        </div>
        <div class="thread thread--compact reveal">%s</div>
      </div>
    </section>
''' % (_contact_form(), EMAIL, EMAIL, journey) + cta_band(
        title='Not ready to write a brief?',
        text='A paragraph describing the annoying part of the week is enough to start. If automation is not the '
             'answer, we will say so in the reply.',
        primary=('/work.html', 'See the demonstration'),
        secondary=('/services.html', 'Read the services'),
        idx='03 · Also useful')

    page('Contact Elite Bot Studios: email first, one working day',
         'Email contact@elitebotstudios.me or use the form. Describe the process as it runs today and you get a written '
         'reply within one working day. No call to book.',
         '/contact.html', body)


# --------------------------------------------------------------------------- #
# Legal
# --------------------------------------------------------------------------- #
THIRD_PARTIES = [
    ('Vercel', 'Hosts and serves this website', 'Standard request data: IP address, user agent, requested URL'),
    ('Google Apps Script', 'Receives the enquiry form and adds it to the enquiry sheet',
     'The fields you submit: name, business email, company, service, budget range and your description'),
    ('Google Sheets', 'Stores enquiries in Elite Bot Studios | Client Inquiries, a private spreadsheet in our Drive',
     'The same fields, plus a submission timestamp and an enquiry reference'),
    ('Google Analytics 4', 'Aggregate traffic measurement',
     'Page views, referrer, approximate location, cookie identifiers'),
    ('Cloudflare', 'DNS and proxy for the domain', 'Standard request data'),
]


def privacy():
    rows = ''.join('<tr><th scope="row">%s</th><td data-label="What it does">%s</td>'
                   '<td data-label="What it receives">%s</td></tr>' % r for r in THIRD_PARTIES)
    body = '''
    <div class="sheet-head">
      <p class="kicker">Legal <span class="sep">·</span> privacy notice</p>
      <h1 class="display">Privacy notice</h1>
      <p class="lede">Last updated %s. This notice describes what this website does today, not what it might do
        later.</p>
    </div>

    <section class="sect">
      <div class="rail"><span class="rail-num">The detail</span></div>
      <div class="prose">
        <h2>Who we are</h2>
        <p>Elite Bot Studios. The only contact address for data questions is
          <a href="mailto:%s">%s</a>.</p>

        <h2>What the enquiry form collects</h2>
        <p>Email is how we work, so most of what we hold is email correspondence. If you write to us directly, we keep
          your message and our replies. If you use the form, we hold your name, business email address, company name
          (optional), the service you select, a budget range (optional), and the description you write. There is also
          a hidden field that only a bot fills in; if it is filled, the submission is discarded. Nothing else is
          collected, and there is no tracking of individual keystrokes or session recording.</p>

        <h2>Where a submission goes</h2>
        <p>The form sends your answers to a Google Apps Script web app that belongs to our Google account. The script
          checks them and adds one row to our client inquiries spreadsheet, which sits in our own Google Drive. The
          name of the file is listed in the table further down. Each row holds the submission time in UTC, an enquiry reference, the fields you
          entered, the page you sent it from, and a status column we use to track the reply.</p>
        <p>The spreadsheet is private. It is not published, not shared by link, and there is no read endpoint on the
          web app: the only thing a visitor can do is add a row. You cannot see anyone else's enquiry, and nobody
          else can see yours. It is not used for marketing, and it is not connected to any CRM or mailing list.</p>
        <p>The page tells you that an enquiry was recorded only after the script confirms that the row was written.
          If anything fails, it says so, keeps your answers in the form, and asks you to send again or email instead.
          A submission that is caught by the hidden bot field, or one that repeats an enquiry we already received, is
          not stored a second time.</p>

        <h2>Analytics</h2>
        <p>The site uses Google Analytics 4 (measurement ID G-HLQ4G5HBMZ) for aggregate traffic figures: pages viewed,
          referral source and approximate region. IP anonymisation is on. Advertising features and Google Signals are
          not enabled, and no data from this site is used for ad targeting.</p>
        <p>The tag loads only after the page has rendered, or on your first interaction, so it never delays the page.
          It sets the usual Google Analytics cookies: <code>_ga</code> and <code>_ga_&lt;container-id&gt;</code>.
          Blocking them has no effect on how the site works.</p>

        <h2>The demonstration on the work page</h2>
        <p>The lead qualification tool runs entirely in your browser. It sends no data anywhere, calls no server, and
          stores nothing. The record it starts with is illustrative.</p>

        <h2>Third parties that receive data</h2>
        <div class="table-wrap">
          <table class="spec spec--plain spec--stack">
            <thead><tr><th scope="col">Provider</th><th scope="col">What it does</th><th scope="col">What it receives</th></tr></thead>
            <tbody>%s</tbody>
          </table>
        </div>
        <p style="margin-top:16px">No other third party receives enquiry data. We do not sell, rent or share it, and we
          do not add you to a marketing list you did not ask for.</p>

        <h2>How long enquiries are kept, and how to have one deleted</h2>
        <p>An enquiry stays in the spreadsheet for as long as needed to answer you and, if we work together, to
          deliver the project: in practice, we clear enquiries that went no further once a year has passed. Rows hold
          no attachments and no analytics identifiers, so deleting a row removes that enquiry completely, apart from
          any copies in our email correspondence, which follow the same rule.</p>
        <p>To have an enquiry deleted, email <a href="mailto:%s">%s</a> with the enquiry reference shown when you
          submitted the form (or the email address you used if you no longer have it). We confirm when the row is
          gone. Google, as the provider of Apps Script and Sheets, processes the data on our instructions and holds
          it in our account; their retention of backups is outside our control and is described in Google's own
          terms.</p>

        <h2>Your rights</h2>
        <p>You can ask what personal data we hold about you, ask for it to be corrected, ask for a copy, or ask for it
          to be deleted. Write to <a href="mailto:%s">%s</a> and we will answer within a reasonable time.</p>
      </div>
    </section>
''' % (SITE_UPDATED, EMAIL, EMAIL, rows, EMAIL, EMAIL, EMAIL, EMAIL)
    page('Privacy notice: cookies, enquiries and data | Elite Bot Studios',
         'What this website collects, where an enquiry goes, which third parties receive data, '
         'how long it is kept, and how to ask for it to be deleted.', '/privacy.html', body)


def terms():
    body = '''
    <div class="sheet-head">
      <p class="kicker">Legal <span class="sep">·</span> terms of use</p>
      <h1 class="display">Terms of use</h1>
      <p class="lede">Last updated %s.</p>
    </div>

    <section class="sect">
      <div class="rail"><span class="rail-num">The detail</span></div>
      <div class="prose">
        <h2>This website</h2>
        <p>The material here is provided for information. Descriptions of services describe work we offer to scope and
          build; they are not a guarantee of a particular outcome for a particular business. Client work is governed
          by a separate signed agreement, and where that agreement conflicts with anything on this page, the agreement
          wins.</p>

        <h2>Demonstrations and specifications</h2>
        <p>The lead qualification tool on the work page is a rules-based demonstration that runs in your browser. It
          is not an AI model, not trained on any data, not connected to a server, and not a client deliverable. The
          record it starts with is illustrative: the name, company and values are examples. Systems described as
          specifications have not been built; they are written designs.</p>

        <h2>No client work is published yet</h2>
        <p>This site contains no client names, logos, testimonials or case studies, because none have been agreed with
          a client for publication. When that changes, the page will say so.</p>

        <h2>How enquiries work</h2>
        <p>Everything begins with an email. There is no booking system, no scheduler and no calendar on this site, and
          no appointment of any kind exists until both sides have confirmed it in writing. Scope, price, timeline and
          deliverables are agreed by email, and work begins only after an agreement has been confirmed.</p>
        <p>Calls are not part of the sales process. Once a project is under agreement, a call can be arranged
          privately by email where it helps, on both sides' agreement. Nothing on this site advertises or promises a
          call.</p>

        <h2>No client relationship</h2>
        <p>Sending an enquiry does not create a contract. Work begins only under a signed agreement with a defined
          scope, price and delivery window.</p>

        <h2>Intellectual property</h2>
        <p>The design, copy and code of this site belong to Elite Bot Studios. Systems built for a client are handed
          over as set out in that client's agreement; the client's own systems and data remain theirs throughout.</p>

        <h2>Liability</h2>
        <p>The site is provided as is. We take reasonable care to keep it accurate and available, but we do not
          warrant uninterrupted access, and we are not liable for decisions taken on the basis of a demonstration.
          Liability for client work is set out in the relevant agreement.</p>

        <h2>Contact</h2>
        <p>Questions about these terms: <a href="mailto:%s">%s</a></p>
        <p class="mono mono--faint" style="margin-top:26px">These terms were last reviewed on %s</p>
      </div>
    </section>
''' % (SITE_UPDATED, EMAIL, EMAIL, SITE_UPDATED)
    page('Terms of use: demonstrations, specifications and enquiries', 'Terms for using this website, how demonstrations and specifications '
         'differ from delivered work, and how enquiries are handled.', '/terms.html', body)


# --------------------------------------------------------------------------- #
# 404 and offline
# --------------------------------------------------------------------------- #
def page_404():
    body = '''
    <section class="plate-center">
      <div>
        <p class="kicker" style="justify-content:center">Error 404 <span class="sep">·</span> not found</p>
        <h1 class="display">That page does not <em>exist</em>.</h1>
        <p class="lede" style="max-width:44ch">The link may be out of date, or it may point at a page from the previous
          version of this site. The current pages are below.</p>
        <div class="cta-row" style="margin-top:28px">
          <a class="btn" href="/">Home <span class="arw" aria-hidden="true">→</span></a>
          <a class="btn btn--line" href="/services.html">Services</a>
          <a class="btn btn--line" href="/work.html">Work</a>
          <a class="btn btn--line" href="/contact.html">Contact</a>
        </div>
        <p class="mono" style="margin-top:30px;color:var(--faint)">Or email %s</p>
      </div>
    </section>''' % EMAIL
    page('Page not found | Elite Bot Studios', 'That page does not exist. Links to the current pages of Elite Bot '
         'Studios.', '/404.html', body)


def offline():
    body = '''
    <section class="plate-center">
      <div>
        <p class="kicker" style="justify-content:center">Offline <span class="sep">·</span> cached page</p>
        <h1 class="display">You are <em>offline</em>.</h1>
        <p class="lede" style="max-width:44ch">This page was cached so you would see an explanation rather than a
          browser error. Reconnect and the site will load normally.</p>
        <div class="cta-row" style="margin-top:28px">
          <a class="btn" href="/">Try the homepage <span class="arw" aria-hidden="true">→</span></a>
        </div>
      </div>
    </section>'''
    page('Offline | Elite Bot Studios', 'You are offline. This page was cached so you would see an explanation rather '
         'than a browser error.', '/offline.html', body)
