#!/usr/bin/env python3
"""Lint a weekly diary file before it is saved.

Usage:
    python3 lint_diary.py --date YYYY-MM-DD [--diary path/to/week.md] [--lang auto|ru|en] < week.md

Checks:
  1. Header: `# Дневник · YYYY-Www` and the week line match the ISO week of --date.
  2. The top block is two or three callouts: `[!info]` with the week's task,
     followed by `[!abstract]` with the result (complete work) or, for
     incomplete work, `[!success]` with what works and `[!warning]` with
     what is missing.
  3. One or more detail headings `## YYYY-MM-DD · [project · ]title` (one per
     active project), all inside the week of --date, at least one dated --date,
     with the `· not done` suffix for incomplete results.
  4. Every detail section has a `**Ход работы**` numbered list (2–5 steps) and a
     `**Демо**` block; `**Результат**` is required for complete results. The
     `**Сделано за неделю**` list has well-formed one-line items and contains
     every complete section's `date · title` (with project prefix when there is
     more than one project), while incomplete results are not listed. The
     feedback slot exists, is unique and is the last block.
  5. Budget: the whole file is <= 350 words and <= 30 lines, excluding code,
     tables, diagrams and images.
  6. At most 3 callouts (task, state, feedback) and at most 1 visual (mermaid,
     table, or image).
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
MAX_CALLOUTS = 4
MAX_VISUALS = 1
MIN_STEPS = 2
MAX_STEPS = 5

LABELS = {
    "ru": {
        "file_title": "Дневник",
        "week_line": "Неделя",
        "task_callout": "Задача",
        "result_callout": "Результат",
        "success_callout": "Готово",
        "warning_callout": "Не готово",
        "b_list": "Сделано за неделю",
        "b_work": "Ход работы",
        "b_result": "Результат",
        "b_demo": "Демо",
        "feedback": "Фидбек преподавателя",
        "suffix": "не готово",
    },
    "en": {
        "file_title": "Diary",
        "week_line": "Week",
        "task_callout": "Task",
        "result_callout": "Result",
        "success_callout": "Done",
        "warning_callout": "Not done",
        "b_list": "Done this week",
        "b_work": "How it was made",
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
NUMBERED_RE = re.compile(r"^\d+\.\s+\S")
HEADING_RE = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\s+·\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*```(\w*)")
TABLE_RE = re.compile(r"^\s*\|")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)|!\[\[([^\]]+)\]\]")
CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")


def detect_lang(text: str, requested: str) -> str:
    if requested in LABELS:
        return requested
    return "ru" if CYRILLIC_RE.search(text) else "en"


def parse_callout(lines: list[str], start: int):
    """Return (type, title, body_lines, end) or None if lines[start] is not a callout."""
    m = CALLOUT_RE.match(lines[start])
    if not m:
        return None
    end = start + 1
    while end < len(lines) and lines[end].lstrip().startswith(">"):
        end += 1
    return m.group(1).lower(), m.group(2), lines[start + 1 : end], end


def callout_has_text(body: list[str]) -> bool:
    return any(line.lstrip().lstrip(">").strip() for line in body)


def next_nonempty(lines: list[str], start: int) -> int | None:
    return next((i for i in range(start, len(lines)) if lines[i].strip()), None)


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

    # 2. Top callouts: task callout, then state callout(s)
    incomplete = False
    if week_idx is not None:
        top_i = next_nonempty(lines, week_idx + 1)
    else:
        top_i = None
    if top_i is None:
        errors.append("missing top callouts after the week line")
    else:
        task = parse_callout(lines, top_i)
        if task is None:
            errors.append(
                "the first block after the week line must be the task callout "
                f"('> [!info] {L['task_callout']}')"
            )
        else:
            t_type, t_title, t_body, t_end = task
            if t_type != "info":
                errors.append(
                    f"task callout type must be [!info] (got [!{t_type}])"
                )
            if t_title.casefold() != L["task_callout"].casefold():
                errors.append(
                    f"task callout title must be '{L['task_callout']}' (got {t_title!r})"
                )
            if not callout_has_text(t_body):
                errors.append("task callout body is empty")

            state_i = next_nonempty(lines, t_end)
            state = parse_callout(lines, state_i) if state_i is not None else None
            if state is None:
                errors.append(
                    "second block after the task callout must be "
                    f"'[!abstract] {L['result_callout']}' or "
                    f"'[!success] {L['success_callout']}' (leave a blank line between callouts)"
                )
            else:
                s_type, s_title, s_body, s_end = state
                if s_type == "abstract":
                    incomplete = False
                    if s_title.casefold() != L["result_callout"].casefold():
                        errors.append(
                            f"result callout title must be '{L['result_callout']}' "
                            f"(got {s_title!r})"
                        )
                    if not callout_has_text(s_body):
                        errors.append("result callout body is empty")
                elif s_type == "success":
                    incomplete = True
                    if s_title.casefold() != L["success_callout"].casefold():
                        errors.append(
                            f"success callout title must be '{L['success_callout']}' "
                            f"(got {s_title!r})"
                        )
                    if not callout_has_text(s_body):
                        errors.append("success callout body is empty")
                    warn_i = next_nonempty(lines, s_end)
                    warn = parse_callout(lines, warn_i) if warn_i is not None else None
                    if warn is None or warn[0] != "warning":
                        errors.append(
                            "success callout must be followed by "
                            f"'[!warning] {L['warning_callout']}' (leave a blank line "
                            "between callouts)"
                        )
                    else:
                        w_type, w_title, w_body, w_end = warn
                        if w_title.casefold() != L["warning_callout"].casefold():
                            errors.append(
                                f"warning callout title must be '{L['warning_callout']}' "
                                f"(got {w_title!r})"
                            )
                        if not callout_has_text(w_body):
                            errors.append("warning callout body is empty")
                elif s_type == "warning":
                    incomplete = True
                    errors.append(
                        "split the state into two callouts: '[!success] "
                        f"{L['success_callout']}' with what already works, then '[!warning] "
                        f"{L['warning_callout']}' with what is missing (leave a blank line "
                        "between them)"
                    )
                else:
                    errors.append(
                        f"state callout type must be [!abstract] or [!success] "
                        f"(got [!{s_type}])"
                    )

    # 3. Detail sections
    headings = []
    for i, line in enumerate(lines):
        if line.startswith("## "):
            hm = HEADING_RE.match(line)
            headings.append((i, hm))
    if not headings:
        errors.append(
            "file must contain at least one detail heading "
            "'## YYYY-MM-DD · [project · ]title'"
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

    # Completed list (global block before the detail sections)
    first_heading = headings[0][0] if headings else len(lines)
    bold_blocks: list[tuple[int, str]] = []
    for idx in range(0, first_heading):
        bm = BOLD_LINE_RE.match(lines[idx])
        if bm:
            bold_blocks.append((idx, bm.group(1).strip().casefold()))

    list_idx = next(
        (idx for idx, name in bold_blocks if name == L["b_list"].casefold()), None
    )
    items: list[tuple[str, str]] = []
    if list_idx is not None:
        k = list_idx + 1
        while k < first_heading:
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

    suffix_re = re.compile(rf"·\s*{re.escape(L['suffix'])}\s*$", re.IGNORECASE)
    sections_with_suffix = 0
    saw_current_date = False

    for h_pos, (h_idx, hm) in enumerate(headings):
        sec_end = (
            headings[h_pos + 1][0]
            if h_pos + 1 < len(headings)
            else (feedback_idx if feedback_idx is not None and feedback_idx > h_idx else len(lines))
        )
        if not hm:
            errors.append(
                f"detail heading must match '## YYYY-MM-DD · [project · ]title' "
                f"(got: {lines[h_idx]!r})"
            )
            continue
        h_date, h_title = hm.group(1), hm.group(2)
        try:
            h_day = datetime.date.fromisoformat(h_date)
        except ValueError:
            errors.append(f"detail heading has bad date: {h_date}")
            continue
        h_iso = h_day.isocalendar()
        if (h_iso.year, h_iso.week) != (iso.year, iso.week):
            errors.append(
                f"detail heading date {h_date} is not in week {iso.year}-W{iso.week:02d}"
            )
        if h_date == date:
            saw_current_date = True
        has_suffix = bool(suffix_re.search(h_title))
        clean_title = suffix_re.sub("", h_title).strip(" ·")
        if has_suffix:
            sections_with_suffix += 1
        if not clean_title:
            errors.append("detail heading title is empty")
            continue
        if len(clean_title.split()) > 8:
            errors.append(
                f"detail heading title has {len(clean_title.split())} words; "
                "keep it to 3–7 (plus project name)"
            )

        # Bold blocks inside this section
        sec_blocks: list[tuple[int, str]] = []
        for idx in range(h_idx + 1, sec_end):
            bm = BOLD_LINE_RE.match(lines[idx])
            if bm:
                sec_blocks.append((idx, bm.group(1).strip().casefold()))

        def sec_block(label: str) -> int | None:
            want = label.casefold()
            return next((idx for idx, name in sec_blocks if name == want), None)

        work_idx = sec_block(L["b_work"])
        if work_idx is None:
            errors.append(
                f"detail section '{h_date} · {clean_title}' is missing "
                f"'**{L['b_work']}**' block"
            )
        else:
            steps = 0
            k = work_idx + 1
            while k < sec_end:
                s = lines[k].strip()
                if not s:
                    k += 1
                    continue
                if NUMBERED_RE.match(s):
                    steps += 1
                    k += 1
                    continue
                break
            if steps < MIN_STEPS or steps > MAX_STEPS:
                errors.append(
                    f"detail section '{h_date} · {clean_title}' has {steps} "
                    f"'{L['b_work']}' step(s); expected {MIN_STEPS}–{MAX_STEPS} "
                    f"numbered items"
                )
        if sec_block(L["b_demo"]) is None:
            errors.append(
                f"detail section '{h_date} · {clean_title}' is missing "
                f"'**{L['b_demo']}**' block"
            )
        if not has_suffix and sec_block(L["b_result"]) is None:
            errors.append(
                f"detail section '{h_date} · {clean_title}' is missing "
                f"'**{L['b_result']}**' block"
            )

        listed = any(d == h_date and t == clean_title for d, t in items)
        if has_suffix:
            if listed:
                errors.append(
                    f"incomplete result '{h_date} · {clean_title}' must not be listed "
                    f"under '**{L['b_list']}**' yet"
                )
        elif not listed:
            if list_idx is None:
                errors.append(
                    f"missing '**{L['b_list']}**' block with '- {h_date} · {clean_title} — ...'"
                )
            else:
                errors.append(
                    f"completed list must contain '- {h_date} · {clean_title} — ...' "
                    "for the current result"
                )

    if headings and not saw_current_date:
        errors.append(f"no detail section heading has the --date {date}")
    if incomplete and headings and sections_with_suffix == 0:
        errors.append(
            f"warning callout is used but no detail section has the '· {L['suffix']}' suffix"
        )
    if not incomplete and sections_with_suffix > 0:
        errors.append(
            f"a detail section has the '· {L['suffix']}' suffix but the top callouts "
            "are not [!warning]"
        )

    # 4–8. Budget, visuals, banned phrases, images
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
