# Nextlook

Nextlook is a digital agency website showcasing services in digital marketing, web development, video editing, influencer marketing, branding, and AI automation.

## Deployment (Vercel)

1. Import this repository into Vercel (Framework Preset: **Other**).
2. `vercel.json` serves the static site from `dist/` and routes `/api/project-brief` to the serverless function in `api/project-brief.js`.
3. Add the following Environment Variables in **Vercel Project Settings -> Environment Variables**:
   - `LEAD_TO_EMAIL`: `nexoraai.org@gmail.com`
   - `LEAD_FROM_EMAIL`: `Nextlook Website <nexoraai.org@gmail.com>`
   - **Gmail / SMTP** (recommended with a Gmail App Password):
     - `SMTP_HOST`: `smtp.gmail.com`
     - `SMTP_PORT`: `465`
     - `SMTP_USER`: `nexoraai.org@gmail.com`
     - `SMTP_PASS`: `<your-16-char-gmail-app-password>`
   - **Or Resend API**:
     - `RESEND_API_KEY`: `<your-resend-api-key>`
   - **Optional Webhook**:
     - `LEAD_WEBHOOK_URL`: `<your-webhook-url>`

## Lead Automation (WAT Framework)

Following `CLAUDE.md`:
- **Workflow SOP**: `workflows/lead_notification.md`
- **Serverless Endpoint**: `api/project-brief.js` (handles `/contact/`, `/brochure/`, and `/book/` submissions)
- **Deterministic CLI Tool**: `tools/send_lead_email.py` (copy `.env.example` to `.env` and run `python tools/send_lead_email.py --test`)
