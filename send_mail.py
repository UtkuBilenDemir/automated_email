#!/usr/bin/env python3
import os
import ssl
import smtplib
from pathlib import Path
from email.message import EmailMessage

from dotenv import load_dotenv

# Load .env from the same directory as this script (no directory walking)
load_dotenv(Path(__file__).resolve().parent / ".env")

SMTP_HOST = os.environ["SMTP_HOST"]
SMTP_PORT = int(os.environ["SMTP_PORT"])
SMTP_USER = os.environ["SMTP_USER"]
SMTP_PASS = os.environ["SMTP_PASS"]
SMTP_FROM = os.environ["SMTP_FROM"]


def send_one(to_addr: str, subject: str, html_body: str) -> None:
    msg = EmailMessage()
    msg["From"] = SMTP_FROM
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg.set_content("HTML email")
    msg.add_alternative(html_body, subtype="html")

    context = ssl.create_default_context()

    if SMTP_PORT == 465:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context) as smtp:
            smtp.login(SMTP_USER, SMTP_PASS)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
            smtp.starttls(context=context)
            smtp.login(SMTP_USER, SMTP_PASS)
            smtp.send_message(msg)


if __name__ == "__main__":
    send_one(
        to_addr="mail@utkubilen.de",
        subject="Test mail from Python",
        html_body="<p>Hello from <b>Python</b> 🐍</p>",
    )
    print("Sent.")