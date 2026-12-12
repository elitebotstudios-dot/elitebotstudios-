/**
 * ARCHIVED — NOT USED BY THE WEBSITE.
 *
 * The contact form no longer posts here. Enquiries now go to a Google Apps
 * Script web app and are appended to a private Google Sheet; see
 * apps-script/README.md. This function is kept only so the retired Resend
 * implementation remains reviewable, and it is unreferenced by every page.
 *
 * It cannot deliver anything as configured: with no RESEND_API_KEY it answers
 * 503 not_configured and sends nothing. Safe to delete in a later branch.
 *
/**
 * Contact delivery endpoint (Vercel serverless function).
 *
 * Delivery requires two environment variables set in the Vercel project:
 *   RESEND_API_KEY  – API key for Resend (https://resend.com)
 *   CONTACT_TO      – destination inbox, e.g. contact@elitebotstudios.me
 * Optional:
 *   CONTACT_FROM    – verified sender, defaults to Resend's test sender
 *
 * Without those variables the endpoint answers 503 "not_configured" and the
 * website tells the visitor the truth: nothing was sent, email instead. It never
 * pretends a message was delivered.
 *
 * No message bodies are logged anywhere; only status codes.
 */

const MAX = { name: 100, email: 254, company: 120, service: 40, budget: 40, message: 4000 };

/* The service slugs are exactly the values submitted by /contact.html.
   Anything outside this list is rejected rather than stored loosely. */
const SERVICES = [
  'ai-agents',
  'workflow-automation',
  'lead-management',
  'customer-support',
  'crm-integrations',
  'not-sure'
];

const BUDGETS = ['', 'under-2k', '2k-5k', '5k-15k', '15k-plus', 'retainer'];

/* Human-readable labels for the notification email. */
const SERVICE_LABELS = {
  'ai-agents': 'AI agent development',
  'workflow-automation': 'Business workflow automation',
  'lead-management': 'Lead management automation',
  'customer-support': 'AI customer support',
  'crm-integrations': 'CRM & business integrations',
  'not-sure': 'Not sure yet — help me decide'
};

const BUDGET_LABELS = {
  '': 'Not provided',
  'under-2k': 'Under $2,000',
  '2k-5k': '$2,000 – $5,000',
  '5k-15k': '$5,000 – $15,000',
  '15k-plus': '$15,000+',
  'retainer': 'Ongoing retainer'
};

function clean(value, limit) {
  return String(value == null ? '' : value)
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .trim()
    .slice(0, limit);
}

function validEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value) && value.length <= MAX.email;
}

module.exports = async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');

  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    res.status(405).json({ ok: false, error: 'method_not_allowed' });
    return;
  }

  let body = req.body;
  if (typeof body === 'string') {
    try { body = JSON.parse(body); } catch (_) { body = null; }
  }
  if (!body || typeof body !== 'object') {
    res.status(400).json({ ok: false, error: 'invalid_body' });
    return;
  }

  /* Honeypot: real visitors never fill this hidden field. Answer 200 so a bot
     cannot tell that it was filtered. */
  if (clean(body.website, 200)) {
    res.status(200).json({ ok: true, delivered: false });
    return;
  }

  const name = clean(body.name, MAX.name);
  const email = clean(body.email, MAX.email);
  const company = clean(body.company, MAX.company);
  const service = clean(body.service, MAX.service);
  const budget = clean(body.budget, MAX.budget);
  const message = clean(body.message, MAX.message);

  const errors = {};
  if (name.length < 2) errors.name = 'Enter your name.';
  if (!validEmail(email)) errors.email = 'Enter a valid business email address.';
  if (SERVICES.indexOf(service) === -1) errors.service = 'Choose the service you need.';
  if (message.length < 20) errors.message = 'Please describe the process (at least 20 characters).';
  if (BUDGETS.indexOf(budget) === -1) errors.budget = 'Choose a budget range from the list, or leave it blank.';

  if (Object.keys(errors).length) {
    res.status(422).json({ ok: false, error: 'validation', fields: errors });
    return;
  }

  const apiKey = process.env.RESEND_API_KEY;
  const to = process.env.CONTACT_TO;
  const from = process.env.CONTACT_FROM || 'Elite Bot Studios <onboarding@resend.dev>';

  if (!apiKey || !to) {
    res.status(503).json({ ok: false, error: 'not_configured' });
    return;
  }

  const text = [
    'New enquiry — elitebotstudios.me',
    '',
    'Name: ' + name,
    'Email: ' + email,
    'Company: ' + (company || 'Not provided'),
    'Service: ' + (SERVICE_LABELS[service] || service),
    'Budget: ' + (BUDGET_LABELS[budget] || 'Not provided'),
    'Received: ' + new Date().toISOString(),
    '',
    'Process description:',
    message
  ].join('\n');

  try {
    const response = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: {
        Authorization: 'Bearer ' + apiKey,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        from,
        to: [to],
        reply_to: email,
        subject: 'New enquiry — ' + (SERVICE_LABELS[service] || service) + (company ? ' — ' + company : ''),
        text
      })
    });

    if (!response.ok) {
      /* Status only; the provider's message may echo the payload. */
      res.status(502).json({ ok: false, error: 'provider_rejected', status: response.status });
      return;
    }
    res.status(200).json({ ok: true, delivered: true });
  } catch (_) {
    res.status(502).json({ ok: false, error: 'provider_unreachable' });
  }
};
