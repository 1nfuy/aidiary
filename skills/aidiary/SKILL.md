---
name: aidiary
description: "Maintain a clean weekly markdown diary for a teacher (Obsidian): update the week's summary with the latest result instead of piling up entries. Use when the user mentions aidiary / diary / дневник or asks to record the outcome of a task in the diary."
---

# Student diary (aidiary)

The skill may be mentioned at the start of a task: do the task first, keep track of what actually changed and how it is proven (files, commands, tests, commits, screenshots), then update the diary at the end.

The teacher reads the weekly file on screen during the student's talk (≤ 10 minutes) and writes feedback into the same file. The file is **one weekly summary**, not a log of entries: the teacher must see the week's task, what now works, what was completed during the week, the demo of the current result, and a feedback slot — all on one screen.

`<skill-dir>` below is the directory containing this `SKILL.md` (the base directory reported when the skill loads). All script and reference paths are relative to it.

## Workflow

1. **Target file.** If the user gave a path, use it. Otherwise use the current ISO week's file `<project>/diary/YYYY-Www.md` (one diary per project/discipline). If the file exists, **read it first** and keep its contents in mind: you are updating the summary, not appending to it.
2. **Facts.** Collect only what was really done in this session: what now works, which paths/commands/tests/commits/screenshots prove it, what is still open. Never invent numbers, links or results.
3. **Update the weekly summary** using the merge rules and the template below. Labels follow the entry language (see table).
4. **Screenshots.** If a visual demo helps, save the screenshot to `<diary-folder>/assets/YYYY-MM-DD-slug.png` and embed it with a path relative to the diary file: `![demo](assets/2026-12-28-demo.png)`. At most one image per file. Never reference an image that does not exist.
5. **Lint the whole file before saving.** Put the full updated file into a temp file and run:
   `python3 <skill-dir>/scripts/lint_diary.py --date YYYY-MM-DD --diary <file> < updated.md`
   Fix every reported error and re-run until it passes. Do not save a failing file.
6. **Save** with `python3 <skill-dir>/scripts/update_diary.py <file> --date YYYY-MM-DD < updated.md`. Never write the diary file directly with Write. The script preserves existing teacher feedback verbatim and refuses if the new file tries to change it.
7. **Verify** the file and reply to the user in 1–2 lines: file path, current result title, anything that could not be verified.

## Merge rules

- The file holds **exactly one** detail section (`## YYYY-MM-DD · <result name>`) — the current result. Never add a second entry.
- When a new result arrives, the old detail section disappears: its heading and a one-line essence become an item of `**Сделано за неделю**`, together with all earlier results. Details stay only for the current result.
- `**Сделано за неделю**` keeps one line per completed result: `- YYYY-MM-DD · <result name> — <one-line essence>`. If a result is already listed, update that line instead of adding a duplicate. An incomplete result is not listed until it is done.
- The top callout is always the end-of-week state: rewrite `Задача` and `Результат` (`Готово` / `Не готово` in the warning callout) so they describe what works now, not what happened earlier.
- The feedback slot is always last. Copy existing teacher feedback verbatim; never edit or delete it. If there is none, leave the slot empty (`>` line only).
- Drop details that are no longer true or relevant. The file has no history beyond the one-line list.

## Templates

Current result is complete:

```markdown
# Дневник · YYYY-Www

Неделя DD.MM.YYYY – DD.MM.YYYY

> [!abstract] Итог недели
> Задача: <one sentence: the week's project or assignment>
> Результат: <1–2 sentences: what works by now>

**Сделано за неделю**
- YYYY-MM-DD · <earlier result> — <one-line essence>
- YYYY-MM-DD · <current result> — <one-line essence>

## YYYY-MM-DD · <current result name>

**Результат**
- <what appeared> — <what it gives> (`path/to/file` or commit)
- <up to 5 bullets, only significant items>

**Демо**
1. <what to show on screen: screenshot, command with expected output, URL>
2. <optional fallback: how to reproduce>

> [!note] Фидбек преподавателя
>
```

Current result is not finished — add `· не готово` to the heading and use the warning callout instead of the summary; the current result is not added to `**Сделано за неделю**` yet (`**Результат**` becomes optional, `**Демо**` still shows what already works):

```markdown
# Дневник · YYYY-Www

Неделя DD.MM.YYYY – DD.MM.YYYY

> [!warning] Не готово
> Задача: <one sentence: the week's project or assignment>
> Готово: <what already works, including earlier results>
> Не готово: <what is missing and what blocks it>

**Сделано за неделю**
- YYYY-MM-DD · <earlier result> — <one-line essence>

## YYYY-MM-DD · <current result name> · не готово

**Демо**
1. ...

> [!note] Фидбек преподавателя
>
```

If the first result of the week is incomplete and nothing is done yet, omit `**Сделано за неделю**` entirely.

## Labels by entry language

Entries are written in the user's language. Use these labels verbatim; the linter checks them.

| Role | ru | en |
| --- | --- | --- |
| File title | `# Дневник · YYYY-Www` | `# Diary · YYYY-Www` |
| Week line | `Неделя DD.MM.YYYY – DD.MM.YYYY` | `Week DD.MM.YYYY – DD.MM.YYYY` |
| Top callout (done) | `[!abstract] Итог недели` | `[!abstract] Week summary` |
| Top callout (not done) | `[!warning] Не готово` | `[!warning] Not done` |
| Callout labels | `Задача`, `Результат`, `Готово`, `Не готово` | `Task`, `Result`, `Done`, `Not done` |
| Completed list | `**Сделано за неделю**` | `**Done this week**` |
| Detail headings | `**Результат**`, `**Демо**` | `**Result**`, `**Demo**` |
| Feedback slot | `[!note] Фидбек преподавателя` | `[!note] Teacher feedback` |
| Incomplete suffix | `· не готово` | `· not done` |

For any other language, keep the same structure and translate the labels consistently; the linter supports `--lang ru` and `--lang en` explicitly (default `--lang auto` picks `ru` when Cyrillic is present).

## Hard rules

- **One weekly summary.** Never append entries; rewrite the file around the current state. No per-day log, no status system, no weekly table of contents, no tags, no frontmatter.
- **Result first.** The top callout answers in 3–4 lines: what the week's task is, what works, is it done.
- **Budget.** The whole file is ≤ 350 words and ≤ 30 lines (code, tables, diagrams and images are not counted). If it does not fit, cut details, not evidence.
- **Every claim has support.** Path, command, test, commit, screenshot. Without support, phrase it as an assumption or drop it.
- **No process.** No "first…, then…". Mention an obstacle only if it affected the result or the decision.
- **Decoration limits.** At most 2 callouts (the top one and the feedback slot) and at most 1 visual (a mermaid diagram, a table, or one screenshot — not several at once).
- **Impersonal voice.** Describe the result, not the student's actions: "CLI converts…", "Added a flag…". No "I did", no "the agent did", no "in this session", no retelling the prompt.
- **Plain language.** Verbs and facts instead of evaluations. Banned phrasing includes: "в рамках задачи", "успешно реализован", "значительно улучшено", "удобный/гибкий/эффективный", "стоит отметить", "таким образом", "полностью готов", "successfully implemented", "significantly improved", "worth noting", "user-friendly", "flexible", "efficient", "seamless".
- **Honesty.** Not done, not verified or broken — say so in the `Не готово` line. The teacher needs the real status more than a pretty story.
- **Feedback untouched.** Existing teacher feedback is copied verbatim and stays last.
- **No question sections.** After `**Демо**` comes only the feedback slot; do not add "Вопросы", "To discuss" or similar blocks. Questions are asked during the talk.
- **No emoji** in headings, no horizontal rules every two lines, no bold spanning half a paragraph.

## Before saving

Read the file through the teacher's eyes:

- 30 seconds — the top callout tells what the week's task is and what works now.
- 2 minutes — `**Сделано за неделю**` shows the week's progress in one-line rows, `**Демо**` shows the current result, `**Результат**` explains it.
- 10 minutes — the structure is the talk outline: week context, progress, current result, demo; the feedback slot is where the teacher writes the answer.

If the file is longer than one screen or most lines describe the process, cut it.

## Obsidian

- Callout: first line `> [!type] Title`, body lines start with `> `. Only the callout types listed in the template: top callout (`[!abstract]` or `[!warning]`) and the feedback slot (`[!note]`). No other callouts: the 2-callout limit leaves no room for a third.
- Mermaid: a ` ```mermaid ` block, `flowchart LR` or `sequenceDiagram`, 3–8 nodes, no custom styles, emoji or long captions.
- Files in backticks: `` `src/auth.py` ``. Relative markdown image links for screenshots. Wikilinks `[[note]]` only if the note really exists.

## Examples

Bad:

> In the context of this task the report export feature was successfully implemented, which allows users to conveniently download data. Changes were made to several files and testing was carried out.

Good:

> `POST /reports/export` returns a PDF in ~1 s; a "Download PDF" button is now on the report card.

See `references/example.md` for a complete weekly file and an incomplete variant.
