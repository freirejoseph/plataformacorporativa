from __future__ import annotations

import smtplib
from email.message import EmailMessage
from email.utils import formataddr

from shared.config.settings import PlatformSettings


def send_email(
    settings: PlatformSettings,
    *,
    to: str,
    subject: str,
    body: str,
) -> None:
    host = settings.smtp_host.strip()
    from_email = settings.smtp_from_email.strip()
    if not host or not from_email:
        raise RuntimeError("El servidor SMTP no esta configurado.")

    message = EmailMessage()
    message["From"] = formataddr((settings.smtp_from_name, from_email))
    message["To"] = to
    message["Subject"] = subject
    if settings.smtp_reply_to:
        message["Reply-To"] = settings.smtp_reply_to
    message.set_content(body)

    smtp_class = smtplib.SMTP_SSL if settings.smtp_use_ssl else smtplib.SMTP
    with smtp_class(host, settings.smtp_port, timeout=settings.smtp_timeout_seconds) as smtp:
        smtp.ehlo()
        if settings.smtp_use_tls and not settings.smtp_use_ssl:
            smtp.starttls()
            smtp.ehlo()
        if settings.smtp_auth_mode != "anonymous" and settings.smtp_username:
            smtp.login(settings.smtp_username, settings.smtp_password)
        smtp.send_message(message)
