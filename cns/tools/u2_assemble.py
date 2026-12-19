"""Joins cns/draft/parts/unit-2-*.html (in name order), pastes the generated fragments from cns/draft/frags/
(<!--FRAG:name-->), numbers figures ('Figure @') and writes cns/draft/unit-2.html."""
import os, re, glob
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'draft')
parts = sorted(glob.glob(os.path.join(D, 'parts', 'unit-2-*.html')))
txt = '\n'.join(open(p, encoding='utf-8').read() for p in parts)
def frag(m):
    return open(os.path.join(D, 'frags', m.group(1) + '.html'), encoding='utf-8').read()
for _ in range(4):
    txt = re.sub(r'<!--FRAG:([A-Za-z0-9_\-]+)-->', frag, txt)
n = [0]
def num(m):
    n[0] += 1
    return f'Figure {n[0]} ·'
txt = re.sub(r'Figure @ ·', num, txt)
open(os.path.join(D, 'unit-2.html'), 'w', encoding='utf-8').write(txt)
print(f'assembled {len(parts)} parts, {n[0]} figures, {len(txt)} bytes')
