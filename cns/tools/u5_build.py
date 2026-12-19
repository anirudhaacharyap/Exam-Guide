"""Joins cns/draft/parts/unit-5-*.html into cns/draft/unit-5.html, filling {{FIG:id}}, {{Q:n}} (bank question n) and {{QL:line}} (internals line)."""
import json, re, html, glob, os
ROOT = r'C:\Users\aniru\rl-study-guide'
SRC = r'C:\Users\aniru\study-tools\cns-sources\text'
figs = json.load(open(ROOT + r'\cns\draft\parts\figs.json', encoding='utf-8'))
qb = [l.strip() for l in open(SRC + r'\unit5-qb.txt', encoding='utf-8').read().splitlines()]
intl = [l.strip() for l in open(SRC + r'\units3-5-internals-qb.txt', encoding='utf-8').read().splitlines()]
text = ''.join(open(f, encoding='utf-8').read() for f in sorted(glob.glob(ROOT + r'\cns\draft\parts\unit-5-?.html')))
order = []
def fig(m):
    fid = m.group(1); order.append(fid)
    return re.sub(r'Figure \d+ ·', f'Figure {len(order)} ·', figs[fid])
text = re.sub(r'\{\{FIG:([\w-]+)\}\}', fig, text)
def q(m):
    n = int(m.group(1)); line = qb[n + 2]  # question n is file line n+3 (1-based)
    return f'<span class="meta">Question bank · QB {n}</span><span class="wording">"{html.escape(line, quote=False)}"</span>'
text = re.sub(r'\{\{Q:(\d+)\}\}', q, text)
def ql(m):
    ln = int(m.group(1)); line = intl[ln - 1]
    return f'<span class="meta">Internals bank · Unit 5</span><span class="wording">"{html.escape(line, quote=False)}"</span>'
text = re.sub(r'\{\{QL:(\d+)\}\}', ql, text)
assert '{{' not in text, re.findall(r'\{\{[^}]*\}\}', text)
open(ROOT + r'\cns\draft\unit-5.html', 'w', encoding='utf-8').write(text)
print('figures in order:', order); print(len(text), 'bytes')
