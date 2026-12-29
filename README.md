# aidiary

An agent skill that keeps a clean weekly diary of student work with a coding agent. After each task the agent updates the week's file in place: one summary of what works, a one-line list of the week's results, details and a demo for the current result, and a slot for the teacher's feedback. The student shows the file in Obsidian during a 10-minute talk; the teacher writes feedback right into it.

The file never piles up entries: previous results collapse into one-line rows, so the teacher always sees the week's final state on one screen.

## What the weekly file looks like

```markdown
# Diary · 2026-W53

Week 28.12.2026 – 03.01.2027

> [!info] Task
> Build a small Python toolkit for the student project: CSV export, API auth and a task harness.

> [!abstract] Result
> CSV files convert to Markdown tables, `/api/*` is closed by a Bearer token, and `harness.py` runs JSON plans and writes a report.

**Done this week**
- 2026-12-28 · CSV to Markdown table — `csv2md.py`: escapes `|`, right-aligns numeric columns, 5 tests.
- 2026-12-29 · Token auth for API — `auth/token.py`: Bearer check on `/api/*`, 401 on a bad token.
- 2026-12-30 · Task harness — `harness.py`: runs JSON plans, writes `report.md`, 4 tests.

## 2026-12-30 · Task harness

**How it was made**
1. Student set the task: «Make a harness that runs JSON plans» — chose the plan format and `report.md`.
2. Asked for step statuses and tests; rejected parallel runs.

**Result**
- `harness.py` — runs steps from a JSON plan (`name`, `cmd`), records exit code, duration and output for each.
- `report.md` — `Step / Status / Time` table plus a `Failed steps` section.
- 4 tests: all-ok plan, failing step, continuing after a failure, empty plan (`python3 -m unittest -v`).

**Demo**
1. `python3 harness.py run plan.json` → table of three steps and `report.md` next to it.

> [!note] Teacher feedback
> Good split into steps. Add a timeout per step and cover it with a test.
```

Incomplete work uses `· not done` in the heading and a `[!success] Done` callout plus a `[!warning] Not done` callout as the second and third top callouts instead of the result callout; it is not added to the completed list until it is finished. Full rules and templates are in [`skills/aidiary/SKILL.md`](skills/aidiary/SKILL.md); complete, incomplete and two-project samples are in [`skills/aidiary/references/example.md`](skills/aidiary/references/example.md).

Labels are localized: the file uses the label set of its language (English shown above; the Russian label set is in [`skills/aidiary/SKILL.md`](skills/aidiary/SKILL.md)). The content is written in the user's language; the skill also forbids mixing English words into a Russian entry (and vice versa).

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

- If no path is given, the agent uses `~/.aidiary/weeks/YYYY-Www.md` for the current ISO week — one file per week, no matter how many projects (no `diary/` folder is created inside the project).
- The agent finishes the task, reads the existing weekly file, updates the top two callouts and the project's current-result section (including `**How it was made**` — what the student did), collapses previous details into the `Done this week` list, lints the whole file and saves it.
- Existing teacher feedback is kept verbatim: the save script injects it under the feedback slot and refuses if the update tries to change it.
- Screenshots go to `~/.aidiary/assets/YYYY-MM-DD-slug.png` and are embedded with a relative link (at most one per file).

## What the scripts guarantee

`skills/aidiary/scripts/lint_diary.py` validates the whole weekly file before saving:

- file title and week line match the ISO week of the result date;
- top block: `[!info]` task callout followed by `[!abstract]` result callout or `[!success]` Done callout + `[!warning]` Not done callout;
- one or more detail headings `## YYYY-MM-DD · [project · ]title` (one per active project), all within the week and one dated with `--date`;
- every detail section has `**How it was made**` (2–5 numbered steps), `**Demo**`, and `**Result**` for complete results;
- a well-formed completed list containing every complete section and no incomplete ones, and the feedback slot as the unique last block;
- budget: at most 350 words and 30 lines (code, tables, diagrams and images excluded);
- at most 3 callouts (task, state, feedback) and 1 visual (mermaid, table or screenshot);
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
  references/example.md  complete, incomplete and two-project weekly samples
  scripts/lint_diary.py  whole-file validator
  scripts/update_diary.py atomic writer with feedback protection
```

## License

MIT
