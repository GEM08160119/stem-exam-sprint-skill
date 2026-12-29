---
name: stem-exam-sprint
description: >-
  End-to-end zero-to-high-score final exam sprint coach for university STEM
  courses (e.g., Mechanics of Materials, Theoretical Mechanics, Electrical
  Engineering, Calculus, Linear Algebra). Use when the user asks to prepare for
  a university final exam, plan a sprint schedule, extract slides/workbooks or
  university MEOL online tests, generate eye-friendly LaTeX PDF study guides,
  solution manuals, visual topic cheatsheets, personal sprint notes, or mock
  exams, or run interactive chapter-by-chapter tutoring with handwritten photo
  grading. Supports full end-to-end orchestration or triggering any single
  module independently.
---

# University STEM Final Exam Sprint Coach (`stem-exam-sprint`)

## Overview

A battle-tested **zero-to-high-score final exam sprint workflow** for university STEM courses. It combines multi-source material synthesis, eye-friendly LaTeX PDF generation with automated visual QA, interactive Socratic tutoring with line-by-line handwritten photo grading, cross-session mistake tracking, and closed-book mock exams.

Supports both **full end-to-end orchestration (Modules 1 -> 6)** for a new course and **standalone invocation of any single module** (e.g., "only parse online tests", "generate a full workbook solution PDF", "start interactive tutoring on Chapter 4", or "create a visual cheatsheet for this hard topic").

## Dependencies

- **`cua-driver`** *(optional, for authenticated campus portals)*: When extracting online tests or resources behind university SSO login (such as Chinese university MEOL platforms), use `cua-driver` to operate the user's already-signed-in browser instead of hitting login walls in a sandboxed browser.
- **`uv`** *(optional)*: Preferred runner for helper scripts (`uv run`); both scripts in `scripts/` use Python 3 stdlib and can also be invoked directly with `python` / `python3`.

## Configurable Defaults（首次使用可一键自定义）

Before starting a new course, adopt sensible defaults and let the user override any of them on the fly:

1. **PDF Visual Identity & Author Badge**:
   - Eye-friendly soft-color card layout with **single-question cards kept intact on one page** (no mid-card splits);
   - Cover author box & left footer badge (default accent: Wisteria Purple `#8E74BC`, configurable to the user's name/handle, e.g., `Author: <Your Name>`).
2. **Workspace Isolation**:
   - Store LaTeX build sources, parsed JSON, preview grids, and `study_profile.md` inside a dedicated build directory (e.g., `./sprint_workspace/<course>_<artifact>/`);
   - Sync verified final `.pdf` and `.tex` deliverables into the user's active course folder.
3. **Tutoring Mode & Portal Privacy Boundary**:
   - Default to **Interactive Mastery Mode**: teach 1 core pattern -> assign 1-2 representative problems -> user uploads handwritten photo -> grade line-by-line & log real mistakes -> advance once mastered;
   - When parsing online tests, **strip historical student answers/scores by default** and keep only clean stems, original figures, official answers, step-by-step explanations, and exam-frequency tiers.
4. **Hard Quality Guardrails**:
   - **Plan before acting**: Present a concise execution plan before generating large documents or running batch captures;
   - **Chat math safety**: Never emit custom LaTeX macros (e.g., `\mm`, `\MPa`) in chat responses (prevents KaTeX parse errors); write physical units as plain text (`mm`, `kN`, `MPa`, `GPa`) or standard `\text{...}`;
   - **Zero-missing-glyph LaTeX**: Avoid raw Emoji, circled digits (`①②③④`), and backticks in `.tex` sources; always leave a space after `\enspace`.

## Quick Start（Module Routing）

Route any natural-language user request directly to the matching module(s):

- "Help me cram for my `<Course>` final in N days" -> **Full Pipeline (Modules 1 -> 6)**
- "Scrape & solve my university MEOL online tests into a PDF" -> **Module 2 + Module 3**
- "Turn these slides / workbook into a complete study guide / solution PDF" -> **Module 3**
- "Teach me Chapter X" / user uploads a handwritten solution photo -> **Module 4**
- "I totally don't understand this chapter" -> **Module 4 Anti-Stuck Visual Cheatsheet Off-Ramp**
- "Generate my personal final sprint cheat sheet & big-problem templates" -> **Module 5**
- "Give me a closed-book mock exam and grade my handwritten answers" -> **Module 6**

## Workflow（6 Modular Sprint Stages）

### Module 1: Diagnostic Intake & Cross-Session Study Profile

1. **5-Question Rapid Intake** (skip any item the user already provided):
   - Days remaining & competing exams;
   - Target score & honest baseline;
   - Exam format (closed-book / open-book) & exact in-scope / excluded chapters;
   - Preferred tutoring rhythm (default: Interactive Mastery Mode);
   - Available materials (slides, textbook, workbook, official sample exams, recordings, online test links).
2. **Material Inventory**: Anchor the whole sprint on **official sample papers + instructor-highlighted problems + high-weight calculation templates**.
3. **Initialize Cross-Session Learning Profile (`study_profile.md`)**:
   - Create or load `<workspace>/<course>_profile/study_profile.md` using [study_profile_template.md](./references/study_profile_template.md);
   - Update it continuously after every graded photo, completed chapter, deferred hard topic, or delivered PDF so context compaction or new sessions never lose personal weakness history.

### Module 2: Multi-Source Extraction & Campus Portal Capture（3-Tier Fallback）

1. **Tier 1 (Direct Local Read)**: Read PDFs, slides, workbooks, images, and transcripts directly.
2. **Tier 2 (Authenticated Campus Portal via Local Browser)**: For SSO-protected platforms like MEOL, follow [meol_capture_playbook.md](./references/meol_capture_playbook.md) using `cua-driver` on the user's already-logged-in browser (wait >=8.5s after each `Ctrl+S` complete-webpage save so iframes/images finish flushing to disk), then run `scripts/meol_parse.py` for mojibake-free parsing and figure extraction.
3. **Tier 3 (Graceful Manual Handoff)**: If a portal enforces CAPTCHAs, strict anti-bot gates, or uses an unfamiliar DOM, stop immediately and ask the user to manually save the web pages or export PDFs into `raw/`, then seamlessly take over parsing. Never attempt to bypass authentication or CAPTCHAs.

### Module 3: Eye-Friendly LaTeX PDF Production & Automated Visual QA

Applies to full sprint study guides, workbook solution manuals, and online-test solution collections:

1. **Subject-Adaptive Layout (No Rigid Lock-In)**: Pull reusable color palettes, author badges, and non-splitting `QCard` snippets from [latex_style_snippets.md](./references/latex_style_snippets.md), while freely selecting subject-appropriate packages (`tikz` for mechanics, `circuitikz` for circuits, `pgfplots` for calculus/probability, `mhchem` for chemistry).
2. **3-Tier Exam-Frequency Tagging & Errata Detection**:
   - Tag every problem as **High-Risk Must-Master** (red), **High-Frequency Objective** (amber), or **Foundation** (teal);
   - Visually inspect all extracted original figures (via contact sheets) to verify numbers, signs, and graphical options; explicitly flag misprints or disputed official keys.
3. **1-2 Page Proof-Sheet First (Mandatory for >15-page PDFs)**:
   - Compile a 1-2 page sample containing representative cards/figures and run `tex_build_check.py build` + `preview` to visually verify spacing, figure height, and zero overflow before batch-generating the full book.
4. **Final Zero-Error Gate & Delivery**:
   - Run `tex_build_check.py build` and verify `Overfull=0`, `MissingChar=0`, `Undefined=0`;
   - Run `preview` and **visually inspect every contact-sheet grid image**;
   - Run `deliver` to sync `.pdf` + `.tex` to the user's course folder.

### Module 4: Interactive Mastery Tutoring & Handwritten Photo Grading

1. **Core Loop**:
   - Explain 1 high-yield pattern with intuition and a short memory cue (tied to exam point weight);
   - Give 1-2 canonical problems with explicit unit-system & sign reminders;
   - Grade the user's handwritten photo **line by line**: validate correct structure first, pinpoint the exact line of error (unit conversion powers of 10, sign conventions, equilibrium terms, misread counts/geometry), and log the real mistake pattern into `study_profile.md`;
   - Advance immediately once the pattern clicks; assign 1 targeted drill if a core misconception remains.
2. **Anti-Stuck Visual Cheatsheet Off-Ramp**:
   - Triggered when the user misses the same concept twice or reports feeling completely lost;
   - Immediately offer two actions: (a) generate a dedicated 6-10 page **Visual Step-by-Step Topic Cheatsheet PDF** breaking the topic into mechanical recipes, and (b) flag the chapter in `study_profile.md` as "return later" so the user keeps momentum and secures all other high-yield chapters first.

### Module 5: Personalized Final Sprint Notes & Big-Problem Templates

Read the accumulated `study_profile.md` and distill a 6-10 page high-impact exam-eve handbook PDF containing:
- **Personal Mistake Redlist**: only mistakes this student actually made, paired with 3-second sanity checks;
- **One-Page Formula & Unit-System Matrix**;
- **1:1 High-Weight Calculation Problem Templates**: exact problem archetype -> fixed 4-5 step scoring recipe -> required equations -> partial-credit checkpoints.

### Module 6: Closed-Book Mock Exam & Point-by-Point Scoring（Optional Finale）

1. Mirror the target university's official sample exam structure (question types, total 100 points, chapter weights) to author a closed-book mock exam PDF;
2. User completes it under timed conditions and uploads handwritten photos;
3. Grade strictly by rubric partial-credit checkpoints, estimate exam score, and produce a "Final 2-Hour Patch List" synced back into `study_profile.md`.

## Utility Scripts

Both scripts live in `scripts/`, write structured reports to files (keeping stdout concise), and support cross-platform image stitching (**zero-dependency Windows `.NET System.Drawing`** on Windows; automatic **Pillow** fallback on macOS/Linux).

### 1. `scripts/tex_build_check.py`

- **Dual-pass XeLaTeX build & log audit**:
  ```bash
  python scripts/tex_build_check.py build \
    --tex "./sprint_workspace/course_notes/main.tex" \
    --output "./sprint_workspace/course_notes/build_report.json"
  ```
- **Render PDF pages & stitch visual QA contact sheets**:
  ```bash
  python scripts/tex_build_check.py preview \
    --pdf "./sprint_workspace/course_notes/main.pdf" \
    --output-dir "./sprint_workspace/course_notes/preview" \
    --cols 4 --rows 3 --dpi 130
  ```
- **Verified delivery sync (`.pdf` + `.tex`)**:
  ```bash
  python scripts/tex_build_check.py deliver \
    --tex "./sprint_workspace/course_notes/main.tex" \
    --pdf "./sprint_workspace/course_notes/main.pdf" \
    --dest-dir "./course_folder" \
    --basename "Course_Sprint_Guide" \
    --output "./sprint_workspace/course_notes/deliver_report.json"
  ```

### 2. `scripts/meol_parse.py`

- **Parse saved MEOL complete web pages (auto UTF-8/GB18030, strips personal answers/scores, rescues base64 & `.jsp` figures)**:
  ```bash
  python scripts/meol_parse.py parse \
    --raw-dir "./sprint_workspace/online_tests/raw" \
    --fig-dir "./sprint_workspace/online_tests/figs" \
    --output "./sprint_workspace/online_tests/parsed_tests.json"
  ```
- **Stitch extracted figures into labeled contact sheets for visual verification**:
  ```bash
  python scripts/meol_parse.py sheet \
    --fig-dir "./sprint_workspace/online_tests/figs" \
    --output-dir "./sprint_workspace/online_tests/sheets" \
    --per-sheet 8
  ```

## Common Mistakes

1. **Using custom LaTeX macros in chat replies** (e.g., `\mm`, `\kN`, `\MPa`) -> triggers KaTeX render errors; keep chat units plain text or `\text{...}`.
2. **Skipping visual contact-sheet inspection before delivering a PDF** -> misses broken cards, clipped figures, or awkward page breaks; always run `preview` and inspect grids visually.
3. **Including platform historical wrong answers in online-test guides** -> often reflects rushed/non-independent attempts rather than true mastery; strip student answers by default unless explicitly requested.
4. **Grinding endlessly on a single hard chapter** -> kills pre-exam momentum; use the Anti-Stuck Off-Ramp to generate a visual topic cheatsheet and secure the rest of the syllabus first.
