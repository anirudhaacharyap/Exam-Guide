"""Joins cns/draft/parts/unit-3-*.html into cns/draft/unit-3.html and inlines the SVG figures.
Placeholder in a part: {{fig:fig-id}}  (figures are numbered in order of appearance)."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import u3_figs
root = os.path.join(os.path.dirname(__file__), '..', 'draft')
parts = sorted(glob.glob(os.path.join(root, 'parts', 'unit-3-*.html')))
html = '\n'.join(open(p, encoding='utf-8').read() for p in parts)
n = [0]
seen = {}
def rep(m):
    fid = m.group(1)
    cap, svg = u3_figs.FIGS[fid]
    if fid in seen: raise SystemExit('figure placed twice: ' + fid)
    n[0] += 1; seen[fid] = n[0]
    return f'<div class="fig" id="{fid}">{svg}<figcaption>Figure {n[0]} · {cap}</figcaption></div>'
html = re.sub(r'\{\{fig:([\w-]+)\}\}', rep, html)
unused = set(u3_figs.FIGS) - set(seen)
if unused: print('unused figures:', sorted(unused))
open(os.path.join(root, 'unit-3.html'), 'w', encoding='utf-8').write(html)
print(f'{len(parts)} parts, {n[0]} figures, {len(html)//1024} KB')
