// Builds the static site in /public from the study-guide HTML files in /source.
// Content is copied as-is; only the old sidebar, old styles and two personal/leftover lines are dropped.
import fs from 'node:fs';
import katex from 'katex';
import { STORY_INTRO, CHAPTERS, EPILOGUE } from './story.mjs';
import { VIDEOS } from './videos.mjs';

// ---------- videos ----------
const fmtT = (t) => `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`;
function vchip(v) {
  const meta = [v.by, v.t ? `starts at ${fmtT(v.t)}` : ''].filter(Boolean).join(' · ');
  return `<button class="vchip" type="button" data-yt="${v.id}" data-t="${v.t || 0}" data-title="${esc(v.title)}" data-by="${esc(v.by)}" aria-label="Play video: ${esc(v.title)}, ${esc(meta)}">
  <span class="vthumb"><img src="https://i.ytimg.com/vi/${v.id}/mqdefault.jpg" alt="" loading="lazy" decoding="async" width="320" height="180"><span class="vplay" aria-hidden="true"><svg viewBox="0 0 20 20"><path d="M7 5.5v9l7.5-4.5z"/></svg></span></span>
  <span class="vtext"><b>${esc(v.title)}</b><span class="vmeta">${esc(meta)}</span>${v.note ? `<span class="vnote">${esc(v.note)}</span>` : ''}</span>
</button>`;
}
const vblock = (list) => (list.length ? `<div class="vids" data-vids>${list.map(vchip).join('')}</div>` : '');
// Put each unit's videos right after the heading of the topic they explain.
function addVideos(u) {
  const mine = VIDEOS.filter((v) => v.unit === u.num);
  const used = new Set();
  for (const s of u.stops) {
    const $ = load(s.html, null, false);
    let n = 0;
    const byAnchor = new Map();
    for (const v of mine) for (const id of v.at) if ($(`[id="${id}"]`).length) { if (!byAnchor.has(id)) byAnchor.set(id, []); byAnchor.get(id).push(v); }
    for (const [id, list] of byAnchor) { $(`[id="${id}"]`).first().after(vblock(list)); n += list.length; list.forEach((v) => used.add(v)); }
    // The station's first heading may have been the anchor itself (ids live on the h2 of a station).
    if (n) { s.html = $.html(); s.videos = n; }
  }
  for (const v of mine) if (!used.has(v)) console.warn(`  ! video ${v.id} (unit ${v.unit} → ${v.at}) found no section`);
}
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { load } from 'cheerio';

const ROOT = path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, '$1'));
const SITE = path.join(ROOT, 'site');
const OUT = path.join(ROOT, 'public');

// Each subject is built the same way. RL keeps its original URLs (units at /unit-N/, home at /rl/);
// later subjects live under their own folder (/cns/unit-N/, home /cns/). S is the subject being built.
const SUBJECTS = [
  { key: 'rl', code: '22AM72', name: 'Reinforcement Learning', short: 'RL', lines: 'RL Lines', base: '', out: '', src: 'source', forecast: 'forecast',
    exam: '2026-12-18T13:00:00+05:30', examLabel: 'Fri 18 Dec, 1:00 PM', story: true, videos: true, bullet: 'RL',
    searchHint: 'Bellman, discount, recycling robot…',
    fcNote: 'Built from the MSE 1 and MSE 2 papers, the 2025 and 2026 papers and the question banks in your guide. It is a forecast to revise from, not part of your guide.',
    fcHow: '<div class="box fc-how"><p class="fc-why-label">How this faculty sets papers</p><ul><li><b>MSE 2 (19-11-2026) came word for word from the "Question bank (MSE-2)" in your guides.</b> All 16 of its questions are bank questions, taken from the early, shorter part of the bank.</li><li>MSE papers ask define / explain / illustrate (6 + 7 + 7 per unit in MSE 2). End-semester papers add an <b>analyze</b> question in the 12-mark slot (2026: 8 + 12).</li><li>So the bank questions not used yet, especially the analyze ones, are the strongest end-sem candidates. They are in the forecasts below and in the Quiz.</li></ul></div>' },
  { key: 'cns', code: '22AMG73', name: 'Cryptography and Network Security', short: 'CNS', lines: 'CNS Lines', base: '/cns', out: 'cns/', src: 'cns/source', forecast: 'cns/forecast',
    exam: '2026-12-21T13:00:00+05:30', examLabel: 'Mon 21 Dec, 1:00 PM', story: false, videos: false, bullet: 'CNS',
    searchHint: 'Playfair, RSA, SHA-512, IPsec…',
    fcNote: 'Built from the Jan 2026 end-semester paper and the question banks in your guide. It is a forecast to revise from, not part of your guide.',
    fcHow: '<div class="box fc-how"><p class="fc-why-label">How this paper is set</p><ul><li><b>One question per unit, with an OR choice.</b> The Jan 2026 paper: Units 1 and 2 = 8 + 6 + 6, Units 3 and 4 = 8 + 12, Unit 5 = 8 + 8 + 4.</li><li>In Units 1 and 2 the two 6-mark parts are numericals: Playfair, Vigenère, Hill, rail fence, RSA, Diffie–Hellman and AES. Units 3 and 4 put an <b>analyze</b> question with a diagram in the 12-mark slot.</li><li>Questions follow the official question banks closely, so the bank questions not asked yet are the strongest candidates. They are in the forecasts below and in the Quiz.</li></ul></div>' },
];
let S = SUBJECTS[0];
const UNIT_COUNT = 5;
const SPLIT_WORDS = 1200; // sections longer than this split at their sub-headings
const WPM = 200;

const LINES = {
  1: { color: '#1d5fd1', ink: '#1a53b8', tint: '#eef3fc' },
  2: { color: '#11845b', ink: '#0e7350', tint: '#ebf6f1' },
  3: { color: '#d08a06', ink: '#8f5a00', tint: '#fbf4e6' },
  4: { color: '#b4236f', ink: '#9e1f61', tint: '#f9edf3' },
  5: { color: '#6a43c9', ink: '#5b37b3', tint: '#f2eefb' },
};

// ---------- helpers ----------
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const squash = (s) => s.replace(/\s+/g, ' ').trim();
function rmrf(p) { fs.rmSync(p, { recursive: true, force: true }); }
function copyDir(a, b) {
  fs.mkdirSync(b, { recursive: true });
  for (const e of fs.readdirSync(a, { withFileTypes: true })) {
    const s = path.join(a, e.name), d = path.join(b, e.name);
    e.isDirectory() ? copyDir(s, d) : fs.copyFileSync(s, d);
  }
}
function write(rel, data) {
  const p = path.join(OUT, rel);
  fs.mkdirSync(path.dirname(p), { recursive: true });
  fs.writeFileSync(p, data);
}
const hash = (s) => crypto.createHash('sha1').update(s).digest('hex').slice(0, 10);

// Plain text of a fragment, without the duplicated MathML/visual KaTeX layers or SVG.
function plainText($, el) {
  const c = $(el).clone();
  c.find('.katex, svg, script, style').remove();
  return squash(c.text());
}
function mathlessText($, el) {
  const c = $(el).clone();
  c.find('.katex').replaceWith(' … ');
  c.find('svg').remove();
  return squash(c.text());
}

// ---------- parse one unit ----------
function parseUnit(file) {
  const raw = fs.readFileSync(file, 'utf8');
  const $ = load(raw);
  const num = Number((path.basename(file).match(/(\d+)/) || [])[1]);

  // KaTeX stylesheet (the second <style>); shared across units.
  let katexCss = '';
  $('style').each((_, s) => { const t = $(s).html(); if (/KaTeX/.test(t.slice(0, 200))) katexCss = t; });

  // Title from the hero h1: "Course · Unit N<br>Topic"
  const h1 = $('header.hero h1').first();
  const h1Parts = (h1.html() || '').split(/<br\s*\/?>/i).map((p) => squash(load(p).text()));
  const unitTitle = h1Parts[1] || h1Parts[0] || `Unit ${num}`;

  // Parts and short labels from the old table of contents.
  const partOf = {}, tocTitle = {};
  let part = 'Start';
  $('nav.toc details').children().each((_, el) => {
    const e = $(el);
    if (e.hasClass('grp')) part = squash(e.text()).replace(/^Part\s+([A-Z])\s*·\s*/, 'Part $1 · ');
    else if (el.tagName === 'a') {
      const id = (e.attr('href') || '').replace('#', '');
      tocTitle[id] = squash(e.text());
      if (!e.hasClass('l2')) partOf[id] = part;
    }
  });

  // --- Removals confirmed by the user (personal details, leftover generator prompt) ---
  $('main p').each((_, p) => {
    const e = $(p);
    const h = e.html();
    if (e.hasClass('small') && /Next:\s*say|Built for/i.test(e.text())) { e.remove(); return; }
    if (/<b>[^<]*<\/b>\s*\([^)]*\)/.test(h) && e.closest('header.hero').length) {
      e.html(h.replace(/\s*for\s*<b>[^<]*<\/b>\s*\([^)]*\)/, ''));
    }
  });
  // Grok's one-off inline spacing on headings, badges and paragraphs (presentation only).
  $('main').find('h1,h2,h3,h4,span.src,p').each((_, el) => { if (!$(el).closest('.katex, svg').length) $(el).removeAttr('style'); });

  // The guides link to each other by their download names (RL_Unit5_Study_Guide.html#which); point those at the site's pages.
  $('main a[href^="RL_Unit"]').each((_, a) => {
    const m = ($(a).attr('href') || '').match(/^RL_Unit(\d)_Study_Guide\.html(#.*)?$/);
    if (m) $(a).attr('href', `${S.base}/unit-${m[1]}/${m[2] || ''}`);
  });

  // --- Diagrams (markup only; every drawing and label stays as written) ---
  // Each diagram reuses ids like "ar" for its arrowheads. Once sections become separate pages, a reference
  // can resolve to a copy inside a hidden section and the arrowheads vanish, so give each diagram its own ids.
  // Some diagrams also borrow an arrowhead defined in an earlier one; they get their own copy.
  const firstDef = {};
  $('main svg [id]').each((_, e) => { const id = $(e).attr('id'); if (!firstDef[id] && !$(e).closest('.katex').length) firstDef[id] = $.html(e); });
  $('main svg').each((i, svg) => {
    const s = $(svg); if (s.closest('.katex').length) return;
    const own = new Set(s.find('[id]').map((_, e) => $(e).attr('id')).get());
    const borrowed = [...new Set([...$.html(s).matchAll(/url\(#([^)]+)\)/g)].map((m) => m[1]))].filter((id) => !own.has(id) && firstDef[id]);
    if (borrowed.length) s.prepend(`<defs>${borrowed.map((id) => firstDef[id]).join('')}</defs>`);
    const ids = s.find('[id]').map((_, e) => $(e).attr('id')).get();
    if (!ids.length) return;
    const pre = `u${num}d${i}-`;
    s.find('[id]').each((_, e) => $(e).attr('id', pre + $(e).attr('id')));
    s.find('*').each((_, e) => {
      for (const [k, v] of Object.entries(e.attribs || {})) {
        if (!v.includes('#')) continue;
        let nv = v;
        for (const id of ids) nv = nv.split(`url(#${id})`).join(`url(#${pre}${id})`).replace(new RegExp(`^#${id}$`), `#${pre}${id}`);
        if (nv !== v) $(e).attr(k, nv);
      }
    });
  });
  // Scale each diagram from its own drawing size, so label text reads at one size across the unit,
  // and let wide diagrams use more of the page than the reading column.
  $('main .fig').each((_, f) => {
    const fig = $(f), svg = fig.children('svg').first();
    const vb = (svg.attr('viewBox') || '').split(/[\s,]+/).map(Number);
    if (vb.length === 4 && vb[2] > 0) { fig.attr('style', `--vbw:${vb[2]};--vbh:${vb[3]}`); if (vb[2] >= 760) fig.addClass('fig-wide'); }
    const cap = fig.children('figcaption').first();
    if (cap.length) cap.html(cap.html().replace(/^(\s*)(Figure\s+\d+)/, '$1<b class="fig-no">$2</b>'));
    fig.append('<button class="fig-zoom" type="button" aria-label="Enlarge diagram"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 3h5v5M8 17H3v-5M17 3l-6 6M3 17l6-6"/></svg></button>');
  });

  // --- Sections ---
  const sections = [];
  let cur = null;
  const hero = [];
  $('main').children().each((_, el) => {
    const e = $(el);
    if (e.is('h2.sec') || el.tagName === 'h2') {
      const h2Text = squash(e.text());
      cur = { id: e.attr('id') || `s${sections.length}`, title: h2Text.length <= 46 ? h2Text : (tocTitle[e.attr('id')] || h2Text), h2Text, nodes: [el] };
      // Units 2–5 head each part with its own section ("Part E · Exam-oriented revision") that the old
      // table of contents doesn't list, so match it to its part by letter.
      const letter = h2Text.match(/^Part\s+([A-Z])\b/);
      const named = letter && Object.values(partOf).find((p) => p.startsWith(`Part ${letter[1]} `));
      cur.part = partOf[cur.id] || named || (sections.at(-1)?.part ?? 'Start');
      sections.push(cur);
    } else if (!cur) hero.push(el);
    else cur.nodes.push(el);
  });

  const stops = [];
  // Reading length counts the maths too (via its MathML text), since formulas take time to read.
  const wordsOf = (nodes) => nodes.map((n) => { const c = $(n).clone(); c.find('.katex-html, svg').remove(); return squash(c.text()); }).join(' ').split(' ').filter(Boolean).length;
  const headingOf = (el) => {
    const e = $(el);
    if (/^h[2-4]$/.test(el.tagName)) return e;
    const h = e.children('h3, h4').first();
    return h.length ? h : null;
  };

  for (const sec of sections) {
    const words = wordsOf(sec.nodes);
    const isSplit = (el, i) => i > 0 && (el.tagName === 'h3' || $(el).children('h3').length > 0);
    const splitIdx = sec.nodes.map((el, i) => (isSplit(el, i) ? i : -1)).filter((i) => i >= 0);
    let chunks;
    if (words > SPLIT_WORDS && splitIdx.length >= 2) {
      chunks = [];
      // The preamble rides with the first chunk.
      const starts = [0, ...splitIdx.slice(1)];
      for (let k = 0; k < starts.length; k++) chunks.push(sec.nodes.slice(starts[k], starts[k + 1] ?? sec.nodes.length));
    } else chunks = [sec.nodes];

    chunks.forEach((nodes, k) => {
      const lead = k === 0 ? nodes.find((n, i) => i > 0 && isSplit(n, i)) || null : nodes[0];
      const head = lead ? headingOf(lead) : null;
      const label = head ? squash(head.text()) : sec.title;
      const id = k === 0 ? sec.id : ($(lead).attr('id') || (head && head.attr('id')) || `${sec.id}-${k}`);
      const w = wordsOf(nodes);
      let teaser = '';
      for (const n of nodes) {
        const ps = $(n).is('p') ? [n] : $(n).find('p').toArray();
        const p = ps.find((x) => !$(x).hasClass('small') && !$(x).find('.katex').length && plainText($, x).length > 50);
        if (p) { teaser = plainText($, p); break; }
      }
      if (teaser.length > 170) teaser = teaser.slice(0, 165).replace(/\s+\S*$/, '').replace(/[\s.,;:]+$/, '') + '…';
      const htmlParts = (k === 0 && sec === sections[0] ? hero : []).concat(nodes).map((n) => $.html(n));
      stops.push({
        id, parent: sec.id, part: sec.part,
        title: k === 0 ? sec.title : label,
        label: chunks.length > 1 ? label : sec.title,
        sub: chunks.length > 1, minutes: Math.max(1, Math.round(w / WPM)), words: w,
        teaser, html: htmlParts.join('\n'), nodes: (k === 0 && sec === sections[0] ? hero : []).concat(nodes),
      });
    });
  }

  // Search documents: one per heading/card block inside each stop.
  const docs = [];
  for (const st of stops) {
    let block = { a: null, t: st.title, x: [] };
    const flush = () => { const x = squash(block.x.join(' ')); if (x || block.a) docs.push({ u: num, s: st.id, a: block.a, t: block.t, x }); };
    for (const n of st.nodes) {
      const e = $(n);
      if (/^h[1-4]$/.test(n.tagName)) { flush(); block = { a: e.attr('id') || null, t: squash(e.text()), x: [] }; continue; }
      const own = e.attr('id') && !/^ar\d*$/.test(e.attr('id'));
      if (own || e.hasClass('card')) {
        flush();
        const h = e.find('h3, h4').first();
        const meta = e.find('.q .meta').first();
        docs.push({ u: num, s: st.id, a: e.attr('id') || null, t: squash((h.length ? h.text() : meta.text()) || st.title), x: plainText($, n) });
        block = { a: null, t: st.title, x: [] };
        continue;
      }
      block.x.push(plainText($, n));
    }
    flush();
  }

  // Stats for the completion ticket.
  const stats = {
    stations: stops.length,
    formulas: $('main .card[id^="F"]').length,
    numericals: $('main .card[id^="N"]').length,
    pyqs: $('main .q .meta').filter((_, m) => /^PYQ/i.test($(m).text())).length,
  };

  // Flashcards from formula cards: front = number + name, back = formula + clean shortcut.
  const cards = [];
  $('main .card[id^="F"]').each((_, c) => {
    const e = $(c);
    const h = e.children('h4').first().clone();
    const no = squash(h.find('.pill').text());
    h.find('.pill, .src').remove();
    const formula = e.find('.box.formula').first().clone();
    formula.find('.tag').remove();
    let shortcut = '';
    e.find('.box.mn').first().find('b').each((_, b) => {
      if (/Clean shortcut/i.test($(b).text())) {
        let html = '', node = b.next;
        while (node && !(node.type === 'tag' && node.name === 'br')) { html += $.html(node); node = node.next; }
        shortcut = html.replace(/^:\s*/, '').trim();
      }
    });
    cards.push({ id: e.attr('id'), no, name: squash(h.text()), formula: formula.html() || '', shortcut });
  });

  return { num, unitTitle, courseLine: h1Parts[0], stops, docs, stats, katexCss, cards, $ };
}

// ---------- exam forecast (written by Claude, kept apart from the guides) ----------
// forecast/unit-N.mjs holds 15 likely questions per unit with sources, reasoning and answers. Each unit gets them as its
// last chapter (three stations of five), and /forecast/ gathers all units on one printable page.
for (const sj of SUBJECTS) {
  sj.FORECAST = {};
  for (let n = 1; n <= UNIT_COUNT; n++) {
    const f = path.join(ROOT, sj.forecast, `unit-${n}.mjs`);
    if (fs.existsSync(f)) sj.FORECAST[n] = (await import(pathToFileURL(f).href)).default;
  }
}
const FC_PER_STOP = 5;

function fcQuestion(q, i, u, idp = '') {
  const no = i + 1;
  const tag = q.type === 'numerical' ? 'Numerical' : 'Theory';
  const from = q.from.map((s) => `<li>${esc(s)}</li>`).join('');
  let body;
  if (q.type === 'numerical') {
    body = `<p class="fc-ans-label">Solution, step by step</p><ol class="fc-steps">${q.steps.map((s) => `<li>${tex(s)}</li>`).join('')}</ol>
<p class="fc-final"><b>Answer</b> ${tex(q.answer)}</p>`;
  } else {
    const found = [...new Set((String(q.marks).match(/\d+/g) || []).map(Number).filter((m) => m >= 3 && m < 12))].sort((a, b) => a - b);
    const cuts = Array.isArray(q.cuts) ? q.cuts : found.length ? found : [6, 8];
    const items = q.points.map((p, j) => `<li>${tex(p)}</li>${cuts.includes(j + 1) ? `<li class="fc-cut" aria-hidden="true"><span>${j + 1} marks: stop here</span></li>` : ''}`).join('');
    body = `<p class="fc-ans-label">Answer in 12 points <span>${q.hint ? esc(q.hint) : `most important first: write as many points as the question has marks (${cuts.join(', ')} or 12)`}</span></p><ol class="fc-points">${items}</ol>`;
  }
  return `<article class="fc-q" id="${idp}fq${no}">
<div class="fc-top"><span class="fc-no">Question ${no}</span><span class="fc-marks">${esc(q.marks)} marks</span><span class="fc-type">${tag}</span>${q.notAsked ? '<span class="fc-na">Not asked yet</span>' : ''}</div>
<p class="fc-text">${tex(q.q)}</p>
<div class="fc-why"><p class="fc-why-label">${q.notAsked ? 'Why read it anyway' : 'Why this question'}</p><ul class="fc-from">${from}</ul><p>${tex(q.why)}</p></div>
${q.draw ? `<p class="fc-draw"><b>Draw</b> ${tex(q.draw)}</p>` : ''}
${body}
<p class="fc-see"><a href="${S.base}/unit-${u}/#${esc(q.see)}">Read this in your Unit ${u} guide</a></p>
</article>`;
}

function addForecast(u) {
  const f = S.FORECAST[u.num];
  if (!f) return;
  const qs = f.questions;
  const groups = [];
  for (let i = 0; i < qs.length; i += FC_PER_STOP) groups.push(i);
  groups.forEach((start, k) => {
    const end = Math.min(start + FC_PER_STOP, qs.length);
    const id = `forecast${k ? '-' + (k + 1) : ''}`;
    const label = end - start === 1 ? `Question ${end}` : `Questions ${start + 1}–${end}`;
    const intro = k === 0 ? `<h2 class="sec" id="forecast-top">Exam forecast · 15 likely questions</h2>
<div class="box fc-note"><p><b>Written by Claude, not from your guide.</b> ${esc(S.fcNote)}</p></div>
${S.fcHow}
<h3>The pattern in the papers</h3>
${tex(f.pattern)}` : qs.slice(start, end).every((q) => q.notAsked) ? `<h2 class="sec">Not asked yet · ${label}</h2>
<div class="box fc-note"><p><b>Read once, for safety.</b> No MSE or past paper has asked these topics yet, so they are less likely than the 15 above. They fill the gaps so that nothing in the syllabus surprises you.</p></div>` : `<h2 class="sec">Exam forecast · ${label}</h2>`;
    const html = `<div class="fc">${intro}
${qs.slice(start, end).map((q, j) => fcQuestion(q, start + j, u.num)).join('\n')}</div>`;
    const words = html.replace(/<[^>]+>/g, ' ').split(/\s+/).filter(Boolean).length;
    u.stops.push({
      id, parent: 'forecast', part: 'Part F · Exam forecast (by Claude)',
      title: k === 0 ? 'Exam forecast · 15 likely questions' : qs.slice(start, end).every((q) => q.notAsked) ? `Not asked yet · ${label}` : `Exam forecast · ${label}`,
      label, sub: true, minutes: Math.max(1, Math.round(words / WPM)), words,
      teaser: k === 0 ? 'The 15 questions most likely from this unit, with where each came from, why, and a 12-point answer.' : qs.slice(start, end).every((q) => q.notAsked) ? 'Not asked yet: topics no paper has asked so far, to read once for safety.' : `Forecast ${label.toLowerCase()} with answers.`,
      html, nodes: [], forecast: true,
    });
    qs.slice(start, end).forEach((q, j) => {
      const plain = (s) => load(`<p>${s}</p>`).text().replace(/\s+/g, ' ').trim();
      const x = [q.why, ...(q.points || q.steps || []), q.answer || ''].map(plain).join(' ');
      u.docs.push({ u: u.num, s: id, a: `fq${start + j + 1}`, t: `Forecast Q${start + j + 1}: ${plain(q.q).slice(0, 90)}`, x });
    });
  });
}

function forecastPage(units) {
  const list = units.filter((u) => S.FORECAST[u.num]);
  const katexCss = [...new Set(units.map((u) => `/assets/${u.katexFile}`))];
  const nav = list.map((u) => `<a href="#fc-unit-${u.num}" style="--line:${LINES[u.num].color}">${bullet(u.num)}<span>Unit ${u.num}</span></a>`).join('');
  const blocks = list.map((u) => {
    const f = S.FORECAST[u.num], L = LINES[u.num];
    return `<section class="rev-unit fc" id="fc-unit-${u.num}" style="--line:${L.color};--line-ink:${L.ink};--line-tint:${L.tint}">
<div class="rev-head">${bullet(u.num)}<h2>Unit ${u.num} · ${esc(u.unitTitle)}</h2><a class="rev-open" href="${S.base}/unit-${u.num}/#forecast">Open in the unit</a></div>
<h3>The pattern in the papers</h3>
${tex(f.pattern)}
${f.questions.map((q, i) => fcQuestion(q, i, u.num, `u${u.num}-`)).join('\n')}
</section>`;
  }).join('\n');
  return `${head({ title: `Exam forecast · ${S.short} ${S.code}`, desc: '15 likely questions per unit with sources, reasoning and 12-point answers.', css: katexCss })}
<body data-subject="${S.key}" class="page-revise page-forecast" style="--line:#16191f;--line-ink:#16191f;--line-tint:#f1f2f4">
<a class="skip" href="#main">Skip to content</a>
${topbar({})}
<main id="main" class="reader revise" tabindex="-1">
<header class="rev-mast"><h1>Exam forecast</h1><p>Fifteen likely questions for each unit: MSE 1, MSE 2 and past-paper questions first, then close variants. Each one says where it came from and why it is likely, and theory answers come in 12 points, most important first, with a line where to stop for the smaller mark values.</p>
<div class="box fc-note"><p><b>Written by Claude, not from your guide.</b> ${esc(S.fcNote)}</p></div>
${S.fcHow}
<div class="fs-actions"><button class="btn btn-know" type="button" onclick="print()"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 8V3h10v5M5 15H3V9h14v6h-2M6 12h8v5H6z"/></svg>Print or save as PDF</button></div>
<nav class="rev-nav" aria-label="Units">${nav}</nav></header>
${blocks}
</main>
<footer class="page-foot">${MADE}</footer>
${searchDialog()}
</body>
</html>`;
}

// ---------- quiz ----------
// Every question in a guide that has its answer after it, plus every formula card. Text and markup stay as written;
// only in-page links are pointed at the unit's page, and site controls (zoom buttons, video cards) are left out.
function quizItems(u) {
  const { $, num } = u;
  const items = [];
  const stationOf = (id) => u.stops.find((s) => s.html.includes(` id="${id}"`));
  const fix = (html) => {
    const w = load(`<div id="__w">${html}</div>`, null, false);
    w('.fig-zoom, .vids').remove();
    w('a[href^="#"]').each((_, a) => { const h = w(a).attr('href'); if (h.length > 1) w(a).attr('href', `${S.base}/unit-${num}/${h}`); });
    return w('#__w').html().trim();
  };
  const where = (el) => {
    let e = $(el);
    while (e.length && !e.attr('id')) e = e.parent();
    let id = e.attr('id');
    let st = id && stationOf(id);
    if (!st) { const h = $(el).closest('.card, div').prevAll('[id]').first(); id = h.attr('id'); st = id && stationOf(id); }
    return { id, st };
  };
  $('main .q').each((i, q) => {
    const rest = $(q).nextAll().not('.dup');
    if (!rest.length || squash(rest.text()).length <= 20) return; // a repeat that points to another answer
    const box = $(q).parent();
    const { id, st } = where(box);
    if (!st) { console.warn(`  ! quiz: no station for a question in unit ${num}`); return; }
    const title = box.children('h3, h4').first();
    const kind = squash($(q).find('.meta').text() || $(q).children().first().text());
    items.push({
      k: `u${num}q${items.length}`, u: num, type: 'q',
      src: kind.replace(/\s*·.*/, ''),
      q: fix($.html(q)),
      a: fix(rest.map((_, r) => $.html(r)).get().join('\n')),
      from: title.length ? squash(title.text()) : '',
      go: `${S.base}/unit-${num}/#${id === st.id ? st.id : id}`, station: st.title,
    });
  });
  for (const c of u.cards) {
    const st = stationOf(c.id);
    items.push({
      k: `u${num}${c.id}`, u: num, type: 'f', src: 'Formula', no: c.no, name: c.name,
      a: fix(`<div class="fb-formula">${c.formula}</div>${c.shortcut ? `<p class="fb-short"><b>Shortcut</b> ${c.shortcut}</p>` : ''}`),
      go: `${S.base}/unit-${num}/#${c.id}`, station: st ? st.title : '',
    });
  }
  return items;
}

function quizPage(units, counts) {
  const katex = [...new Set(units.map((u) => `/assets/${u.katexFile}`))];
  const chips = units.map((u) => `<label class="qz-chip" style="--line:${LINES[u.num].color}"><input type="checkbox" name="unit" value="${u.num}" checked>${bullet(u.num)}<span>${counts[u.num].q} questions · ${counts[u.num].f} formulas</span></label>`).join('');
  return `${head({ title: `Quiz · ${S.short} ${S.code}`, desc: 'Random questions and formulas from all five units. Miss one and it takes you to the section to read.', css: katex })}
<body data-subject="${S.key}" class="page-quiz" style="--line:#16191f;--line-ink:#16191f;--line-tint:#f1f2f4">
<a class="skip" href="#main">Skip to content</a>
${topbar({})}
<main id="main" class="reader quiz" tabindex="-1">
<header class="rev-mast qz-mast"><h1>Quiz</h1><p>One question at a time, picked at random from the units you choose. Answer it in your head or on paper first. Miss one and it comes back a few questions later, with a link to the section to read.</p></header>
<form class="qz-setup" id="qz-setup" aria-label="What to ask">
  <fieldset><legend>Units</legend><div class="qz-chips">${chips}</div></fieldset>
  <fieldset><legend>Ask</legend><div class="qz-chips">
    <label class="qz-chip"><input type="checkbox" name="type" value="q" checked><span>Exam questions and numericals</span></label>
    <label class="qz-chip"><input type="checkbox" name="type" value="f" checked><span>Formulas</span></label>
  </div></fieldset>
</form>
<div class="qz-score" id="qz-score" aria-live="polite"></div>
<section class="qz-card" id="qz-card" aria-live="polite"><p class="qz-loading">Loading questions…</p></section>
<p class="qz-keys" id="qz-keys"><kbd>H</kbd> formulas · <kbd>K</kbd> I know it · <kbd>D</kbd> don't know · <kbd>N</kbd> next</p>
<button class="qz-reset" id="qz-reset" type="button">Reset quiz history</button>
</main>
<footer class="page-foot">${MADE}</footer>
${searchDialog()}
<div class="toast" id="toast" role="status" aria-live="polite"></div>
</body>
</html>`;
}

// ---------- templates ----------
function head({ title, css = [], desc = '', unit }) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${esc(title)}</title>
<meta name="description" content="${esc(desc)}">
<meta name="theme-color" content="#ffffff">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icon-192.png">
<link rel="preload" href="/assets/fonts/BarlowSemiCondensed-normal-600-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/SourceSerif4-normal-400_700-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fonts.css">
${css.map((c) => `<link rel="stylesheet" href="${c}">`).join('\n')}
<link rel="stylesheet" href="/assets/site.css?v=${BUILD}">
<script src="/assets/app.js?v=${BUILD}" defer></script>
</head>`;
}

const ICONS = {
  search: '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5"/><path d="M12.6 12.6 17 17"/></svg>',
  link: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M8.5 11.5a3.5 3.5 0 0 0 5 0l2.5-2.5a3.5 3.5 0 0 0-5-5l-1 1"/><path d="M11.5 8.5a3.5 3.5 0 0 0-5 0L4 11a3.5 3.5 0 0 0 5 5l1-1"/></svg>',
  deck: '<svg viewBox="0 0 20 20" aria-hidden="true"><rect x="3" y="5" width="11" height="12" rx="2"/><path d="M6 3h9a2 2 0 0 1 2 2v10"/></svg>',
  map: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 6h5l4 8h5"/><circle cx="3" cy="6" r="1.6"/><circle cx="17" cy="14" r="1.6"/><path d="M3 14h4"/><circle cx="10" cy="10" r="1.6"/></svg>',
  close: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5 5 15"/></svg>',
  prev: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 4 6 10l6 6"/></svg>',
  next: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M8 4l6 6-6 6"/></svg>',
  flip: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 8a6 6 0 0 1 11-2M16 12a6 6 0 0 1-11 2"/><path d="M15 2v4h-4M5 18v-4h4"/></svg>',
};

function bullet(n, extra = '') {
  return `<span class="bullet" style="--line:${LINES[n].color}" ${extra}>${n}</span>`;
}

function topbar({ unit, stopsCount, subjects }) {
  if (subjects) return `<header class="topbar">
  <a class="tb-home" href="/" aria-label="All subjects">${ICONS.map}<span>Study Lines</span></a>
  <div class="tb-where"></div>
  <div class="tb-actions"></div>
</header>`;
  return `<header class="topbar">
  <a class="tb-home" href="/${S.key}/" aria-label="All ${S.name} units">${ICONS.map}<span>${S.lines}</span></a>
  ${unit ? `<div class="tb-where">${bullet(unit.num, `style="--line:${LINES[unit.num].color};view-transition-name:line-${unit.num}"`)}<div class="tb-text"><span class="tb-title">${esc(unit.unitTitle)}</span><span class="tb-meta" id="tb-meta">${stopsCount} stations</span></div></div>` : '<div class="tb-where"></div>'}
  <div class="tb-actions">
    ${unit ? `<button class="tb-btn" type="button" data-action="deck" aria-label="Formula flashcards" title="Formula flashcards">${ICONS.deck}<span class="tb-label">Flashcards</span></button>
    <button class="tb-btn" type="button" data-action="copy" aria-label="Copy link to this section" title="Copy link to this section">${ICONS.link}<span class="tb-label">Copy link</span></button>` : ''}
    <a class="tb-btn tb-gh" href="https://github.com/anirudhaacharyap/Exam-Guide" target="_blank" rel="noopener" aria-label="Source code on GitHub" title="Source code on GitHub"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 .2a8 8 0 0 0-2.53 15.59c.4.07.55-.17.55-.38v-1.33c-2.23.48-2.7-1.07-2.7-1.07-.36-.93-.89-1.17-.89-1.17-.73-.5.05-.49.05-.49.8.06 1.23.83 1.23.83.72 1.22 1.87.87 2.33.67.07-.52.28-.87.5-1.07-1.78-.2-3.65-.89-3.65-3.96 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.22 2.2.82a7.6 7.6 0 0 1 4 0c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.28.82 2.15 0 3.08-1.87 3.76-3.66 3.96.29.25.54.73.54 1.48v2.2c0 .21.15.46.55.38A8 8 0 0 0 8 .2Z"/></svg><span class="tb-label">GitHub</span></a>
    <button class="tb-btn tb-exam" type="button" data-action="exam" aria-pressed="false" aria-label="Exam Mode" title="Exam Mode: show only what to study for the exam"><span class="tb-switch" aria-hidden="true"></span><span class="tb-label">Exam Mode</span></button>
    <button class="tb-btn tb-search" type="button" data-action="search" aria-label="Search all units">${ICONS.search}<span class="tb-label">Search</span><kbd>Ctrl K</kbd></button>
  </div>
  <div class="progress" aria-hidden="true"><span id="progress-bar"></span></div>
</header>`;
}

const searchDialog = () => `<dialog class="search" id="search" aria-label="Search">
  <div class="search-box">
    ${ICONS.search}
    <input id="search-input" type="search" placeholder="Search every unit: ${S.searchHint}" autocomplete="off" spellcheck="false" aria-controls="search-results">
    <button class="icon-btn" type="button" data-action="close-search" aria-label="Close search">${ICONS.close}</button>
  </div>
  <ol class="search-results" id="search-results" role="listbox"></ol>
  <p class="search-foot"><kbd>↑</kbd><kbd>↓</kbd> move · <kbd>Enter</kbd> open · <kbd>Esc</kbd> close</p>
</dialog>
<div class="toast" id="toast" role="status" aria-live="polite"></div>`;

// A small credit line at the foot of every page (outside the study content).
const MADE = '<p class="made">Every line on this map was laid with <span class="heart" aria-hidden="true">♥</span><span class="visually-hidden">love</span> by Anirudha and Claude</p>';

// Exam Mode keeps the concepts (Part A), the worked numericals (Part C), the forecast (Part F)
// and the short revision stations of Part E. It only hides stations; no text changes.
const EXAM_REVISE = new Set(['sheet', 'partE', 'defs', 'repeat', 'tested', 'mistakes', 'quick']);
function examStop({ id, part = '' }) {
  if (/^Part [ACF]\b/.test(part)) return true;
  if (/^Part E\b/.test(part)) return EXAM_REVISE.has(id);
  return false;
}

function unitPage(u, allUnits) {
  const line = LINES[u.num];
  const meta = u.stops.map(({ id, parent, part, title, label, sub, minutes, teaser, videos }) => ({ id, parent, part, title, label, sub, minutes, teaser, v: videos || 0, ex: examStop({ id, part }) ? 1 : 0 }));
  const data = { num: u.num, title: u.unitTitle, stats: u.stats, stops: meta, cards: u.cards };
  const articles = u.stops.map((s, i) => `<article class="stop" id="stop-${esc(s.id)}" data-stop="${esc(s.id)}"${i ? ' hidden' : ''}>
${s.html}
</article>`).join('\n');
  return `${head({ title: `Unit ${u.num} · ${u.unitTitle} · ${S.short} ${S.code}`, desc: `${S.name} Unit ${u.num}: ${u.unitTitle}. Study guide split into stations.`, css: [`/assets/${u.katexFile}`] })}
<body data-subject="${S.key}" class="page-unit" style="--line:${line.color};--line-ink:${line.ink};--line-tint:${line.tint}">
<a class="skip" href="#main">Skip to content</a>
${topbar({ unit: u, stopsCount: u.stops.length })}
<nav class="rail" id="rail" aria-label="Unit ${u.num} stations">
  <button class="rail-strip" type="button" id="rail-strip" aria-expanded="false" aria-controls="rail-panel" aria-label="Show all stations"><span class="rail-track" id="rail-track"></span></button>
  <div class="rail-panel" id="rail-panel"><div class="rail-head">${bullet(u.num)}<div><b>Unit ${u.num}</b><span id="rail-count"></span></div></div><ol class="rail-list" id="rail-list"></ol></div>
</nav>
<button class="mobile-index" type="button" id="mobile-index" aria-controls="rail-panel" aria-expanded="false"><span class="mi-dot"></span><span id="mobile-index-label">Stations</span></button>
<main id="main" class="reader" tabindex="-1">
${articles}
<nav class="nextstop" id="nextstop" aria-label="Next station"></nav>
</main>
<footer class="page-foot">${MADE}</footer>
<div class="peek" id="peek" role="dialog" aria-modal="false" hidden></div>
<div class="deck" id="deck" role="dialog" aria-modal="true" aria-label="Formula flashcards" hidden></div>
<div class="terminus" id="terminus" role="dialog" aria-modal="true" aria-label="Unit complete" hidden></div>
${searchDialog()}
<script type="application/json" id="unit-data">${JSON.stringify(data).replace(/</g, '\\u003c')}</script>
</body>
</html>`;
}

function landingPage(units) {
  const storyTotal = S.story ? CHAPTERS.reduce((a, c) => a + c.stops.length, 0) : 0;
  const storyDots = '<span class="route-fill"></span>' + CHAPTERS.map((c) => `<i class="st" data-ids="${c.stops.map((s) => s.id).join(' ')}" style="--line:${c.unit ? LINES[c.unit].color : '#16191f'}" title="${esc(c.title)}"></i>`).join('');
  const story = `<li class="line-row service story-row" style="--line:#16191f;--line-ink:#16191f;--line-tint:#eef0f3" data-story data-total="${storyTotal}">
  <a class="line-link" href="/story/">
    <div class="line-id"><span class="bullet">S</span><div><span class="line-name">The whole story <span class="start-here">Start here</span></span><span class="line-sub"><span data-done>0</span> of ${storyTotal} stops · Units 1 to 5 as one journey, about 45 min</span></div></div>
    <div class="route story-route" aria-hidden="true">${storyDots}</div>
  </a>
</li>`;
  const rows = [];
  for (let n = 1; n <= UNIT_COUNT; n++) {
    const u = units.find((x) => x.num === n);
    const line = LINES[n];
    if (!u) {
      rows.push(`<li class="line-row soon" style="--line:${line.color};--line-ink:${line.ink}">
  <div class="line-id"><span class="bullet-stack"><span class="unit-word">Unit</span>${bullet(n)}</span><div><span class="line-name">Unit ${n}</span><span class="line-sub">Opens when this unit's guide is added</span></div></div>
  <div class="route soon-route" aria-hidden="true"></div>
</li>`);
      continue;
    }
    // One dot per main section; the fill shows progress across every station.
    const groups = [];
    for (const s of u.stops) { const g = groups.at(-1); if (g && g.p === s.parent) g.ids.push(s.id); else groups.push({ p: s.parent, title: s.title, ids: [s.id] }); }
    const stations = '<span class="route-fill"></span>' + groups.map((g) => `<i class="st" data-ids="${esc(g.ids.join(' '))}" title="${esc(g.title)}"></i>`).join('');
    rows.push(`<li class="line-row" style="--line:${line.color};--line-ink:${line.ink};--line-tint:${line.tint}" data-unit="${n}" data-total="${u.stops.length}">
  <a class="line-link" href="${S.base}/unit-${n}/">
    <div class="line-id"><span class="bullet-stack"><span class="unit-word">Unit</span>${bullet(n, `style="--line:${line.color};view-transition-name:line-${n}"`)}</span><div><span class="line-name">${esc(u.unitTitle)}</span><span class="line-sub"><span data-done>0</span> of ${u.stops.length} stations · ${u.stats.formulas} formulas · ${u.stats.numericals} numericals</span><span class="ticket-stamp">Cleared</span></div></div>
    <div class="route" aria-hidden="true">${stations}</div>
  </a>
</li>`);
  }
  const decks = units.filter((u) => u.cards.length).map((u) => `<a class="deck-chip" href="${S.base}/unit-${u.num}/#deck" style="--line:${LINES[u.num].color}" aria-label="Unit ${u.num}: ${u.cards.length} cards">${bullet(u.num)}<span>${u.cards.length}</span></a>`).join('');
  const formulaCount = units.reduce((a, u) => a + u.cards.length, 0);
  const hasPrac = units.some((u) => u.stops.some((s) => s.parent === 'prac'));
  const arrow = '<svg class="tool-go" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5"/></svg>';
  const tool = (href, b, name, sub, attr = '') => `<li class="line-row service tool-row" style="--line:#16191f;--line-ink:#16191f;--line-tint:#eef0f3"${attr}>
  <a class="line-link" href="${href}"><div class="line-id"><span class="bullet">${b}</span><div><span class="line-name">${name}</span><span class="line-sub">${sub}</span></div></div>${arrow}</a>
</li>`;
  const tools = [
    Object.keys(S.FORECAST).length ? tool(`${S.base}/forecast/`, 'E', 'Exam forecast', '15 likely questions per unit, with why and 12-point answers') : '',
    tool(`${S.base}/quiz/`, 'Q', 'Quiz', 'Random questions and formulas from every unit. Miss one and it shows you where to read', ' data-quiz'),
    hasPrac ? tool(`${S.base}/practice/`, 'P', 'Practice line', 'Scenario, numerical and "pick the method" practice from every unit') : '',
    tool(`${S.base}/revise/`, 'R', 'Night-before express', 'Every unit\'s revision pages on one line'),
    tool(`${S.base}/formulas/`, 'F', 'Formula sheet', `All ${formulaCount} formulas on one page, ready to print`),
    `<li class="line-row service tool-row decks" style="--line:#16191f;--line-ink:#16191f">
  <div class="line-link"><div class="line-id"><span class="bullet deck-bullet">${ICONS.deck}</span><div><span class="line-name">Formula flashcards</span><span class="line-sub">Recall each formula, then flip to check</span></div></div>
  <div class="deck-chips" aria-label="Flashcards by unit">${decks}</div></div>
</li>`,
  ].filter(Boolean).join('\n');
  return `${head({ title: `${S.name} (${S.code}) · Study lines`, desc: `Unit-by-unit study guide for ${S.name} ${S.code}: concepts, formulas, solved numericals, past-paper questions and revision.` })}
<body data-subject="${S.key}" class="page-home">
<a class="skip" href="#main">Skip to content</a>
${topbar({})}
<main id="main" class="home" tabindex="-1">
  <section class="masthead">
    <div class="mast-title">
      <a class="mast-back" href="/"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 4 6 10l6 6"/></svg>All subjects</a>
      <h1>${S.name}</h1>
      <p class="mast-sub">${S.code} · five units, one station at a time</p>
    </div>
    <div class="countdown" id="countdown" data-exam="${S.exam}" hidden>
      <p class="cd-num" id="cd-num"></p>
      <p class="cd-label">to the exam · ${S.examLabel}</p>
    </div>
  </section>
  <a class="resume" id="resume" href="/${S.key}/" hidden><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 18V3h9l-2 3.5L14 10H5"/></svg><span><b>Resume</b> <span id="resume-text"></span></span></a>
  <div class="home-grid${S.story ? '' : ' no-story'}">
    <section class="hg-units" aria-labelledby="h-units"><h2 class="hg-label" id="h-units">Unit notes</h2>
      <ol class="network">
${rows.join('\n')}
      </ol>
    </section>
${S.story ? `    <section class="hg-story" aria-labelledby="h-story"><h2 class="hg-label" id="h-story">The big picture</h2>
      <ol class="network">
${story}
      </ol>
    </section>` : ''}
    <section class="hg-tools" aria-labelledby="h-tools"><h2 class="hg-label" id="h-tools">Practise and revise</h2>
      <ol class="network">
${tools}
      </ol>
    </section>
  </div>
  <p class="home-foot">Tips: <kbd>Ctrl K</kbd> searches everything · <kbd>←</kbd> <kbd>→</kbd> move between stations · works offline after your first visit<button class="install" id="install" type="button" hidden>Install app</button></p>
</main>
<footer class="page-foot">${MADE}</footer>
${searchDialog()}
</body>
</html>`;
}

// The front door: one line per subject.
function subjectsPage(built) {
  const rows = built.map(({ sj, units }) => {
    const total = units.reduce((a, u) => a + u.stops.length, 0);
    const dots = '<span class="route-fill"></span>' + units.map((u) => `<i class="st" data-unit="${u.num}" data-total="${u.stops.length}" style="--line:${LINES[u.num].color}" title="Unit ${u.num} · ${esc(u.unitTitle)}"></i>`).join('');
    return `    <li class="line-row subject-row" style="--line:#16191f;--line-ink:#16191f;--line-tint:#eef0f3" data-subject="${sj.key}" data-total="${total}">
      <a class="line-link" href="/${sj.key}/">
        <div class="line-id"><span class="bullet subject-bullet">${sj.bullet}</span><div><span class="line-name">${esc(sj.name)}</span><span class="line-sub">${sj.code} · ${units.length} units · <span data-done>0</span> of ${total} stations</span></div></div>
        <div class="route" aria-hidden="true">${dots}</div>
      </a>
    </li>`;
  }).join('\n');
  return `${head({ title: 'Study Lines · Subjects', desc: `Study guides, one subject at a time: ${built.map(({ sj }) => `${sj.name} (${sj.code})`).join(', ')}.` })}
<body data-subject="rl" class="page-subjects">
<a class="skip" href="#main">Skip to content</a>
${topbar({ subjects: true })}
<main id="main" class="home subjects" tabindex="-1">
  <section class="masthead">
    <div class="mast-title">
      <h1>Subjects</h1>
      <p class="mast-sub">Pick a subject. Each one is its own map of lines and stations.</p>
    </div>
  </section>
  <ol class="network subject-list">
${rows}
  </ol>
</main>
<footer class="page-foot">${MADE}</footer>
</body>
</html>`;
}

function revisePage(units) {
  const blocks = [];
  const nav = [];
  for (const u of units) {
    const st = u.stops.filter((s) => /revis/i.test(s.part) && !/source/i.test(s.title));
    if (!st.length) continue;
    // Prefix ids so units don't collide on one page.
    const html = st.map((s) => s.html).join('\n')
      .replace(/\sid="([^"]+)"/g, ` id="u${u.num}-$1"`)
      .replace(/url\(#([^)]+)\)/g, `url(#u${u.num}-$1)`)
      .replace(/href="#([^"]+)"/g, (m, id) => (st.some((s) => s.html.includes(` id="${id}"`)) ? `href="#u${u.num}-${id}"` : `href="${S.base}/unit-${u.num}/#${id}"`));
    nav.push(`<a href="#unit-${u.num}" style="--line:${LINES[u.num].color}">${bullet(u.num)}<span>${esc(u.unitTitle)}</span></a>`);
    blocks.push(`<section class="rev-unit" id="unit-${u.num}" style="--line:${LINES[u.num].color};--line-ink:${LINES[u.num].ink};--line-tint:${LINES[u.num].tint}" data-unit="${u.num}">
<div class="rev-head">${bullet(u.num)}<h2>Unit ${u.num} · ${esc(u.unitTitle)}</h2><a class="rev-open" href="${S.base}/unit-${u.num}/">Open the full unit</a></div>
${html}
</section>`);
  }
  const katex = [...new Set(units.map((u) => `/assets/${u.katexFile}`))];
  return `${head({ title: `Night-before express · ${S.short} ${S.code}`, desc: 'Every unit\'s revision section on one page.', css: katex })}
<body data-subject="${S.key}" class="page-revise" style="--line:#16191f;--line-ink:#16191f;--line-tint:#f1f2f4">
<a class="skip" href="#main">Skip to content</a>
${topbar({})}
<main id="main" class="reader revise" tabindex="-1">
<header class="rev-mast"><h1>Night-before express</h1><p>Part E of every unit on one line, word for word: formula sheets, definitions, repeated questions, common mistakes and the final checklists.</p><nav class="rev-nav" aria-label="Units">${nav.join('')}</nav></header>
${blocks.join('\n')}
</main>
<footer class="page-foot">${MADE}</footer>
${searchDialog()}
</body>
</html>`;
}

function tex(html) {
  return html
    .replace(/\$\$([\s\S]+?)\$\$/g, (_, t) => katex.renderToString(t, { displayMode: true, throwOnError: true }))
    .replace(/\$([^$]+?)\$/g, (_, t) => katex.renderToString(t, { throwOnError: true }));
}

function storyPage(units) {
  const total = CHAPTERS.reduce((a, c) => a + c.stops.length, 0);
  const unitTitle = (n) => units.find((u) => u.num === n)?.unitTitle || `Unit ${n}`;
  let k = 0;
  const chapters = CHAPTERS.map((c) => {
    const col = c.unit ? LINES[c.unit] : { color: '#16191f', ink: '#16191f', tint: '#eef0f3' };
    const head = c.unit
      ? `<div class="ch-head">${bullet(c.unit)}<div><h2>${esc(c.title)}</h2><p>${esc(c.sub)}</p></div><a class="ch-open" href="${S.base}/unit-${c.unit}/">Open Unit ${c.unit}</a></div>`
      : `<div class="ch-head"><span class="bullet">P</span><div><h2>${esc(c.title)}</h2><p>${esc(c.sub)}</p></div></div>`;
    const stops = c.stops.map((s) => {
      k++;
      const go = s.go.map(([u, id, label]) => `<a class="s-go-link" href="${S.base}/unit-${u}/#${id}" style="--line:${LINES[u].color}" title="Unit ${u}: ${esc(unitTitle(u))}">${bullet(u)}<span>${esc(label)}</span></a>`).join('');
      return `<li class="sstop" id="${s.id}" data-k="${k}">
  <h3><span class="sdot" aria-hidden="true"></span><span class="s-num">${k}</span>${esc(s.title)}</h3>
  <div class="s-body">${tex(s.body)}</div>
  <p class="s-key"><span class="s-key-tag">Remember</span>${tex(s.key)}</p>
  <p class="s-go"><span class="s-go-tag">Go deeper</span>${go}</p>
  ${vblock(VIDEOS.filter((v) => s.go.some(([gu, gid]) => gu === v.unit && v.at.includes(gid))).slice(0, 1))}
</li>`;
    }).join('\n');
    return `<li class="chapter" style="--line:${col.color};--line-ink:${col.ink};--line-tint:${col.tint}" data-unit="${c.unit}">
${head}
<ol class="ch-stops">
${stops}
</ol>
</li>`;
  }).join('\n');
  const rows = EPILOGUE.rows.map((r) => `<tr>${r.map((c, i) => (i ? `<td>${tex(c)}</td>` : `<th scope="row">${tex(c)}</th>`)).join('')}</tr>`).join('');
  const katexCss = units[0] ? [`/assets/${units[0].katexFile}`] : [];
  return `${head({ title: `The whole story · ${S.short} ${S.code}`, desc: 'Reinforcement Learning, Units 1 to 5, told as one story with links into every unit.', css: katexCss })}
<body data-subject="${S.key}" class="page-story" style="--line:#16191f;--line-ink:#16191f;--line-tint:#eef0f3">
<a class="skip" href="#main">Skip to content</a>
${topbar({})}
<div class="story-progress" aria-hidden="true"><span id="story-bar"></span></div>
<main id="main" class="reader story" tabindex="-1" data-total="${total}">
<header class="story-mast">
  <h1>The whole story</h1>
  <p class="story-lead">${STORY_INTRO}</p>
  <p class="story-meta"><span id="story-count">0</span> of ${total} stops read · about 45 minutes · your place is saved on this device</p>
  <a class="btn btn-know story-continue" id="story-continue" href="#" hidden>Continue from <span id="story-continue-title"></span></a>
</header>
<ol class="story-route-list">
${chapters}
</ol>
<section class="epilogue" id="epilogue">
  <h2>${esc(EPILOGUE.title)}</h2>
  <p>${EPILOGUE.lead}</p>
  <div class="tw"><table><thead><tr><th scope="col">Method</th><th scope="col">Learns towards</th><th scope="col">Needs</th><th scope="col">Character</th></tr></thead><tbody>${rows}</tbody></table></div>
  <p class="epi-next">Now go line by line: <a href="/unit-1/">start Unit 1</a>, drill scenario and numerical questions on the <a href="/practice/">Practice line</a>, or jump to the <a href="/revise/">Night-before express</a> if the exam is tomorrow.</p>
</section>
</main>
<footer class="page-foot">${MADE}</footer>
${searchDialog()}
</body>
</html>`;
}

function practicePage(units) {
  const blocks = [], nav = [];
  for (const u of units) {
    const st = u.stops.filter((s) => s.parent === 'prac' || s.parent === 'which');
    if (!st.length) continue;
    const html = st.map((s) => s.html).join('\n')
      .replace(/\sid="([^"]+)"/g, ` id="u${u.num}-$1"`)
      .replace(/url\(#([^)]+)\)/g, `url(#u${u.num}-$1)`)
      .replace(/href="#([^"]+)"/g, (m, id) => (st.some((s) => s.html.includes(` id="${id}"`)) ? `href="#u${u.num}-${id}"` : `href="${S.base}/unit-${u.num}/#${id}"`));
    nav.push(`<a href="#unit-${u.num}" style="--line:${LINES[u.num].color}">${bullet(u.num)}<span>${esc(u.unitTitle)}</span></a>`);
    blocks.push(`<section class="rev-unit" id="unit-${u.num}" style="--line:${LINES[u.num].color};--line-ink:${LINES[u.num].ink};--line-tint:${LINES[u.num].tint}" data-unit="${u.num}">
<div class="rev-head">${bullet(u.num)}<h2>Unit ${u.num} · ${esc(u.unitTitle)}</h2><a class="rev-open" href="${S.base}/unit-${u.num}/#prac">Open in the unit</a></div>
${html}
</section>`);
  }
  // A link to another unit's section that is also on this page stays on this page.
  const page = blocks.join('\n');
  const joined = page.replace(new RegExp(`href="${S.base}/unit-(\\d)/#([^"]+)"`, 'g'), (m, n, id) => (page.includes(` id="u${n}-${id}"`) ? `href="#u${n}-${id}"` : m));
  blocks.length = 0; blocks.push(joined);
  const katex = [...new Set(units.map((u) => `/assets/${u.katexFile}`))];
  return `${head({ title: `Practice line · ${S.short} ${S.code}`, desc: 'Every unit\'s MSE-style practice on one page: scenarios, numerical drills, symbolic templates and example banks.', css: katex })}
<body data-subject="${S.key}" class="page-revise page-practice" style="--line:#16191f;--line-ink:#16191f;--line-tint:#f1f2f4">
<a class="skip" href="#main">Skip to content</a>
${topbar({})}
<main id="main" class="reader revise" tabindex="-1">
<header class="rev-mast"><h1>Practice line</h1><p>The MSE-style practice from every unit on one line, word for word: scenario recipes, numerical and symbolic drills, "pick the method" questions and example banks. Questions can come from anywhere in the syllabus, so work through all five.</p><nav class="rev-nav" aria-label="Units">${nav.join('')}</nav></header>
${blocks.join('\n')}
</main>
<footer class="page-foot">${MADE}</footer>
${searchDialog()}
</body>
</html>`;
}

// ---------- formula sheet ----------
// Every formula card of every unit on one page: number, name, formula and clean shortcut (the same text the flashcards use).
function formulaSheetPage(units) {
  const katex = [...new Set(units.map((u) => `/assets/${u.katexFile}`))];
  const total = units.reduce((a, u) => a + u.cards.length, 0);
  const nav = units.filter((u) => u.cards.length).map((u) => `<a href="#fs-unit-${u.num}" style="--line:${LINES[u.num].color}">${bullet(u.num)}<span>${u.cards.length} formulas</span></a>`).join('');
  const blocks = units.filter((u) => u.cards.length).map((u) => {
    const L = LINES[u.num];
    const cards = u.cards.map((c) => `<article class="fs-card" id="fs-u${u.num}-${esc(c.id)}">
  <h3><span class="pill">${esc(c.no)}</span><span class="fs-name">${esc(c.name)}</span><a class="fs-open" href="${S.base}/unit-${u.num}/#${esc(c.id)}" aria-label="Open ${esc(c.no)} in Unit ${u.num}" title="Open in the unit"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M8 4h8v8M16 4 6 14"/></svg></a></h3>
  <div class="fb-formula">${c.formula}</div>
  ${c.shortcut ? `<p class="fb-short"><b>Shortcut</b> ${c.shortcut}</p>` : ''}
</article>`).join('\n');
    return `<section class="fs-unit" id="fs-unit-${u.num}" style="--line:${L.color};--line-ink:${L.ink};--line-tint:${L.tint}" data-unit="${u.num}">
<div class="rev-head">${bullet(u.num)}<h2>Unit ${u.num} · ${esc(u.unitTitle)}</h2></div>
<div class="fs-grid">
${cards}
</div>
</section>`;
  }).join('\n');
  return `${head({ title: `Formula sheet · ${S.short} ${S.code}`, desc: `All ${total} formulas from the five units on one page, with their shortcuts. Ready to print or save as PDF.`, css: katex })}
<body data-subject="${S.key}" class="page-formulas" style="--line:#16191f;--line-ink:#16191f;--line-tint:#f1f2f4">
<a class="skip" href="#main">Skip to content</a>
${topbar({})}
<main id="main" class="reader formulas" tabindex="-1">
<header class="rev-mast fs-mast"><h1>Formula sheet</h1><p>All ${total} formulas from the five units, with the shortcut for each. Print it or save it as a PDF for the morning of the exam.</p>
<div class="fs-actions"><button class="btn btn-know" type="button" id="fs-print"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 8V3h10v5M5 15H3V9h14v6h-2M6 12h8v5H6z"/></svg>Print or save as PDF</button><label class="fs-toggle"><input type="checkbox" id="fs-short" checked> Show shortcuts</label></div>
<nav class="rev-nav" aria-label="Units">${nav}</nav></header>
${blocks}
<p class="fs-print-foot">${S.short} ${S.code} formula sheet · from the ${S.lines} study guide</p>
</main>
<footer class="page-foot">${MADE}</footer>
${searchDialog()}
</body>
</html>`;
}

// ---------- build ----------
let BUILD = '';
function main() {
  const built = [];
  let hashSrc = '';
  for (const sj of SUBJECTS) {
    S = sj;
    const SRC = path.join(ROOT, sj.src);
    if (!fs.existsSync(SRC)) continue;
    const files = fs.readdirSync(SRC).filter((f) => /^unit-\d+\.html$/i.test(f)).sort((a, b) => parseInt(a.match(/\d+/)) - parseInt(b.match(/\d+/)));
    if (!files.length) continue;
    const units = files.map((f) => parseUnit(path.join(SRC, f)));
    if (sj.videos) units.forEach(addVideos);
    units.forEach(addForecast);
    hashSrc += files.map((f) => fs.readFileSync(path.join(SRC, f), 'utf8')).join('') + Object.keys(sj.FORECAST).map((n) => fs.readFileSync(path.join(ROOT, sj.forecast, `unit-${n}.mjs`), 'utf8')).join('');
    built.push({ sj, units });
  }
  BUILD = hash(hashSrc + fs.readFileSync(path.join(SITE, 'assets', 'site.css'), 'utf8') + fs.readFileSync(path.join(SITE, 'assets', 'app.js'), 'utf8') + fs.readFileSync(new URL(import.meta.url), 'utf8') + fs.readFileSync(new URL('./story.mjs', import.meta.url), 'utf8') + fs.readFileSync(new URL('./videos.mjs', import.meta.url), 'utf8'));

  rmrf(OUT);
  copyDir(SITE, OUT);

  for (const { sj, units } of built) {
    S = sj;
    const o = sj.out;
    for (const u of units) {
      const name = `katex-${hash(u.katexCss)}.css`;
      u.katexFile = name;
      if (!fs.existsSync(path.join(OUT, 'assets', name))) write(`assets/${name}`, u.katexCss);
      write(`${o}unit-${u.num}/index.html`, unitPage(u, units));
    }
    write(`${sj.key}/index.html`, landingPage(units));
    write(`${o}revise/index.html`, revisePage(units));
    if (sj.story) write(`${o}story/index.html`, storyPage(units));
    write(`${o}practice/index.html`, practicePage(units));
    write(`${o}formulas/index.html`, formulaSheetPage(units));
    if (Object.keys(sj.FORECAST).length) write(`${o}forecast/index.html`, forecastPage(units));
    const quiz = units.flatMap(quizItems);
    const counts = Object.fromEntries(units.map((u) => [u.num, { q: quiz.filter((x) => x.u === u.num && x.type === 'q').length, f: quiz.filter((x) => x.u === u.num && x.type === 'f').length }]));
    write(`${o}quiz/index.html`, quizPage(units, counts));
    write(`${o}quiz/items.json`, JSON.stringify(quiz));
    write(`${o}search-index.json`, JSON.stringify({
      units: units.map((u) => ({ n: u.num, t: u.unitTitle, s: Object.fromEntries(u.stops.map((s) => [s.id, s.title])) })),
      docs: units.flatMap((u) => u.docs),
    }));
    write(`${o}units.json`, JSON.stringify(units.map((u) => ({ n: u.num, t: u.unitTitle, stops: u.stops.map((s) => ({ id: s.id, title: s.title })) }))));
    console.log(`[${sj.short}] Quiz: ${quiz.filter((x) => x.type === 'q').length} questions, ${quiz.filter((x) => x.type === 'f').length} formulas`);
    for (const u of units) console.log(`[${sj.short}] Unit ${u.num}: ${u.unitTitle} — ${u.stops.length} stations, ${u.docs.length} search entries, ${u.cards.length} flashcards`);
  }
  S = SUBJECTS[0];
  write('index.html', subjectsPage(built));

  // Service worker precache list.
  const all = [];
  (function walk(d, rel = '') {
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
      const r = rel + '/' + e.name;
      if (e.isDirectory()) walk(path.join(d, e.name), r);
      else if (!/sw\.js$|\.png$/.test(r) || /icon-192/.test(r)) all.push(r.replace(/\/index\.html$/, '/'));
    }
  })(OUT);
  const swSrc = fs.readFileSync(path.join(OUT, 'sw.js'), 'utf8')
    .replace('__VERSION__', BUILD)
    .replace('__PRECACHE__', JSON.stringify(all.map((p) => (/\.(css|js)$/.test(p) && /site\.css|app\.js/.test(p) ? `${p}?v=${BUILD}` : p))));
  fs.writeFileSync(path.join(OUT, 'sw.js'), swSrc);
  console.log(`Built ${built.map(({ sj, units }) => `${sj.short}: ${units.length} unit(s)`).join(', ')} into public/ (build ${BUILD})`);
}
main();
