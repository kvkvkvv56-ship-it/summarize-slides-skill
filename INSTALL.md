# Installation Guide

This guide installs and validates the `summarize-slides` skill for agents that support local skill folders.

Repository:

- `https://github.com/Li-Baichuan-James/summarize-slides-skill`

Raw files:

- `https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/SKILL.md`
- `https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/INSTALL.md`
- `https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/README.md`
- `https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/LICENSE`
- `https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/scripts/extract_pdf_text.py`
- `https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/agents/openai.yaml`

Important naming rule:

- repository name: `summarize-slides-skill`
- installed local skill folder: `summarize-slides`
- do not install into a folder named `summarize-slides-skill`

## For Humans

Copy this prompt to your agent:

```text
Install and validate the `summarize-slides` skill by following this guide:
https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/INSTALL.md
```

## For LLM Agents

Follow this order.

### 1. Detect the host family

Use observable signals rather than guessing.

- `Codex` -> paths or docs clearly refer to Codex or `$CODEX_HOME`
- `Claude Code` -> paths or docs clearly refer to Claude Code or `.claude`
- `OpenCode` -> paths or docs clearly refer to OpenCode or `opencode`
- `.agents/skills style setup` -> environment uses `.agents/skills` and does not identify a more specific host

If signals conflict, report the conflict and ask for the target host.

### 2. Resolve the skills directory

Defaults:

- `Codex` -> `${CODEX_HOME:-~/.codex}/skills/`
- `Claude Code` -> `~/.claude/skills/`
- `OpenCode` -> `~/.config/opencode/skills/`
- `.agents/skills style setup` -> `~/.agents/skills/`

Create:

```text
<skills-dir>/summarize-slides/
<skills-dir>/summarize-slides/scripts/
<skills-dir>/summarize-slides/agents/
```

### 3. Install files

Download or copy these files into `<skills-dir>/summarize-slides/`:

- `SKILL.md`
- `README.md`
- `INSTALL.md`
- `LICENSE`

Download or copy this file into `<skills-dir>/summarize-slides/scripts/`:

- `extract_pdf_text.py`

Download or copy this optional UI metadata file into `<skills-dir>/summarize-slides/agents/` when the host supports `agents/openai.yaml`:

- `openai.yaml`

Make the script executable when the host supports normal filesystem execution:

```bash
chmod +x "<skills-dir>/summarize-slides/scripts/extract_pdf_text.py"
```

### 4. Validate file placement

Confirm:

- `<skills-dir>/summarize-slides/SKILL.md` exists
- `<skills-dir>/summarize-slides/README.md` exists
- `<skills-dir>/summarize-slides/INSTALL.md` exists
- `<skills-dir>/summarize-slides/LICENSE` exists
- `<skills-dir>/summarize-slides/scripts/extract_pdf_text.py` exists
- `<skills-dir>/summarize-slides/agents/openai.yaml` exists, if the host uses OpenAI-style skill metadata

If the host caches skill discovery per session, restart the host, reload the skill list, or run its discoverability refresh step before continuing.

### 5. Probe PDF intake capability

This skill does not require a companion `pdf` skill. Check available intake options and report the best one.

Probe in this order:

1. host exposes a native PDF/document reader or bundled `pdf` skill
2. `pdftotext -v`
3. `python3 -c "import pypdf"`
4. `python3 -c "import PyPDF2"`
5. `python3 -c "import pdfplumber"`
6. bundled script help:

```bash
python3 "<skills-dir>/summarize-slides/scripts/extract_pdf_text.py" --help
```

PDF intake status values:

- `native-ready`
- `pdftotext-ready`
- `python-library-ready`
- `script-ready-no-parser`
- `unavailable`

`script-ready-no-parser` means the script is installed, but this machine still needs `pdftotext`, `pypdf`, `PyPDF2`, or `pdfplumber` to parse real PDFs.

### 6. Probe destination capabilities

The skill is destination-neutral. At runtime the agent must clarify the user's final destination before summarizing when it is not already specified.

For Feishu/Lark, check:

```bash
command -v lark-cli
lark-cli docs +create --api-version v2 --help
lark-cli skills read lark-doc references/lark-doc-create.md
lark-cli skills read lark-doc references/lark-doc-md.md
lark-cli skills read lark-doc references/style/lark-doc-style.md
lark-cli skills read lark-doc references/style/lark-doc-create-workflow.md
```

For optional PDF export, check only when the user wants PDF:

```bash
command -v pandoc
command -v xelatex
command -v pdflatex
command -v latexmk
```

For IMA Copilot or other knowledge bases, check whether the current host exposes an official connector, CLI, browser automation route, or documented import path. Do not mark installation incomplete just because a destination-specific publisher is unavailable.

Destination status values:

- `local-markdown-ready`
- `feishu-lark-ready`
- `feishu-lark-auth-needed`
- `pdf-export-ready`
- `ima-or-knowledge-base-ready`
- `destination-tooling-unavailable`

Missing Feishu/Lark, PDF export, IMA Copilot, or other publishing tools does not make the skill installation incomplete. It only blocks delivery to that specific destination.

### 7. Report final validation

Report:

- detected host family
- resolved skills directory
- installed skill path
- installed file list
- PDF intake status
- destination capability status for checked targets
- install result: `discoverability-confirmed`, `path-validated`, or `incomplete`

## Validation Standard

Installation is `discoverability-confirmed` when:

- required files exist in the selected skill folder
- the host skill list or UI shows `summarize-slides`

Installation is `path-validated` when:

- required files exist in the selected skill folder
- the host does not expose a skill list or has not refreshed discovery yet

Installation is `incomplete` when:

- required files are missing
- the folder is named incorrectly
- the host family cannot be resolved and the user has not specified the target

Capability checks are separate from installation checks. A machine can have a valid skill install while PDF intake or a specific publishing destination still needs local tooling or authentication.
