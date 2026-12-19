// Checks that every word, formula, diagram and table of each source unit made it into the built site.
// Usage: npm run verify   (after npm run build)
import fs from 'node:fs';
import { load } from 'cheerio';
const strip = (s) => s.replace(/\s+/g, '');
let failed = false;
// Each subject: its guides and where the build puts its pages.
for (const [NAME, SRC, PUB] of [['RL', 'source', 'public'], ['CNS', 'cns/source', 'public/cns']]) {
if (!fs.existsSync(SRC) || !fs.readdirSync(SRC).some((x) => /^unit-\d+\.html$/.test(x))) continue;
console.log(`— ${NAME}`);
for (const f of fs.readdirSync(SRC).filter((f) => /^unit-\d+\.html$/.test(f))) {
  const n = f.match(/\d+/)[0];
  const src = load(fs.readFileSync(`${SRC}/${f}`, 'utf8'));
  const out = load(fs.readFileSync(`${PUB}/unit-${n}/index.html`, 'utf8'));
  // Site controls added inside sections (diagram zoom buttons, video cards) are not study content.
  out('.fig-zoom, .vids').remove();
  // The exam forecast stations are Claude's writing, kept apart from the guide.
  out('article.stop').filter((_, e) => out(e).find('.fc').length > 0).remove();
  // The two removals the site makes on purpose: the author's name/college, and the leftover generator prompt.
  const removed = [];
  src('main header.hero p').each((_, p) => { const m = src(p).html().match(/\s*for\s*<b>[^<]*<\/b>\s*\([^)]*\)/); if (m) removed.push(load(m[0]).text()); });
  src('main p.small').each((_, p) => { if (/Next:\s*say|Built for/i.test(src(p).text())) removed.push(src(p).text()); });
  let a = strip(src('main').text());
  for (const r of removed) a = a.replace(strip(r), '');
  const b = strip(out('article.stop').map((_, e) => out(e).text()).get().join(''));
  const counts = ['.katex', 'svg', 'table', '.card', '.box', '.step', 'li', 'p'].map((s) => [s, src(`main ${s}`).length, out(`article ${s}`).filter((_, e) => !out(e).closest('.fig-zoom').length).length]);
  const pCount = counts.find(([s]) => s === 'p'); pCount[1] -= removed.filter((r) => /Next:|Built/.test(r)).length;
  const bad = counts.filter(([, x, y]) => x !== y);
  console.log(`Unit ${n}: ${counts.map(([s, x, y]) => `${s} ${x}→${y}`).join(', ')}`);
  console.log(`  removed on purpose: ${removed.map((r) => `“${r.trim()}”`).join(', ') || 'nothing'}`);
  if (a !== b || bad.length) {
    failed = true;
    let i = 0; while (i < a.length && a[i] === b[i]) i++;
    console.log(`  ✗ content differs near: …${a.slice(Math.max(0, i - 60), i + 60)}…\n    built: …${b.slice(Math.max(0, i - 60), i + 60)}…`);
  } else console.log('  ✓ every character of content is intact');
}
// Quiz: every question and answer matches its guide word for word, and every "Go to" link opens a real section.
if (fs.existsSync(`${PUB}/quiz/items.json`)) {
  const items = JSON.parse(fs.readFileSync(`${PUB}/quiz/items.json`, 'utf8'));
  const src = {}, pages = {};
  for (const n of [...new Set(items.map((x) => x.u))]) { src[n] = load(fs.readFileSync(`${SRC}/unit-${n}.html`, 'utf8')); pages[n] = fs.readFileSync(`${PUB}/unit-${n}/index.html`, 'utf8'); }
  const want = {};
  for (const n in src) {
    const $ = src[n];
    want[n] = { q: [], f: [] };
    $('main .q').each((_, q) => {
      const rest = $(q).nextAll().not('.dup');
      if (!rest.length || rest.text().replace(/\s+/g, ' ').trim().length <= 20) return;
      want[n].q.push(strip($(q).text()) + '|' + strip(rest.text()));
    });
  }
  let bad = 0, dead = 0;
  const qs = {};
  for (const x of items) {
    const id = x.go.split('#')[1];
    if (!pages[x.u].includes(`id="${id}"`)) { dead++; console.log(`  ✗ quiz link goes nowhere: ${x.go}`); }
    if (x.type !== 'q') continue;
    (qs[x.u] ||= []).push(strip(load(x.q).text()) + '|' + strip(load(x.a).text()));
  }
  for (const n in want) {
    const a = want[n].q, b = qs[n] || [];
    if (a.length !== b.length) { bad++; console.log(`  ✗ Unit ${n}: ${a.length} questions in the guide, ${b.length} in the quiz`); continue; }
    a.forEach((t, i) => { if (t !== b[i]) { bad++; console.log(`  ✗ Unit ${n} quiz question ${i + 1} differs from the guide`); } });
  }
  const f = items.filter((x) => x.type === 'f').length;
  console.log(`Quiz: ${items.length - f} questions + ${f} formulas`);
  if (bad || dead) failed = true; else console.log('  ✓ every question and answer matches its guide, and every "Go to" link opens its section');
}
// Formula sheet: every formula card of every unit, with the same formula and shortcut as the guide.
if (fs.existsSync(`${PUB}/formulas/index.html`)) {
  const sheet = load(fs.readFileSync(`${PUB}/formulas/index.html`, 'utf8'));
  let bad = 0, total = 0;
  for (const f of fs.readdirSync(SRC).filter((f) => /^unit-\d+\.html$/.test(f))) {
    const n = f.match(/\d+/)[0];
    const src = load(fs.readFileSync(`${SRC}/${f}`, 'utf8'));
    src('main .card[id^="F"]').each((_, c) => {
      total++;
      const id = src(c).attr('id');
      const out = sheet(`#fs-u${n}-${id}`);
      const want = src(c).find('.box.formula').first().clone(); want.find('.tag').remove();
      if (!out.length || strip(out.find('.fb-formula').text()) !== strip(want.text())) { bad++; console.log(`  ✗ formula sheet: Unit ${n} ${id} missing or different`); }
    });
  }
  console.log(`Formula sheet: ${sheet('.fs-card').length} of ${total} formulas`);
  if (bad || sheet('.fs-card').length !== total) failed = true; else console.log('  ✓ every formula is on the sheet exactly as in its guide');
}
}
process.exit(failed ? 1 : 0);
