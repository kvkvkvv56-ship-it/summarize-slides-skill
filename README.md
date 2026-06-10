# Summarize Slides Skill

<div align="center">

## 课件.skill -> 多目标交付

<img src="assets/summarize-slides-readme.jpg" alt="考试周破防哥" width="220" />

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![AgentSkills](https://img.shields.io/badge/AgentSkills-Standard-green)](https://agentskills.io)
[![Output](https://img.shields.io/badge/Output-Clarified%20By%20User-00A1E9)](#中文)
[![Markdown First](https://img.shields.io/badge/Source-Markdown%20First-4c9a2a)](#中文)

[中文](#中文) | [English](#english)

</div>

## 中文

`summarize-slides` 用来把大学课件、lecture slides、课程讲义或已提取的逐页文本整理成考前复习资料。

新版不再把 `pdf skill`、LaTeX、PDF 编译或飞书云文档作为硬依赖。它的稳定路径是：

1. 先确认用户希望输出到哪里
2. 读取课件并保留页码映射
3. 按讲次或主题分段
4. 合并成中文优先、术语中英对照、带页码引用的复习稿
5. 交付到用户指定目标，例如本地 Markdown、飞书云文档、PDF、IMA Copilot 或其他知识库

### 安装

复制给 OpenCode / Claude Code / Codex / 其他支持 skills 的 agent：

```text
Fetch and follow instructions from:
https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/INSTALL.md
```

### 快速开始

如果用户没有说输出目标，agent 会先问：

```text
你希望这份复习资料最终输出到哪里？例如：本地 Markdown、飞书云文档、PDF、IMA Copilot，或其他知识库/发布位置。
```

也可以直接指定目标：

```text
把这个课件整理成考前复习资料，并输出为飞书云文档。
```

```text
只总结第 3 讲到第 5 讲，中文为主，保留英文术语，导出为 PDF。
```

```text
把这个课件整理成复习资料，发布到 IMA Copilot。
```

### 默认行为

- 输入：PDF 课件、导出的 slides、课程讲义、OCR 文本或逐页提取内容
- 工作稿：优先生成 `Summary - <source-stem>.md`
- 最终交付：由用户在工作前明确指定
- 输出目录：源文件同级的 `Summary - <source-stem>`
- 文风：中文主写，重要术语保留英文括注
- 引用：尽量保留页码或紧凑页码范围，方便回查原课件

### 与 `pdf` skill 的关系

- 有 `pdf` skill 或宿主 PDF 工具时优先使用
- 没有 `pdf` skill 时，回退到本地工具或仓库内的 `scripts/extract_pdf_text.py`
- PDF 读取能力是运行时能力检查，不再是安装或使用这个 skill 的硬门槛

### 与发布目标的关系

- 飞书/Lark：可用 `lark-cli docs +create --api-version v2 --doc-format markdown --content @file.md`
- PDF：用户明确要求时再走 PDF 导出，并检查 Pandoc、浏览器打印或 LaTeX 等可用路径
- IMA Copilot / 其他知识库：优先用可用连接器、CLI、浏览器或导入路线；没有自动发布能力时，保留导入就绪的 Markdown/PDF 并报告阻塞
- 本地 Markdown：适合需要可编辑、可迁移的复习稿

### 仓库内容

- `SKILL.md`：技能的权威说明，包含触发条件、工作流、边界与交付要求
- `INSTALL.md`：安装入口与能力验证说明
- `scripts/extract_pdf_text.py`：没有 PDF skill 时的本地提取辅助脚本
- `agents/openai.yaml`：OpenAI/Codex 风格展示元数据
- `LICENSE`：许可文件
- `README.md`：面向公开发布的中英双语介绍

## English

`summarize-slides` turns lecture PDFs, exported slides, course handouts, OCR text, or page-by-page slide extracts into exam-oriented study materials.

The workflow is destination-neutral:

1. clarify the final output destination first
2. read the source while preserving page mapping
3. segment by lecture or topic
4. merge a Chinese-first, bilingual-term, page-cited study draft
5. deliver to the chosen target, such as local Markdown, Feishu/Lark Docx, PDF, IMA Copilot, or another knowledge base

It no longer requires a separate `pdf` skill, LaTeX, compiled PDF output, or Feishu/Lark publishing by default.

### Installation

Tell your agent:

```text
Fetch and follow instructions from:
https://raw.githubusercontent.com/Li-Baichuan-James/summarize-slides-skill/main/INSTALL.md
```

### Quick Start

If no destination is specified, the agent should ask where to output the study material.

You can also specify the target directly:

```text
Summarize this lecture PDF into an exam-review study sheet and publish it as a Feishu/Lark document.
```

```text
Summarize Lectures 3 to 5, keep Chinese as the main language, retain English terms, and export as PDF.
```

```text
Summarize this deck and publish it to IMA Copilot.
```

### Deliverables

- working draft: `Summary - <source-stem>.md`
- final output: clarified by the user before work starts
- output folder: `Summary - <source-stem>` beside the source file
- writing style: Chinese-first, with important English terms in parentheses
- citations: page numbers or tight page ranges where extraction quality permits

### PDF Intake

The skill prefers native PDF readers or an installed `pdf` skill when available, but it can fall back to local tools such as `pdftotext`, Python PDF libraries, or `scripts/extract_pdf_text.py`.

### Publishing

Feishu/Lark, PDF, IMA Copilot, and other targets are destination-specific runtime capabilities. If publishing is blocked by missing tooling, authentication, permissions, or unknown import routes, the agent should report the blocker and keep the local import-ready artifact.
