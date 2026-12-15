// Checks that every word, formula, diagram and table of each source unit made it into the built site.
// Usage: npm run verify   (after npm run build)
import fs from 'node:fs';
import { load } from 'cheerio';
const strip = (s) => s.replace(/\s+/g, '');
let failed = false;
for (const f of fs.readdirSync('source').filter((f) => /^unit-\d+\.html$/.test(f))) {
  const n = f.match(/\d+/)[0];
  const src = load(fs.readFileSync(`source/${f}`, 'utf8'));
  const out = load(fs.readFileSync(`public/unit-${n}/index.html`, 'utf8'));
  // Site controls added inside sections (diagram zoom buttons, video cards) are not study content.
  out('.fig-zoom, .vids').remove();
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
process.exit(failed ? 1 : 0);
