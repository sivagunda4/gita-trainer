# Bhagavad Gītā Sloka Assembly Trainer — Chapter Build & Fix Specification

Use this file as a standalone prompt/checklist when adding a new chapter (`chNN/`) or updating existing chapters so every chapter matches in layout, audio sync, text quality, and behavior.

> **Source of truth:** Always base edits on the **latest active repository files/zip explicitly provided in the current conversation**—never assume an older cached filename or version.

---

## 1. Repository & Branch Rules (`main` vs `feature`)

- **`main` branch (GitHub Pages target — web-only):**
  - Responsive web view for desktop, tablet, and mobile browsers.
  - **Do NOT** include PWA / app-install files on `main`: no `manifest.json`, no `sw.js`, no `icons/`, no `serviceWorker` registration, no `apple-touch-icon`, no `beforeinstallprompt`, and no "Install App" banners.
- **`feature` branch (optional, paused):**
  - Holds any PWA / mobile app-install setup separately from `main`.
- **Flat-root zip structure (when packaging for GitHub upload):**
  - Do **not** wrap files inside an extra outer folder. Put `index.html`, `README.md`, and `chNN/` folders directly at the zip root so GitHub Pages finds `/index.html` immediately.
  ```text
  index.html          # Chapter launcher (embedded once in Google Sites)
  README.md
  ch05/
    index.html
    audio.mp3
  ch06/
    index.html
    audio.mp3
  ch12/
    index.html
    audio.mp3
  chNN/               # New chapter folder
    index.html        # Lightweight HTML referencing ./audio.mp3
    audio.mp3         # Compressed mono 22050 Hz 40 kbps teacher recording
  ```
- **Launcher update:** Update the chapter card in root `index.html` to mark the new chapter `Available` and link to `./chNN/`. Update the remaining planned chapters label accordingly.

---

## 2. Audio Pipeline & Timestamps

- **Single audio source:** Use **only** the uploaded teacher MP3 recording.
  - No Web Speech API / TTS, no chimes, no voice selector, and no local file loader button.
- **Compression:** Convert teacher MP3 to mono, 22050 Hz, 40 kbps as `chNN/audio.mp3`:
  ```bash
  ffmpeg -y -i input.mp3 -ac 1 -ar 22050 -b:a 40k chNN/audio.mp3
  ```
- **Timestamp extraction:** Detect real line-level and quarter-level (`p1`–`p4`) timestamps via `ffmpeg` silence detection—never use estimated times:
  ```bash
  ffmpeg -i input.mp3 -af silencedetect=noise=-32dB:d=0.28 -f null - 2>&1 | grep "silence_"
  ```
  - Merge tiny mid-phrase breath splits (e.g., `~0.28–0.31s` gaps inside a single quarter).
  - Split any merged double-quarter segment (e.g., long compound lines `> 5.8s–6.5s` with no internal pause) cleanly at midpoint.
  - Verify consumed body segments equal: `3 (Opening) + speaker_intros + (num_slokas × 4 quarters)`.
  - Capture **Colophon** start/end timestamps separately (`l1Start`, `l1End`, `l2Start`, `l2End`).
- **Mobile audio playback attributes:**
  - `<audio id="teacherAudioEl" playsinline webkit-playsinline preload="metadata">`
  - Prime audio inside the user gesture handler (`if (audio.readyState === 0) audio.load();`).
- **Teacher audio player signature:**
  - Always call `playTeacherSegment(startSec, endSec, label, reps)` with **numeric** `startSec` and `endSec` (never pass string keys like `'full'`).

---

## 3. Text, Speakers & OCR Audit Rules

- **Opening & Colophon:** Include both **Opening Salutation** (`id: 'opening'`, `number: 0`) and **Ending Salutation / Colophon** (`id: 'colophon'`, `number: N + 1`) as playable and assemblable items.
- **Speakers folded inside Line 1:** Place speaker introductions (e.g., `అర్జున ఉవాచ` / `arjuna uvāca`, `శ్రీ భగవానువాచ` / `śrī bhagavānuvāca`) directly at the start of **Line 1** of their respective śloka—no separate speaker banners or standalone buttons.
- **Bilingual toggle:** **తెలుగు** and **English (IAST)**, grounded in the provided chapter PDFs/text.
- **Mandatory OCR & spelling audit before building:**
  - **Telugu checks:**
    - Zero `�` replacement characters.
    - Replace all OCR avagraha artifacts (`≥`, `౭`, `>` used as avagraha) with proper Telugu avagraha `ఽ` (or clean sandhi spelling matching existing chapters).
    - Check common retroflex/dental OCR swaps (`డ` vs `ద`, e.g., `న్డ్రియ` → `న్ద్రియ`).
    - Check dropped conjuncts, missing vowel signs, and garbled ligatures against the audio chanting and IAST text.
  - **English (IAST) checks:**
    - Strip stray OCR bars/symbols (`|`, `ļ`, `ł`, `ı`, stray spaces inside words, mismatched diacritics).
    - Verify diacritics (`ā, ī, ū, ṛ, ṁ, ḥ, ñ, ṅ, ṇ, ṭ, ḍ, ś, ṣ, ē, ō`).
    - Double-check speaker labels and Colophon text.

---

## 4. UI Modes & Required Features (All 4 Modes)

Top mode switcher: responsive `grid-cols-2 sm:grid-cols-4` with 4 modes:

1. **Learning Mode (`learn`)**
   - Hide the separate top **Teacher Audio** card and **Auto-play** toggle (keep Auto-play in **Sloka Assembler** only).
   - **Unified Play + Repeat (1×–20×):** Individual repeat counters for **Q1, Q2, Q3, Q4, ½ Line 1, ½ Line 2, and Full Śloka**, plus Speed slider and always-visible **■ Stop** controls.
   - **Display layout toggle:** **1 Whole**, **2 Halves**, or **4 Quarters** with live audio-text sync highlighting.
   - **Mahāprāṇa controls:** Counter badge, breakdown chips, and user-toggleable inline highlight.

2. **Sloka Assembler (`assemble`)**
   - Word-by-word assembly (Combined or Separate Line 1/Line 2 banks).
   - Top **Teacher Audio** controls and **Auto-play** toggle visible here.

3. **Match by Number (`match`)**
   - Fill-in-the-blank drag-and-drop / tap matching ślokas to numbered slots.
   - Custom **From / To** numeric range inputs (`1` to `CHAPTER_SLOKAS.length`) plus an **All** button (no fixed range buckets).
   - Include **Mahāprāṇa** counter and highlight toggle.

4. **Multi-Sloka Assembler (`multi`)**
   - User selects **1 to 5** ślokas to assemble together from **one single shared word bank**.
   - Controls: **Count (`1`–`5`)**, **Start #**, **Load Consecutive**, **Random Set**, **Next Set →**, **Listen: `1×`–`5×`** dropdown, **Shuffle Pool**, **Clear**, **Reveal**, and **Check All**.
   - Each śloka card has:
     - Its own **▶ Listen** (shows repeat count when `>1×`, e.g., `▶ Listen (3×)`) playing **that exact card's** `AUDIO_TIMESTAMPS.slokas[num]` (`l1Start` to `l2End`) and **■** stop button.
     - Live word count (`placed / total`), theme line, and status badge.
   - **Word manipulation (no forced reassembly):**
     - **Drag-to-reorder:** Drag any placed word onto another placed word (same or different card) to move it right to that index.
     - **Tap-to-swap (mobile-friendly):** Tap a placed word to highlight/select it, then tap another word to swap them (or tap a different card to move it there).
     - **Return to pool:** Tap the **`×`** button on any placed word chip to return it to the shared word bank.
   - **Auto-check & auto-play on completion:**
     - As soon as all slots of a card are filled in the **exact right order**, immediately highlight the card green with a **`✓ Correct`** badge and green chips, then **automatically play that śloka** `multiState.repeatCount` (`1×`–`5×`) times.
     - If all slots are filled with wrong order, highlight mismatches with a **`Check word order`** badge and do **not** auto-play.
   - Respect the **తెలుగు / English (IAST)** toggle (re-sync tiles cleanly when switching languages).

---

## 5. Chapter-Specific Values to Replace When Cloning a Template

Never leave hardcoded numbers or strings from a previous chapter:

- `<title>`, main header title, and Telugu chapter banner (`అధ్యాయము N • <name>`).
- Audio duration labels (`Teacher recording (MM:SS)` and Colophon tooltip range).
- All range input limits (`min="1" max="N"`, `value="N"`) and JS bounds — prefer `CHAPTER_SLOKAS.length` dynamically in JS validators (`applyCustomRange`, `multiState`, Match-by-Number).
- JS data blocks:
  - `AUDIO_TIMESTAMPS` (`opening`, `colophon`, `slokas`, `speakers`)
  - `PADA_TIMESTAMPS` (`"1"`..`"N"` each with `p1`–`p4`)
  - `ENGLISH_DATA` (`opening`, `colophon`, `slokas`)
  - `CHAPTER_SLOKAS` (`1`..`N`)
  - `OPENING_ITEM` (`number: 0`) and `COLOPHON_ITEM` (`number: N + 1`)

---

## 6. Mobile Web & Pre-Push Verification Checklist

- [ ] `<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />`
- [ ] No horizontal overflow and no nested scroll locks below `640px`.
- [ ] Minimum `42px` height touch targets on word tiles and controls.
- [ ] Sticky bottom **■ Stop** bar visible on mobile while audio plays.
- [ ] All inline `<script>` blocks pass `node --check`.
- [ ] Zero leftover text/names/counts from the template chapter.
- [ ] Zero PWA tags/files (`manifest.json`, `sw.js`, `serviceWorker`, `apple-touch-icon`, `beforeinstallprompt`) on `main`.
- [ ] Flat-root zip verified (`index.html`, `README.md`, `chNN/` at top level).
- [ ] After pushing to GitHub, wait for **Actions → `pages-build-deployment`** green checkmark and hard-refresh (`Ctrl + Shift + R` / `Cmd + Shift + R`).

---

## 7. Future Enhancements (Full-Gītā Exam Readiness, Progress Tracking & Recitation AI)

Planned upgrades to prepare for full 18-chapter (700-śloka) oral recitation while keeping `main` compatible with zero-backend GitHub Pages hosting:

### 7.1 Client-Side Progress & Weak-Spot Tracker (Zero Backend)
Because all chapters live on the same GitHub Pages origin, every `chNN/index.html` and the root launcher `index.html` share the same `localStorage` and `IndexedDB` namespace:
- **Unified Storage Schema (`gita_progress_v1`):** Track per-chapter, per-śloka metrics across all 18 chapters:
  - **Assembly & Recall Accuracy:** Attempts, first-try accuracy, and completion speed across *Assembler*, *Match by Number*, and *Multi-Sloka Assembler*.
  - **Phonetic & *Mahāprāṇa* Weak-Spot Flags:** Tag ślokas containing aspirated consonants (*mahāprāṇa*), sibilants (*śa / ṣa / sa*), or complex *sandhi* where mistakes occur so they surface in a "Needs Review" filter.
  - **Verse-to-Verse Bridge Strength:** Specifically track sequential transitions (`śloka N` ending → `śloka N+1` opening) in Multi-Sloka mode to prevent memory blanks during continuous oral recitation.
  - **Spaced Repetition (`nextReviewDate`):** Schedule weak ślokas for daily review while pushing mastered ślokas out to 3, 7, 14, and 30-day intervals.
- **Root Launcher Mastery Dashboard (`index.html`):** Read `gita_progress_v1` on the root page to render an 18-chapter completion heatmap, overall exam readiness percentage, and a **"Practice Weakest Ślokas"** quick-launch button.
- **JSON Export / Import Backup:** Add 1-click **Export Progress (`.json`)** and **Import Progress** controls in the root launcher so 700-śloka history is never lost on browser cache clears or device switches.

### 7.2 Mode 5: Blind Recitation & Teacher Audio Comparison (`recite`)
Add a 5th mode to each `chNN/index.html` (expanding top mode switcher to `grid-cols-2 sm:grid-cols-5`) designed specifically for oral exam simulation:
- **Progressive Text Hiding (Cloze Levels):**
  1. Full text (Telugu / IAST)
  2. First word / *pāda* prompt only
  3. Blind mode (displays only Chapter & Śloka number, e.g., `Ch 05 • Śloka 12`)
- **In-Browser Microphone Recording (`MediaRecorder` API):** Record continuous chanting across a selected verse range (`From`–`To`) with tap/spacebar markers to advance ślokas without touching the backend.
- **Instant Side-by-Side Comparison:** Toggle back-to-back between **Your Recording** and the teacher's exact `AUDIO_TIMESTAMPS.slokas[num]` slice (`l1Start`–`l2End`) to audit *swara* (pitch), *matra* (vowel duration), and *sandhi* pauses.
- **1-Tap Exam Self-Grading Rubric:**
  - `Smooth & Accurate` → Increases śloka mastery score.
  - `Hesitated / Forgot Bridge` → Flags verse transition for *Multi-Sloka* bridge drills.
  - `Pronunciation / Tempo Slip` → Flags śloka for `0.75x` slow-speed shadowing in Learning Mode.

### 7.3 Browser-Based Pitch & Pacing Overlay (Web Audio API)
- **Pitch Contour Visualization (`Pitchy`):** Extract fundamental frequency (`F0`) from the teacher's `./audio.mp3` segment and overlay the user's normalized pitch curve in real time to verify melodic fidelity regardless of vocal octave.
- **Pacing / *Matra* Variance Check:** Compare recorded duration (`userDuration`) against `l2End - l1Start` from `AUDIO_TIMESTAMPS` to flag rushing or dragging relative to the teacher's tempo.

### 7.4 Optional Cloud Sync & AI Pronunciation Backend (Post-Exam / Scale Phase)
Keep `main` 100% static until needed; add external services only if cross-device sync or automated Sanskrit phoneme scoring is desired:
- **Cross-Device Sync (Supabase):** Optional lightweight client SDK integration in `index.html` to sync `gita_progress_v1` across phone and laptop without running a custom server.
- **Automated Sanskrit Phoneme Grading (FastAPI + AI4Bharat IndicConformer / CREPE):** Serverless GPU endpoint (e.g., Modal or RunPod) that scores recorded *pāda* clips against expected IAST text to flag missed *visargas* (`ḥ`), *anusvāras* (`ṁ`), and *mahāprāṇa* aspiration errors automatically.
