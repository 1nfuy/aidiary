# aidiary

An agent skill that keeps a weekly diary of student work with a coding agent. After the task is done, the agent appends a short, result-focused entry to a markdown file; the student shows that file in Obsidian during a 10-minute talk, and the teacher writes feedback right under the entry.

The entry is a showcase of the result, not a process log: what was asked, what now works, how to demo it, and an empty slot for the teacher's feedback.

## What an entry looks like

```markdown
## 2026-12-28 · CSV to Markdown table

> [!abstract] Итог
> Задача: Сделать CLI, которое переводит CSV в Markdown-таблицу.
> Результат: `csv2md.py` печатает таблицу, экранирует `|` и выравнивает числовые колонки вправо.

**Результат**
- `csv2md.py` — CLI: `python3 csv2md.py file.csv` выводит таблицу в stdout.
- 5 тестов на экранирование и выравнивание (`python3 -m unittest -v`).

**Демо**
1. `python3 csv2md.py sample.csv` → шапка, разделитель `| :--- | ---: |`, две строки с Ann и Bob.

> [!note] Фидбек преподавателя
>
```

Incomplete work gets `· не готово` in the heading and a warning callout instead of the summary. The full template and rules are in [`skills/aidiary/SKILL.md`](skills/aidiary/SKILL.md); sample entries are in [`skills/aidiary/references/example.md`](skills/aidiary/references/example.md).

Entry labels are localized: Russian (`Итог`, `Задача`, `Результат`, `Демо`, `Фидбек преподавателя`) or English (`Summary`, `Task`, `Result`, `Demo`, `Teacher feedback`). The content is written in the user's language.

## Installation

### Claude Code (plugin marketplace)

```
/plugin marketplace add 1nfuy/aidiary
/plugin install aidiary@aidiary
```

### Manual (any agent that reads `SKILL.md`)

```bash
git clone https://github.com/1nfuy/aidiary.git
cp -r aidiary/skills/aidiary ~/.claude/skills/aidiary
```

For a single project, copy it to `<project>/.claude/skills/aidiary` instead.

Requirements: Python 3.10+ (standard library only). Obsidian is optional — the files are plain markdown with Obsidian callouts.

## Usage

Mention the skill in the prompt, at the start or at the end:

```
Build the CSV to Markdown CLI, add tests, and record the result with aidiary in diary/2026-W53.md.
```

- If no path is given, the agent uses `<project>/diary/YYYY-Www.md` for the current ISO week (one diary per project or course).
- The agent finishes the task first, then writes the entry, runs the linter, and appends the entry to the end of the file. Earlier entries and teacher feedback are never touched.
- Screenshots go to `<diary-folder>/assets/YYYY-MM-DD-slug.png` and are embedded with a relative link (at most one per entry).
- The teacher writes feedback into the `[!note]` slot at the end of the entry.

## What the scripts guarantee

`skills/aidiary/scripts/lint_entry.py` checks every entry before it is appended:

- heading date and title, top callout with the required lines;
- required blocks and an empty feedback slot at the end;
- budget: at most 350 words and 30 lines (code, tables, diagrams and images excluded);
- at most 2 callouts and 1 visual (mermaid, table or screenshot);
- no banned filler phrases (Russian and English);
- embedded images exist relative to the diary file.

`skills/aidiary/scripts/append_entry.py` appends the entry with a `---` separator, creates the weekly file with a header when needed, and verifies that the old content stayed byte-for-byte unchanged (sha256 check with rollback on mismatch).

## Repository layout

```
.claude-plugin/
  marketplace.json       Claude Code marketplace manifest
  plugin.json            plugin manifest
skills/aidiary/
  SKILL.md               skill instructions
  references/example.md  complete and incomplete sample entries
  scripts/lint_entry.py  entry validator
  scripts/append_entry.py append-only writer with integrity check
```

## License

MIT
