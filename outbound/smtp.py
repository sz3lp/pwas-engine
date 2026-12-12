"""
SMTP Engine & Dry-Run Dispatcher for PWAS Outbound Campaigns.
Supports multi-provider configuration via .env or environment variables:
- Gmail (smtp.gmail.com:587)
- Outlook / Office 365 (smtp.office365.com:587)
- SendGrid (smtp.sendgrid.net:587)
- Custom Enterprise SMTP Relay
Includes dry-run mode for zero-risk inspection of rendered emails and attached PDFs.
"""

import os
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class SMTPEngine:
    """Configures and dispatches emails via SMTP or dry-run simulation."""

    def __init__(
        self,
        provider: Optional[str] = None,
        host: Optional[str] = None,
        port: Optional[int] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        from_address: Optional[str] = None,
        use_tls: bool = True,
    ):
        self.provider = (provider or os.getenv("SMTP_PROVIDER", "custom")).lower()
        self.host = host or os.getenv("SMTP_HOST")
        self.port = int(port or os.getenv("SMTP_PORT", "587"))
        self.username = username or os.getenv("SMTP_USER")
        self.password = password or os.getenv("SMTP_PASS")
        self.from_address = from_address or os.getenv("SMTP_FROM", "compliance@pwas-audit.org")
        self.use_tls = use_tls if use_tls is not None else os.getenv("SMTP_USE_TLS", "true").lower() == "true"

        # Apply provider defaults if specific host not supplied
        if not self.host:
            if self.provider == "gmail":
                self.host = "smtp.gmail.com"
                self.port = 587
            elif self.provider in ("outlook", "office365"):
                self.host = "smtp.office365.com"
                self.port = 587
            elif self.provider == "sendgrid":
                self.host = "smtp.sendgrid.net"
                self.port = 587
                if not self.username:
                    self.username = "apikey"

    def is_configured(self) -> bool:
        """Returns True if minimum SMTP host and authentication credentials exist."""
        return bool(self.host and self.username and self.password)

    def build_message(
        self,
        recipient_email: str,
        subject: str,
        text_body: str,
        html_body: Optional[str] = None,
        attachment_path: Optional[Path] = None,
        attachment_name: Optional[str] = None,
    ) -> MIMEMultipart:
        """Constructs standards-compliant MIME message with multipart/alternative and attachments."""
        msg = MIMEMultipart("mixed")
        msg["From"] = self.from_address
        msg["To"] = recipient_email
        msg["Subject"] = subject
        msg["X-Mailer"] = "PWAS Compliance Dispatcher 2.0"

        # Alternative body (text + html)
        body_part = MIMEMultipart("alternative")
        body_part.attach(MIMEText(text_body, "plain", "utf-8"))
        if html_body:
            body_part.attach(MIMEText(html_body, "html", "utf-8"))
        msg.attach(body_part)

        # Attachment if provided
        if attachment_path:
            att_file = Path(attachment_path)
            if att_file.is_file():
                with open(att_file, "rb") as f:
                    part = MIMEApplication(f.read(), Name=attachment_name or att_file.name)
                part["Content-Disposition"] = f'attachment; filename="{attachment_name or att_file.name}"'
                msg.attach(part)

        return msg

    def send(
        self,
        recipient_email: str,
        subject: str,
        text_body: str,
        html_body: Optional[str] = None,
        attachment_path: Optional[Path] = None,
        attachment_name: Optional[str] = None,
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        """
        Dispatches email or performs dry-run inspection.
        Returns dict with status ('SENT', 'DRY_RUN', 'ERROR'), details, and size.
        """
        msg = self.build_message(
            recipient_email=recipient_email,
            subject=subject,
            text_body=text_body,
            html_body=html_body,
            attachment_path=attachment_path,
            attachment_name=attachment_name,
        )

        attachment_info = None
        if attachment_path:
            att_path = Path(attachment_path)
            attachment_info = {
                "name": attachment_name or att_path.name,
                "path": str(att_path),
                "exists": att_path.is_file(),
                "size_bytes": att_path.stat().st_size if att_path.is_file() else 0,
            }

        if dry_run or not self.is_configured():
            sim_reason = "DRY RUN MODE ENABLED" if dry_run else "SMTP credentials not configured (simulated send)"
            return {
                "status": "DRY_RUN" if dry_run else "SIMULATED",
                "recipient": recipient_email,
                "subject": subject,
                "from_address": self.from_address,
                "host": self.host or "dry-run.local",
                "attachment": attachment_info,
                "rendered_text_len": len(text_body),
                "rendered_html_len": len(html_body) if html_body else 0,
                "reason": sim_reason,
            }

        # Actual SMTP transmission
        try:
            with smtplib.SMTP(self.host, self.port, timeout=30) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)

            return {
                "status": "SENT",
                "recipient": recipient_email,
                "subject": subject,
                "from_address": self.from_address,
                "host": self.host,
                "attachment": attachment_info,
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "recipient": recipient_email,
                "subject": subject,
                "error": str(e),
                "host": self.host,
            }
