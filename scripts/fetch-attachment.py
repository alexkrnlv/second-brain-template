#!/usr/bin/env python3
"""
fetch-attachment.py — Download email attachments to INBOX/

Downloads binary attachments (PDFs, images, spreadsheets) from IMAP emails.

Usage:
    # Download attachments by account name + UID
    python3 scripts/fetch-attachment.py --account Gmail --uid 12345

    # List attachments without downloading
    python3 scripts/fetch-attachment.py --account Gmail --uid 12345 --list

    # Specify output directory (default: INBOX/)
    python3 scripts/fetch-attachment.py --account Gmail --uid 12345 --output ./INBOX/

Credentials:
    Reads encrypted passwords from ~/.imap-mcp/accounts.json
    using the key at ~/.imap-mcp/.key (same as IMAP MCP server).
"""

import argparse
import email
import imaplib
import json
import re
import subprocess
import sys
from email.header import decode_header
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DEFAULT_INBOX = PROJECT_ROOT / "INBOX"

IMAP_CONFIG = Path.home() / ".imap-mcp" / "accounts.json"
IMAP_KEY = Path.home() / ".imap-mcp" / ".key"


def decrypt_imap_password(encrypted: str) -> str:
    """Decrypt an IMAP MCP password using node crypto (same algo as the MCP server)."""
    key = IMAP_KEY.read_text().strip()
    iv_hex, ciphertext_hex = encrypted.split(":")

    script = f"""
const crypto = require('crypto');
const decipher = crypto.createDecipheriv('aes-256-cbc', Buffer.from('{key}', 'hex'), Buffer.from('{iv_hex}', 'hex'));
let d = decipher.update('{ciphertext_hex}', 'hex', 'utf8');
d += decipher.final('utf8');
process.stdout.write(d);
"""
    result = subprocess.run(
        ["node", "-e", script],
        capture_output=True, text=True, timeout=5,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Failed to decrypt password: {result.stderr}")
    return result.stdout


def get_imap_account(name: str) -> dict:
    """Load an IMAP account by name from the MCP config."""
    if not IMAP_CONFIG.exists():
        raise FileNotFoundError(f"IMAP config not found: {IMAP_CONFIG}")
    if not IMAP_KEY.exists():
        raise FileNotFoundError(f"IMAP encryption key not found: {IMAP_KEY}")

    accounts = json.loads(IMAP_CONFIG.read_text())
    for acc in accounts:
        if acc["name"].lower() == name.lower():
            return {
                **acc,
                "password": decrypt_imap_password(acc["password"]),
            }

    available = [a["name"] for a in accounts]
    raise ValueError(f"Account '{name}' not found. Available: {', '.join(available)}")


def safe_filename(name: str) -> str:
    """Sanitize a filename for safe local storage."""
    if name and "=?" in name:
        parts = decode_header(name)
        name = "".join(
            part.decode(enc or "utf-8") if isinstance(part, bytes) else part
            for part, enc in parts
        )
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', name or 'attachment')
    return name.strip('. ')


def ensure_unique(filepath: Path) -> Path:
    """If file exists, add a numeric suffix."""
    if not filepath.exists():
        return filepath
    stem = filepath.stem
    suffix = filepath.suffix
    counter = 1
    while filepath.exists():
        filepath = filepath.parent / f"{stem}_{counter}{suffix}"
        counter += 1
    return filepath


# ---------------------------------------------------------------------------
# IMAP attachment download
# ---------------------------------------------------------------------------

def imap_fetch_attachments(account_name: str, uid: str, output_dir: Path,
                           list_only: bool = False, folder: str = "INBOX") -> list[dict]:
    """Fetch attachments from an IMAP email by UID."""
    acc = get_imap_account(account_name)

    if acc.get("tls", True):
        conn = imaplib.IMAP4_SSL(acc["host"], acc.get("port", 993))
    else:
        conn = imaplib.IMAP4(acc["host"], acc.get("port", 143))

    conn.login(acc["user"], acc["password"])
    conn.select(folder, readonly=True)

    status, data = conn.uid("FETCH", uid, "(BODY.PEEK[])")
    if status != "OK" or not data:
        conn.logout()
        raise ValueError(f"Email UID {uid} not found in {folder}")

    raw_email = None
    for item in data:
        if isinstance(item, tuple) and len(item) >= 2 and isinstance(item[1], bytes):
            raw_email = item[1]
            break
    if raw_email is None:
        conn.logout()
        raise ValueError(f"Could not extract email body for UID {uid}")
    msg = email.message_from_bytes(raw_email)
    conn.logout()

    attachments = []
    for part in msg.walk():
        content_disposition = part.get("Content-Disposition", "")
        if "attachment" not in content_disposition and "inline" not in content_disposition:
            continue

        filename = part.get_filename()
        if not filename:
            content_type = part.get_content_type()
            if content_type in ("text/plain", "text/html"):
                continue
            ext = content_type.split("/")[-1] if content_type else "bin"
            filename = f"attachment.{ext}"

        filename = safe_filename(filename)
        size = len(part.get_payload(decode=True) or b"")

        info = {
            "filename": filename,
            "content_type": part.get_content_type(),
            "size": size,
            "size_human": f"{size / 1024:.1f} KB" if size < 1024 * 1024 else f"{size / (1024*1024):.1f} MB",
        }

        if not list_only:
            filepath = ensure_unique(output_dir / filename)
            filepath.write_bytes(part.get_payload(decode=True))
            info["saved_to"] = str(filepath)

        attachments.append(info)

    return attachments


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Download email attachments to INBOX/",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--account", "-a", required=True,
                        help="IMAP account name (e.g. Gmail)")
    parser.add_argument("--uid", "-u", required=True,
                        help="Email UID")
    parser.add_argument("--folder", "-f", default="INBOX",
                        help="IMAP folder (default: INBOX)")
    parser.add_argument("--list", "-l", action="store_true",
                        help="List attachments without downloading")
    parser.add_argument("--output", "-o", default=None,
                        help="Output directory (default: INBOX/)")

    args = parser.parse_args()

    output_dir = Path(args.output) if args.output else DEFAULT_INBOX
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        attachments = imap_fetch_attachments(
            account_name=args.account,
            uid=args.uid,
            output_dir=output_dir,
            list_only=args.list,
            folder=args.folder,
        )

        if not attachments:
            print(json.dumps({"attachments": [], "message": "No attachments found"}))
            sys.exit(0)

        action = "Found" if args.list else "Downloaded"
        print(json.dumps({"attachments": attachments, "count": len(attachments)}, indent=2))
        print(f"\n{action} {len(attachments)} attachment(s):", file=sys.stderr)
        for att in attachments:
            dest = f" → {att['saved_to']}" if att.get("saved_to") else ""
            print(f"  • {att['filename']} ({att['size_human']}){dest}", file=sys.stderr)

    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
