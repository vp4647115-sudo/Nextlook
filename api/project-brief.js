import nodemailer from 'nodemailer';

const MAX_BYTES = 24000;
const MAX_SUBMISSIONS_PER_HOUR = 5;
const ALLOWED_SERVICES = new Set([
  'Digital Marketing',
  'Website Development',
  'Video Editing',
  'Influencer Marketing',
  'Branding and Graphic Design',
  'AI and Automation',
  'Multiple services',
  'Agency Brochure',
  'Discovery Call'
]);

const FIELDS = [
  ['Name', 150],
  ['Business name', 150],
  ['Email', 150],
  ['Phone', 150],
  ['Required service', 80],
  ['Estimated budget', 100],
  ['Timeline', 100],
  ['Project requirements', 4000]
];

const UUID_V4_RE = /^[\da-f]{8}-[\da-f]{4}-4[\da-f]{3}-[89ab][\da-f]{3}-[\da-f]{12}$/i;
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// Warm-instance idempotency & rate-limit cache
const processedRefs = new Map();
const emailTimestamps = new Map();

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function setSecurityHeaders(res) {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'no-referrer');
  res.setHeader('Cache-Control', 'no-store');
}

async function parseJsonBody(req) {
  if (req.body && typeof req.body === 'object' && !Buffer.isBuffer(req.body)) {
    return req.body;
  }
  const chunks = [];
  let total = 0;
  for await (const chunk of req) {
    total += chunk.length;
    if (total > MAX_BYTES) {
      const err = new RangeError('Request body too large');
      err.statusCode = 413;
      throw err;
    }
    chunks.push(chunk);
  }
  return JSON.parse(Buffer.concat(chunks).toString('utf8'));
}

function buildLeadEmail(lead) {
  const subject = `[Nextlook Lead] ${lead.service} — ${lead.name} (${lead.business})`;
  const text = [
    `New Lead Submission on Nextlook`,
    `================================`,
    `Reference ID : ${lead.reference}`,
    `Submitted At : ${lead.submittedAt}`,
    ``,
    `Client Details:`,
    `- Name          : ${lead.name}`,
    `- Business Name : ${lead.business}`,
    `- Email         : ${lead.email}`,
    `- Phone         : ${lead.phone}`,
    ``,
    `Lead Information:`,
    `- Service       : ${lead.service}`,
    `- Budget        : ${lead.budget}`,
    `- Timeline      : ${lead.timeline}`,
    ``,
    `Project Requirements:`,
    lead.requirements
  ].join('\n');

  const html = `
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 640px; margin: 0 auto; color: #1a1625; background: #ffffff; border: 1px solid #e5e2ee; border-radius: 12px; overflow: hidden;">
      <div style="background: #211043; color: #ffffff; padding: 24px 28px;">
        <p style="margin: 0 0 6px; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: #c7b8ea;">New Website Lead</p>
        <h1 style="margin: 0; font-size: 22px; font-weight: 600;">${escapeHtml(lead.service)}</h1>
      </div>
      <div style="padding: 24px 28px;">
        <h2 style="margin: 0 0 12px; font-size: 14px; text-transform: uppercase; letter-spacing: 0.06em; color: #5c5373;">Client Details</h2>
        <table style="width: 100%; border-collapse: collapse; margin-bottom: 24px; font-size: 15px;">
          <tr><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; color: #5c5373; width: 150px;">Name</td><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; font-weight: 600;">${escapeHtml(lead.name)}</td></tr>
          <tr><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; color: #5c5373;">Business</td><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; font-weight: 600;">${escapeHtml(lead.business)}</td></tr>
          <tr><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; color: #5c5373;">Email</td><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7;"><a href="mailto:${escapeHtml(lead.email)}" style="color: #4f28a3;">${escapeHtml(lead.email)}</a></td></tr>
          <tr><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; color: #5c5373;">Phone</td><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7;"><a href="tel:${escapeHtml(lead.phone)}" style="color: #4f28a3;">${escapeHtml(lead.phone)}</a></td></tr>
        </table>

        <h2 style="margin: 0 0 12px; font-size: 14px; text-transform: uppercase; letter-spacing: 0.06em; color: #5c5373;">Project Details</h2>
        <table style="width: 100%; border-collapse: collapse; margin-bottom: 24px; font-size: 15px;">
          <tr><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; color: #5c5373; width: 150px;">Required Service</td><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7;">${escapeHtml(lead.service)}</td></tr>
          <tr><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; color: #5c5373;">Estimated Budget</td><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7;">${escapeHtml(lead.budget)}</td></tr>
          <tr><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7; color: #5c5373;">Timeline</td><td style="padding: 8px 0; border-bottom: 1px solid #eeeaf7;">${escapeHtml(lead.timeline)}</td></tr>
        </table>

        <h2 style="margin: 0 0 8px; font-size: 14px; text-transform: uppercase; letter-spacing: 0.06em; color: #5c5373;">Project Requirements</h2>
        <div style="background: #f7f5fc; border: 1px solid #e5e2ee; border-radius: 8px; padding: 14px 16px; font-size: 15px; line-height: 1.55; white-space: pre-wrap;">${escapeHtml(lead.requirements)}</div>

        <p style="margin: 24px 0 0; font-size: 12px; color: #7a7290;">
          Reference: ${escapeHtml(lead.reference)} &bull; Submitted: ${escapeHtml(lead.submittedAt)}
        </p>
      </div>
    </div>
  `;

  return { subject, text, html };
}

async function sendViaResend(toEmail, fromEmail, replyTo, emailContent) {
  const response = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${process.env.RESEND_API_KEY}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      from: fromEmail,
      to: [toEmail],
      reply_to: replyTo,
      subject: emailContent.subject,
      text: emailContent.text,
      html: emailContent.html
    })
  });
  if (!response.ok) {
    const errText = await response.text().catch(() => '');
    throw new Error(`Resend API error ${response.status}: ${errText}`);
  }
}

async function sendViaSmtp(toEmail, fromEmail, replyTo, emailContent) {
  const port = Number(process.env.SMTP_PORT || 465);
  const transporter = nodemailer.createTransport({
    host: process.env.SMTP_HOST || 'smtp.gmail.com',
    port,
    secure: port === 465,
    auth: {
      user: process.env.SMTP_USER,
      pass: process.env.SMTP_PASS
    }
  });
  await transporter.sendMail({
    from: fromEmail,
    to: toEmail,
    replyTo,
    subject: emailContent.subject,
    text: emailContent.text,
    html: emailContent.html
  });
}

async function sendWebhook(lead) {
  if (!process.env.LEAD_WEBHOOK_URL) return;
  const response = await fetch(process.env.LEAD_WEBHOOK_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(lead)
  });
  if (!response.ok) {
    throw new Error(`Webhook error ${response.status}`);
  }
}

export default async function handler(req, res) {
  setSecurityHeaders(res);

  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ error: 'Use POST to submit a brief.' });
  }

  const origin = req.headers.origin;
  const host = req.headers.host;
  if (origin && host) {
    try {
      const originHost = new URL(origin).host;
      if (originHost !== host) {
        return res.status(403).json({ error: 'Open the form on the Nextlook website.' });
      }
    } catch {
      return res.status(403).json({ error: 'Open the form on the Nextlook website.' });
    }
  }

  const contentType = req.headers['content-type'] || '';
  if (!/^application\/json(?:\s*;|$)/i.test(contentType)) {
    return res.status(415).json({ error: 'Open the contact page with JavaScript enabled, or email Nextlook.' });
  }

  let data;
  try {
    data = await parseJsonBody(req);
  } catch (error) {
    const tooLarge = error instanceof RangeError;
    return res.status(tooLarge ? 413 : 400).json({
      error: tooLarge ? 'The brief is too large.' : 'The brief could not be read.'
    });
  }

  if (
    !data ||
    typeof data !== 'object' ||
    Array.isArray(data) ||
    data.website_check ||
    data.consent !== 'yes' ||
    typeof data.submissionId !== 'string' ||
    !UUID_V4_RE.test(data.submissionId)
  ) {
    return res.status(400).json({ error: 'Check your entries and accept the privacy notice.' });
  }

  const values = FIELDS.map(([key]) => (typeof data[key] === 'string' ? data[key].trim() : ''));
  if (values.some((value, i) => !value || value.length > FIELDS[i][1])) {
    return res.status(400).json({ error: 'Complete every field and check its length.' });
  }

  const [name, business, rawEmail, phone, service, budget, timeline, requirements] = values;
  const email = rawEmail.toLowerCase();

  if (!EMAIL_RE.test(email) || !ALLOWED_SERVICES.has(service)) {
    return res.status(400).json({ error: 'Enter a valid email and choose a service.' });
  }

  const reference = data.submissionId.toLowerCase();
  const payloadSignature = JSON.stringify(values);

  if (processedRefs.has(reference)) {
    if (processedRefs.get(reference) === payloadSignature) {
      return res.status(200).json({ reference });
    }
    return res.status(409).json({
      error: 'This reference was already used. Reload the form and try again.'
    });
  }

  const now = Date.now();
  const recent = (emailTimestamps.get(email) || []).filter((ts) => now - ts < 3600000);
  if (recent.length >= MAX_SUBMISSIONS_PER_HOUR) {
    res.setHeader('Retry-After', '3600');
    return res.status(429).json({
      error: 'Too many submissions. Please try again later or email Nextlook.'
    });
  }

  const lead = {
    reference,
    submittedAt: new Date(now).toISOString(),
    name,
    business,
    email,
    phone,
    service,
    budget,
    timeline,
    requirements
  };

  const toEmail = process.env.LEAD_TO_EMAIL || 'nexoraai.org@gmail.com';
  const fromEmail = process.env.LEAD_FROM_EMAIL || (process.env.SMTP_USER ? `Nextlook Website <${process.env.SMTP_USER}>` : 'Nextlook Website <onboarding@resend.dev>');
  const emailContent = buildLeadEmail(lead);

  const hasResend = Boolean(process.env.RESEND_API_KEY);
  const hasSmtp = Boolean(process.env.SMTP_USER && process.env.SMTP_PASS);
  const hasWebhook = Boolean(process.env.LEAD_WEBHOOK_URL);

  if (!hasResend && !hasSmtp && !hasWebhook) {
    console.error('Nextlook lead automation is not configured: set SMTP_USER/SMTP_PASS, RESEND_API_KEY, or LEAD_WEBHOOK_URL.');
    return res.status(503).json({
      error: 'We could not send your brief right now. Please email Nextlook directly.'
    });
  }

  try {
    if (hasResend) {
      await sendViaResend(toEmail, fromEmail, email, emailContent);
    } else if (hasSmtp) {
      await sendViaSmtp(toEmail, fromEmail, email, emailContent);
    }
    if (hasWebhook) {
      await sendWebhook(lead);
    }

    processedRefs.set(reference, payloadSignature);
    recent.push(now);
    emailTimestamps.set(email, recent);

    return res.status(201).json({ reference });
  } catch (error) {
    console.error('Nextlook lead notification failed:', error?.message || error);
    return res.status(503).json({
      error: 'We could not send your brief. Please try again or email Nextlook.'
    });
  }
}
