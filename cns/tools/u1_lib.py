# Shared cipher + HTML helpers for the Unit 1 generators (imports the verified functions from u1_calc.py).
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import io, contextlib
_src = open(os.path.join(os.path.dirname(__file__), 'u1_calc.py'), encoding='utf-8').read().split('# =============================================================')[0]
exec(_src)   # defines A, n, ch, clean, caesar, pf_*, playfair, vig, autokey, inv26, det2, matmul, inv2, det3, adj3, inv3, hill, rail, rail_dec, columnar, columnar_dec

def bm(M):
    return '\\begin{bmatrix}' + ' \\\\ '.join(' & '.join(str(x) for x in r) for r in M) + '\\end{bmatrix}'
def row(v):
    return '\\begin{bmatrix}' + ' & '.join(str(x) for x in v) + '\\end{bmatrix}'
def tbl(head, rows, cls=''):
    h = ''.join('<th>%s</th>' % c for c in head)
    r = ''.join('<tr>' + ''.join('<td>%s</td>' % c for c in rr) + '</tr>' for rr in rows)
    return '<div class="tw"><table><tbody><tr>%s</tr>%s</tbody></table></div>' % (h, r)
def mat_table(M, bold=()):
    out = '<div class="tw"><table><tbody>'
    for i, r in enumerate(M):
        out += '<tr>' + ''.join(('<td><b>%s</b></td>' if (i, j) in bold else '<td>%s</td>') % ('I/J' if c == 'I' else c) for j, c in enumerate(r)) + '</tr>'
    return out + '</tbody></table></div>'
def key_bold(M, key):
    ks = []
    for c in clean(key).replace('J', 'I'):
        if c not in ks: ks.append(c)
    return {(i, j) for i in range(5) for j in range(5) if M[i][j] in ks}
def pf_rows(pairs, M, d=1):
    P = pf_pos(M); rows = []
    for pr in pairs:
        c, rule = pf_pair(M, P, pr, d)
        a, b = pr
        rows.append((pr, '%s (r%d, c%d), %s (r%d, c%d)' % (a, P[a][0]+1, P[a][1]+1, b, P[b][0]+1, P[b][1]+1), rule.replace('same row', 'same row: take the letter on the right' if d == 1 else 'same row: take the letter on the left').replace('same column', 'same column: take the letter below' if d == 1 else 'same column: take the letter above').replace('rectangle', 'rectangle: swap the columns'), '<b>%s</b>' % c))
    return rows
def step(h, body): return '<div class="step"><b class="h">%s</b>%s</div>' % (h, body)
def card(id_, title, badge, meta, wording, steps, marks, final):
    s = '<div class="card" id="%s"><h3><span class="pill">%s</span> %s</h3><p>%s</p>\n' % (id_, id_, title, badge)
    s += '<div class="q"><span class="meta">%s</span><span class="wording">%s</span></div>\n<div class="steps">\n' % (meta, wording)
    names = ['Step 1 · Given', 'Step 2 · Find', 'Step 3 · Formula / rule selection', 'Step 4 · Setup / substitution', 'Step 5 · Step-by-step working']
    for nm, b in zip(names, steps): s += step(nm, b) + '\n'
    s += step('Step 6 · Final answer', '<div class="final">%s</div>' % final) + '\n</div><p class="small">Marks split: %s</p></div>\n' % marks
    return s
