# Example weekly file (tone and size calibration)

The diary is one weekly summary that is rewritten as the week goes: the top callout shows the current state, `**Done this week**` keeps one line per completed result, and only the latest result has a detail section with a demo.

## Complete current result

```markdown
# Diary · 2026-W53

Week 28.12.2026 – 03.01.2027

> [!abstract] Week summary
> Task: Build a small Python toolkit for the student project: CSV export, API auth and a task harness.
> Result: CSV files convert to Markdown tables, `/api/*` is closed by a Bearer token, and `harness.py` runs JSON plans and writes a report.

**Done this week**
- 2026-12-28 · CSV to Markdown table — `csv2md.py`: escapes `|` and line breaks, right-aligns numeric columns, 5 tests.
- 2026-12-29 · Token auth for API — `auth/token.py`: Bearer check on `/api/*`, 401 on a bad token.
- 2026-12-30 · Task harness — `harness.py`: runs JSON plans, writes `report.md` with step statuses, 4 tests.

## 2026-12-30 · Task harness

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

> [!warning] Not done
> Task: Build a small Python toolkit for the student project: CSV export, API auth and a task harness.
> Done: CSV export, token auth and a sequential task harness work.
> Not done: `harness.py --jobs N` starts steps in parallel, but output interleaves and the report order is unstable.

**Done this week**
- 2026-12-28 · CSV to Markdown table — `csv2md.py`: escapes `|` and line breaks, right-aligns numeric columns, 5 tests.
- 2026-12-29 · Token auth for API — `auth/token.py`: Bearer check on `/api/*`, 401 on a bad token.
- 2026-12-30 · Task harness — `harness.py`: runs JSON plans, writes `report.md` with step statuses, 4 tests.

## 2026-12-31 · Parallel steps in harness · not done

**Demo**
1. `python3 harness.py run plan.json --jobs 2` → all steps pass, but `report.md` rows can come out in a different order.

> [!note] Teacher feedback
>
```

## What matters here

- The whole file is one screen: week state, one-line progress list, and details of the current result only.
- When a new result arrives, the previous detail section collapses into its `**Done this week**` line — there is never more than one `##` section in the file.
- An incomplete result is marked `· not done` in the heading, uses the warning callout, and is not added to `**Done this week**` until it is finished.
- Teacher feedback sits in the last callout and is copied verbatim on every update; the script refuses to change it.
- Labels are in English here; Russian files use the label table from `SKILL.md` (`Дневник`, `Итог недели`, `Задача`, `Результат`, `Сделано за неделю`, `Демо`, `Фидбек преподавателя`).
