/* Elite Bot Studios — site behaviour
   ------------------------------------------------------------------------
   Vanilla JS, no dependencies. Every feature degrades to a working static
   page if this file fails to load.

   1. sticky header state
   2. mobile navigation
   3. scroll reveal (respects prefers-reduced-motion)
   4. footer year
   5. contact form -> POST to a Google Apps Script web app (private Sheet)
   6. lead qualification demo (transparent, deterministic, local)
   ===================================================================== */
(function () {
  'use strict';

  /* ------------------------------------------------- 0. conversion events -- */
  /* GA4 is loaded by the inline tag in the footer (deferred). Every call here is
     a no-op if analytics has not loaded yet or is blocked. */
  var track = function (name, params) {
    try {
      if (typeof window.gtag === 'function') {
        window.gtag('event', name, params || {});
      }
    } catch (e) { /* analytics must never break the page */ }
  };
  window.ebsTrack = track;

  /* Enquiry intent.
     ------------------------------------------------------------------------
     Three events, and only three, because a measurement plan with twelve
     "conversions" measures nothing:

       enquiry_click   someone chose a channel (mailto or the form page)
       generate_lead   the enquiry was stored — fired ONLY when the endpoint
                       answers ok:true and stored:true, never on a submit click
       form_failed     a submission that did not deliver, with the reason, so a
                       drop in leads can be told apart from a drop in traffic
       demo_run        the lead qualification demonstration was used on /work

     The enquiry_click delegate stays here; the other three are fired from the
     places that can actually prove they happened. */
  document.addEventListener('click', function (e) {
    var link = e.target.closest && e.target.closest('a[href^="mailto:"], a[href*="contact.html"]');
    if (!link) return;
    var href = link.getAttribute('href') || '';
    track('enquiry_click', {
      enquiry_channel: href.indexOf('mailto:') === 0 ? 'email' : 'form',
      link_text: (link.textContent || '').trim().slice(0, 60)
    });
  }, true);

  /* ---------------------------------------------------- 1. header state -- */
  var header = document.getElementById('siteHeader');
  if (header) {
    var onScroll = function () {
      header.classList.toggle('is-scrolled', window.scrollY > 8);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ------------------------------------------------------- 2. mobile nav -- */
  var toggle = document.getElementById('navToggle');
  var links = document.getElementById('navLinks');
  if (toggle && links) {
    var setOpen = function (open) {
      links.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });
    links.addEventListener('click', function (e) {
      if (e.target.closest('a')) setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 880) setOpen(false);
    });
  }

  /* ------------------------------------------- 3. scrollable region focus -- */
  /* Diagrams and wide tables scroll sideways on a phone. A region that scrolls
     but cannot be reached with the keyboard is a dead end for anyone not using
     a mouse, so it takes focus only while it actually overflows. Desktop stays
     out of the tab order, where nothing overflows. */
  function syncScrollFocus() {
    var regions = document.querySelectorAll('.figure, .fig-body, .table-wrap, .demo-output pre, pre');
    Array.prototype.forEach.call(regions, function (el) {
      /* tabindex alone is what a keyboard needs. No role is added: <figure>
         already has one, and overriding it would only confuse a screen reader. */
      if (el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2) {
        if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '0');
      } else if (el.getAttribute('tabindex') === '0') {
        el.removeAttribute('tabindex');
      }
    });
  }
  syncScrollFocus();
  window.addEventListener('load', syncScrollFocus);
  var scrollTimer;
  window.addEventListener('resize', function () {
    clearTimeout(scrollTimer);
    scrollTimer = setTimeout(syncScrollFocus, 120);
  });

  /* ---------------------------------------------------------- 3. reveal -- */
  /* Animation is an enhancement. Elements are only hidden once JavaScript has
     confirmed it can reveal them again, and a timeout un-hides everything if
     the observer never reports back. */
  var reduces = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var targets = document.querySelectorAll('.reveal');
  if (targets.length && !reduces && 'IntersectionObserver' in window) {
    /* Scoped on purpose: a second, unrelated `show()` in this file once
       overwrote this one, which left a whole section invisible on the one page
       that also had a form. Nothing outside this block may touch `reveal`. */
    var revealPending = [];
    var revealNow = function (el) { el.classList.remove('is-pending'); };
    var revealAll = function () {
      revealPending.forEach(revealNow);
      revealPending = [];
    };
    var revealInView = function () {
      revealPending = revealPending.filter(function (el) {
        var r = el.getBoundingClientRect();
        var seen = r.top < window.innerHeight * 1.05 && r.bottom > -window.innerHeight * 0.5;
        if (seen) revealNow(el);
        return !seen;
      });
    };

    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          revealNow(entry.target);
          var i = revealPending.indexOf(entry.target);
          if (i > -1) revealPending.splice(i, 1);
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '120px 0px -4% 0px', threshold: 0.01 });

    Array.prototype.forEach.call(targets, function (el) {
      /* Anything already in view is left alone: no flash, no wasted frame. */
      if (el.getBoundingClientRect().top > window.innerHeight * 0.92) {
        el.classList.add('is-pending');
        revealPending.push(el);
        io.observe(el);
      }
    });

    /* Three independent safety nets, because a blank section is a far worse
       outcome than a missing transition: a sweep on scroll, a sweep shortly
       after load, and a hard un-hide a few seconds in. */
    var sweepQueued = false;
    var sweep = function () {
      if (sweepQueued || !revealPending.length) return;
      sweepQueued = true;
      window.requestAnimationFrame(function () { sweepQueued = false; revealInView(); });
    };
    window.addEventListener('scroll', sweep, { passive: true });
    window.addEventListener('resize', sweep, { passive: true });
    ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach(function (type) {
      window.addEventListener(type, sweep, { passive: true });
    });
    /* The observer is the fast path; this timer is the reliable one. A browser
       can coalesce or skip intersection updates during a fast flick, and a
       whole section staying invisible is far worse than a late fade. It stops
       as soon as every element has resolved. */
    var revealTick = window.setInterval(function () {
      if (!revealPending.length) { window.clearInterval(revealTick); return; }
      revealInView();
    }, 250);
    window.addEventListener('load', function () { setTimeout(revealInView, 60); });
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { revealInView(); }).catch(function () {});
    }
    setTimeout(revealInView, 1200);
    setTimeout(revealAll, 5000);
    window.addEventListener('beforeprint', revealAll);
    document.addEventListener('visibilitychange', function () { if (document.hidden) revealAll(); });
  }

  /* ------------------------------------------- 3b. figures draw themselves -- */
  /* A drawing sheet is drawn, not printed: the first figure in the first
     section traces its own lines once. Everything else stays still, because
     twenty animated diagrams is a slideshow, not a studio. */
  var figures = document.querySelectorAll('.figure--draw');
  /* Arm first: the strokes are only hidden once this script is running, so a
     failed or blocked script leaves a fully drawn figure. */
  Array.prototype.forEach.call(figures, function (el) {
    if (!reduces) el.classList.add('is-armed');
  });
  if (figures.length && !reduces && 'IntersectionObserver' in window) {
    var figIo = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-drawn');
        figIo.unobserve(entry.target);
      });
    }, { threshold: 0.25 });
    Array.prototype.forEach.call(figures, function (el) { figIo.observe(el); });
  } else {
    Array.prototype.forEach.call(figures, function (el) { el.classList.add('is-drawn'); });
  }

  /* ------------------------------------------------------------ 4. year -- */
  var year = document.getElementById('year');
  if (year) year.textContent = String(new Date().getFullYear());

  /* ----------------------------------------------------------- 5. contact -- */
  /* The form posts to a Google Apps Script web app which appends one row to a
     private spreadsheet owned by the studio.

     Two things about that endpoint shape the code below and are worth stating
     plainly:

     1. Apps Script answers HTTP 200 even when it rejects a submission, so the
        status line proves nothing. Success is read from the JSON body: the
        enquiry counts as stored only when the body says ok:true AND stored:true.
        Short of that, the visitor is told it did not send and keeps their text.

     2. Custom request headers cannot be set on an Apps Script response and a
        CORS preflight is not reliably answered, so this must stay a "simple
        request": the body travels as text/plain and is JSON inside. Posting
        application/json would trigger a preflight and fail. An opaque
        cross-origin request is never used here either: its response cannot
        confirm anything, and claiming success from one would be a lie.

     The endpoint URL is public by design. It is not a secret and it grants no
     read access: the script only ever writes a row, and the spreadsheet stays
     private to the studio's account. */
  /* The Apps Script web app this form posts to. Public by design: it grants
     append-only access to one function. The spreadsheet id and every
     credential stay in Apps Script Script Properties. */
  var LEAD_ENDPOINT = 'https://script.google.com/macros/s/AKfycbw0Vuxgh4JyZ432OP6OPMr182223RruR3Zzqt1C5UcYUQN30xB1ZZghw_7fZ8afUdjA/exec';
  var form = document.getElementById('contactForm');
  if (form) {
    var status = document.getElementById('formStatus');
    var submit = form.querySelector('button[type="submit"]');
    /* Baseline for the server's minimum-submission-time check: the moment this
       page finished loading. Deliberately NOT reset on the first keystroke,
       because a password manager or browser autofill can fill the whole form
       instantly and a person can click Send a moment later; measuring from the
       first interaction would refuse that perfectly honest submission. */
    var formOpenedAt = Date.now();

    var setStatus = function (tone, html) {
      if (!status) return;
      status.setAttribute('data-tone', tone);
      status.innerHTML = html;
      status.classList.add('is-shown');
      status.setAttribute('role', tone === 'error' ? 'alert' : 'status');
    };
    var clearFieldErrors = function () {
      Array.prototype.forEach.call(form.querySelectorAll('.has-error'), function (f) {
        f.classList.remove('has-error');
        var msg = f.querySelector('.field-error');
        if (msg) msg.remove();
      });
    };
    var markError = function (input, message) {
      if (!input) return;
      var field = input.closest('.field');
      if (!field) return;
      field.classList.add('has-error');
      var msg = document.createElement('span');
      msg.className = 'field-error';
      msg.textContent = message;
      field.appendChild(msg);
    };
    var mailto = '<a href="mailto:contact@elitebotstudios.me">contact@elitebotstudios.me</a>';

    /* A reference comes back from the script and is shown to the visitor, so it
       is checked against the exact format before it goes anywhere near innerHTML. */
    var cleanReference = function (value) {
      return (typeof value === 'string' && /^EBS-\d{6}-[2-9A-HJ-NP-Z]{4}$/.test(value)) ? value : '';
    };
    var failure = function (message) {
      setStatus('error', message + ' Your answers are still in the form, so you can send again. '
        + 'If it keeps failing, email ' + mailto + '.');
    };
    var fieldMessages = {
      name: 'Please enter your name.',
      email: 'Please enter a valid business email address.',
      service: 'Please choose the service you need.',
      budget: 'Please choose a budget range from the list.',
      message: 'Please describe the process you want automated (at least 20 characters).',
      company: 'That company name is too long.'
    };

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      clearFieldErrors();
      if (status) status.classList.remove('is-shown');

      var data = {
        name: (form.elements.name.value || '').trim(),
        email: (form.elements.email.value || '').trim(),
        company: (form.elements.company.value || '').trim(),
        service: (form.elements.service.value || '').trim(),
        budget: (form.elements.budget.value || '').trim(),
        message: (form.elements.message.value || '').trim(),
        website: (form.elements.website.value || '').trim(), /* honeypot */
        page: window.location.pathname || '/contact.html',
        startedAt: formOpenedAt
      };

      /* Fast local feedback only. The server validates everything again and is
         the only authority on what gets stored. */
      var problems = 0;
      if (data.name.length < 2) { markError(form.elements.name, fieldMessages.name); problems++; }
      if (!/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(data.email)) {
        markError(form.elements.email, fieldMessages.email); problems++;
      }
      if (!data.service) { markError(form.elements.service, fieldMessages.service); problems++; }
      if (data.message.length < 20) { markError(form.elements.message, fieldMessages.message); problems++; }
      if (problems) {
        setStatus('error', 'Please fix the ' + problems + ' highlighted field' + (problems > 1 ? 's' : '') + ' and send again.');
        var first = form.querySelector('.has-error input, .has-error select, .has-error textarea');
        if (first) first.focus();
        return;
      }

      /* No endpoint configured means nothing is transmitted at all. Say so;
         never show a success message for a form that cannot send. */
      if (!LEAD_ENDPOINT) {
        track('form_failed', { reason: 'endpoint_not_configured', form_id: 'contact_form' });
        setStatus('warn', '<strong>The enquiry form is not connected on this deployment yet.</strong> '
          + 'Nothing was sent. Please email ' + mailto + ' directly and we will reply there.');
        return;
      }

      if (submit) { submit.disabled = true; submit.dataset.label = submit.textContent; submit.textContent = 'Sending…'; }

      /* A request that never answers is a failure, not a wait. */
      var controller = ('AbortController' in window) ? new AbortController() : null;
      var timedOut = false;
      var timer = setTimeout(function () {
        timedOut = true;
        if (controller) controller.abort();
      }, 25000);

      fetch(LEAD_ENDPOINT, {
        method: 'POST',
        /* text/plain keeps this a CORS "simple request": application/json would
           add a preflight that Apps Script does not answer. */
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify(data),
        mode: 'cors',
        credentials: 'omit',
        redirect: 'follow',
        signal: controller ? controller.signal : undefined
      }).then(function (res) {
        /* The status line is advisory. Apps Script returns 200 for a rejected
           submission, and an error page would not be JSON at all. */
        return res.text().then(function (text) {
          var json = null;
          try { json = JSON.parse(text); } catch (err) { json = null; }
          return { status: res.status, json: json };
        });
      }).then(function (out) {
        var body = out.json || {};
        var reference = cleanReference(body.reference);

        if (body.ok === true && body.stored === true) {
          /* The row exists in the spreadsheet. Only now is it a lead. */
          track('generate_lead', {
            service: data.service,
            budget: data.budget || 'unspecified',
            has_company: data.company ? 'yes' : 'no',
            delivery: 'stored_in_google_sheets',
            inquiry_ref: reference || 'unknown',
            form_id: 'contact_form'
          });
          form.reset();
          setStatus('ok', '<strong>Enquiry received' + (reference ? ' — reference ' + reference : '') + '.</strong> '
            + 'It is logged with the studio and we reply to business enquiries within one working day. '
            + (reference ? 'Quote that reference if you write to us about it. ' : '')
            + 'Urgent? Email ' + mailto + '.');
          return;
        }

        if (body.ok === true && body.duplicate === true) {
          /* Already stored by an earlier submission of the same enquiry. It is
             not a new lead, so no conversion event is fired. */
          form.reset();
          setStatus('ok', '<strong>We already have this enquiry.</strong> '
            + 'The same message reached us a moment ago'
            + (reference ? ', logged as ' + reference : '')
            + ', so there is no need to send it twice. We will reply within one working day.');
          return;
        }

        var reason = (body.error || 'http_' + out.status);
        track('form_failed', { reason: reason, status_code: out.status, form_id: 'contact_form' });

        if (body.error === 'validation' && body.fields) {
          var shown = 0;
          Object.keys(body.fields).forEach(function (key) {
            markError(form.elements[key], fieldMessages[key] || 'Please check this field.');
            shown++;
          });
          if (shown) {
            setStatus('error', 'The server could not accept that. Please fix the highlighted field'
              + (shown > 1 ? 's' : '') + ' and send again. Your answers are still here.');
            var firstBad = form.querySelector('.has-error input, .has-error select, .has-error textarea');
            if (firstBad) firstBad.focus();
          } else {
            failure('<strong>That did not send.</strong>');
          }
          return;
        }
        if (body.error === 'throttled') {
          failure('<strong>That is several enquiries from this address in the last hour, so this one was not logged.</strong>');
          return;
        }
        if (body.error === 'busy') {
          failure('<strong>The enquiry form is briefly busy, so this was not logged.</strong> Please send again in a minute.');
          return;
        }
        if (body.error === 'too_fast') {
          failure('<strong>That submission arrived faster than a person could type it, so it was not logged.</strong>');
          return;
        }
        /* Everything else — storage_failed, invalid_body, an HTML error page —
           gets one honest sentence. Internal codes are for the log, not the page. */
        failure('<strong>That did not send.</strong>');
      }).catch(function () {
        track('form_failed', { reason: timedOut ? 'timeout' : 'network_error', form_id: 'contact_form' });
        setStatus('error', timedOut
          ? '<strong>The form did not get an answer in time, so your enquiry was not logged.</strong> '
            + 'Your answers are still here. Please email ' + mailto + ' instead; it reaches the same inbox.'
          : '<strong>Network error, so your enquiry was not logged.</strong> '
            + 'Your answers are still here. Check your connection and send again, or email ' + mailto + '.');
      }).then(function () {
        clearTimeout(timer);
        if (submit) {
          submit.disabled = false;
          submit.textContent = submit.dataset.label || 'Send enquiry';
        }
        if (status && status.classList.contains('is-shown')) {
          status.scrollIntoView({ block: 'nearest', behavior: reduces ? 'auto' : 'smooth' });
        }
      });
    });
  }
  /* --------------------------------------------- 6. lead qualification demo -- */
  /* IMPORTANT: this is a deterministic rules engine, not a language model.
     It is published as a demonstration of the decision logic we implement in a
     real qualification workflow. The scoring weights are visible on the page so
     nobody has to take the output on trust. */
  var demo = document.getElementById('leadDemo');
  if (demo) {
    var f = function (name) { return demo.querySelector('[name="' + name + '"]'); };
    var outScore = demo.querySelector('[data-out="score"]');
    var outVerdict = demo.querySelector('[data-out="verdict"]');
    var outRoute = demo.querySelector('[data-out="route"]');
    var outAction = demo.querySelector('[data-out="action"]');
    var outMail = demo.querySelector('[data-out="mail"]');
    var outBars = demo.querySelector('[data-out="bars"]');

    var WEIGHTS = [
      { key: 'budget',   label: 'Budget signal',      max: 30 },
      { key: 'timeline', label: 'Timeline',           max: 25 },
      { key: 'fit',      label: 'Service fit',        max: 25 },
      { key: 'size',     label: 'Company size',       max: 12 },
      { key: 'channel',  label: 'Source quality',     max: 8 }
    ];

    var score = function () {
      var budgetMap = { none: 2, low: 8, mid: 20, high: 30 };
      var timelineMap = { browsing: 2, quarter: 10, month: 18, urgent: 25 };
      var fitMap = { unclear: 8, adjacent: 15, core: 25 };
      var sizeMap = { solo: 4, small: 8, mid: 11, large: 12 };
      var channelMap = { cold: 2, social: 4, search: 6, referral: 8 };

      var parts = {
        budget: budgetMap[f('budget').value] || 0,
        timeline: timelineMap[f('timeline').value] || 0,
        fit: fitMap[f('fit').value] || 0,
        size: sizeMap[f('size').value] || 0,
        channel: channelMap[f('channel').value] || 0
      };
      var total = 0;
      WEIGHTS.forEach(function (w) { total += parts[w.key]; });

      var verdict = total >= 78 ? 'hot' : (total >= 52 ? 'warm' : 'cold');
      var route = {
        hot: 'Route to a written reply: answer the question they asked, ask for the two details needed to scope it, create the deal in the CRM.',
        warm: 'Route to a nurture sequence: send the relevant case context, follow up in 3 business days, add a task in the CRM.',
        cold: 'Route to a long-term newsletter segment: no sales notification, review again in 90 days.'
      }[verdict];
      var action = {
        hot: 'Immediate: reply within 1 business hour with the two questions that unblock a scope, and log the lead as a qualified opportunity.',
        warm: 'Next step: automated 3-touch follow-up (day 0, day 3, day 10) inviting a reply with the details.',
        cold: 'Next step: add to the low-frequency nurture list and skip the sales notification entirely.'
      }[verdict];

      var name = (f('leadName').value || 'there').trim().split(' ')[0] || 'there';
      var company = (f('leadCompany').value || '').trim();
      var mail = {
        hot: 'Subject: ' + (company ? company + ': ' : '') + 'next steps on your automation enquiry\n\n'
          + 'Hi ' + name + ',\n\n'
          + 'Thanks for getting in touch. Based on what you described, the shortest path is for me to write down how '
          + 'I would build it: the steps, the tools it touches, what stays manual, and a price.\n\n'
          + 'Two things would help first: which system currently holds your customer records, and who decides when a '
          + 'lead gets followed up. Reply with those and I will send the plan.\n\n'
          + 'Best regards,\nElite Bot Studios',
        warm: 'Subject: ' + (company ? company + ': ' : '') + 'automating that workflow\n\n'
          + 'Hi ' + name + ',\n\n'
          + 'Thanks for the detail you shared. Before we go further, here is the short version of how we would approach it: '
          + 'we map the workflow end to end, identify the two or three steps that consume the most time, and automate those first.\n\n'
          + 'If you want to see what that looks like in practice, reply with a good week and I will send over a short plan.\n\n'
          + 'Best regards,\nElite Bot Studios',
        cold: 'Subject: ' + (company ? company + ': ' : '') + 'keeping the door open\n\n'
          + 'Hi ' + name + ',\n\n'
          + 'Thanks for reaching out. It sounds like the timing may not be right just yet, so I will not fill your inbox.\n\n'
          + 'I will check back in a few months. In the meantime, if a specific process starts costing you real hours each week, '
          + 'reply to this email and we will pick it up from there.\n\n'
          + 'Best regards,\nElite Bot Studios'
      }[verdict];

      if (outScore) outScore.textContent = String(total);
      if (outVerdict) {
        outVerdict.textContent = verdict === 'hot' ? 'Qualified | priority' : (verdict === 'warm' ? 'Qualified | nurture' : 'Not qualified');
        outVerdict.setAttribute('data-v', verdict);
      }
      if (outRoute) outRoute.textContent = route;
      if (outAction) outAction.textContent = action;
      if (outMail) outMail.textContent = mail;
      if (outBars) {
        outBars.innerHTML = WEIGHTS.map(function (w) {
          var pct = Math.round((parts[w.key] / w.max) * 100);
          return '<div class="bar-row"><span>' + w.label + '</span>'
            + '<span class="bar-track"><span class="bar-fill" style="width:' + pct + '%"></span></span>'
            + '<b>' + parts[w.key] + '/' + w.max + '</b></div>';
        }).join('');
      }
      return total;
    };

    /* One event per visit, not one per keystroke: the point of the measurement is
       whether anybody starts using the demonstration, not how fast they type. */
    var demoCounted = false;
    var countDemo = function () {
      if (demoCounted) return;
      demoCounted = true;
      track('demo_run', { demo: 'lead_qualification', page: '/work.html' });
    };
    demo.addEventListener('input', countDemo, { once: false });
    demo.addEventListener('change', countDemo, { once: false });

    demo.addEventListener('input', score);
    demo.addEventListener('change', score);
    score();
    /* The drafted reply grows after the score is written, so the scrollable
       region is re-measured once it has content. */
    syncScrollFocus();
  }
}());
