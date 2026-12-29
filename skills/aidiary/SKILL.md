---
name: aidiary
description: "Maintain a clean weekly markdown diary for a teacher (Obsidian): update the week's summary with the latest result instead of piling up entries. Use when the user mentions aidiary / diary / дневник or asks to record the outcome of a task in the diary."
---

# Student diary (aidiary)

The skill may be mentioned at the start of a task: do the task first, keep track of what actually changed and how it is proven (files, commands, tests, commits, screenshots) and of what the student did to get there (prompts, decisions, reviews, corrections), then update the diary at the end.

The teacher reads the weekly file on screen during the student's talk (≤ 10 minutes) and writes feedback into the same file. The file is **one weekly summary**, not a log of entries: the teacher must see the week's task, what now works, what the student did to build the current result, the demo of the current result, and a feedback slot — all on one screen.

`<skill-dir>` below is the directory containing this `SKILL.md` (the base directory reported when the skill loads). All script and reference paths are relative to it.

## Workflow

1. **Target file.** If the user gave a path, use it. Otherwise use `~/.aidiary/weeks/YYYY-Www.md` for the current ISO week — **one file per week**, no matter how many projects. Ignore any old `<project>/diary/` files. If the file exists, **read it first** and keep its contents in mind: you are updating the summary, not appending to it.
2. **Facts.** Collect only what was really done in this session: what now works, which paths/commands/tests/commits/screenshots prove it, what is still open — and what the **student** did: their prompts, decisions, reviews and corrections. Never invent numbers, links or results. If the student did something outside the session that matters for the project, ask one clarifying question.
3. **Project.** The project name comes from the user's prompt, otherwise from the git repo root folder name, otherwise from the current directory name. The file holds one detail section per active project's current result. Add the `<project> · ` segment to every detail heading and completed-list row only when the week file has more than one project.
4. **Update the weekly summary** using the merge rules and the template below. Labels follow the entry language (see table).
5. **Screenshots.** If a visual demo helps, save the screenshot to `~/.aidiary/assets/YYYY-MM-DD-slug.png` and embed it relative to the diary file: `![demo](../assets/2026-12-28-demo.png)`. At most one image per file. Never reference an image that does not exist.
6. **Lint the whole file before saving.** Put the full updated file into a temp file and run:
   `python3 <skill-dir>/scripts/lint_diary.py --date YYYY-MM-DD --diary <file> < updated.md`
   Fix every reported error and re-run until it passes. Do not save a failing file.
7. **Save** with `python3 <skill-dir>/scripts/update_diary.py <file> --date YYYY-MM-DD < updated.md`. Never write the diary file directly with Write. The script preserves existing teacher feedback verbatim and refuses if the new file tries to change it.
8. **Verify** the file and reply to the user in 1–2 lines: file path, current result title, anything that could not be verified.

## Merge rules

- The file holds **one detail section per active project** (`## YYYY-MM-DD · [<project> · ]<result name>`) — the current result of that project. Never add a second section for the same project.
- When a new result arrives for a project, that project's old detail section disappears: its heading and a one-line essence become an item of `**Сделано за неделю**`, together with all earlier results. Details stay only for the current result.
- `**Сделано за неделю**` keeps one line per completed result across all projects: `- YYYY-MM-DD · <result name> — <one-line essence>` (with the `<project> · ` prefix when the week has more than one project). If a result is already listed, update that line instead of adding a duplicate. An incomplete result is not listed until it is done.
- The top callouts are always the end-of-week state: rewrite `Задача` and `Результат` (or `Готово` / `Не готово` as two callouts) so they describe what works now across all projects, not what happened earlier.
- The feedback slot is always last and only one per file. Copy existing teacher feedback verbatim; never edit or delete it. If there is none, leave the slot empty (`>` line only).
- Drop details that are no longer true or relevant. The file has no history beyond the one-line list.

## Templates

Current result is complete:

```markdown
# Дневник · YYYY-Www

Неделя DD.MM.YYYY – DD.MM.YYYY

> [!info] Задача
> <one sentence: the week's project(s) or assignment>

> [!abstract] Результат
> <1–2 sentences: what works by now>

**Сделано за неделю**
- YYYY-MM-DD · <earlier result> — <one-line essence>
- YYYY-MM-DD · <current result> — <one-line essence>

## YYYY-MM-DD · [<project> · ]<current result name>

**Ход работы**
1. <student action: task set, choice, review, correction; a short prompt is quoted, a long prompt is summarized>
2. <2–5 steps total>

**Результат**
- <what appeared> — <what it gives> (`path/to/file` or commit)
- <up to 5 bullets, only significant items>

**Демо**
1. <what to show on screen: screenshot, command with expected output, URL>
2. <optional fallback: how to reproduce>

> [!note] Фидбек преподавателя
>
```

Current result is not finished — use the success and warning callouts as the second and third callout instead of the abstract one, add `· не готово` to the section heading, and do not add the result to `**Сделано за неделю**` yet (`**Результат**` becomes optional, `**Ход работы**` and `**Демо**` still show what the student did and what already works):

```markdown
# Дневник · YYYY-Www

Неделя DD.MM.YYYY – DD.MM.YYYY

> [!info] Задача
> <one sentence: the week's project(s) or assignment>

> [!success] Готово
> <what already works, including earlier results — 1–2 lines>

> [!warning] Не готово
> <what is missing and what blocks it — 1–2 lines>

**Сделано за неделю**
- YYYY-MM-DD · <earlier result> — <one-line essence>

## YYYY-MM-DD · [<project> · ]<current result name> · не готово

**Ход работы**
1. ...

**Демо**
1. ...

> [!note] Фидбек преподавателя
>
```

- Use the success + warning pair when **any** active project result is not finished; use the abstract variant only when every active project is done.
- If a project's current result is incomplete, add `· не готово` to its heading and keep it out of `**Сделано за неделю**`; other projects' completed results stay in the list.
- If the first result of the week is incomplete and nothing is done yet, omit `**Сделано за неделю**` entirely.
- With more than one project, the top callouts cover all projects briefly, and each active project gets its own `##` section. The budget below is shared by the whole file: shrink sections to fit.

## Labels by entry language

Entries are written in the user's language. Use these labels verbatim; the linter checks them.

| Role | ru | en |
| --- | --- | --- |
| File title | `# Дневник · YYYY-Www` | `# Diary · YYYY-Www` |
| Week line | `Неделя DD.MM.YYYY – DD.MM.YYYY` | `Week DD.MM.YYYY – DD.MM.YYYY` |
| Task callout | `[!info] Задача` | `[!info] Task` |
| Result callout (done) | `[!abstract] Результат` | `[!abstract] Result` |
| State callout (done part) | `[!success] Готово` | `[!success] Done` |
| State callout (not done) | `[!warning] Не готово` | `[!warning] Not done` |
| Completed list | `**Сделано за неделю**` | `**Done this week**` |
| Work log heading | `**Ход работы**` | `**How it was made**` |
| Detail headings | `**Результат**`, `**Демо**` | `**Result**`, `**Demo**` |
| Feedback slot | `[!note] Фидбек преподавателя` | `[!note] Teacher feedback` |
| Incomplete suffix | `· не готово` | `· not done` |

For any other language, keep the same structure and translate the labels consistently; the linter supports `--lang ru` and `--lang en` explicitly (default `--lang auto` picks `ru` when Cyrillic is present).

## Hard rules

- **One weekly summary.** Never append entries; rewrite the file around the current state. No per-day log, no status system, no weekly table of contents, no tags, no frontmatter.
- **One file per week.** Default path `~/.aidiary/weeks/YYYY-Www.md`; never create a `diary/` folder inside the project unless the user gave that path explicitly.
- **Result first.** The top callouts answer in 3–4 lines: what the week's task is, what works, is it done.
- **Budget.** The whole file is ≤ 350 words and ≤ 30 lines (code, tables, diagrams and images are not counted). With several projects every section shrinks to fit. If it does not fit, cut details, not evidence.
- **Every claim has support.** Path, command, test, commit, screenshot. Without support, phrase it as an assumption or drop it.
- **Student actions are recorded.** `**Ход работы**` lists 2–5 numbered steps of what the student actually did: prompts, decisions, reviews, corrections, in third person ("Студент поставил задачу: «…»", "Выбрал…", "Попросил…"). Quote a prompt verbatim only when it is short (≤ ~12 words); summarize longer prompts in one line. Reconstruct the steps from the session; do not list the agent's own steps.
- **Impersonal voice.** `**Результат**`, `**Демо**` and the top callouts describe what works, not the agent's actions: "CLI converts…", "Added a flag…". No "I did", no "the agent did", no "in this session", no retelling the prompt. The student is named only in `**Ход работы**`.
- **One language per entry.** Do not mix Russian and English words in the same entry: write ordinary words in the entry language ("переключение режима рассуждений", not "переключение reasoning"). Untranslated Latin script is allowed only for inline code in backticks (paths, commands, identifiers), keyboard shortcuts (`Ctrl-R`), established acronyms (`API`, `CLI`, `TUI`, `JSON`, `CSV`), proper names (`Python`, `Obsidian`, `Markdown`) and short technical tokens. Bad: "убрать визуальный шум в логе TUI и починить переключение reasoning по Ctrl-R". Good: "убрать визуальный шум в логе TUI и починить переключение режима рассуждений по Ctrl-R". The same rule applies in reverse: no Russian words inside an English entry.
- **Plain language.** Verbs and facts instead of evaluations. Banned phrasing includes: "в рамках задачи", "успешно реализован", "значительно улучшено", "удобный/гибкий/эффективный", "стоит отметить", "таким образом", "полностью готов", "successfully implemented", "significantly improved", "worth noting", "user-friendly", "flexible", "efficient", "seamless".
- **Honesty.** Not done, not verified or broken — say so in the `Не готово` line. The teacher needs the real status more than a pretty story.
- **Feedback untouched.** Existing teacher feedback is copied verbatim and stays last.
- **No question sections.** After `**Демо**` comes only the feedback slot; do not add "Вопросы", "To discuss" or similar blocks. Questions are asked during the talk.
- **No emoji** in headings, no horizontal rules every two lines, no bold spanning half a paragraph.

## Before saving

Read the file through the teacher's eyes:

- 30 seconds — the top callouts tell what the week's task is and what works now.
- 2 minutes — `**Сделано за неделю**` shows the week's progress in one-line rows, `**Ход работы**` shows what the student did, `**Демо**` shows the current result, `**Результат**` explains it.
- 10 minutes — the structure is the talk outline: week context, progress, the student's actions, current result, demo; the feedback slot is where the teacher writes the answer.

If the file is longer than one screen or most lines describe the agent's process, cut it.

## Obsidian

- Callout: first line `> [!type] Title`, body lines start with `> `. Only the callout types listed in the template: task callout (`[!info]`), state callouts (`[!abstract]`, or `[!success]` + `[!warning]` when something is not done) and the feedback slot (`[!note]`). Leave a blank line between callouts so Obsidian renders them separately. No other callouts.
- Mermaid: a ` ```mermaid ` block, `flowchart LR` or `sequenceDiagram`, 3–8 nodes, no custom styles, emoji or long captions.
- Files in backticks: `` `src/auth.py` ``. Relative markdown image links for screenshots. Wikilinks `[[note]]` only if the note really exists.

## Examples

Bad:

> In the context of this task the report export feature was successfully implemented, which allows users to conveniently download data. Changes were made to several files and testing was carried out.

Good:

> `POST /reports/export` returns a PDF in ~1 s; a "Download PDF" button is now on the report card.

See `references/example.md` for a complete weekly file, an incomplete variant and a two-project week.
