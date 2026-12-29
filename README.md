# aidiary

An agent skill that keeps a clean weekly diary of student work with a coding agent. After each task the agent updates the week's file in place: one summary of what works, a one-line list of the week's results, details and a demo for the current result, and a slot for the teacher's feedback. The student shows the file in Obsidian during a 10-minute talk; the teacher writes feedback right into it.

The file never piles up entries: previous results collapse into one-line rows, so the teacher always sees the week's final state on one screen.

## What the weekly file looks like

```markdown
# Diary · 2026-W53

Week 28.12.2026 – 03.01.2027

> [!abstract] Week summary
> Task: Build a small Python toolkit for the student project: CSV export, API auth and a task harness.
> Result: CSV files convert to Markdown tables, `/api/*` is closed by a Bearer token, and `harness.py` runs JSON plans and writes a report.

**Done this week**
- 2026-12-28 · CSV to Markdown table — `csv2md.py`: escapes `|`, right-aligns numeric columns, 5 tests.
- 2026-12-29 · Token auth for API — `auth/token.py`: Bearer check on `/api/*`, 401 on a bad token.
- 2026-12-30 · Task harness — `harness.py`: runs JSON plans, writes `report.md`, 4 tests.

## 2026-12-30 · Task harness

**Result**
- `harness.py` — runs steps from a JSON plan (`name`, `cmd`), records exit code, duration and output.
- `report.md` — `Step / Status / Time` table and a `Failed steps` section.

**Demo**
1. `python3 harness.py run plan.json` → table of three steps and `report.md` next to it.

> [!note] Teacher feedback
> Good split into steps. Add a timeout per step and cover it with a test.
```

Incomplete work uses `· not done` in the heading and a `[!warning] Not done` callout instead of the summary; it is not added to the completed list until it is finished. Full rules and templates are in [`skills/aidiary/SKILL.md`](skills/aidiary/SKILL.md); complete and incomplete samples are in [`skills/aidiary/references/example.md`](skills/aidiary/references/example.md).

Labels are localized: the file uses the label set of its language (English shown above; the Russian label set is in [`skills/aidiary/SKILL.md`](skills/aidiary/SKILL.md)). The content is written in the user's language.

## Installation

### Any agent (skills CLI)

Use the [Agent Skills CLI](https://github.com/vercel-labs/skills) to install the skill into any harness that supports the open Agent Skills format — Claude Code, Codex, Cursor, OpenCode, Gemini CLI, GitHub Copilot, Windsurf, Zed, Cline, Roo Code and many more. It detects your installed agents and picks the right skills directory for each one:

```bash
# User-wide install (prompts for which agents to target)
npx skills add 1nfuy/aidiary -g

# Pick agents and scope explicitly
npx skills add 1nfuy/aidiary -g -a claude-code -a codex -a cursor
npx skills add 1nfuy/aidiary          # current project only

# Preview the skill in the repository first
npx skills add 1nfuy/aidiary --list
```

By default the CLI symlinks the skill so `npx skills update` keeps it current; add `--copy` to copy the files instead. Requires Node.js 22.20+.

### Claude Code (plugin marketplace)

```
/plugin marketplace add 1nfuy/aidiary
/plugin install aidiary@aidiary
```

### Manual

Copy the `skills/aidiary` folder into the skills directory your harness reads. The shared Agent Skills location (`~/.agents/skills/aidiary`, or `.agents/skills/aidiary` in a project) works for Codex, Cursor, OpenCode, Gemini CLI, GitHub Copilot, Windsurf, Zed, Amp, Cline, Roo Code and others; Claude Code uses `~/.claude/skills/aidiary` (or `.claude/skills/aidiary` in a project).

```bash
git clone https://github.com/1nfuy/aidiary.git
cp -r aidiary/skills/aidiary ~/.agents/skills/aidiary
```

See the [supported agents list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) for harness-specific paths.

Requirements: Python 3.10+ (standard library only). Obsidian is optional — the files are plain markdown with Obsidian callouts.

## Usage

Mention the skill in the prompt, at the start or at the end:

```
Build the CSV to Markdown CLI, add tests, and record the result with aidiary in diary/2026-W53.md.
```

- If no path is given, the agent uses `<project>/diary/YYYY-Www.md` for the current ISO week (one diary per project or course).
- The agent finishes the task, reads the existing weekly file, updates the summary and current-result section, collapses previous details into the `Done this week` list, lints the whole file and saves it.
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
