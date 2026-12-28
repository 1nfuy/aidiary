# Example entries (tone and size calibration)

This is what a weekly file looks like after two entries: a complete result and a compact incomplete one. The second entry was appended after the first one together with its feedback slot; nothing above was changed.

```markdown
# Diary · 2026-W53

Week 28.12.2026 – 03.01.2027

---

## 2026-12-28 · CSV to Markdown table

> [!abstract] Summary
> Task: Build a small CLI that turns a CSV file into a Markdown table.
> Result: `csv2md.py` prints a ready Markdown table, escapes `|` and line breaks, and right-aligns numeric columns.

**Result**
- `csv2md.py` — CLI: `python3 csv2md.py file.csv` prints the table to stdout; an empty file prints nothing.
- Numeric columns (including `1,000`) get `---:`, the rest get `:---`; short rows are padded with empty cells.
- 5 tests cover escaping, alignment, empty input and uneven rows (`python3 -m unittest -v`).

**Demo**
1. `python3 csv2md.py sample.csv` → header, separator `| :--- | ---: |`, and two rows with Ann and Bob.

> [!note] Teacher feedback
>

---

## 2026-12-30 · Token auth for API · not done

> [!warning] Not done
> Task: Close the `/api/*` endpoints with a token.
> Done: Bearer token check is in place; a bad token returns 401 instead of a 500.
> Not done: tokens have no expiry and there is no refresh flow.

**Demo**
1. `curl localhost:8000/api/orders` → 401; with `Authorization: Bearer <token from .env>` → 200.

> [!note] Teacher feedback
>
```

## What matters here

- The first entry is ~110 words, readable in a minute, yet it shows what appeared, what proves it, how to demo it and where the teacher writes the feedback.
- The second entry has no `**Result**` block — the warning callout already says what is done and what is missing. The heading carries `· not done`.
- Neither entry retells the process, lists every changed file or uses evaluative words like "convenient" or "successfully".
- Each entry ends with the empty feedback slot, the only place the teacher writes into.
- Labels are in English here; Russian entries use the label table from `SKILL.md` (`Итог`, `Задача`, `Результат`, `Демо`, `Фидбек преподавателя`).
