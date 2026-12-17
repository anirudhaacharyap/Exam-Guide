// Checks one forecast file: shape, 15 questions, 12 points for theory, and that every bit of TeX renders.
// Usage: node forecast/check.mjs 3
import katex from 'katex';
const n = process.argv[2];
const { default: f } = await import(`./unit-${n}.mjs?${Date.now()}`);
const errs = [];
const tex = (s, where) => {
  if (typeof s !== 'string') { errs.push(`${where}: not a string`); return; }
  s.replace(/\$\$([\s\S]+?)\$\$/g, (_, t) => { try { katex.renderToString(t, { displayMode: true, throwOnError: true }); } catch (e) { errs.push(`${where}: ${e.message.slice(0, 120)}`); } return ''; })
   .replace(/\$([^$]+?)\$/g, (_, t) => { try { katex.renderToString(t, { throwOnError: true }); } catch (e) { errs.push(`${where}: ${e.message.slice(0, 120)}`); } return ''; });
};
if (f.unit !== Number(n)) errs.push('unit number mismatch');
tex(f.pattern, 'pattern');
const asked = (f.questions || []).filter((q) => !q.notAsked);
if (asked.length !== 15) errs.push(`expected 15 forecast questions, got ${asked.length}`);
if ((f.questions || []).findIndex((q) => q.notAsked) !== -1 && (f.questions || []).slice((f.questions || []).findIndex((q) => q.notAsked)).some((q) => !q.notAsked)) errs.push('not-asked questions must come last');
(f.questions || []).forEach((q, i) => {
  const w = `Q${i + 1}`;
  for (const k of ['q', 'marks', 'type', 'from', 'why', 'see']) if (q[k] == null) errs.push(`${w}: missing ${k}`);
  if (!['theory', 'numerical'].includes(q.type)) errs.push(`${w}: type must be theory or numerical`);
  tex(q.q, `${w}.q`); tex(q.why, `${w}.why`); if (q.draw) tex(q.draw, `${w}.draw`);
  if (!Array.isArray(q.from) || !q.from.length) errs.push(`${w}: from must be a non-empty array`);
  if (q.type === 'theory') {
    if (!Array.isArray(q.points) || q.points.length !== 12) errs.push(`${w}: theory needs exactly 12 points, got ${q.points?.length}`);
    (q.points || []).forEach((p, j) => tex(p, `${w}.points[${j}]`));
  } else {
    if (!Array.isArray(q.steps) || q.steps.length < 3) errs.push(`${w}: numerical needs steps`);
    (q.steps || []).forEach((p, j) => tex(p, `${w}.steps[${j}]`));
    tex(q.answer, `${w}.answer`);
  }
});
console.log(errs.length ? errs.join('\n') : `Unit ${n}: OK, ${asked.length} questions${f.questions.length > asked.length ? ` + ${f.questions.length - asked.length} not asked yet` : ''}`);
process.exit(errs.length ? 1 : 0);
