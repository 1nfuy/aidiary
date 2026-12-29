# Example weekly file (tone and size calibration)

The diary is one weekly summary that is rewritten as the week goes: the top callouts show the current state, `**Done this week**` keeps one line per completed result, and each active project has one detail section with the student's actions, the current result and a demo.

## Complete current result

```markdown
# Diary · 2026-W53

Week 28.12.2026 – 03.01.2027

> [!info] Task
> Build a small Python toolkit for the student project: CSV export, API auth and a task harness.

> [!abstract] Result
> CSV files convert to Markdown tables, `/api/*` is closed by a Bearer token, and `harness.py` runs JSON plans and writes a report.

**Done this week**
- 2026-12-28 · CSV to Markdown table — `csv2md.py`: escapes `|` and line breaks, right-aligns numeric columns, 5 tests.
- 2026-12-29 · Token auth for API — `auth/token.py`: Bearer check on `/api/*`, 401 on a bad token.
- 2026-12-30 · Task harness — `harness.py`: runs JSON plans, writes `report.md` with step statuses, 4 tests.

## 2026-12-30 · Task harness

**How it was made**
1. Student set the task: «Make a harness that runs JSON plans» — chose the plan format and `report.md`.
2. Asked for step statuses and tests — 4 tests appeared.
3. Rejected parallel runs: step output interleaves.

**Result**
- `harness.py` — runs steps from a JSON plan (`name`, `cmd`), records exit code, duration and output for each.
- `report.md` — table `Step / Status / Time` plus a `Failed steps` section with the output of failed commands.
- 4 tests: all-ok plan, failing step, continuing after a failure, empty plan (`python3 -m unittest -v`).

**Demo**
1. `python3 harness.py run plan.json` → table of three steps (lint, tests, check report) and `report.md` written next to it.

> [!note] Teacher feedback
> Good split into steps. Add a timeout per step and cover it with a test.
```

## Incomplete current result

```markdown
# Diary · 2026-W53

Week 28.12.2026 – 03.01.2027

> [!info] Task
> Build a small Python toolkit for the student project: CSV export, API auth and a task harness.

> [!success] Done
> CSV export, token auth and a sequential task harness work.

> [!warning] Not done
> `harness.py --jobs N` starts steps in parallel, but the step output interleaves and the report row order is unstable.

**Done this week**
- 2026-12-28 · CSV to Markdown table — `csv2md.py`: escapes `|` and line breaks, right-aligns numeric columns, 5 tests.
- 2026-12-29 · Token auth for API — `auth/token.py`: Bearer check on `/api/*`, 401 on a bad token.
- 2026-12-30 · Task harness — `harness.py`: runs JSON plans, writes `report.md` with step statuses, 4 tests.

## 2026-12-31 · Parallel steps in harness · not done

**How it was made**
1. Student asked to add `--jobs N` for parallel step runs.
2. Checked output with two jobs: step output interleaves and `report.md` row order is unstable.

**Demo**
1. `python3 harness.py run plan.json --jobs 2` → all steps pass, but `report.md` rows can come out in a different order.

> [!note] Teacher feedback
>
```

## Two projects in one week

```markdown
# Diary · 2026-W53

Week 28.12.2026 – 03.01.2027

> [!info] Task
> Build a Python toolkit for the student project and a web page with the course schedule.

> [!abstract] Result
> The toolkit converts CSV to Markdown and checks API tokens; the schedule page lists classes from `schedule.json`.

**Done this week**
- 2026-12-30 · Toolkit · Task harness — `harness.py`: runs JSON plans, writes `report.md`, 4 tests.
- 2026-12-31 · Schedule · Course schedule page — `schedule.html`: lists classes from `schedule.json`, 3 tests.

## 2026-12-30 · Toolkit · Task harness

**How it was made**
1. Student set the toolkit task and picked JSON plans for the harness.
2. Asked for step statuses and tests; rejected parallel runs.

**Result**
- `harness.py` — runs JSON plans, writes `report.md` with step statuses.
- 4 tests pass (`python3 -m unittest -v`).

**Demo**
1. `python3 harness.py run plan.json` → step table and `report.md`.

## 2026-12-31 · Schedule · Course schedule page

**How it was made**
1. Student asked for a schedule page fed from `schedule.json`.
2. Chose a static page with no server.

**Result**
- `schedule.html` — lists classes from `schedule.json`, grouped by day.
- 3 tests cover empty, one-day and full-week schedules.

**Demo**
1. Open `schedule.html` → five day columns with rooms and times.

> [!note] Teacher feedback
>
```

## What matters here

- The whole file is one screen: week state, one-line progress list, and details of each active project's current result.
- The top block is two or three callouts: `[!info]` with the task, then `[!abstract]` (all done) or, when something is not done, `[!success]` with what works followed by `[!warning]` with what is missing. Leave a blank line between them.
- `**How it was made**` records what the student actually did (prompts, decisions, reviews) in 2–5 numbered steps; it is the only place the student is named.
- When a new result arrives, the previous detail section collapses into its `**Done this week**` line.
- An incomplete result is marked `· not done` in the heading, is not added to `**Done this week**` until it is finished, and makes the top block use `[!success]` + `[!warning]`.
- When a week has more than one project, every detail heading and completed-list row carries the `<project> · ` prefix; otherwise the prefix is omitted.
- Teacher feedback sits in the last callout and is copied verbatim on every update; the script refuses to change it.
- Labels are in English here; Russian files use the label table from `SKILL.md` (`Дневник`, `Задача`, `Результат`, `[!success] Готово`, `[!warning] Не готово`, `Сделано за неделю`, `Ход работы`, `Демо`, `Фидбек преподавателя`).
