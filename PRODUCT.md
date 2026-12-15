# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS/vanilla JS, no framework (proposed by Claude, accepted by the user). A local Node build script turns the source study-guide HTML files into site pages. Deployed from GitHub to Vercel as a static site with no build step on Vercel.

## Users

Primary: the author, a 7th-semester AI & ML engineering student preparing for the Reinforcement Learning (22AM72) semester-end exam on 18 December 2026, 1 PM. Secondary: classmates in the same course, who get the shared Vercel link. They read on phones and laptops, often in short sessions, and in the final days before the exam.

## Product Purpose

A study site for the five units of the RL course. Each unit's guide (concepts, formulas, solved numericals, answered PYQs, revision) is split into one section per page, so nobody faces one enormous scroll. Success: a student can open any unit from anywhere, find any topic quickly, track which sections they have finished, and revise everything the night before.

## Positioning

The content is the student's own exam-mapped guide, built from their college notes, Sutton & Barto, and past papers, with every numerical in six steps and every PYQ answered. The site's job is to make that dense material approachable without changing a word of it.

## Operating Context

Read on phones between classes and on laptops at a desk; revision bursts in the 3 days before the exam; offline use in the exam hall or with bad Wi-Fi. Links get passed around class chat groups.

## Capabilities and Constraints

- Content is fixed: the source HTML is correct and must not be edited. Exceptions confirmed by the user: remove the author's name/college line from the hero and the leftover generator prompt line at the end ("Next: say ...").
- Formulas are pre-rendered KaTeX; diagrams are inline SVG with their own hard-coded colours (light backgrounds).
- Light theme only (user decision).
- Features confirmed: landing page with 5 unit cards, top nav bar, one section per page with a pull to the next section, hidden-but-hinted section index, game-like unit completion, full-text search, resume where you left off, offline/installable (PWA), formula flashcards, formula/numerical reference peek, night-before revision page built from each unit's Part E, copy link to section, exam countdown (18 Dec 2026, 1 PM IST), reading time per section.
- Units 2–5 arrive later as HTML files of the same structure.

## Brand Commitments

User direction for impeccable: scope it to typography, spacing and subtle (not heavy) animation. Use a different font and style from the Grok original.

## Evidence on Hand

source/unit-1.html (Unit 1 guide). Units 2–5 pending. No logos or brand assets.

## Product Principles

1. The content is sacred; presentation serves it.
2. Small bites: one section at a time, always a clear next step.
3. Progress should feel earned and visible.
4. Works anywhere, including offline and on a phone.
5. Calm under exam pressure: subtle motion, nothing noisy.

## Accessibility & Inclusion

Respect prefers-reduced-motion; keyboard navigable; 44px touch targets on mobile.
