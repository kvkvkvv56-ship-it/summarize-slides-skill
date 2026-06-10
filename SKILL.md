---
name: summarize-slides
description: Use when the user wants to turn lecture PDFs, course slides, handouts, or page-by-page extracted slide content into exam-oriented study materials with page-cited key points, formulas, concepts, examples, and study guidance. Before processing, clarify the final output destination when it is not specified: local Markdown, Feishu/Lark Docx, PDF, IMA Copilot, another knowledge base, or another publishing target. Also applies to 课件复习资料, 考点总结, 公式/概念速查表, and cheat sheet requests.
---

# Summarize Slides

Turn long lecture slides or course handouts into concise, page-cited, exam-oriented study materials.

This skill is destination-neutral. Do not assume the user wants Feishu/Lark, PDF, Markdown-only, IMA Copilot, or any other target. If the destination is not already explicit, ask one clarification question before reading, extracting, or summarizing the source.

## Required First Question

If the user has not specified the final destination, ask:

```text
你希望这份复习资料最终输出到哪里？例如：本地 Markdown、飞书云文档、PDF、IMA Copilot，或其他知识库/发布位置。
```

Do not proceed with source extraction or summarization until the destination is clear.

If the user did specify a destination, do not ask again. Continue with that target.

## Core Principle

Use Markdown as the stable working draft unless the chosen destination makes another intermediate format clearly better. The final deliverable is whatever the user chose.

Controller workflow:

1. clarify destination and scope
2. read the source globally
3. segment by lecture or topic
4. create focused per-segment notes
5. merge into one exam-review draft
6. run a fresh coverage verifier
7. write the canonical local artifact
8. deliver or publish to the chosen target

## Non-Negotiables

- Clarify the final output destination before work when it is missing.
- Do not require a separate `pdf` skill. Use it if available, but fall back to host-native PDF tools, local CLI tools, or the bundled extraction script.
- Do not require LaTeX, `xelatex`, or PDF compilation unless the user chooses PDF output.
- Do not make Feishu/Lark the default destination.
- Do not make PDF the default destination.
- Do not stop at an inline chat summary unless the user explicitly asks for chat-only output.
- Keep generated files in one folder named `Summary - <source-stem>` unless the user chose another location.
- Write extraction files, notes, drafts, verification notes, and helper artifacts inside that output folder from the start.
- Default writing style is Chinese-first, with important technical terms preserved in English parentheses.
- Each summarized point should include the source slide page number or a tight page range whenever the source permits it.
- If extraction quality is too poor to preserve formulas, symbols, or page mapping, report the blocker instead of inventing uncertain math.
- If delivery to the chosen destination is blocked by missing tooling, missing auth, permissions, or unsupported import routes, keep the local artifact and report the exact blocker.

## When to Use

Use this skill when the user wants any of the following from a PDF slide deck, lecture PDF, exported slides, course handout, OCR text, or page-by-page slide content:

- a study sheet
- a cheat sheet
- a key-points summary
- a formula sheet
- exam-point extraction from slides
- 总结这个课件
- 把这个课件整理成复习资料
- 提炼这份 slides 的考点
- 做一个公式和概念速查表
- 做成考试前看的 cheat sheet
- 输出到飞书云文档、PDF、IMA Copilot、知识库或其他目标位置

Do not use this skill for:

- homework solving where the main task is solving new problems
- essay or article summarization where slide-page lookup is unimportant
- publishing tasks that do not involve slide or lecture summarization

## Destination Targets

Treat the destination as a runtime choice.

### Local Markdown

Use when the user wants a portable file, wants to edit later, or has not requested a hosted destination after clarification.

Deliver:

- `Summary - <source-stem>.md`
- optional extracted text and verification notes

### Feishu/Lark Docx

Use when the user asks for 飞书云文档, Lark Docx, or a Feishu/Lark folder/wiki destination.

Before running `lark-cli docs` commands in an agent environment, read the version-matched CLI guidance:

```bash
lark-cli skills read lark-doc references/lark-doc-create.md
lark-cli skills read lark-doc references/lark-doc-md.md
lark-cli skills read lark-doc references/style/lark-doc-style.md
lark-cli skills read lark-doc references/style/lark-doc-create-workflow.md
```

Preferred command:

```bash
lark-cli docs +create --api-version v2 --as user --doc-format markdown --content @"/absolute/path/Summary - source.md"
```

If the user specified a Feishu folder or wiki parent, pass the corresponding parent argument, for example:

```bash
lark-cli docs +create --api-version v2 --as user --parent-token "<folder-token>" --doc-format markdown --content @"/absolute/path/Summary - source.md"
```

When publishing succeeds, return the document URL.

### PDF

Use when the user asks for PDF, print-ready output, or a file suitable for offline sharing.

Keep Markdown as the canonical source when practical, then export to PDF with the best available local path, such as Pandoc, a browser print pipeline, or LaTeX. Check the required tool before promising PDF output. If PDF export fails, report the exact build blocker and keep the Markdown artifact.

### IMA Copilot or Other Knowledge Bases

Use when the user asks to publish to IMA Copilot, an AI knowledge base, LMS, wiki, or another destination.

Prefer an available official connector, CLI, browser automation route, or documented import path for that target. If no direct publishing route exists in the current agent environment, produce the best import-ready artifact the destination accepts, usually Markdown or PDF, and report that automated publishing is blocked by missing destination tooling or authentication.

Do not invent an upload API or claim publication succeeded without a returned URL, item id, uploaded file evidence, or visible destination confirmation.

### Chat-Only

Use only when the user explicitly asks for inline output. Chat-only is not the default successful deliverable for slide summarization.

## Source Reading

Prefer the best available source reader in this order:

1. host-native PDF/document reading tools or an installed `pdf` skill
2. local CLI tools such as `pdftotext`
3. Python libraries such as `pypdf`, `PyPDF2`, or `pdfplumber`
4. bundled script: `scripts/extract_pdf_text.py`
5. user-provided extracted text or page images

If none can recover readable page text or page mapping, ask the user for a better export, OCR text, or screenshots.

Bundled script:

```bash
python3 scripts/extract_pdf_text.py "/absolute/path/source.pdf" --out-dir "/absolute/path/Summary - source"
```

The script tries `pdftotext`, then Python PDF libraries if installed. Its output is page-marked Markdown plus JSON.

## Output Naming

If the user provides a source file path:

- output folder: `Summary - <source-stem>` beside the source file
- working Markdown: `Summary - <source-stem>.md`
- extracted text: `<source-stem>_extracted.md`
- extraction JSON: `<source-stem>_extracted.json`
- verifier notes: `<source-stem>_verifier.md`
- optional PDF: `Summary - <source-stem>.pdf`

If the user provides only text, OCR, images, or a URL without a local file:

- use the lecture/course title if known
- otherwise use `lecture-slides`
- create `Summary - <chosen-stem>` in the current working directory unless the user specified another location

If the user specifies a custom output path or filename, follow it.

## Workflow

### Step 1. Clarify Destination and Scope

- Identify whether the final destination is explicit.
- If not explicit, ask the required first question and stop.
- Identify the source: local PDF, URL, uploaded file, exported text, OCR text, or page images.
- Determine the requested scope. Default to the whole deck.
- Record user style instructions. Default to Chinese-first exam review.
- Create the output folder before extraction or note-taking.

Ask additional clarification only when a missing detail changes the deliverable, such as no usable source, unclear page range, or an unknown destination-specific parent folder required by the user.

### Step 2. Extract or Read the Source

Build page-aware source data. Preserve page numbers.

If a `pdf` skill or host PDF reader exists, use it. If not, use local tools or the bundled extraction script.

For URLs or remote files, download only when the environment and permissions allow it. Otherwise ask the user to provide the file.

### Step 3. Global Scan

Do not jump straight into chunk summaries.

Create a segmentation map covering the source:

- title, course, lecture, or chapter markers
- topic transitions
- formula-heavy areas
- example-heavy areas
- pages that are blank, duplicate, or intentionally excluded

The segmentation map must cover all relevant pages exactly once unless an omission is explicitly justified.

### Step 4. Segment Reading

Use one segment per independent lecture or topic block.

Each segment note must include:

- segment id
- page range covered
- main exam points
- core formulas
- key concepts with English terms
- representative examples or recurring problem patterns
- solving techniques or pitfalls
- diagrams or tables worth recreating, if any
- uncertainty or extraction concerns

If subagents are available and the segments are independent, dispatch them in parallel. If not, process the same segment structure sequentially.

### Step 5. Merge the Draft

The target output is not a page-by-page narrative. Organize for fast review by lecture or topic.

Use destination-compatible Markdown by default:

- one `#` title
- `##` and `###` headings for topics
- compact bullets
- Markdown tables for comparisons or formula lookup
- inline math such as `$E = mc^2$` when the target supports it
- code fences only for literal code or pseudocode

Avoid raw HTML unless required by the chosen destination.

Every major block should include the useful subset of:

- `定义`
- `公式`
- `判据`
- `技巧`
- `典型例题`
- `易错点`
- `页码`

### Step 6. Verify Coverage and Destination Fit

Run a fresh verifier pass after merging.

The verifier checks:

- all major segments are represented
- formulas are not missing from formula-heavy sections
- key concept names include English where appropriate
- bullets include page references or explicit extraction-failure notes
- the output is exam-oriented rather than a generic chapter summary
- examples and solving patterns are included when useful
- cited pages match the summarized concept in sampled checks
- the draft is compatible with the chosen destination

The verifier returns:

- `verdict`: `APPROVED`, `APPROVED_WITH_NOTES`, or `REJECTED`
- `coverage findings`
- `style and fidelity findings`
- `destination risks`

If the verifier returns `APPROVED_WITH_NOTES` or `REJECTED`, fix the draft and re-check. Do not deliver a stale or rejected draft.

### Step 7. Write the Canonical Local Artifact

Write the approved draft to:

```text
Summary - <source-stem>/Summary - <source-stem>.md
```

Before destination delivery, verify the file exists and is non-empty.

### Step 8. Deliver to the Chosen Destination

Deliver according to the clarified target:

- Local Markdown: return the Markdown path.
- Feishu/Lark: create the Docx document and return the URL.
- PDF: export the PDF and return the PDF path.
- IMA Copilot or other knowledge base: publish through an available connector/tool, or return the import-ready artifact plus the exact missing publishing capability.
- Chat-only: provide the concise inline summary.

Do not claim destination delivery succeeded without evidence from the destination tool, filesystem, browser, or returned API response.

### Step 9. Final Response

A complete final response includes:

- destination result first, such as URL, uploaded item, PDF path, or Markdown path
- local Markdown path when it exists
- blockers, if any

Do not paste the full study sheet into the final response unless the user requested inline output.

## Style Rules

- Chinese main text.
- Important terms in English parentheses immediately after the Chinese term.
- Short bullets over long paragraphs.
- Prefer exam language: `定义`, `公式`, `判据`, `技巧`, `典型例题`, `易错点`.
- Compress filler but preserve meaning.
- Do not copy slide sentences verbatim unless a definition must remain exact.
- Keep page citations visible, usually like `（p. 12）` or `（pp. 12-14）`.
- Use tables for dense formula or concept lookup when they improve scanability.

## Common Failure Modes

- starting extraction before clarifying destination
- assuming Feishu/Lark when the user did not ask for it
- assuming PDF when the user did not ask for it
- requiring `pdf` skill even though local extraction would work
- requiring LaTeX when the user did not choose PDF
- summarizing the whole deck in one pass without segmentation
- losing page mapping during chunking
- writing a generic chapter summary instead of exam points
- leaving only a chat summary without writing the requested artifact
- claiming destination delivery succeeded without URL, file, upload id, or visible confirmation
- scattering generated files outside the output folder
- publishing before verifier approval
- dropping English terms because they were added too late
- over-compressing the cheat sheet until it becomes unreadable
