---
version: 1
slug: "site"
primary_target: "site"
related_targets: []
---

# Surface: study site (landing + unit reader + revise + flashcards)

Scope: whole static site. Visitor mode: Read (landing is the guide's index, also Read).
Audience/job: RL 22AM72 students revising for the 18 Dec 2026 1 PM exam; open a unit, read one section at a time, find any topic, revise everything the night before.
Constraints: source content verbatim (except name/college line and leftover generator prompt); light only; impeccable scoped by user to type, spacing, subtle motion.

## Direction contract

THESIS: The course is a metro network. Each unit is a coloured line, each section a station; the reader always knows which station they are at and which is next. Refuses the docs-site default of an always-open sidebar tree and one endless scroll.

OWN-WORLD: Cool signage white ground (never cream), near-black ink, one line colour per unit (U1 blue, U2 green, U3 amber, U4 magenta, U5 violet) used only for route lines, station dots, line bullets and links. Barlow Semi Condensed signage voice for frame, headings and labels; Source Serif 4 reading face for the column. Rounded-square line bullets, 3px route strokes, hollow/filled/ringed station marks.

STORY: Reader picks a line on the network map, rides it station by station, sees progress fill along the route, and reaches the terminus with a punched ticket.

FIRST VIEWPORT: Landing: masthead title and exam countdown top-left, five lines drawn horizontally across the page as the network map with stations as dots (filled = done), each line labelled with its bullet and unit topic; Resume pill above the map; Revision Express line and Formula deck below. Unit page: slim top bar (home, line bullet, station n/N, search), collapsed route rail on left edge, calm 68ch column.

FORM: Metro route map / transit timetable, position 3 of 7 on the grounded list; seed:3a2ccc03851d75bd. Raises: from the emission-line rail, state shown by mark form (filled done, hollow unread, ringed current), never hue alone; from the cutting-bench rail, a persistent flag at the station where you stopped; from the WPA poster, one plain imperative per next-stop panel.

Signature interaction: the next-stop panel at the end of each section draws a route segment from the current station to the next as it enters view; the hidden index rail slides out as the full line map. Motion grammar: 150–300 ms, cubic-bezier(0.16,1,0.3,1), reduced-motion keeps opacity only.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
