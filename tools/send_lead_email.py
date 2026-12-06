#!/usr/bin/env python3
"""
Deterministic lead notification tool for Nextlook (WAT Layer 3).
Reads credentials from .env and sends a formatted lead email via Resend or SMTP.

Usage:
    python tools/send_lead_email.py --test
    python tools/send_lead_email.py --json-file .tmp/sample_lead.json
"""

import argparse
from datetime import datetime, timezone
from email.message import EmailMessage
from html import escape
import json
import os
from pathlib import Path
import smtplib
import ssl
import sys
import urllib.error
import urllib.request
import uuid


def load_dotenv(env_path: Path) -> None:
    """Load key=value pairs from .env into os.environ if not already set."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def build_email_content(lead: dict) -> tuple[str, str, str]:
    """Return (subject, plain_text, html) for a lead dictionary."""
    subject = f"[Nextlook Lead] {lead['service']} — {lead['name']} ({lead['business']})"
    text = "\n".join([
        "New Lead Submission on Nextlook",
        "================================",
        f"Reference ID : {lead['reference']}",
        f"Submitted At : {lead['submittedAt']}",
        "",
        "Client Details:",
        f"- Name          : {lead['name']}",
        f"- Business Name : {lead['business']}",
        f"- Email         : {lead['email']}",
        f"- Phone         : {lead['phone']}",
        "",
        "Lead Information:",
        f"- Service       : {lead['service']}",
        f"- Budget        : {lead['budget']}",
        f"- Timeline      : {lead['timeline']}",
        "",
        "Project Requirements:",
        lead["requirements"],
    ])
    html = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 640px; margin: 0 auto; color: #1a1625; border: 1px solid #e5e2ee; border-radius: 12px; overflow: hidden;">
      <div style="background: #211043; color: #ffffff; padding: 24px 28px;">
        <p style="margin: 0 0 6px; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: #c7b8ea;">New Website Lead</p>
        <h1 style="margin: 0; font-size: 22px;">{escape(lead['service'])}</h1>
      </div>
      <div style="padding: 24px 28px;">
        <p><strong>Name:</strong> {escape(lead['name'])}<br>
        <strong>Business:</strong> {escape(lead['business'])}<br>
        <strong>Email:</strong> {escape(lead['email'])}<br>
        <strong>Phone:</strong> {escape(lead['phone'])}<br>
        <strong>Budget:</strong> {escape(lead['budget'])}<br>
        <strong>Timeline:</strong> {escape(lead['timeline'])}</p>
        <p><strong>Requirements:</strong></p>
        <div style="background: #f7f5fc; border: 1px solid #e5e2ee; border-radius: 8px; padding: 14px 16px; white-space: pre-wrap;">{escape(lead['requirements'])}</div>
        <p style="margin-top: 20px; font-size: 12px; color: #7a7290;">Reference: {escape(lead['reference'])} &bull; Submitted: {escape(lead['submittedAt'])}</p>
      </div>
    </div>
    """
    return subject, text, html


def send_via_resend(to_email: str, from_email: str, reply_to: str, subject: str, text: str, html: str) -> None:
    payload = json.dumps({
        "from": from_email,
        "to": [to_email],
        "reply_to": reply_to,
        "subject": subject,
        "text": text,
        "html": html,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        headers={
            "Authorization": f"Bearer {os.environ['RESEND_API_KEY']}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status >= 400:
            raise RuntimeError(f"Resend returned HTTP {resp.status}")


def send_via_smtp(to_email: str, from_email: str, reply_to: str, subject: str, text: str, html: str) -> None:
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    port = int(os.environ.get("SMTP_PORT", "465"))
    user = os.environ["SMTP_USER"]
    password = os.environ["SMTP_PASS"]

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Reply-To"] = reply_to
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")

    context = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=context, timeout=15) as server:
            server.login(user, password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls(context=context)
            server.login(user, password)
            server.send_message(msg)


def main() -> int:
    parser = argparse.ArgumentParser(description="Send a Nextlook lead notification email.")
    parser.add_argument("--test", action="store_true", help="Send a sample test lead email")
    parser.add_argument("--json-file", type=Path, help="Path to a JSON file with lead fields")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    load_dotenv(root / ".env")

    if args.json_file:
        raw = json.loads(args.json_file.read_text(encoding="utf-8"))
        lead = {
            "reference": raw.get("submissionId", str(uuid.uuid4())),
            "submittedAt": raw.get("submittedAt", datetime.now(timezone.utc).isoformat()),
            "name": raw["Name"],
            "business": raw["Business name"],
            "email": raw["Email"],
            "phone": raw["Phone"],
            "service": raw["Required service"],
            "budget": raw["Estimated budget"],
            "timeline": raw["Timeline"],
            "requirements": raw["Project requirements"],
        }
    elif args.test:
        lead = {
            "reference": str(uuid.uuid4()),
            "submittedAt": datetime.now(timezone.utc).isoformat(),
            "name": "Test Lead",
            "business": "Nextlook Verification",
            "email": os.environ.get("LEAD_TO_EMAIL", "nexoraai.org@gmail.com"),
            "phone": "+91 91126 35335",
            "service": "Website Development",
            "budget": "$5,000 - $10,000",
            "timeline": "4-6 weeks",
            "requirements": "This is a test lead notification from tools/send_lead_email.py.",
        }
    else:
        parser.print_help()
        return 1

    to_email = os.environ.get("LEAD_TO_EMAIL", "nexoraai.org@gmail.com")
    smtp_user = os.environ.get("SMTP_USER", "")
    from_email = os.environ.get("LEAD_FROM_EMAIL") or (
        f"Nextlook Website <{smtp_user}>" if smtp_user else "Nextlook Website <onboarding@resend.dev>"
    )
    subject, text, html = build_email_content(lead)

    if os.environ.get("RESEND_API_KEY"):
        send_via_resend(to_email, from_email, lead["email"], subject, text, html)
        print(f"Sent lead email via Resend to {to_email} (ref: {lead['reference']})")
        return 0
    if smtp_user and os.environ.get("SMTP_PASS"):
        send_via_smtp(to_email, from_email, lead["email"], subject, text, html)
        print(f"Sent lead email via SMTP to {to_email} (ref: {lead['reference']})")
        return 0

    print("Error: Set RESEND_API_KEY or SMTP_USER + SMTP_PASS in .env", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
