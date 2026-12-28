# aidiary

An agent skill that keeps a clean weekly diary of student work with a coding agent. After each task the agent updates the week's file in place: one summary of what works, a one-line list of the week's results, details and a demo for the current result, and a slot for the teacher's feedback. The student shows the file in Obsidian during a 10-minute talk; the teacher writes feedback right into it.

The file never piles up entries: previous results collapse into one-line rows, so the teacher always sees the week's final state on one screen.

## What the weekly file looks like

```markdown
# Дневник · 2026-W53

Неделя 28.12.2026 – 03.01.2027

> [!abstract] Итог недели
> Задача: Собрать небольшой Python-набор для учебного проекта: экспорт CSV, авторизация API и мини-харнесс.
> Результат: CSV переводится в Markdown-таблицу, `/api/*` закрыт токеном, `harness.py` выполняет JSON-планы и пишет отчёт.

**Сделано за неделю**
- 2026-12-28 · CSV в Markdown-таблицу — `csv2md.py`: экранирование `|`, выравнивание чисел, 5 тестов.
- 2026-12-29 · Авторизация API по токену — `auth/token.py`: проверка Bearer, 401 на плохой токен.
- 2026-12-30 · Мини-харнесс — `harness.py`: шаги из JSON, `report.md`, 4 теста.

## 2026-12-30 · Мини-харнесс

**Результат**
- `harness.py` — выполняет шаги из JSON-плана (`name`, `cmd`), пишет код возврата, длительность и вывод.
- `report.md` — таблица `Step / Status / Time` и раздел `Failed steps`.

**Демо**
1. `python3 harness.py run plan.json` → таблица из трёх шагов и `report.md` рядом.

> [!note] Фидбек преподавателя
> Хорошее разбиение на шаги. Добавь таймаут на шаг и тест на него.
```

Incomplete work uses `· не готово` in the heading and a `[!warning] Не готово` callout instead of the summary; it is not added to the completed list until it is finished. Full rules and templates are in [`skills/aidiary/SKILL.md`](skills/aidiary/SKILL.md); complete and incomplete samples are in [`skills/aidiary/references/example.md`](skills/aidiary/references/example.md).

Labels are localized: Russian (`Дневник`, `Итог недели`, `Задача`, `Результат`, `Сделано за неделю`, `Демо`, `Фидбек преподавателя`) or English (`Diary`, `Week summary`, `Task`, `Result`, `Done this week`, `Demo`, `Teacher feedback`). The content is written in the user's language.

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
- The agent finishes the task, reads the existing weekly file, updates the summary and current-result section, collapses previous details into the `Сделано за неделю` list, lints the whole file and saves it.
- Existing teacher feedback is kept verbatim: the save script injects it under the feedback slot and refuses if the update tries to change it.
- Screenshots go to `<diary-folder>/assets/YYYY-MM-DD-slug.png` and are embedded with a relative link (at most one per file).

## What the scripts guarantee

`skills/aidiary/scripts/lint_diary.py` validates the whole weekly file before saving:

- file title and week line match the ISO week of the result date;
- top callout with the required lines, exactly one detail heading for the current result;
- required blocks, a well-formed completed list, and the feedback slot as the last block;
- budget: at most 350 words and 30 lines (code, tables, diagrams and images excluded);
- at most 2 callouts and 1 visual (mermaid, table or screenshot);
- no banned filler phrases (Russian and English);
- embedded images exist relative to the diary file.

`skills/aidiary/scripts/update_diary.py` writes the file atomically and preserves existing teacher feedback verbatim.

## Repository layout

```
.claude-plugin/
  marketplace.json       Claude Code marketplace manifest
  plugin.json            plugin manifest
  icon.png               plugin icon
skills/aidiary/
  SKILL.md               skill instructions
  references/example.md  complete and incomplete weekly samples
  scripts/lint_diary.py  whole-file validator
  scripts/update_diary.py atomic writer with feedback protection
```

## License

MIT
