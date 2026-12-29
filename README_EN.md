<div align="center">

# STEM Exam Sprint Skill (`stem-exam-sprint`)

**End-to-End Zero-to-High-Score Final Exam Sprint Agent Skill for University STEM Courses**

*From multi-source material synthesis, mojibake-free university MEOL online test parsing, and eye-friendly LaTeX PDF production with automated visual QA, to Socratic handwritten-photo grading, cross-session mistake tracking, and closed-book mock exams.*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Standard-Agent%20Skill-8E74BC.svg)](./skills/stem-exam-sprint/SKILL.md)
[![Cross-Platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-2E8B57.svg)](#4-installation--quick-start)

[简体中文](./README.md) | **English**

</div>

---

## 1. Real Output Showcase

Rendered directly from real LaTeX PDF deliverables produced during a 5-day zero-to-high-score *Mechanics of Materials* sprint (`XeLaTeX` dual-pass verified with `Overfull=0 / MissingChar=0 / Undefined=0`):

| Online Tests Full Solution (3-Tier Exam Tags) | Visual Step-by-Step Topic Cheatsheet (TikZ) | Personal Sprint Notes & Big-Problem Templates |
| :---: | :---: | :---: |
| <img src="./assets/demo_online_test_card.png" width="290" alt="Online Test Solution Cards"/> | <img src="./assets/demo_cheatsheet_visual.png" width="290" alt="Visual Topic Cheatsheet"/> | <img src="./assets/demo_sprint_note.png" width="290" alt="Personal Sprint Notes"/> |

---

## 2. Design Philosophy: Light Scripts + Flexible References

STEM subjects differ dramatically—mechanics relies on free-body and moment diagrams, circuits need `circuitikz`, calculus needs long derivations. This skill separates **subject-agnostic engineering drudgery** from **subject-specific pedagogy**:

- **2 lightweight, cross-platform CLI scripts** handle dual-pass `XeLaTeX` auditing, contact-sheet grid rendering, and mixed-encoding (`UTF-8`/`GB18030`) university MEOL HTML parsing with `base64`/`.jsp` figure rescue.
- **Modular reference guides** provide eye-friendly palettes, non-splitting card snippets, and domain package tips without locking you into a rigid subject template.
- **End-to-End OR Standalone**: Run the full 6-module sprint from scratch, or invoke any single module independently (e.g., parse online tests only, build a workbook solution manual, tutor Chapter 5, or generate a closed-book mock exam).

---

## 3. Six Modules & Five Field-Tested Optimizations

### Six Modular Stages

1. **Module 1 · Diagnostic Intake & Material Inventory**: Rapid 5-question intake (days left, closed/open-book scope, target score) anchored on official sample exams and instructor-marked focus problems.
2. **Module 2 · Multi-Source Extraction & Campus Portal Capture**: Direct local reads + mojibake-free MEOL online test parsing (strips personal historical attempts/scores by default) + clean 3-tier fallback.
3. **Module 3 · Eye-Friendly LaTeX PDF Production**: Generates sprint study guides, workbook full solutions, and online test guides with 3-tier exam-frequency badges and errata alerts.
4. **Module 4 · Interactive Mastery Tutoring & Handwritten Photo Grading**: Teach 1 core recipe -> assign 1-2 canonical problems -> grade handwritten photos line-by-line -> log verified mistake patterns -> advance upon mastery.
5. **Module 5 · Personalized Final Sprint Handbook**: Aggregates real personal mistakes from `study_profile.md` plus 1:1 high-weight calculation problem templates into a compact 6-10 page exam-eve handbook.
6. **Module 6 · Closed-Book Mock Exam & Rubric Scoring (Optional)**: Mirrors the university's official exam rubric, grades timed handwritten photos by partial-credit checkpoints, and outputs a final 2-hour patch list.

### Five Practical Optimizations

- **Cross-Session Study Profile (`study_profile.md`)**: Persists chapter progress and real mistake patterns across context compactions and new chats (see [sample profile](./examples/sample_study_profile.md)).
- **Proof-Sheet First (>15 pages)**: Compiles and visually inspects a 1-2 page sample before batch-generating long PDFs, preventing full-book rework.
- **Anti-Stuck Visual Cheatsheet Off-Ramp**: Automatically switches to a dedicated visual step-by-step cheatsheet PDF + optional "defer and return later" flag whenever a student gets stuck twice on a hard chapter.
- **3-Tier Portal Capture Fallback**: Local files -> authenticated local browser via `cua-driver` (respecting an 8.5-second async flush delay after `Ctrl+S`) -> graceful manual save handoff if CAPTCHAs/anti-bot gates appear.
- **Cross-Platform Visual QA Grids**: Zero third-party dependencies on Windows (uses built-in `.NET System.Drawing`), automatic Pillow fallback on macOS/Linux.

---

## 4. Installation & Quick Start

```bash
git clone https://github.com/<your-username>/stem-exam-sprint-skill.git
```

Copy `skills/stem-exam-sprint/` into your AI Agent's skills directory:

| AI Agent | Global Skills Path | Workspace-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/stem-exam-sprint/` | `.agents/skills/stem-exam-sprint/` |
| **Claude Code** | `~/.claude/skills/stem-exam-sprint/` | `.claude/skills/stem-exam-sprint/` |
| **Codex** | `~/.agents/skills/stem-exam-sprint/` | `.agents/skills/stem-exam-sprint/` |
| **Gemini CLI** | `~/.gemini/skills/stem-exam-sprint/` | `.gemini/skills/stem-exam-sprint/` |
| **OpenCode** | `~/.config/opencode/skills/stem-exam-sprint/` | `.opencode/skills/stem-exam-sprint/` |

### Prerequisites

- **Python 3.8+** (stdlib-only parsing; macOS/Linux image grid stitching uses `pip install pillow` or `uv run --with pillow`)
- **TeX Live / MiKTeX** (`xelatex` + `pdftoppm` on `PATH`)

---

## 5. CLI Helper Scripts

```bash
# 1) Dual-pass XeLaTeX build + zero-error log audit
python skills/stem-exam-sprint/scripts/tex_build_check.py build \
  --tex ./work/main.tex --output ./work/build_report.json

# 2) Render pages & stitch visual QA contact sheets
python skills/stem-exam-sprint/scripts/tex_build_check.py preview \
  --pdf ./work/main.pdf --output-dir ./work/preview --cols 4 --rows 3 --dpi 130

# 3) Verified delivery sync (.pdf + .tex)
python skills/stem-exam-sprint/scripts/tex_build_check.py deliver \
  --tex ./work/main.tex --pdf ./work/main.pdf \
  --dest-dir ./my_course --basename Course_Sprint_Guide \
  --output ./work/deliver_report.json

# 4) Parse saved university MEOL online test web pages
python skills/stem-exam-sprint/scripts/meol_parse.py parse \
  --raw-dir ./online_tests/raw --fig-dir ./online_tests/figs \
  --output ./online_tests/parsed_tests.json

# 5) Stitch extracted figures into labeled contact sheets
python skills/stem-exam-sprint/scripts/meol_parse.py sheet \
  --fig-dir ./online_tests/figs --output-dir ./online_tests/sheets --per-sheet 8
```

---

## 6. License & Attribution

- **Author**: **G.E.M.Tao**
- **License**: [MIT License](./LICENSE) — Stars, Forks, and PRs for additional campus platforms and STEM packages are warmly welcome!
