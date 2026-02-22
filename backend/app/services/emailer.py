from __future__ import annotations

import smtplib
from email.message import EmailMessage

from ..config import Settings
from ..schemas import DigestPreview, DigestSendResult


def send_digest_email(settings: Settings, recipient_email: str | None, digest: DigestPreview) -> DigestSendResult:
    recipient = recipient_email or settings.digest_default_recipient
    if not recipient:
        return DigestSendResult(sent=False, recipient_email=None, message="No recipient email provided.")

    if not (settings.smtp_host and settings.smtp_username and settings.smtp_password):
        return DigestSendResult(
            sent=False,
            recipient_email=recipient,
            message="SMTP not configured. Preview was generated but email was not sent.",
        )

    msg = EmailMessage()
    msg["Subject"] = digest.subject
    msg["From"] = settings.smtp_from
    msg["To"] = recipient
    msg.set_content(digest.text_body)
    msg.add_alternative(digest.html_body, subtype="html")

    if settings.smtp_use_tls:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as server:
            server.starttls()
            server.login(settings.smtp_username, settings.smtp_password)
            server.send_message(msg)
    else:
        with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, timeout=20) as server:
            server.login(settings.smtp_username, settings.smtp_password)
            server.send_message(msg)

    return DigestSendResult(sent=True, recipient_email=recipient, message="Digest email sent.")
