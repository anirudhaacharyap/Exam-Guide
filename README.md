# RL Lines: Reinforcement Learning (22AM72) study guide

A static study site built from the unit study-guide HTML files. Each unit is a metro line, and each section is a station: one page at a time, a hidden route index on the left edge, and a "Next stop" panel at the end of every station. Clearing every station on a line punches your ticket.

## Add a unit

1. Save the unit's HTML file as `source/unit-N.html` (for example `source/unit-2.html`).
2. Run `npm run build`, then `npm run verify`. The verifier confirms every character, formula, diagram and table of the source made it into the site.
3. Commit and push. Vercel rebuilds automatically.

The landing page, search, flashcards, night-before page, Practice line, Quiz and Formula sheet all pick up the new unit by themselves.

## Run locally

```bash
npm install
npm run dev        # builds, then serves on http://localhost:4173
```

## Deploy on Vercel

1. Push this folder to a GitHub repository.
2. On vercel.com, choose **Add New → Project** and import the repository. `vercel.json` already sets the build (`npm run build`) and the output folder (`public`), so no settings need changing.
3. Deploy. Every later push redeploys.

## What's where

| Path | What it is |
|---|---|
| `/`, `/rl/`, `/cns/` (built) | `/` is the Subjects page, one row per subject. Subjects are listed in `SUBJECTS` at the top of `build.mjs` (names, exam date, source and forecast folders, URL base); the build runs once per subject with `S` set to it. Reinforcement Learning keeps its original URLs (home `/rl/`, units `/unit-N/`, tools `/quiz/`, `/revise/` …). Cryptography and Network Security lives under `/cns/` (`/cns/unit-N/`, `/cns/quiz/` …). Progress is kept per subject in localStorage (`rl:*`, `cns:*`). |
| `source/` | The original RL study guides. Never edited by the build. |
| `cns/draft/unit-N.html` → `cns/source/unit-N.html` | CNS guides, written by Claude from the faculty slides, question banks, the Jan 2026 paper and Stallings. Drafts use `$…$` maths; `node cns/tools/make-source.mjs N` renders the maths, checks the structure and writes the source the build reads. `cns/tools/uN_calc.py` recomputes every numerical; `cns/forecast/unit-N.mjs` is checked with `cd cns/forecast && node check.mjs N`. |
| `build.mjs` | Splits each guide into stations and writes the site into `public/` |
| `story.mjs` | The text of "The whole story" page (`/story/`): new writing, separate from the guides. Each stop links into a unit section by id. |
| `videos.mjs` | YouTube video for each topic: which unit section it sits under, start time, and a short caveat if any. Add or swap a video here and rebuild. |
| `forecast/unit-N.mjs` | Exam forecast written by Claude: 15 likely questions per unit (MSE 1 and past-paper questions first, then close variants), each with its sources, why it is likely, and a 12-point answer or a step-by-step numerical. Shown as the last chapter of each unit and on `/forecast/`; `node forecast/check.mjs N` checks a file. Not part of the guides, so verify leaves it out. |
| `/formulas/` (built) | The formula sheet: every formula card with its shortcut, two columns on screen and on paper; "Print or save as PDF" with a switch to leave the shortcuts out. |
| `/practice/`, `/quiz/` (built) | The Practice line gathers every unit's MSE-style practice and "Which method when". The Quiz asks every question in the guides that has an answer after it, plus every formula card, at random; missed ones come back a few questions later with a link to their section. Quiz data is `public/quiz/items.json`. |
| `site/assets/site.css` | All styling: type, spacing, colours, motion |
| `site/assets/app.js` | Station switching, route index, next stop, progress, unit clear, formula peek, flashcards, search, copy link, countdown |
| `site/sw.js`, `site/manifest.webmanifest` | Offline support and "install as app" |
| `scripts/verify.mjs` | Content-integrity check, including that every quiz question and answer matches its guide and every quiz link opens its section |

## What the build changes in your content

Only two things, both on purpose: it drops the author's name and college from the Unit 1 cover line, and the leftover "Next: say …" generator line at the end. Everything else is copied as it is. Progress, checklist ticks and flashcard state live in each reader's own browser.

## Keyboard

`Ctrl K` or `/` to search · `←` `→` to change station · in flashcards, `Space` flips, `G` means got it, `A` means again · `Esc` closes · in the quiz, `H` shows formulas, `K` I know it, `D` don't know, `Y` I had it, `M` I missed something, `N` next.
