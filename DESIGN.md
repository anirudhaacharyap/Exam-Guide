---
name: RL Lines
description: A metro route map around a calm reading column. Each unit is a coloured line, each section a station.
colors:
  ink: "#15181d"
  ink-2: "#353b45"
  muted: "#5d6470"
  hairline: "#e4e7ec"
  hairline-strong: "#d2d7de"
  ground: "#f3f4f6"
  paper: "#ffffff"
  line-1-blue: "#1d5fd1"
  line-1-blue-ink: "#1a53b8"
  line-1-blue-tint: "#eef3fc"
  line-2-green: "#11845b"
  line-2-green-ink: "#0e7350"
  line-2-green-tint: "#ebf6f1"
  line-3-amber: "#d08a06"
  line-3-amber-ink: "#8f5a00"
  line-3-amber-tint: "#fbf4e6"
  line-4-magenta: "#b4236f"
  line-4-magenta-ink: "#9e1f61"
  line-4-magenta-tint: "#f9edf3"
  line-5-violet: "#6a43c9"
  line-5-violet-ink: "#5b37b3"
  line-5-violet-tint: "#f2eefb"
  service-black: "#16191f"
  amber-note: "#8f5a00"
  amber-note-tint: "#fdf6e9"
  green-note: "#1c6f49"
  green-note-tint: "#edf6f1"
  red-note: "#b42318"
  red-note-tint: "#fdf1f0"
  search-hit: "#ffe58a"
typography:
  display:
    fontFamily: "'Barlow Semi Condensed', 'Arial Narrow', system-ui, sans-serif"
    fontSize: "clamp(44px, 6.4vw, 80px)"
    fontWeight: 700
    lineHeight: 0.92
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "'Barlow Semi Condensed', 'Arial Narrow', system-ui, sans-serif"
    fontSize: "clamp(28px, 3.6vw, 38px)"
    fontWeight: 650
    lineHeight: 1.08
    letterSpacing: "-0.01em"
  title:
    fontFamily: "'Barlow Semi Condensed', 'Arial Narrow', system-ui, sans-serif"
    fontSize: "25px"
    fontWeight: 650
    lineHeight: 1.18
    letterSpacing: "-0.005em"
  body:
    fontFamily: "'Source Serif 4', Georgia, 'Times New Roman', serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.65
  label:
    fontFamily: "'Barlow Semi Condensed', 'Arial Narrow', system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.01em"
rounded:
  sm: "6px"
  md: "10px"
  lg: "14px"
  xl: "18px"
  pill: "999px"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "24px"
  s6: "32px"
  s7: "48px"
  s8: "64px"
  s9: "96px"
components:
  line-bullet:
    backgroundColor: "{colors.line-1-blue}"
    textColor: "{colors.paper}"
    typography: "{typography.label}"
    rounded: "8px"
    size: "28px"
  button-primary:
    backgroundColor: "{colors.line-1-blue}"
    textColor: "{colors.paper}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "0 24px"
    height: "46px"
  button-quiet:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.pill}"
    padding: "0 24px"
    height: "46px"
  button-know:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.pill}"
    height: "48px"
  topbar-search:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.muted}"
    rounded: "{rounded.md}"
    padding: "0 12px"
    height: "38px"
  card:
    backgroundColor: "{colors.paper}"
    rounded: "{rounded.lg}"
    padding: "24px"
  callout-box:
    backgroundColor: "{colors.ground}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "16px 24px"
  number-pill:
    backgroundColor: "{colors.line-1-blue}"
    textColor: "{colors.paper}"
    rounded: "7px"
    height: "24px"
  ref-chip:
    backgroundColor: "{colors.line-1-blue-tint}"
    textColor: "{colors.line-1-blue-ink}"
    rounded: "5px"
  network-panel:
    backgroundColor: "{colors.paper}"
    rounded: "{rounded.xl}"
  deck-chip:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    height: "36px"
---

# Design System: RL Lines

## Overview

**Creative North Star: "The Route Map"**

The course is a metro network. Each unit is a coloured line, each section a station, and the reader always knows which station they are at and which is next. The frame (top bar, rail, landing, buttons, labels) speaks in transit signage: condensed sans, rounded-square line bullets, 3 to 4px route strokes, stations drawn as hollow, filled or ringed dots. Inside that frame sits a calm, single reading column set in a book serif, so the dense study material stays quiet.

The ground is a cool signage white, never cream, with near-black ink. Colour is rationed: one line colour per unit, spent only on route strokes, station dots, line bullets, links, number pills and their tints. State is always carried by mark form (hollow = unread, filled = done, ringed = current, flagged = where you stopped), never by hue alone. Motion is subtle: 150 to 320ms on an expo-out curve, with reduced motion keeping opacity only.

The study content inside `.reader` is the user's fixed material. This system styles it and never rewrites it.

**Key Characteristics:**
- Two voices: Barlow Semi Condensed for signage (frame, headings, labels, numerals), Source Serif 4 for reading text.
- One line colour per unit, injected as `--line`, `--line-ink`, `--line-tint` on `body`, `.line-row` and `.rev-unit`.
- Mostly flat, bordered surfaces on white; shadows only on floating layers and the primary button.
- Light theme only. Static site, 4px spacing scale.
- Hidden-but-hinted index: a 30px left-edge rail on desktop, a bottom pill and sheet on phones.

## Colors

A cool white and near-black base, with five saturated line colours that each own one unit.

### Primary (the active line)
The primary colour is whichever unit line is in scope; the CSS reads it as `var(--line)`. Defaults to Line 1 blue.
- **Line 1 Blue** (#1d5fd1; ink #1a53b8, tint #eef3fc): Unit 1.
- **Line 2 Green** (#11845b; ink #0e7350, tint #ebf6f1): Unit 2.
- **Line 3 Amber** (#d08a06; ink #8f5a00, tint #fbf4e6): Unit 3. The bright amber is for strokes and fills; text on amber tint uses the darker ink.
- **Line 4 Magenta** (#b4236f; ink #9e1f61, tint #f9edf3): Unit 4.
- **Line 5 Violet** (#6a43c9; ink #5b37b3, tint #f2eefb): Unit 5.
- **Service Black** (#16191f): the Revision Express and Formula deck rows on the landing page and the revise page, which belong to no single unit.

Each line has three roles: the line colour itself (bullets, route strokes, station dots, primary button fill, progress bar), the ink (links and text on tint, darker for contrast), and the tint (chips, defined-term panels, active rail row, question panels).

### Neutral
- **Signage Ink** (#15181d): body and heading text, toast and Know button fill.
- **Ink 2** (#353b45): secondary text, quiet button text, table headers.
- **Muted Grey** (#5d6470): metadata, captions, list markers, labels.
- **Hairline** (#e4e7ec): standard 1px dividers and card borders.
- **Hairline Strong** (#d2d7de): input and chip borders, tear line, scrollbar thumb.
- **Platform Grey** (#f3f4f6): landing page ground, deck ground, quiet hover, neutral callouts.
- **Paper** (#ffffff): the reading column, top bar, panels, cards.

### Semantic notes (inside reading content)
- **Amber Note** (#8f5a00 on #fdf6e9): mnemonic and flag callouts.
- **Green Note** (#1c6f49 on #edf6f1): why and tip callouts, and the flashcard "short" label.
- **Red Note** (#b42318 on #fdf1f0): warning callouts, and the countdown inside the final 24 hours.
- **Highlight Yellow** (#ffe58a): search hit marks only.

### Named Rules
**The Line Colour Rule.** A unit's colour is used only for route strokes, station dots, line bullets, links, number pills, progress and their tints. Never for body text, page backgrounds or decoration.
**The Mark Before Hue Rule.** Progress and current position are shown by the form of the mark (hollow, filled, ringed, flagged) first; colour reinforces it and never carries it alone.

## Typography

**Display / Headline / Label Font:** Barlow Semi Condensed (with Arial Narrow, system-ui), weights 500, 600, 700, self-hosted woff2 with `font-display: swap`.
**Body Font:** Source Serif 4 (with Georgia, Times New Roman), variable 400 to 700, roman and italic, self-hosted.
**Mono:** system monospace stack, only for `code` and `.tex` inside content at 0.88em.

**Character:** A transit sign next to a printed book. The condensed sans is compact and legible at small sizes, which suits station names, counters and timetable numerals; the serif keeps long reading comfortable at 18px on a 1.65 line height.

### Hierarchy
- **Display** (700, clamp(44px, 6.4vw, 80px), 0.92, -0.02em): landing masthead title only.
- **H1** (700, clamp(34px, 5vw, 50px), 1.04, -0.012em): unit and section covers in the reader.
- **Headline / H2** (650, clamp(28px, 3.6vw, 38px), 1.08): section titles; `h2.sec` is preceded by a hollow station dot.
- **Title / H3** (650, 25px, 1.18, 22px on phones): sub-sections, with 48px above and 12px below.
- **H4** (650, 19.5px, 1.25): card and step headings.
- **Ticket and next-stop titles** (650 26px; 700 40px on the terminus ticket; 700 clamp(36px, 4.6vw, 54px) tabular numerals for the countdown).
- **Body** (Source Serif 4, 400, 18px, 1.65; 17px under 900px): reading text, `text-wrap: pretty`, column 46rem (about 68ch).
- **Lead** (serif 19px, Ink 2, 40em max): hero and revise intro paragraphs.
- **Label** (Barlow 600, 14 to 15px, +0.01em): top bar buttons, chips, metadata, with `font-variant-numeric: tabular-nums` for counts and times.
- **Small caps-style micro labels** (Barlow 700, 11 to 13px, +0.07 to +0.14em tracking, uppercase): callout tags, search group heads, rail part names and the ticket stamp.

### Named Rules
**The Two Voices Rule.** Sans for anything that navigates, labels or counts; serif for anything that is read as running text. Never set a heading in the serif or body paragraphs in the sans, except `.small` notes inside content.
**The Tabular Numerals Rule.** Counts, times, progress and countdown always use tabular numerals so they do not jitter.

## Layout

Two layouts share one frame. The landing page is a 1120px wide grid on Platform Grey: a two-column masthead (title left, countdown right-aligned) above the network map. The unit and revise pages are a single 46rem reading column centred on white (reader max width 46rem plus 2 x 32px padding), 48px top and 96px bottom padding, with 16px extra left padding from 1100px so the rail strip never touches text.

Navigation is a sticky 56px top bar (home, line bullet with title and "station n of N", search, actions) with a 2px line-coloured scroll progress at its bottom edge. The rail is a fixed 30px strip at the left edge showing the whole line as a thin route with station dots; it opens to a 340px panel listing parts and stations.

Spacing is a 4px scale (4, 8, 12, 16, 24, 32, 48, 64, 96). Headings take more space above than below. Cards and callouts use 24px and 16/24px padding. Landing line rows use 24/32px padding with a two-column grid: line identity (260 to 380px) beside the route.

Responsive: one breakpoint at 900px does the heavy lifting. Under it the top bar drops labels and title (keeps bullet and "n/N"), the rail becomes a bottom sheet (up to 78vh, 18px top corners, grip bar) opened by a fixed 46px "Stations" pill that tucks away on scroll down, the landing grid collapses to one column, and reader padding becomes 24px/16px with extra bottom room for the pill. At 640px wide SVG figures get a 600px minimum and a "swipe sideways" caption note. At 420px inline KaTeX scrolls horizontally and ticket stats go 2 columns. Touch targets are at least 44px (checklist rows, mobile pill, buttons).

Print hides the frame (top bar, rail, next stop, peek, deck, dialogs), shows every station, and removes the column cap.

## Elevation & Depth

Hybrid, mostly flat. Reading surfaces (cards, tables, figures, line rows) are flat white panels separated by 1px hairlines. Shadow appears only on layers that float above the page and on the primary button, so lift always means "this sits on top".

### Shadow Vocabulary
- **Floating layer** (`0 2px 6px rgba(21,24,29,.08), 0 24px 56px -16px rgba(21,24,29,.28)`): rail panel, peek popover and sheet, search dialog, terminus ticket.
- **Resting lift** (`0 1px 2px rgba(21,24,29,.06), 0 8px 24px -8px rgba(21,24,29,.14)`): flashcard faces, resume pill, mobile index pill.
- **Primary button** (`0 1px 2px rgba(0,0,0,.08), 0 6px 16px -6px rgba(21,24,29,.28)`).
- Scrims: rgba(21,24,29,.3) behind the mobile rail sheet, .32 with 2px blur behind search, .5 with 3px blur behind the terminus.

### Named Rules
**The Float Only Rule.** Shadows belong to layers that overlay the page. Panels inside the page get a hairline, not a shadow. All shadows are soft, offset downward and low in opacity.

## Shapes

Rounded-square and pill forms, with circles reserved for stations. Line bullets are rounded squares (8px at 28px; 11px at 40px) like a metro roundel sign. Primary actions, chips, search pills and toast are full pills (999px). Panels step through 6, 10, 14 and 18px radii: 10px for callouts, tables and figures, 14px for cards and popovers, 18px for the network panel, flashcard faces, ticket and bottom sheets. Stations are circles: hollow with a 3px line-coloured ring (unread), filled (done), ringed with a soft halo (current), with sub-stations drawn smaller. Route strokes are 3px (rail) or 4px (landing, next-stop), rounded at the ends.

A dashed outline marks "extra" and "coming soon" content (dashed callout border, dashed route for lines not yet shipped, dashed source badge).

## Components

### Line Bullet
The signature mark. A 28px rounded-square in the line colour with a white bold numeral. Scales to 20px (search groups), 24px (chips), 40px (landing rows). The Service variant is black, and the deck variant is white with a 2px black inset ring and an icon.

### Buttons
- **Shape:** full pill (999px), 46px high, 24px horizontal padding, Barlow 650 17px.
- **Primary:** line colour fill, white text, resting shadow; hover lifts 1px and the arrow nudges 2px right; active presses to scale .98.
- **Quiet:** transparent with a Hairline Strong border, Ink 2 text, Platform Grey hover.
- **Deck actions:** "Again" is paper with a border, "Know" is Ink with white text; both 48px; icon buttons are 46px circles.
- **Focus:** 2px line-colour outline with 2px offset, on every interactive element.

### Top Bar and Search
A white 56px bar with a bottom hairline. Search is a 38px, 10px-radius outlined button (min 168px) showing a muted label and a `kbd` hint. The search dialog is a 680px panel, 14px radius, 60px high borderless input at 19px, results grouped by unit with line bullets; the selected row gets a 3px inset bar in its unit's colour and hits are marked yellow.

### Callout Boxes (content)
Tinted panels with a 1px border mixed from the callout colour, 10px radius, and a small uppercase tag with a 9px station dot. Definition uses the line tint; mnemonic and flag use amber; why and tip use green; warn uses red; formula and example use neutral greys; extra uses a dashed paper panel. No thick side stripes.

### Cards, Tables, Figures (content)
Cards are white with a hairline and 14px radius. Tables sit in a bordered 10px-radius wrapper with a #f7f8fa header in Barlow 600, tabular numerals and vertical hairlines. Figures are bordered 10px panels holding the author's own SVG colours.

### Number Pill and Reference Chip
The pill (F1, N1) is a 24px high 7px-radius line-colour roundel with white 700 text. Inline references to a formula or numerical are small 5px-radius chips in line tint; hover or expanded flips them to a line fill with white text, and tapping opens the peek.

### Peek Popover / Sheet
A 460px popover (14px radius, floating shadow, 62vh max) anchored to the tapped chip, with a sticky head (pill, title, "Open" link, close) and a fade at the bottom when more content scrolls. On phones it becomes a bottom sheet with an 18px top radius, a grip bar and swipe-down to dismiss.

### Route Rail
Collapsed: a 30px strip with a 3px route at 28% line tint and 7px station dots (4px for sub-stations); vertical "Stations" label appears on hover or hint. Open: 340px panel with a continuous route down its left and the stations as links, done filled, current tinted and ringed.

### Next-Stop Panel (signature)
At the end of each station: a 4px route draws left to right from a filled "here" dot to a hollow "next" dot as it enters view (700ms), then the heading "Next stop: <title>", a serif teaser, a primary Continue button, a quiet back button and the reading time. The last station reads "End of the line" and offers "Clear Unit N".

### Network Map (landing)
A single bordered 18px panel of line rows separated by hairlines. Each row: bullet, line name, "n of N stations" beside a horizontal route whose fill scales to progress and whose dots follow the mark-before-hue states; the last visited station carries a ringed flag; cleared lines show a slightly rotated "Cleared" stamp. Lines not yet shipped show a dashed route. Hover tints the row with its line tint.

### Flashcards
A full-screen Platform Grey deck with a 640px stage; the card flips 180deg on Y (520ms), front shows the pill and name, back shows the formula in serif 28px with a short line. A 4px progress bar fills in the line colour. Cards leave left or right with a small tilt.

### Terminus Ticket
When every station is done, a 460px ticket on a dim blurred scrim: a line-colour head with white bullet, "Unit N cleared" in 40px, a rotated circular "All stations" punch stamp that scales in, a dashed tear line with notches, four tabular stats and action buttons. A short confetti burst in the five line colours plays unless reduced motion is on.

### Motion
Tokens: 150ms (fast), 220ms (base), 320ms (slow), curve `cubic-bezier(0.16, 1, 0.3, 1)`. Section entry slides up 10px and fades; page changes use the View Transitions API with the line bullet shared across pages; route fills use 700ms. Under `prefers-reduced-motion` transitions collapse to opacity and visibility only, route lines show filled, flips and slides become fades.

## Do's and Don'ts

### Do:
- **Do** set every unit-scoped surface through the three variables `--line`, `--line-ink` and `--line-tint`, so a new unit only needs a new triple.
- **Do** show state with mark form: hollow dot unread, filled done, ringed current, flagged where you stopped.
- **Do** use Barlow for navigation, labels, numerals and headings, and Source Serif 4 at 18px / 1.65 for reading text in a 46rem column.
- **Do** use the 4px spacing scale and the 6/10/14/18px radius ladder.
- **Do** keep motion between 150 and 320ms on the expo-out curve (route fills may run 700ms), and provide an opacity-only reduced-motion path.
- **Do** keep text on a line tint in the line's ink colour, and use the darker amber ink (#8f5a00) for any amber-line text.
- **Do** give every interactive element a 2px line-colour focus ring and at least 44px touch height on phones.

### Don't:
- **Don't** open with an always-visible sidebar tree or one endless scroll; sections are single stations, the index is a collapsed rail.
- **Don't** use a line colour for anything but route strokes, stations, bullets, links, pills, progress and their tints.
- **Don't** edit, reword or restructure the study content inside `.reader`; only restyle it.
- **Don't** use cream or warm paper grounds, a dark theme, or thick coloured side stripes on callouts.
- **Don't** let colour alone distinguish done from unread.
- **Don't** put shadows on in-page panels or use hard offset shadows.
- **Don't** use a serif for headings or labels, or the sans for running paragraphs.

### Not canonized (defects the build carries)
- Uppercase, widely tracked micro labels outside content callouts (`.map-head` above the network, `.tt-route` on the ticket, `.rl-part`, `.sr-group`) behave as eyebrows; they are present in the build but are not a rule for new surfaces.
- The ticket tear notches use a hard-coded #474a50 that approximates the dimmed scrim rather than a token.
- The confetti burst is one-off celebration, not a reusable motion pattern.
