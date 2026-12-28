#!/usr/bin/env python3
"""Save an updated weekly diary file, preserving existing teacher feedback.

Usage:
    python3 update_diary.py <file.md> [--lang auto|ru|en] < updated.md

The new content is the complete weekly file (lint it first with lint_diary.py).
If the file already contains teacher feedback inside the `[!note]` slot, that
text is kept verbatim: the script either verifies the new content copied it
exactly, or injects it under the feedback slot of the new content. If the new
content tries to replace existing feedback with different text, the script
refuses and writes nothing.

The write is atomic (temp file + rename). Exit code 0 on success.
"""
import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

FEEDBACK_TITLES = {
    "ru": "Фидбек преподавателя",
    "en": "Teacher feedback",
}
CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")


def detect_lang(text: str, requested: str) -> str:
    if requested in FEEDBACK_TITLES:
        return requested
    return "ru" if CYRILLIC_RE.search(text) else "en"


def feedback_header_re(lang: str) -> re.Pattern:
    title = re.escape(FEEDBACK_TITLES[lang])
    return re.compile(
        rf"^>\s*\[!note\]\s*(?:\*\*)?{title}(?:\*\*)?\s*$", re.IGNORECASE
    )


def split_feedback(text: str, header: re.Pattern):
    """Return (lines, header_idx, body_lines) for the feedback slot, or None."""
    lines = text.splitlines()
    idx = next((i for i, l in enumerate(lines) if header.match(l)), None)
    if idx is None:
        return None
    body: list[str] = []
    for line in lines[idx + 1 :]:
        if line.strip().startswith(">"):
            body.append(line.rstrip())
        elif not line.strip():
            continue
        else:
            break
    return lines, idx, body


def has_text(body: list[str]) -> bool:
    return any(line.lstrip().lstrip(">").strip() for line in body)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="weekly diary markdown file")
    parser.add_argument(
        "--lang",
        default="auto",
        choices=["auto", "ru", "en"],
        help="entry language (default: auto)",
    )
    args = parser.parse_args()

    new_text = sys.stdin.read().strip()
    if not new_text:
        sys.exit("error: empty file content on stdin")
    if new_text.startswith("---"):
        sys.exit("error: diary file must not start with '---'")
    new_text += "\n"

    lang = detect_lang(new_text, args.lang)
    header = feedback_header_re(lang)
    path = Path(args.file)
    path.parent.mkdir(parents=True, exist_ok=True)

    old_text = path.read_text(encoding="utf-8") if path.exists() else None
    old_body: list[str] = []
    old_has_feedback = False
    if old_text is not None:
        old_split = split_feedback(old_text, header)
        if old_split is not None:
            old_body = old_split[2]
            old_has_feedback = has_text(old_body)

    new_split = split_feedback(new_text, header)
    if new_split is None:
        sys.exit(f"error: new content has no feedback slot '> [!note] {FEEDBACK_TITLES[lang]}'")
    lines, idx, new_body = new_split

    if old_has_feedback:
        if has_text(new_body) and new_body != old_body:
            sys.exit(
                "error: existing teacher feedback must be preserved verbatim; "
                "leave the feedback slot empty or copy the old text exactly"
            )
        # Keep everything up to the feedback header, then the old feedback body.
        result = "\n".join(lines[: idx + 1]) + "\n" + "\n".join(old_body) + "\n"
    else:
        result = new_text

    # Atomic write.
    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(result)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise

    saved = path.read_text(encoding="utf-8")
    if old_has_feedback and "\n".join(old_body) not in saved:
        sys.exit("error: feedback verification failed after write")
    if old_text is not None and old_has_feedback:
        status = "existing feedback preserved"
    elif old_text is None:
        status = "created"
    else:
        status = "saved"
    print(f"{status}: {path} ({len(saved.splitlines())} lines)")


if __name__ == "__main__":
    main()
