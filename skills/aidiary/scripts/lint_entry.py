#!/usr/bin/env python3
"""Lint a diary entry before it is appended to the weekly file.

Usage:
    python3 lint_entry.py --date YYYY-MM-DD [--diary path/to/week.md] [--lang auto|ru|en] < entry.md

Checks:
  1. The entry starts with `## YYYY-MM-DD · title` matching --date.
  2. The first block is the top callout: `[!abstract]` with Task/Result lines
     (complete work) or `[!warning]` with Task/Done/Not done lines (incomplete
     work, heading carries the `· not done` suffix).
  3. Required blocks are present and the feedback slot exists and is empty.
  4. Budget: <= 350 words and <= 30 lines, excluding code, tables, diagrams, images.
  5. At most 2 callouts and at most 1 visual (mermaid, table, or image).
  6. No banned filler phrases.
  7. Every embedded image exists relative to the diary file.

Exit code 0 when the entry passes, 1 otherwise (errors go to stderr).
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

MAX_WORDS = 350
MAX_LINES = 30
MAX_CALLOUTS = 2
MAX_VISUALS = 1

LABELS = {
    "ru": {
        "abstract": "Итог",
        "warning": "Не готово",
        "task": "Задача",
        "result": "Результат",
        "done": "Готово",
        "not_done": "Не готово",
        "b_result": "Результат",
        "b_demo": "Демо",
        "feedback": "Фидбек преподавателя",
        "suffix": "не готово",
    },
    "en": {
        "abstract": "Summary",
        "warning": "Not done",
        "task": "Task",
        "result": "Result",
        "done": "Done",
        "not_done": "Not done",
        "b_result": "Result",
        "b_demo": "Demo",
        "feedback": "Teacher feedback",
        "suffix": "not done",
    },
}

BANNED = [
    # Russian
    "в рамках данной задачи",
    "в рамках задачи",
    "был успешно",
    "была успешно",
    "было успешно",
    "были успешно",
    "успешно реализован",
    "успешно выполнен",
    "значительно улучшен",
    "значительно повышен",
    "стоит отметить",
    "следует отметить",
    "таким образом",
    "полностью готов",
    "полностью реализован",
    "удобный интерфейс",
    "удобный",
    "гибкий",
    "эффективный",
    "оптимальный",
    # English
    "in the context of this task",
    "successfully implemented",
    "successfully completed",
    "was successfully",
    "significantly improved",
    "it is worth noting",
    "worth noting",
    "thus,",
    "fully ready",
    "fully implemented",
    "user-friendly",
    "flexible",
    "efficient",
    "seamless",
    "comprehensive",
]

HEADING_RE = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s+·\s+(.+?)\s*$")
CALLOUT_RE = re.compile(r"^>\s*\[!(\w+)\]\s*(.*?)\s*$")
BOLD_LINE_RE = re.compile(r"^\*\*(.+?)\*\*\s*:?\s*$")
FENCE_RE = re.compile(r"^\s*```(\w*)")
TABLE_RE = re.compile(r"^\s*\|")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)|!\[\[([^\]]+)\]\]")
CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")


def label_line_re(label: str) -> re.Pattern:
    esc = re.escape(label)
    # Accept "Label: text", "**Label:** text", "**Label**: text", "Label — text"
    return re.compile(
        rf"^>\s*(?:\*\*)?{esc}(?::\*\*|\*\*:|:|\s+—)\s*\S"
    )


def detect_lang(text: str, requested: str) -> str:
    if requested in LABELS:
        return requested
    return "ru" if CYRILLIC_RE.search(text) else "en"


def lint(entry: str, date: str, diary: Path | None, lang: str) -> list[str]:
    errors: list[str] = []
    labels = LABELS[lang]
    lines = entry.splitlines()

    if not lines:
        return ["entry is empty"]
    if lines[0].strip() == "---":
        errors.append(
            "entry must not start with a '---' separator; append_entry.py adds it"
        )

    # 1. Heading
    first_idx = next((i for i, l in enumerate(lines) if l.strip()), None)
    if first_idx is None:
        return ["entry is empty"]
    if first_idx != 0:
        errors.append("entry must start with the '## YYYY-MM-DD · title' heading (no text before it)")
    heading = HEADING_RE.match(lines[first_idx])
    if not heading:
        errors.append(
            "first line must match '## YYYY-MM-DD · <result name>' "
            f"(got: {lines[first_idx]!r})"
        )
        return errors

    heading_date, title = heading.group(1), heading.group(2)
    if heading_date != date:
        errors.append(f"heading date {heading_date} does not match --date {date}")

    suffix_re = re.compile(rf"·\s*{re.escape(labels['suffix'])}\s*$", re.IGNORECASE)
    has_suffix = bool(suffix_re.search(title))
    clean_title = suffix_re.sub("", title).strip(" ·")
    if not clean_title:
        errors.append("heading title is empty")
    elif len(clean_title.split()) > 8:
        errors.append(
            f"heading title has {len(clean_title.split())} words; keep it to 3–7"
        )

    # 2. Top callout
    i = first_idx + 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines):
        errors.append("missing top callout after the heading")
        return errors

    top = CALLOUT_RE.match(lines[i])
    if not top:
        errors.append(
            "the first block after the heading must be a callout "
            f"('> [!abstract] {labels['abstract']}' or '> [!warning] {labels['warning']}')"
        )
        return errors

    top_type, top_title = top.group(1).lower(), top.group(2)
    callout_lines: list[str] = []
    j = i
    while j < len(lines) and lines[j].lstrip().startswith(">"):
        callout_lines.append(lines[j])
        j += 1
    callout_text = "\n".join(callout_lines)

    if top_type == "warning":
        incomplete = True
        if top_title.casefold() != labels["warning"].casefold():
            errors.append(
                f"warning callout title must be '{labels['warning']}' (got {top_title!r})"
            )
        if not has_suffix:
            errors.append(
                f"incomplete entry needs the heading suffix '· {labels['suffix']}'"
            )
        required = [labels["task"], labels["done"], labels["not_done"]]
    elif top_type == "abstract":
        incomplete = False
        if top_title.casefold() != labels["abstract"].casefold():
            errors.append(
                f"top callout title must be '{labels['abstract']}' (got {top_title!r})"
            )
        if has_suffix:
            errors.append(
                f"heading has the '· {labels['suffix']}' suffix but the top callout is not [!warning]"
            )
        required = [labels["task"], labels["result"]]
    else:
        errors.append(
            f"top callout type must be [!abstract] or [!warning] (got [!{top_type}])"
        )
        return errors

    for label in required:
        if not any(label_line_re(label).match(l) for l in callout_lines):
            errors.append(f"top callout is missing a non-empty '{label}: ...' line")

    # 3. Required blocks and feedback slot
    bold_labels = []
    for idx, line in enumerate(lines):
        m = BOLD_LINE_RE.match(line)
        if m:
            bold_labels.append((idx, m.group(1).strip().casefold()))

    def has_block(label: str) -> bool:
        return any(name == label.casefold() for _, name in bold_labels)

    if not incomplete and not has_block(labels["b_result"]):
        errors.append(f"missing '**{labels['b_result']}**' block")
    if not has_block(labels["b_demo"]):
        errors.append(f"missing '**{labels['b_demo']}**' block")

    feedback_re = re.compile(
        rf"^>\s*\[!note\]\s*(?:\*\*)?{re.escape(labels['feedback'])}(?:\*\*)?\s*$",
        re.IGNORECASE,
    )
    feedback_idx = next(
        (idx for idx, line in enumerate(lines) if feedback_re.match(line)), None
    )
    if feedback_idx is None:
        errors.append(
            f"missing empty feedback slot '> [!note] {labels['feedback']}' at the end"
        )
    else:
        for line in lines[feedback_idx + 1 :]:
            if line.strip() and line.strip() != ">":
                errors.append(
                    "feedback slot must be empty and last: "
                    f"unexpected content after it: {line.strip()!r}"
                )
                break

    # 4. Budget, 5. visuals, code/table/image accounting
    code_fence = None
    in_table = False
    words = 0
    counted_lines = 0
    callouts = 0
    visuals = 0
    prose_lines: list[str] = []

    for line in lines:
        fence = FENCE_RE.match(line)
        if fence:
            lang_fence = fence.group(1).lower()
            if code_fence is None:
                code_fence = lang_fence or "code"
                if lang_fence == "mermaid":
                    visuals += 1
            else:
                code_fence = None
            continue
        if code_fence is not None:
            continue

        if TABLE_RE.match(line):
            if not in_table:
                visuals += 1
                in_table = True
            continue
        in_table = False

        image = IMAGE_RE.search(line)
        if image:
            visuals += 1
            target = (image.group(1) or image.group(2) or "").strip()
            target = target.split()[0] if target else ""
            target = target.strip("<>")
            if target and not re.match(r"^[a-z]+://", target):
                base = diary.parent if diary else Path.cwd()
                if not (base / target).exists():
                    errors.append(f"embedded image does not exist: {target}")
            continue

        if not line.strip():
            continue

        counted_lines += 1
        words += len(re.findall(r"\w+", line))
        prose_lines.append(line)
        if CALLOUT_RE.match(line):
            callouts += 1

    if words > MAX_WORDS:
        errors.append(f"entry has {words} words; budget is {MAX_WORDS}")
    if counted_lines > MAX_LINES:
        errors.append(f"entry has {counted_lines} lines; budget is {MAX_LINES}")
    if callouts > MAX_CALLOUTS:
        errors.append(f"entry has {callouts} callouts; limit is {MAX_CALLOUTS}")
    if visuals > MAX_VISUALS:
        errors.append(f"entry has {visuals} visuals; limit is {MAX_VISUALS}")

    # 6. Banned phrases (prose only, code blocks already skipped)
    prose = "\n".join(prose_lines).casefold()
    for phrase in BANNED:
        if phrase in prose:
            errors.append(f"banned phrase: {phrase!r}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--date",
        default=datetime.date.today().isoformat(),
        help="entry date YYYY-MM-DD (default: today)",
    )
    parser.add_argument(
        "--diary",
        default=None,
        help="path to the diary file; images are resolved relative to its folder",
    )
    parser.add_argument(
        "--lang",
        default="auto",
        choices=["auto", "ru", "en"],
        help="entry language (default: auto)",
    )
    args = parser.parse_args()

    entry = sys.stdin.read()
    lang = detect_lang(entry, args.lang)
    diary = Path(args.diary) if args.diary else None
    errors = lint(entry.strip(), args.date, diary, lang)

    if errors:
        print(f"lint failed ({len(errors)} error(s), lang={lang}):", file=sys.stderr)
        for err in errors:
            print(f"- {err}", file=sys.stderr)
        return 1

    print(f"ok: entry passes lint (lang={lang})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
