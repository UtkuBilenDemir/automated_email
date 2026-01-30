# src/smtp.py
import os
import ssl
import smtplib
from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv


def load_env(repo_root: Path) -> None:
    load_dotenv(repo_root / ".env")


def build_message(
    *,
    from_addr: str,
    to_addr: str,
    subject: str,
    html_body: str,
    attachments: list[Path] | None = None,
) -> EmailMessage:
    attachments = attachments or []

    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg.set_content(
        "This email contains HTML. Please view it in an HTML-capable client."
    )
    msg.add_alternative(html_body, subtype="html")

    for p in attachments:
        p = Path(p)
        data = p.read_bytes()
        msg.add_attachment(
            data, maintype="application", subtype="octet-stream", filename=p.name
        )

    return msg


def send_message(
    msg: EmailMessage,
    *,
    smtp_host: str,
    smtp_port: int,
    smtp_user: str,
    smtp_pass: str,
    timeout_seconds: int = 20,
    debug_smtp: bool = False,
) -> None:
    context = ssl.create_default_context()

    if smtp_port == 465:
        with smtplib.SMTP_SSL(
            smtp_host, smtp_port, context=context, timeout=timeout_seconds
        ) as smtp:
            if debug_smtp:
                smtp.set_debuglevel(1)
            smtp.ehlo()
            smtp.login(smtp_user, smtp_pass)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=timeout_seconds) as smtp:
            if debug_smtp:
                smtp.set_debuglevel(1)
            smtp.ehlo()
            smtp.starttls(context=context)
            smtp.ehlo()
            smtp.login(smtp_user, smtp_pass)
            smtp.send_message(msg)


def smtp_settings_from_env() -> dict:
    return {
        "smtp_host": os.environ["SMTP_HOST"],
        "smtp_port": int(os.environ["SMTP_PORT"]),
        "smtp_user": os.environ["SMTP_USER"],
        "smtp_pass": os.environ["SMTP_PASS"],
        "smtp_from": os.environ["SMTP_FROM"],
    }
