/* Elite Bot Studios — site behaviour
   ------------------------------------------------------------------------
   Vanilla JS, no dependencies. Every feature degrades to a working static
   page if this file fails to load.

   1. sticky header state
   2. mobile navigation
   3. scroll reveal (respects prefers-reduced-motion)
   4. footer year
   5. contact form -> POST /api/contact, with honest error states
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
       generate_lead   the form was delivered — fired ONLY when the API answers
                       with ok:true, never on the click of a submit button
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
  var form = document.getElementById('contactForm');
  if (form) {
    var status = document.getElementById('formStatus');
    var submit = form.querySelector('button[type="submit"]');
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
      var field = input.closest('.field');
      if (!field) return;
      field.classList.add('has-error');
      var msg = document.createElement('span');
      msg.className = 'field-error';
      msg.textContent = message;
      field.appendChild(msg);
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
        website: (form.elements.website.value || '').trim() /* honeypot */
      };

      var problems = 0;
      if (data.name.length < 2) { markError(form.elements.name, 'Please enter your name.'); problems++; }
      if (!/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(data.email)) {
        markError(form.elements.email, 'Please enter a valid business email address.'); problems++;
      }
      if (!data.service) { markError(form.elements.service, 'Please choose the service you need.'); problems++; }
      if (data.message.length < 20) {
        markError(form.elements.message, 'Please describe the process you want automated (at least 20 characters).'); problems++;
      }
      if (problems) {
        setStatus('error', 'Please fix the ' + problems + ' highlighted field' + (problems > 1 ? 's' : '') + ' and send again.');
        var first = form.querySelector('.has-error input, .has-error select, .has-error textarea');
        if (first) first.focus();
        return;
      }

      if (submit) { submit.disabled = true; submit.dataset.label = submit.textContent; submit.textContent = 'Sending…'; }

      /* A request that never answers is a failure, not a wait. After 20s the
         visitor is told plainly and given the email address. */
      var controller = ('AbortController' in window) ? new AbortController() : null;
      var timedOut = false;
      var timer = setTimeout(function () {
        timedOut = true;
        if (controller) controller.abort();
      }, 20000);

      fetch(form.getAttribute('action'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
        signal: controller ? controller.signal : undefined
      }).then(function (res) {
        return res.json().catch(function () { return {}; }).then(function (json) {
          return { ok: res.ok, status: res.status, json: json };
        });
      }).then(function (out) {
        if (!(out.ok && out.json && out.json.ok)) {
          track('form_failed', {
            reason: out.status === 503 ? 'endpoint_not_configured' : (out.json && out.json.error) || ('http_' + out.status),
            status_code: out.status
          });
        }
        if (out.ok && out.json && out.json.ok) {
          /* The server has already accepted the message and handed it to the
             mail provider at this point. A submit click proves nothing; this
             line only runs when the API says the enquiry was delivered. */
          track('generate_lead', {
            service: data.service || 'unspecified',
            budget: data.budget || 'unspecified',
            has_company: data.company ? 'yes' : 'no',
            delivery: 'accepted_by_provider',
            form_id: 'contact_form'
          });
          form.reset();
          setStatus('ok', '<strong>Enquiry received.</strong> We reply to business enquiries within one working day. '
            + 'If it is urgent, email <a href="mailto:contact@elitebotstudios.me">contact@elitebotstudios.me</a>.');
        } else if (out.status === 503) {
          setStatus('warn', '<strong>The enquiry form is not connected on this deployment yet.</strong> '
            + 'Nothing was sent. Please email <a href="mailto:contact@elitebotstudios.me">contact@elitebotstudios.me</a> directly '
            + 'and we will respond to your message there.');
        } else {
          setStatus('error', '<strong>That did not send.</strong> '
            + (out.json && out.json.error ? 'The server said: ' + out.json.error + '. ' : '')
            + 'Please try again, or email <a href="mailto:contact@elitebotstudios.me">contact@elitebotstudios.me</a>.');
        }
      }).catch(function () {
        track('form_failed', { reason: timedOut ? 'timeout' : 'network_error' });
        setStatus('error', timedOut
          ? '<strong>The form did not get an answer in time, so your message was not sent.</strong> '
            + 'Please email <a href="mailto:contact@elitebotstudios.me">contact@elitebotstudios.me</a> instead; '
            + 'it reaches the same inbox.'
          : '<strong>Network error. Your message was not sent.</strong> '
            + 'Please check your connection and try again, or email '
            + '<a href="mailto:contact@elitebotstudios.me">contact@elitebotstudios.me</a>.');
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
