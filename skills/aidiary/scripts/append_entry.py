#!/usr/bin/env python3
"""Append a diary entry to a markdown file without touching existing content.

Usage:
    python3 append_entry.py <file.md> [--date YYYY-MM-DD] [--lang auto|ru|en] < entry.md

If the file does not exist (or is empty), it is created with a weekly header
for the ISO week of --date (default: today). Otherwise the entry is appended
with a horizontal-rule separator. Existing text is verified to stay
byte-for-byte unchanged after the write; on mismatch the file is restored.

The header language follows the entry language (auto: ru if Cyrillic is
present, otherwise en).
"""
import argparse
import datetime
import hashlib
import re
import sys
from pathlib import Path

HEADERS = {
    "ru": ("# Дневник · {week}", "Неделя {mon} – {sun}"),
    "en": ("# Diary · {week}", "Week {mon} – {sun}"),
}
CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="markdown file to append to")
    parser.add_argument(
        "--date",
        default=datetime.date.today().isoformat(),
        help="entry date YYYY-MM-DD (default: today)",
    )
    parser.add_argument(
        "--lang",
        default="auto",
        choices=["auto", "ru", "en"],
        help="header language (default: auto by entry language)",
    )
    args = parser.parse_args()

    entry = sys.stdin.read().strip()
    if not entry:
        sys.exit("error: empty entry on stdin")
    if entry.startswith("---"):
        sys.exit("error: entry must not start with '---'; the script adds separators")

    try:
        day = datetime.date.fromisoformat(args.date)
    except ValueError:
        sys.exit(f"error: bad --date {args.date!r}, expected YYYY-MM-DD")

    lang = args.lang
    if lang == "auto":
        lang = "ru" if CYRILLIC_RE.search(entry) else "en"

    path = Path(args.file)
    path.parent.mkdir(parents=True, exist_ok=True)

    old = path.read_bytes() if path.exists() else b""
    was_empty = not old.strip()

    if was_empty:
        iso = day.isocalendar()
        monday = day - datetime.timedelta(days=day.weekday())
        sunday = monday + datetime.timedelta(days=6)
        title, week_line = HEADERS[lang]
        header = (
            title.format(week=f"{iso.year}-W{iso.week:02d}")
            + "\n\n"
            + week_line.format(mon=f"{monday:%d.%m.%Y}", sun=f"{sunday:%d.%m.%Y}")
            + "\n\n---\n\n"
        )
        block = header.encode("utf-8") + entry.encode("utf-8") + b"\n"
    else:
        lead = b"" if old.endswith(b"\n") else b"\n"
        block = lead + b"\n---\n\n" + entry.encode("utf-8") + b"\n"

    with path.open("ab") as fh:
        fh.write(block)

    new = path.read_bytes()
    intact = new.startswith(old) and len(new) == len(old) + len(block)
    if not intact:
        path.write_bytes(old)
        sys.exit("error: existing content changed during append; file restored")

    before = hashlib.sha256(old).hexdigest()[:12]
    after = hashlib.sha256(old + block).hexdigest()[:12]
    print(
        f"appended {len(entry.splitlines())} lines to {path} "
        f"(existing content intact: sha256 {before} -> {after})"
    )


if __name__ == "__main__":
    main()
