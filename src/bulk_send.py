# src/bulk_send.py
import csv
import time
from pathlib import Path

from dotenv import load_dotenv

from src.templates import render_template
from src.smtp import build_message, send_message, smtp_settings_from_env


def _truthy(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "y", "send"}


def load_rows(csv_path: Path) -> list[dict]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            rows.append(
                {
                    (k or "").strip(): (v.strip() if isinstance(v, str) else v)
                    for k, v in row.items()
                }
            )
        return rows


def parse_attachments(row: dict, attachments_dir: Path) -> list[Path]:
    val = (row.get("attachments") or "").strip()
    if not val:
        return []
    names = [x.strip() for x in val.split(";") if x.strip()]
    paths = []
    for name in names:
        p = (attachments_dir / name).resolve()
        if not p.exists():
            raise FileNotFoundError(f"Attachment not found: {p}")
        paths.append(p)
    return paths


def run_bulk(
    *,
    csv_path: Path,
    template_path: Path,
    default_subject: str | None,
    dry_run: bool,
    sleep_seconds: float | None,
    max_send: int | None,
    debug_smtp: bool,
) -> None:
    repo_root = Path(__file__).resolve().parent.parent
    load_dotenv(repo_root / ".env")

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    settings = smtp_settings_from_env()
    smtp_from = settings["smtp_from"]

    default_subject = default_subject or "Hello"
    sleep_seconds = (
        sleep_seconds
        if sleep_seconds is not None
        else float((Path(__file__).resolve().parent.parent / ".env").exists() and 0.8)
    )
    # If you want env-driven sleep, set it explicitly via CLI; keep defaults simple.

    attachments_dir = repo_root / "attachments"

    rows = load_rows(csv_path)

    prepared = []
    skipped = 0

    for row in rows:
        to_addr = row.get("email") or row.get("to")
        if not to_addr:
            skipped += 1
            continue

        # If 'send' column exists, require truthy; otherwise send by default
        if "send" in row and not _truthy(row.get("send")):
            skipped += 1
            continue

        subject = (row.get("subject") or "").strip() or default_subject
        html = render_template(template_path, row)
        attachments = parse_attachments(row, attachments_dir)

        msg = build_message(
            from_addr=smtp_from,
            to_addr=to_addr,
            subject=subject,
            html_body=html,
            attachments=attachments,
        )
        prepared.append(msg)

    total = len(prepared)
    print(f"Prepared {total} emails (skipped {skipped}). DRY_RUN={dry_run}")

    if dry_run:
        for i, msg in enumerate(prepared, start=1):
            print(f"[DRY_RUN] {i}/{total} -> {msg['To']} | {msg['Subject']}")
        return

    if max_send is not None:
        prepared = prepared[:max_send]
        total = len(prepared)
        print(f"Safety cap applied: sending only {total} emails.")

    # Default throttling
    if sleep_seconds is None:
        sleep_seconds = 0.8

    for i, msg in enumerate(prepared, start=1):
        send_message(
            msg,
            smtp_host=settings["smtp_host"],
            smtp_port=settings["smtp_port"],
            smtp_user=settings["smtp_user"],
            smtp_pass=settings["smtp_pass"],
            debug_smtp=debug_smtp,
        )
        print(f"Sent {i}/{total} -> {msg['To']}")
        time.sleep(sleep_seconds)

    print("Done.")
