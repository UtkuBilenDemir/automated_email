#!/usr/bin/env python3
from __future__ import annotations

import os
import ssl
import sys
import smtplib
from pathlib import Path
from typing import Iterable, Optional
from email.message import EmailMessage

from dotenv import load_dotenv


def log(msg: str) -> None:
    print(msg)
    sys.stdout.flush()


def env_required(name: str) -> str:
    value = os.getenv(name)
    if value is None or value == "":
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def load_env() -> None:
    env_path = Path(__file__).resolve().parent / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path, override=False)
    else:
        load_dotenv(override=False)


def send_one(
    *,
    to_addr: str,
    subject: str,
    html_body: str,
    attachments: Optional[Iterable[Path]] = None,
    timeout_seconds: int = 20,
    debug_smtp: bool = True,
) -> None:
    attachments = list(attachments or [])

    smtp_host = env_required("SMTP_HOST")
    smtp_port = int(env_required("SMTP_PORT"))
    smtp_user = env_required("SMTP_USER")
    smtp_pass = env_required("SMTP_PASS")
    smtp_from = env_required("SMTP_FROM")

    msg = EmailMessage()
    msg["From"] = smtp_from
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg.set_content("This email contains HTML. Please view it in an HTML-capable client.")
    msg.add_alternative(html_body, subtype="html")

    for p in attachments:
        p = Path(p)
        data = p.read_bytes()
        msg.add_attachment(
            data,
            maintype="application",
            subtype="octet-stream",
            filename=p.name,
        )

    context = ssl.create_default_context()
    log(f"CONNECT {smtp_host}:{smtp_port} (timeout={timeout_seconds}s)")

    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=timeout_seconds, context=context) as smtp:
            if debug_smtp:
                smtp.set_debuglevel(1)
            log("EHLO")
            smtp.ehlo()
            log("LOGIN")
            smtp.login(smtp_user, smtp_pass)
            log("SEND")
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=timeout_seconds) as smtp:
            if debug_smtp:
                smtp.set_debuglevel(1)
            log("EHLO")
            smtp.ehlo()
            log("STARTTLS")
            smtp.starttls(context=context)
            smtp.ehlo()
            log("LOGIN")
            smtp.login(smtp_user, smtp_pass)
            log("SEND")
            smtp.send_message(msg)


def main() -> None:
    log("RUNNING send_mail.py")
    load_env()
    log("ENV LOADED")

    log(f"SMTP_HOST={os.getenv('SMTP_HOST')}")
    log(f"SMTP_PORT={os.getenv('SMTP_PORT')}")
    log(f"SMTP_USER={os.getenv('SMTP_USER')}")
    log(f"SMTP_FROM={os.getenv('SMTP_FROM')}")

    send_one(
        to_addr="mail@utkubilen.de",
        subject="Test mail from Python",
        html_body="<p>Hello from <b>Python</b> 🐍</p>",
    )
    log("Sent.")


if __name__ == "__main__":
    main()