---
name: aidiary
description: "Append a short, result-focused entry about the finished work to a weekly markdown diary for a teacher (Obsidian). Use when the user mentions aidiary / diary / дневник or asks to record the outcome of a task in the diary."
---

# Student diary (aidiary)

The skill may be mentioned at the start of a task: do the task first, keep track of what actually changed and how it is proven (files, commands, tests, commits, screenshots), then append the entry at the end.

The teacher reads the entry on screen during the student's talk (≤ 10 minutes) and writes feedback into the same file right under the entry. So the entry is a showcase of the result, not a report about the process: the teacher must see what was asked, what now works, and how to demo it within 30 seconds, and use the rest as the talk outline.

`<skill-dir>` below is the directory containing this `SKILL.md` (the base directory reported when the skill loads). All script and reference paths are relative to it.

## Workflow

1. **Target file.** If the user gave a path, use it. Otherwise use the current ISO week's file `<project>/diary/YYYY-Www.md` (one diary per project/discipline; create it if missing).
2. **Facts.** Collect only what was really done: what now works, which paths/commands/tests/commits/screenshots prove it, what is still open. Never invent numbers, links or results.
3. **Scale.** A small task is 5–10 lines. A substantial result is up to 30 lines. One result is one entry; two independent results are two entries.
4. **Write the entry** using the template below and the labels for the entry language (see table). When unsure about tone or size, compare with `references/example.md`.
5. **Screenshots.** If a visual demo helps, save the screenshot to `<diary-folder>/assets/YYYY-MM-DD-slug.png` and embed it with a path relative to the diary file: `![demo](assets/2026-12-28-demo.png)`. At most one image per entry. Never reference an image that does not exist.
6. **Lint before appending.** Put the entry into a temp file and run:
   `python3 <skill-dir>/scripts/lint_entry.py --date YYYY-MM-DD --diary <file> < entry.md`
   Fix every reported error and re-run until it passes. Do not append a failing entry.
7. **Append.** Run `python3 <skill-dir>/scripts/append_entry.py <file> --date YYYY-MM-DD < entry.md`. Never overwrite an existing file with Write and never edit earlier entries. The script checks that the old content stayed byte-for-byte unchanged.
8. **Verify** the tail of the file and reply to the user in 1–2 lines: file path, entry title, anything that could not be verified.

## Entry template

Complete result:

```markdown
## YYYY-MM-DD · <result name, 3–7 words>

> [!abstract] Итог
> Задача: <one sentence: what was required, as context for the teacher>
> Результат: <1–2 sentences: what now works and why it matters>

**Результат**
- <what appeared> — <what it gives> (`path/to/file` or commit)
- <up to 5 bullets, only significant items>

**Демо**
1. <what to show on screen: screenshot, command with expected output, URL>
2. <optional fallback: how to reproduce>

> [!note] Фидбек преподавателя
>
```

Incomplete result — add the suffix `· не готово` to the heading and replace the top callout (the `**Результат**` block becomes optional, `**Демо**` still shows what already works):

```markdown
## YYYY-MM-DD · <result name> · не готово

> [!warning] Не готово
> Задача: <one sentence>
> Готово: <what already works>
> Не готово: <what is missing and what blocks it>

**Демо**
1. ...

> [!note] Фидбек преподавателя
>
```

## Labels by entry language

Entries are written in the user's language. Use these labels verbatim; the linter checks them.

| Role | ru | en |
| --- | --- | --- |
| Top callout (done) | `[!abstract] Итог` | `[!abstract] Summary` |
| Top callout (not done) | `[!warning] Не готово` | `[!warning] Not done` |
| Callout labels | `Задача`, `Результат`, `Готово`, `Не готово` | `Task`, `Result`, `Done`, `Not done` |
| Block headings | `**Результат**`, `**Демо**` | `**Result**`, `**Demo**` |
| Feedback slot | `[!note] Фидбек преподавателя` | `[!note] Teacher feedback` |
| Incomplete heading suffix | `· не готово` | `· not done` |

For any other language, keep the same structure and translate the labels consistently; the linter supports `--lang ru` and `--lang en` explicitly (default `--lang auto` picks `ru` when Cyrillic is present).

## Hard rules

- **Result first.** The top callout answers in 4 lines: what was asked, what works, is it done.
- **Budget.** ≤ 350 words and ≤ 30 lines (code, tables, diagrams and images are not counted). If it does not fit, cut details, not evidence.
- **Every claim has support.** Path, command, test, commit, screenshot. Without support, phrase it as an assumption or drop it.
- **No process.** No "first…, then…". Mention an obstacle only if it affected the result or the decision.
- **No status system.** Headings stay clean; only incomplete work gets the `· не готово` suffix and the warning callout. No weekly table of contents, no tags, no frontmatter.
- **Decoration limits.** At most 2 callouts (the top one and the feedback slot) and at most 1 visual (a mermaid diagram, a table, or one screenshot — not several at once).
- **Impersonal voice.** Describe the result, not the student's actions: "CLI converts…", "Added a flag…". No "I did", no "the agent did", no "in this session", no retelling the prompt.
- **Plain language.** Verbs and facts instead of evaluations. Banned phrasing includes: "в рамках задачи", "успешно реализован", "значительно улучшено", "удобный/гибкий/эффективный", "стоит отметить", "таким образом", "полностью готов", "successfully implemented", "significantly improved", "worth noting", "user-friendly", "flexible", "efficient", "seamless".
- **Honesty.** Not done, not verified or broken — say so in the `Не готово` line. The teacher needs the real status more than a pretty story.
- **No question sections.** After `**Демо**` comes only the empty feedback slot; do not add "Вопросы", "To discuss" or similar blocks. Questions are asked during the talk.
- **Append only.** Never touch old entries, their feedback slots, headings or separators.
- **No emoji** in headings, no horizontal rules every two lines, no bold spanning half a paragraph.

## Before appending

Read the entry through the teacher's eyes:

- 30 seconds — the top callout tells what was asked and what works.
- 2 minutes — `Демо` lets the teacher see the result, `Результат` explains it.
- 10 minutes — the structure is the talk outline: context (top callout), result, demo; the feedback slot is where the teacher writes the answer.

If the entry is longer than one screen or most lines describe the process, cut it.

## Obsidian

- Callout: first line `> [!type] Title`, body lines start with `> `. Only the callout types listed in the template: top callout (`[!abstract]` or `[!warning]`) and the feedback slot (`[!note]`). No other callouts: the 2-callout limit leaves no room for a third.
- Mermaid: a ` ```mermaid ` block, `flowchart LR` or `sequenceDiagram`, 3–8 nodes, no custom styles, emoji or long captions.
- Files in backticks: `` `src/auth.py` ``. Relative markdown image links for screenshots. Wikilinks `[[note]]` only if the note really exists.

## Examples

Bad:

> In the context of this task the report export feature was successfully implemented, which allows users to conveniently download data. Changes were made to several files and testing was carried out.

Good:

> `POST /reports/export` returns a PDF in ~1 s; a "Download PDF" button is now on the report card.

See `references/example.md` for a full entry and an incomplete entry.
