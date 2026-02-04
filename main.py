# main.py
#!/usr/bin/env python3
import argparse
from pathlib import Path

from src.bulk_send import run_bulk


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Send bulk emails from a CSV using SMTP.")
    p.add_argument(
        "--csv",
        type=Path,
        default=Path("data/test_recipients.csv"),
        help="Path to recipients CSV.",
    )
    p.add_argument(
        "--template",
        type=Path,
        default=Path("templates/test_email.html"),
        help="Path to HTML template.",
    )
    p.add_argument(
        "--subject",
        default="THIS IS A TEST",
        help="Default subject (used if CSV has no subject column).",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Do not send; just print what would happen.",
    )
    p.add_argument("--no-dry-run", action="store_true", help="Actually send emails.")
    p.add_argument(
        "--sleep", type=float, default=None, help="Seconds to sleep between sends."
    )
    p.add_argument(
        "--max-send",
        type=int,
        default=None,
        help="Maximum number of emails to send (safety cap).",
    )
    p.add_argument(
        "--debug-smtp", action="store_true", help="Enable SMTP debug output."
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()

    # Default safety: dry-run unless explicitly disabled
    dry_run = True
    if args.no_dry_run:
        dry_run = False
    if args.dry_run:
        dry_run = True

    run_bulk(
        csv_path=args.csv,
        template_path=args.template,
        default_subject=args.subject,
        dry_run=dry_run,
        sleep_seconds=args.sleep,
        max_send=args.max_send,
        debug_smtp=args.debug_smtp,
    )


if __name__ == "__main__":
    main()
