// Turns a CNS draft guide (cns/draft/unit-N.html, maths written as $inline$ and $$display$$) into the site's
// source format (cns/source/unit-N.html: KaTeX pre-rendered, KaTeX stylesheet embedded), and checks its structure.
// Usage: node cns/tools/make-source.mjs N      (from the repo root)
import fs from 'node:fs';
import path from 'node:path';
import katex from 'katex';
import { load } from 'cheerio';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, '$1')), '..', '..');
const n = process.argv[2];
const draftFile = path.join(ROOT, 'cns', 'draft', `unit-${n}.html`);
const outFile = path.join(ROOT, 'cns', 'source', `unit-${n}.html`);
const errs = [], warns = [];
let draft = fs.readFileSync(draftFile, 'utf8');

// ---- maths ----
const render = (t, display, where) => {
  try { return katex.renderToString(t.trim(), { displayMode: display, throwOnError: true, output: 'htmlAndMathml' }); }
  catch (e) { errs.push(`TeX error near "${where.slice(0, 60)}": ${e.message.slice(0, 140)}`); return `<code>${t}</code>`; }
};
draft = draft.replace(/\$\$([\s\S]+?)\$\$/g, (m, t) => `<span class="katex-display">${render(t, true, t).replace(/^<span class="katex-display">|<\/span>$/g, '')}</span>`);
draft = draft.replace(/\$([^$\n]+?)\$/g, (m, t) => render(t, false, t));
if (/(?<!\\)\$/.test(load(draft).text())) warns.push('a stray $ is left in the text (unbalanced maths delimiter?)');

// ---- structure ----
const $ = load(draft, null, false);
const need = ['nav.toc details', 'main', 'main header.hero h1', 'h2.sec#how', 'h2.sec#map', 'h2.sec#partA', 'h2.sec#partB', 'h2.sec#partC', 'h2.sec#partD', 'h2.sec#prac', 'h2.sec#partE', 'h2.sec#sources'];
for (const s of need) if (!$(s).length) errs.push(`missing ${s}`);
const h1 = $('main header.hero h1').html() || '';
if (!/<br\s*\/?>/i.test(h1)) errs.push('hero h1 must be "Cryptography and Network Security (22AMG73) · Unit N<br>Unit title"');
const ids = {};
$('[id]').each((_, e) => { if ($(e).closest('.katex, svg').length) return; const id = $(e).attr('id'); ids[id] = (ids[id] || 0) + 1; });
for (const [id, c] of Object.entries(ids)) if (c > 1) errs.push(`duplicate id "${id}" (${c}×)`);
$('a[href^="#"]').each((_, a) => { const id = $(a).attr('href').slice(1); if (id && !ids[id]) errs.push(`link to missing id #${id}`); });
$('main > *').each((_, e) => { if (!$(e).is('header.hero') && ['section', 'article'].includes(e.tagName)) errs.push(`<${e.tagName}> wrapper at top level: main's children must be flat (h2, h3, p, div …)`); });
$('.card[id^="F"]').each((_, c) => {
  const e = $(c), id = e.attr('id');
  if (!e.children('h4').first().find('.pill').length) errs.push(`${id}: needs <h4><span class="pill">${id}</span> Name …</h4> as first child`);
  if (!e.find('.box.formula').length) errs.push(`${id}: needs a .box.formula`);
  if (!/Clean shortcut/.test(e.find('.box.mn').text())) errs.push(`${id}: needs a .box.mn with "✅ <b>Clean shortcut:</b> …"`);
});
$('.card[id^="N"]').each((_, c) => {
  const e = $(c), id = e.attr('id');
  if (e.find('.step').length < 6) errs.push(`${id}: numerical needs the 6 .step blocks`);
  if (!e.find('.final').length) errs.push(`${id}: needs a .final answer`);
});
$('.q').each((_, q) => {
  const e = $(q);
  if (!e.children('.meta').length || !e.children('.wording').length) errs.push(`a .q block lacks .meta or .wording: "${e.text().slice(0, 60)}"`);
  const rest = e.nextAll().not('.dup');
  if (!rest.length && !e.nextAll('.dup').length) errs.push(`question has no answer after it: "${e.text().slice(0, 70)}"`);
});
$('.fig').each((_, f) => { if (!$(f).children('svg').length) errs.push('a .fig without a direct <svg> child'); else if (!$(f).children('svg').attr('viewBox')) errs.push('an svg without viewBox'); });
$('nav.toc a[href^="#"]').each((_, a) => { const id = $(a).attr('href').slice(1); if (!ids[id]) errs.push(`toc link to missing #${id}`); });

const counts = { sections: $('h2.sec').length, topics: $('h3').length, formulas: $('.card[id^="F"]').length, numericals: $('.card[id^="N"]').length, questions: $('.q').length, diagrams: $('.fig').length, maths: $('.katex').length };

// ---- write ----
const katexCss = fs.readFileSync(path.join(ROOT, 'node_modules', 'katex', 'dist', 'katex.min.css'), 'utf8');
const fontsDir = path.join(ROOT, 'node_modules', 'katex', 'dist', 'fonts');
const css = katexCss.replace(/url\(fonts\/([^)]+?\.woff2)\)\s*format\("woff2"\)(,\s*url\([^)]+\)\s*format\("[^"]+"\))*/g, (m, f) => `url(data:font/woff2;base64,${fs.readFileSync(path.join(fontsDir, f)).toString('base64')}) format("woff2")`);
const title = load(h1.split(/<br\s*\/?>/i)[1] || '').text().trim();
const doc = `<!DOCTYPE html><html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CNS 22AMG73 · Unit ${n} Study Guide · ${title}</title>
<style>/* guide styles are supplied by the site */</style>
<style>/* KaTeX (MIT), fonts embedded */
${css}</style>
</head>
<body>
<div class="layout">
${$.html()}
</div>
</body></html>`;
if (!errs.length) { fs.mkdirSync(path.dirname(outFile), { recursive: true }); fs.writeFileSync(outFile, doc); }
console.log(`Unit ${n}: ${Object.entries(counts).map(([k, v]) => `${v} ${k}`).join(', ')}`);
for (const w of warns) console.log(`  ! ${w}`);
if (errs.length) { console.log(errs.map((e) => `  ✗ ${e}`).join('\n')); console.log('  Not written: fix the errors above.'); process.exit(1); }
console.log(`  ✓ written ${path.relative(ROOT, outFile)}`);
