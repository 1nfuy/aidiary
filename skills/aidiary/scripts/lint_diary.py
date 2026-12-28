#!/usr/bin/env python3
"""Lint a weekly diary file before it is saved.

Usage:
    python3 lint_diary.py --date YYYY-MM-DD [--diary path/to/week.md] [--lang auto|ru|en] < week.md

Checks:
  1. Header: `# Дневник · YYYY-Www` and the week line match the ISO week of --date.
  2. The top callout is `[!abstract]` with Task/Result lines (complete work) or
     `[!warning]` with Task/Done/Not done lines (incomplete work).
  3. Exactly one detail heading `## YYYY-MM-DD · title` for --date; its title
     carries the `· not done` suffix for incomplete work.
  4. Required blocks are present: `**Результат**` and `**Демо**` for complete
     work, `**Демо**` for incomplete work. The `**Сделано за неделю**` list has
     well-formed one-line items and includes the current result only when it is
     complete. The feedback slot exists and is the last block.
  5. Budget: the whole file is <= 350 words and <= 30 lines, excluding code,
     tables, diagrams and images.
  6. At most 2 callouts and at most 1 visual (mermaid, table, or image).
  7. No banned filler phrases.
  8. Every embedded image exists relative to the diary file.

Exit code 0 when the file passes, 1 otherwise (errors go to stderr).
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
        "file_title": "Дневник",
        "week_line": "Неделя",
        "abstract": "Итог недели",
        "warning": "Не готово",
        "task": "Задача",
        "result": "Результат",
        "done": "Готово",
        "not_done": "Не готово",
        "b_list": "Сделано за неделю",
        "b_result": "Результат",
        "b_demo": "Демо",
        "feedback": "Фидбек преподавателя",
        "suffix": "не готово",
    },
    "en": {
        "file_title": "Diary",
        "week_line": "Week",
        "abstract": "Week summary",
        "warning": "Not done",
        "task": "Task",
        "result": "Result",
        "done": "Done",
        "not_done": "Not done",
        "b_list": "Done this week",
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

CALLOUT_RE = re.compile(r"^>\s*\[!(\w+)\]\s*(.*?)\s*$")
BOLD_LINE_RE = re.compile(r"^\*\*(.+?)\*\*\s*:?\s*$")
LIST_ITEM_RE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) · (.+?) — (.+)$")
FENCE_RE = re.compile(r"^\s*```(\w*)")
TABLE_RE = re.compile(r"^\s*\|")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)|!\[\[([^\]]+)\]\]")
CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")


def label_line_re(label: str) -> re.Pattern:
    esc = re.escape(label)
    # Accept "Label: text", "**Label:** text", "**Label**: text", "Label — text"
    return re.compile(rf"^>\s*(?:\*\*)?{esc}(?::\*\*|\*\*:|:|\s+—)\s*\S")


def detect_lang(text: str, requested: str) -> str:
    if requested in LABELS:
        return requested
    return "ru" if CYRILLIC_RE.search(text) else "en"


def lint(text: str, date: str, diary: Path | None, lang: str) -> list[str]:
    errors: list[str] = []
    L = LABELS[lang]
    lines = text.splitlines()

    content_idx = [i for i, l in enumerate(lines) if l.strip()]
    if not content_idx:
        return ["file is empty"]

    try:
        day = datetime.date.fromisoformat(date)
    except ValueError:
        return [f"bad --date {date!r}, expected YYYY-MM-DD"]

    iso = day.isocalendar()
    monday = day - datetime.timedelta(days=day.weekday())
    sunday = monday + datetime.timedelta(days=6)

    # 1. Header: file title and week line
    title_re = re.compile(r"^#\s+(.+?)\s+·\s+(\d{4})-W(\d{2})\s*$")
    first = lines[content_idx[0]]
    m = title_re.match(first)
    if not m:
        errors.append(
            f"first line must be '# {L['file_title']} · YYYY-Www' (got: {first!r})"
        )
    else:
        if m.group(1).casefold() != L["file_title"].casefold():
            errors.append(
                f"file title must be '{L['file_title']}' (got {m.group(1)!r})"
            )
        if (int(m.group(2)), int(m.group(3))) != (iso.year, iso.week):
            errors.append(
                f"file title week {m.group(2)}-W{m.group(3)} does not match "
                f"{iso.year}-W{iso.week:02d} for --date {date}"
            )

    if len(content_idx) < 2:
        errors.append("missing week line after the file title")
        week_idx = None
    else:
        week_idx = content_idx[1]
        week_re = re.compile(
            rf"^{re.escape(L['week_line'])}\s+(\d{{2}}\.\d{{2}}\.\d{{4}})\s+[–-]\s+(\d{{2}}\.\d{{2}}\.\d{{4}})\s*$"
        )
        wm = week_re.match(lines[week_idx])
        expected = (f"{monday:%d.%m.%Y}", f"{sunday:%d.%m.%Y}")
        if not wm:
            errors.append(
                f"second line must be '{L['week_line']} DD.MM.YYYY – DD.MM.YYYY' "
                f"(got: {lines[week_idx]!r})"
            )
        elif (wm.group(1), wm.group(2)) != expected:
            errors.append(
                f"week line {wm.group(1)} – {wm.group(2)} does not match the week "
                f"of --date {date} ({expected[0]} – {expected[1]})"
            )

    # 2. Top callout
    top_i = None
    if week_idx is not None:
        top_i = next((i for i in range(week_idx + 1, len(lines)) if lines[i].strip()), None)
    if top_i is None:
        errors.append("missing top callout after the week line")
        return errors

    top = CALLOUT_RE.match(lines[top_i])
    if not top:
        errors.append(
            "the first block after the week line must be a callout "
            f"('> [!abstract] {L['abstract']}' or '> [!warning] {L['warning']}')"
        )
        return errors

    top_type, top_title = top.group(1).lower(), top.group(2)
    callout_lines: list[str] = []
    j = top_i
    while j < len(lines) and lines[j].lstrip().startswith(">"):
        callout_lines.append(lines[j])
        j += 1

    if top_type == "warning":
        incomplete = True
        if top_title.casefold() != L["warning"].casefold():
            errors.append(
                f"warning callout title must be '{L['warning']}' (got {top_title!r})"
            )
        required = [L["task"], L["done"], L["not_done"]]
    elif top_type == "abstract":
        incomplete = False
        if top_title.casefold() != L["abstract"].casefold():
            errors.append(
                f"top callout title must be '{L['abstract']}' (got {top_title!r})"
            )
        required = [L["task"], L["result"]]
    else:
        errors.append(
            f"top callout type must be [!abstract] or [!warning] (got [!{top_type}])"
        )
        return errors

    for label in required:
        if not any(label_line_re(label).match(l) for l in callout_lines):
            errors.append(f"top callout is missing a non-empty '{label}: ...' line")

    # 3. Detail heading
    heading_re = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s+·\s+(.+?)\s*$")
    headings = [
        (i, heading_re.match(lines[i]))
        for i in range(len(lines))
        if lines[i].startswith("## ")
    ]
    if len(headings) != 1:
        errors.append(
            f"file must contain exactly one detail heading '## YYYY-MM-DD · title' "
            f"(found {len(headings)})"
        )
        clean_title = None
    else:
        h_idx, hm = headings[0]
        if not hm:
            errors.append(
                f"detail heading must match '## YYYY-MM-DD · title' "
                f"(got: {lines[h_idx]!r})"
            )
            clean_title = None
        else:
            h_date, h_title = hm.group(1), hm.group(2)
            if h_date != date:
                errors.append(f"detail heading date {h_date} does not match --date {date}")
            suffix_re = re.compile(
                rf"·\s*{re.escape(L['suffix'])}\s*$", re.IGNORECASE
            )
            has_suffix = bool(suffix_re.search(h_title))
            clean_title = suffix_re.sub("", h_title).strip(" ·")
            if not clean_title:
                errors.append("detail heading title is empty")
                clean_title = None
            else:
                if len(clean_title.split()) > 8:
                    errors.append(
                        f"detail heading title has {len(clean_title.split())} words; "
                        "keep it to 3–7"
                    )
                if incomplete and not has_suffix:
                    errors.append(
                        f"incomplete result needs the heading suffix '· {L['suffix']}'"
                    )
                if not incomplete and has_suffix:
                    errors.append(
                        f"heading has the '· {L['suffix']}' suffix but the top callout "
                        "is not [!warning]"
                    )

    # 4. Required blocks, completed list, feedback slot
    bold_blocks: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        bm = BOLD_LINE_RE.match(line)
        if bm:
            bold_blocks.append((idx, bm.group(1).strip().casefold()))

    def block_index(label: str) -> int | None:
        want = label.casefold()
        return next((idx for idx, name in bold_blocks if name == want), None)

    if not incomplete and block_index(L["b_result"]) is None:
        errors.append(f"missing '**{L['b_result']}**' block")
    if block_index(L["b_demo"]) is None:
        errors.append(f"missing '**{L['b_demo']}**' block")

    list_idx = block_index(L["b_list"])
    items: list[tuple[str, str]] = []
    if list_idx is not None:
        k = list_idx + 1
        while k < len(lines):
            s = lines[k].strip()
            if not s:
                k += 1
                continue
            if not s.startswith("- "):
                break
            im = LIST_ITEM_RE.match(s)
            if not im:
                errors.append(
                    "completed list item must look like "
                    f"'- YYYY-MM-DD · <result> — <one-line essence>' (got: {s!r})"
                )
            else:
                try:
                    datetime.date.fromisoformat(im.group(1))
                except ValueError:
                    errors.append(f"completed list item has bad date: {im.group(1)}")
                items.append((im.group(1), im.group(2).strip()))
            k += 1
        if not items:
            errors.append(f"'**{L['b_list']}**' block has no items")

    if not incomplete and clean_title:
        if list_idx is None:
            errors.append(
                f"missing '**{L['b_list']}**' block with the current result"
            )
        elif not any(d == date and t == clean_title for d, t in items):
            errors.append(
                f"completed list must contain '- {date} · {clean_title} — ...' "
                "for the current result"
            )
    if incomplete and clean_title:
        if any(d == date and t == clean_title for d, t in items):
            errors.append(
                "an incomplete result must not be listed under "
                f"'**{L['b_list']}**' yet"
            )

    feedback_re = re.compile(
        rf"^>\s*\[!note\]\s*(?:\*\*)?{re.escape(L['feedback'])}(?:\*\*)?\s*$",
        re.IGNORECASE,
    )
    feedback_idx = next(
        (idx for idx, line in enumerate(lines) if feedback_re.match(line)), None
    )
    if feedback_idx is None:
        errors.append(f"missing feedback slot '> [!note] {L['feedback']}' at the end")
    else:
        for line in lines[feedback_idx + 1 :]:
            if line.strip() and not line.lstrip().startswith(">"):
                errors.append(
                    "feedback slot must be the last block: "
                    f"unexpected content after it: {line.strip()!r}"
                )
                break

    # 5–8. Budget, visuals, banned phrases, images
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
        errors.append(f"file has {words} words; budget is {MAX_WORDS}")
    if counted_lines > MAX_LINES:
        errors.append(f"file has {counted_lines} lines; budget is {MAX_LINES}")
    if callouts > MAX_CALLOUTS:
        errors.append(f"file has {callouts} callouts; limit is {MAX_CALLOUTS}")
    if visuals > MAX_VISUALS:
        errors.append(f"file has {visuals} visuals; limit is {MAX_VISUALS}")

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
        help="date of the current result YYYY-MM-DD (default: today)",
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

    text = sys.stdin.read()
    lang = detect_lang(text, args.lang)
    diary = Path(args.diary) if args.diary else None
    errors = lint(text.strip() + "\n", args.date, diary, lang)

    if errors:
        print(f"lint failed ({len(errors)} error(s), lang={lang}):", file=sys.stderr)
        for err in errors:
            print(f"- {err}", file=sys.stderr)
        return 1

    print(f"ok: diary passes lint (lang={lang})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
