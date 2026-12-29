# University MEOL / Authenticated Portal Capture Playbook

## Scope

Applies to Chinese university online teaching platforms based on **MEOL** (e.g., `/meol/test/stuQtestResult.do?testId=...`, field-tested on Northwest A&F University's portal) or similar campus portals behind Single Sign-On (SSO).

## 3-Tier Capture & Fallback Ladder

1. **Avoid Unauthenticated Sandbox Loops**: A headless or sandboxed browser does not carry the user's campus SSO cookies. Do not attempt to bypass authentication or ask for credentials; instead ask the user to open the course page in their regular local browser (Edge/Chrome) where they are already logged in.
2. **Tier 2 — Local Browser Automation via `cua-driver`**:
   - Read the `cua-driver` skill guide first and always close sessions cleanly with `end_session`.
   - If profile-attached browser mode is unavailable, use the standard native UIA window route (`list_windows` -> `bring_to_front` -> `get_window_state(include_screenshot=true)`).
   - Collect all "View Result" URLs for the course's chapter tests.
   - **Critical Reliability Rules for Batch `Ctrl+S` ("Webpage, Complete")**:
     - Navigate to each test result page, wait until fully rendered, then trigger `Ctrl+S` (Save as type: "Webpage, Complete").
     - Retry `Ctrl+S` up to 3 times if the page is still settling (click neutral canvas area to focus first).
     - Save using clean ASCII filenames (e.g., `01_ch1.html`, `02_ch2.html`) inside `<workspace>/raw/`.
     - **8.5-Second Flush Rule**: A single MEOL test result page contains 15-25 embedded `ueditor/content.html` iframes plus figures. After clicking **Save**, Edge/Chrome flushes files asynchronously for 5-7 seconds. **Wait at least 8.5 seconds** before navigating to the next URL; navigating early aborts writing the main `.html` and leaves orphaned `*_files/` folders.
   - Verify every `<name>.html` and `<name>_files/` pair exists, then run `scripts/meol_parse.py parse` and `sheet`.
3. **Tier 3 — Graceful Manual Handoff**:
   - If the portal presents a CAPTCHA, session timeout, anti-bot challenge, or custom SPA DOM, immediately pause automation and ask the user to either complete verification in their browser or manually save each test page (`Ctrl+S` -> Webpage, Complete) into `<workspace>/raw/`. Once saved, `meol_parse.py` takes over cleanly.

## Privacy & Verification Rules

- **Strip Historical Student Answers by Default**: Discard `stuAnswer`, `stuWrongAnswer`, and personal score tables unless the user explicitly asks to audit their own attempts. Keep only clean stems, original figures, official answers, and exam-frequency annotations.
- **Visual Figure Audit**: Run `scripts/meol_parse.py sheet` to build labeled contact sheets and visually inspect every extracted figure before writing solutions—this reliably catches original portal typos and disputed keys.
