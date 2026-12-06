import { assets, services } from './assets.mjs';

const MAX_BYTES = 24000;
const NOTICE_VERSION = '2026-12-06';
const MAX_SUBMISSIONS_PER_HOUR = 5;
const fields = [
  ['Name', 150], ['Business name', 150], ['Email', 150], ['Phone', 150],
  ['Required service', 80], ['Estimated budget', 100], ['Timeline', 100],
  ['Project requirements', 4000]
];
const typeByExtension = {
  html: 'text/html; charset=utf-8', css: 'text/css; charset=utf-8',
  js: 'text/javascript; charset=utf-8', webp: 'image/webp',
  txt: 'text/plain; charset=utf-8', svg: 'image/svg+xml', xml: 'application/xml'
};

const securityHeaders = {
  'Content-Security-Policy': [
    "default-src 'none'",
    "script-src 'self'",
    "style-src 'self'",
    "img-src 'self'",
    "connect-src 'self'",
    "base-uri 'none'",
    "form-action 'self'",
    "frame-ancestors 'self' https://chatgpt.com"
  ].join('; '),
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'no-referrer',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=()'
};

function json(data, status, headers = {}) {
  return Response.json(data, {
    status,
    headers: {...securityHeaders, 'Cache-Control': 'no-store', ...headers}
  });
}

async function readLimitedJson(request) {
  const reader = request.body.getReader();
  const buffer = new Uint8Array(MAX_BYTES);
  let size = 0;
  for (;;) {
    const {done, value} = await reader.read();
    if (done) break;
    if (size + value.length > MAX_BYTES) {
      await reader.cancel();
      throw new RangeError('Request body too large');
    }
    buffer.set(value, size);
    size += value.length;
  }
  return JSON.parse(new TextDecoder('utf-8', {fatal: true}).decode(buffer.subarray(0, size)));
}

async function submitBrief(request, env, origin) {
  if (request.method !== 'POST') return json({error: 'Use POST to submit a brief.'}, 405, {Allow: 'POST'});
  if (request.headers.get('Origin') !== origin) return json({error: 'Open the form on the Nextlook website.'}, 403);
  if (!/^application\/json(?:\s*;|$)/i.test(request.headers.get('Content-Type') || '') || !request.body) {
    return json({error: 'Open the contact page with JavaScript enabled, or email Nextlook.'}, 415);
  }

  let data;
  try {
    data = await readLimitedJson(request);
  } catch (error) {
    const tooLarge = error instanceof RangeError;
    return json({error: tooLarge ? 'The brief is too large.' : 'The brief could not be read.'}, tooLarge ? 413 : 400);
  }
  if (!data || typeof data !== 'object' || Array.isArray(data) || data.website_check
    || data.consent !== 'yes' || typeof data.submissionId !== 'string'
    || !/^[\da-f]{8}-[\da-f]{4}-4[\da-f]{3}-[89ab][\da-f]{3}-[\da-f]{12}$/i.test(data.submissionId)) {
    return json({error: 'Check your entries and accept the privacy notice.'}, 400);
  }

  const values = fields.map(([key]) => typeof data[key] === 'string' ? data[key].trim() : '');
  if (values.some((value, i) => !value || value.length > fields[i][1])) {
    return json({error: 'Complete every field and check its length.'}, 400);
  }
  const [name, business, rawEmail, phone, service, budget, timeline, requirements] = values;
  const email = rawEmail.toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || !services.includes(service)) {
    return json({error: 'Enter a valid email and choose a service.'}, 400);
  }

  const reference = data.submissionId.toLowerCase();
  const now = Date.now();
  try {
    const result = await env.DB.prepare(`
      INSERT INTO project_briefs (
        reference, received_at, name, business_name, email, phone, service,
        budget, timeline, requirements, privacy_notice_version
      )
      SELECT ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
      WHERE (SELECT COUNT(*) FROM project_briefs WHERE email = ? AND received_at > ?) < ?
      ON CONFLICT(reference) DO NOTHING
    `).bind(reference, now, name, business, email, phone, service, budget, timeline, requirements, NOTICE_VERSION,
      email, now - 3600000, MAX_SUBMISSIONS_PER_HOUR).run();
    if (result.meta.changes) return json({reference}, 201);

    const existing = await env.DB.prepare(`
      SELECT name, business_name, email, phone, service, budget, timeline, requirements
      FROM project_briefs WHERE reference = ?
    `).bind(reference).first();
    if (existing) {
      const sameBrief = existing.name === name && existing.business_name === business
        && existing.email === email && existing.phone === phone && existing.service === service
        && existing.budget === budget && existing.timeline === timeline
        && existing.requirements === requirements;
      return sameBrief ? json({reference}, 200)
        : json({error: 'This reference was already used. Reload the form and try again.'}, 409);
    }
    return json({error: 'Too many submissions. Please try again later or email Nextlook.'},
      429, {'Retry-After': '3600'});
  } catch (error) {
    console.error('Nextlook inquiry storage failed', error?.name);
    return json({error: 'We could not save your brief. Please try again or email Nextlook.'}, 503);
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/project-brief') return submitBrief(request, env, url.origin);
    if (!['GET', 'HEAD'].includes(request.method)) {
      return json({error: 'Method not allowed.'}, 405, {Allow: 'GET, HEAD'});
    }
    const legacy = '/services/creative-production';
    if (url.pathname === legacy || url.pathname.startsWith(legacy + '/')) {
      let suffix = url.pathname.slice(legacy.length);
      if (suffix === '/video-editing/' || suffix === '/video-editing') suffix = '/long-form-editing/';
      url.pathname = '/services/video-editing' + (suffix || '/');
      return Response.redirect(url.toString(), 301);
    }
    const path = url.pathname;
    const index = path.endsWith('/') ? path + 'index.html' : path + '/index.html';
    const key = Object.hasOwn(assets, path) ? path : Object.hasOwn(assets, index) ? index : '/404.html';
    if (key === index && !path.endsWith('/')) {
      url.pathname += '/';
      return Response.redirect(url.toString(), 308);
    }
    const extension = key.split('.').at(-1);
    const asset = assets[key];
    const body = request.method === 'HEAD' ? null : extension === 'webp' ? Uint8Array.from(atob(asset), (char) => char.charCodeAt(0)) : asset;
    return new Response(body, {
      status: key === '/404.html' ? 404 : 200,
      headers: {...securityHeaders, 'Content-Type': typeByExtension[extension],
        'Cache-Control': ['webp', 'svg'].includes(extension) ? 'private, max-age=86400' : 'private, no-cache'}
    });
  }
};
