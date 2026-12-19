"""SVG figure library for the Unit 3 guide (used by u3_build.py)."""
F = ['#eef3fc', '#ebf6f1', '#fbf4e6', '#f9edf3', '#f2eefb']
S = '#1a1d23'
GREEN = '#1d6b45'


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text(x, y, t, size=13, anchor='middle', bold=False, fill=S, italic=False):
    lines = t.split('\n')
    lh = size * 1.2
    y0 = y - (len(lines) - 1) * lh / 2 + size * 0.35
    a = f'<text x="{x}" y="{y0:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{fill}"'
    if bold:
        a += ' font-weight="700"'
    if italic:
        a += ' font-style="italic"'
    a += '>'
    for i, l in enumerate(lines):
        a += f'<tspan x="{x}" dy="{0 if i == 0 else lh:.1f}">{esc(l)}</tspan>'
    return a + '</text>'


def box(x, y, w, h, t='', fill=0, size=13, bold=False, dash=False, rx=6):
    d = ' stroke-dasharray="5 3"' if dash else ''
    r = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{F[fill]}" stroke="{S}" stroke-width="1.4"{d}/>'
    if t:
        r += text(x + w / 2, y + h / 2, t, size, bold=bold)
    return r


def circ(cx, cy, r, t='', fill=2, size=13):
    c = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{F[fill]}" stroke="{S}" stroke-width="1.4"/>'
    if t:
        c += text(cx, cy, t, size, bold=True)
    return c


def arrow(pts, label=None, lx=None, ly=None, dash=False, head=True, size=12, anchor='middle', bold=False):
    d = 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
    a = (f'<path d="{d}" fill="none" stroke="{S}" stroke-width="1.4"' + (' stroke-dasharray="5 3"' if dash else '')
         + (' marker-end="url(#ar)"' if head else '') + '/>')
    if label:
        if lx is None:
            lx = (pts[0][0] + pts[-1][0]) / 2
        if ly is None:
            ly = (pts[0][1] + pts[-1][1]) / 2 - 9
        a += text(lx, ly, label, size, anchor=anchor, bold=bold)
    return a


def line(x1, y1, x2, y2, dash=False):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{S}" stroke-width="1.3"'
            + (' stroke-dasharray="4 4"' if dash else '') + '/>')


def svg(w, h, body, label):
    cls = ' class="wide"' if w >= 600 else ''
    return (f'<svg{cls} viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}"><defs>'
            f'<marker id="ar" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto">'
            f'<path d="M0,0 L9,4.5 L0,9 z" fill="{S}"/></marker></defs><rect width="{w}" height="{h}" fill="#ffffff"/>'
            + body + '</svg>')


FIGS = {}


def reg(id_, caption, w, h, body):
    FIGS[id_] = (caption, svg(w, h, body, caption))


# ------------------------------------------------------------ six methods a-f
def method_fig(id_, caption, outer, k1s, k1r, use_s, tx, gives):
    b = text(12, 18, 'Sender A', 14, anchor='start', bold=True)
    b += box(10, 50, 60, 34, 'M', 0, bold=True)
    b += arrow([(70, 67), (199, 67)])
    b += circ(215, 67, 16, '‖', 2)
    if outer:
        b += arrow([(231, 67), (282, 67)])
        b += circ(300, 67, 18, 'E', 4)
        b += arrow([(300, 30), (300, 49)], outer, 300, 20, bold=True)
        b += arrow([(318, 67), (360, 67)])
    else:
        b += arrow([(231, 67), (360, 67)])
    b += box(360, 46, 400, 42, tx, 3, size=13, bold=True)
    b += arrow([(40, 84), (40, 160), (84 if use_s else 142, 160)])
    if use_s:
        b += circ(100, 160, 15, '‖', 2)
        b += arrow([(100, 205), (100, 176)], 'S', 114, 212, bold=True)
        b += arrow([(115, 160), (142, 160)])
    b += circ(160, 160, 17, 'H', 1)
    if k1s:
        b += arrow([(177, 160), (197, 160)])
        b += circ(215, 160, 17, 'E', 4)
        b += arrow([(215, 207), (215, 178)], k1s, 215, 217, bold=True)
        b += arrow([(215, 143), (215, 83)])
    else:
        b += arrow([(177, 160), (215, 160), (215, 83)])
    b += text(160, 188, 'h', 12, italic=True)
    b += arrow([(560, 88), (560, 236), (80, 236), (80, 300)], 'sent over the network', 320, 227, dash=True)
    dy = 250
    b += text(100, dy + 8, 'Receiver B', 14, anchor='start', bold=True)
    b += box(10, dy + 50, 140, 34, 'Received', 3, bold=True)
    if outer:
        b += arrow([(150, dy + 67), (197, dy + 67)])
        b += circ(215, dy + 67, 18, 'D', 4)
        b += arrow([(215, dy + 30), (215, dy + 49)], outer, 215, dy + 20, bold=True)
        b += arrow([(233, dy + 67), (255, dy + 67)])
    else:
        b += arrow([(150, dy + 67), (255, dy + 67)])
    b += box(260, dy + 50, 66, 34, 'M', 0, bold=True)
    b += box(326, dy + 50, 74, 34, 'E(h)' if k1r else 'h', 0, bold=True)
    if k1r:
        b += arrow([(400, dy + 67), (432, dy + 67)])
        b += circ(450, dy + 67, 18, 'D', 4)
        b += arrow([(450, dy + 30), (450, dy + 49)], k1r, 450, dy + 20, bold=True)
        b += arrow([(468, dy + 67), (540, dy + 67)], 'h', 504, dy + 56, bold=True)
    else:
        b += arrow([(400, dy + 67), (540, dy + 67)], 'h (received)', 470, dy + 56)
    b += circ(560, dy + 67, 20, '=?', 3)
    b += arrow([(580, dy + 67), (640, dy + 67)])
    b += box(640, dy + 50, 150, 34, 'equal: accept', 1, bold=True)
    b += arrow([(293, dy + 84), (293, dy + 160), (337 if use_s else 385, dy + 160)])
    if use_s:
        b += circ(352, dy + 160, 15, '‖', 2)
        b += arrow([(352, dy + 205), (352, dy + 176)], 'S', 366, dy + 212, bold=True)
        b += arrow([(367, dy + 160), (385, dy + 160)])
    b += circ(402, dy + 160, 17, 'H', 1)
    b += arrow([(419, dy + 160), (560, dy + 160), (560, dy + 87)], "h' (recomputed)", 490, dy + 149)
    b += text(700, dy + 130, gives, 13, bold=True, fill=GREEN)
    reg(id_, caption, 800, 480, b)


method_fig('fig-hm-a', 'Method (a): E(K, [M ‖ H(M)]). Confidentiality and authentication.', 'K', None, None, False,
           'E(K, [ M ‖ H(M) ])', 'Confidentiality\n+ Authentication')
method_fig('fig-hm-b', 'Method (b): M ‖ E(K, H(M)). Authentication only.', None, 'K', 'K', False,
           'M ‖ E(K, H(M))', 'Authentication\n(no confidentiality)')
method_fig('fig-hm-c', 'Method (c): M ‖ E(PRa, H(M)). Authentication and digital signature.', None, 'PRa', 'PUa', False,
           'M ‖ E(PRa, H(M))', 'Authentication\n+ digital signature')
method_fig('fig-hm-d', 'Method (d): E(K, [M ‖ E(PRa, H(M))]). Signature plus confidentiality.', 'K', 'PRa', 'PUa', False,
           'E(K, [ M ‖ E(PRa, H(M)) ])', 'Confidentiality + authentication\n+ digital signature')
method_fig('fig-hm-e', 'Method (e): M ‖ H(M ‖ S). Authentication with a shared secret S, no encryption.', None, None, None, True,
           'M ‖ H(M ‖ S)', 'Authentication\n(no confidentiality)')
method_fig('fig-hm-f', 'Method (f): E(K, [M ‖ H(M ‖ S)]). Confidentiality plus authentication.', 'K', None, None, True,
           'E(K, [ M ‖ H(M ‖ S) ])', 'Confidentiality\n+ Authentication')

# ------------------------------------------------------------ hash black box
b = box(20, 60, 220, 60, 'Message M\n(any length)', 0, bold=True)
b += arrow([(240, 90), (330, 90)])
b += box(330, 50, 120, 80, 'Hash function\nH', 1, size=15, bold=True)
b += arrow([(450, 90), (540, 90)])
b += box(540, 60, 220, 60, 'Hash value h = H(M)\n(fixed length n bits)', 2, bold=True)
b += text(390, 160, 'compresses an input of any length into a fixed-size digest', 13, italic=True)
b += box(20, 185, 740, 105, '', 3)
b += text(390, 203, 'Three security properties (n-bit hash value)', 13, bold=True)
b += text(40, 230, '1. Preimage resistance (one-way): given h, infeasible to find M with H(M) = h.   Effort about 2^n.', 13, anchor='start')
b += text(40, 252, '2. Second-preimage resistance: given M1, infeasible to find M2 ≠ M1 with H(M2) = H(M1).   Effort about 2^n.', 13, anchor='start')
b += text(40, 274, '3. Collision resistance (collision-free): infeasible to find any M1 ≠ M2 with H(M1) = H(M2).   Effort about 2^(n/2).', 13, anchor='start')
reg('fig-hash', 'The cryptographic hash function and its three resistance properties.', 780, 310, b)

# ------------------------------------------------------------ SHA overall
b = text(20, 20, 'Steps 1 and 2: pad the message, then append its length', 14, anchor='start', bold=True)
b += box(20, 36, 250, 44, 'Message (L bits)', 0, bold=True)
b += box(270, 36, 340, 44, 'Padding: 1 0 0 … 0   (1 to 1024 bits)', 2, bold=True)
b += box(610, 36, 190, 44, 'L  (128 bits)', 3, bold=True)
b += text(410, 100, 'total = N × 1024 bits   (message + padding ≡ 896 mod 1024, then +128 gives a multiple of 1024)', 13, italic=True)
b += text(20, 128, 'Steps 3, 4 and 5: initialise the buffer (IV), process each 1024-bit block with F (80 rounds), output', 14, anchor='start', bold=True)
for x, l in [(100, 'M1'), (350, 'M2'), (700, 'MN')]:
    b += box(x, 148, 120, 34, l + ' (1024 bits)', 0, size=12, bold=True)
    b += arrow([(x + 60, 182), (x + 60, 232)])
    b += box(x, 232, 120, 46, 'F\n(80 rounds)', 1, bold=True)
b += box(10, 238, 54, 34, 'IV', 4, bold=True)
b += text(37, 288, 'H0 = 512 bits', 11)
b += arrow([(64, 255), (100, 255)])
for fx, ax, hl in [(220, 262, 'H1'), (470, 512, 'H2'), (820, 862, 'HN')]:
    b += arrow([(fx, 255), (ax - 15, 255)])
    b += circ(ax, 255, 15, '+', 2)
    b += text(ax, 290, hl, 12, bold=True)
b += arrow([(277, 255), (350, 255)])
b += arrow([(527, 255), (700, 255)])
b += text(610, 244, '…', 20)
b += arrow([(877, 255), (925, 255)])
b += box(925, 232, 125, 46, '512-bit\nmessage digest', 3, bold=True)
b += arrow([(82, 255), (82, 205), (262, 205), (262, 240)], dash=True)
b += arrow([(332, 255), (332, 205), (512, 205), (512, 240)], dash=True)
b += arrow([(682, 255), (682, 205), (862, 205), (862, 240)], dash=True)
b += text(540, 318, '+ means word-by-word addition modulo 2^64 (eight 64-bit words); dashed arrows: H(i-1) is added to the output of F (feed-forward)', 12, italic=True)
reg('fig-sha-overall', 'SHA-512 message digest generation: padding, length, IV, N applications of F, output.', 1070, 335, b)

# ------------------------------------------------------------ SHA block (F)
b = box(20, 20, 260, 44, 'Mi: current 1024-bit block\n(16 words of 64 bits)', 0, bold=True)
b += arrow([(150, 64), (150, 100)])
b += box(20, 100, 260, 56, 'Message schedule\nexpand 16 words into 80 words\nW0, W1, … , W79', 2, bold=True)
b += box(430, 20, 220, 44, 'H(i-1)  (512 bits)\nbuffer a b c d e f g h', 4, bold=True)
b += arrow([(540, 64), (540, 100)])
rounds = [(100, 'Round 0', 0), (170, 'Round 1', 1), (240, '⋮   (rounds 2 to 78)', None), (310, 'Round 79', 79)]
b += line(300, 128, 300, 332)
b += arrow([(280, 128), (300, 128)], head=False)
for i, (y, l, t) in enumerate(rounds):
    if t is None:
        b += box(430, y, 220, 44, l, 3, dash=True)
    else:
        b += box(430, y, 220, 44, l, 1, bold=True)
        b += arrow([(300, y + 22), (430, y + 22)], f'W{t}', 365, y + 11, bold=True)
        b += arrow([(750, y + 22), (650, y + 22)], f'K{t}', 715, y + 11, bold=True)
    if i < 3:
        b += arrow([(540, y + 44), (540, rounds[i + 1][0])])
b += text(20, 420, 'Kt: 80 constants (first 64 bits of the fractional\nparts of the cube roots of the first 80 primes)', 11, anchor='start')
b += arrow([(540, 354), (540, 412)])
b += circ(540, 428, 16, '+', 2)
b += arrow([(650, 42), (785, 42), (785, 428), (556, 428)], 'H(i-1)', 745, 410, bold=True)
b += arrow([(540, 444), (540, 480)])
b += box(430, 480, 220, 36, 'H(i)  (512 bits)', 3, bold=True)
b += text(520, 428, 'addition mod 2^64,\nword by word', 12, anchor='end')
b += text(20, 250, 'Each round:\n• takes abcdefgh from the previous round\n• uses one 64-bit word Wt and one\n   constant Kt\n• outputs the new abcdefgh\nAfter round 79 the buffer is added\nto H(i-1) to give H(i).', 12, anchor='start')
reg('fig-sha-block', 'SHA-512 processing of a single 1024-bit block (module F): 80 rounds, then addition with the input buffer.', 800, 540, b)

# ------------------------------------------------------------ SHA round
cx = [70 + i * 110 for i in range(8)]
b = text(20, 12, 'inputs (previous buffer)', 12, anchor='start', bold=True)
for i, n in enumerate('abcdefgh'):
    b += box(cx[i] - 40, 20, 80, 34, n, 0, bold=True, size=15)
b += box(cx[0] + 10, 100, 100, 30, 'Maj(a, b, c)', 2, size=12, bold=True)
for i, tx in enumerate([cx[0] + 30, cx[0] + 60, cx[0] + 90]):
    b += arrow([(cx[i], 54), (tx, 100)])
b += box(cx[0] - 40, 170, 80, 30, 'Σ0 (a)', 2, size=12, bold=True)
b += arrow([(cx[0], 54), (cx[0], 170)])
b += box(cx[4] + 90, 100, 100, 30, 'Ch(e, f, g)', 2, size=12, bold=True)
for i, tx in [(4, cx[4] + 110), (5, cx[4] + 140), (6, cx[4] + 170)]:
    b += arrow([(cx[i], 54), (tx, 100)])
b += box(cx[4] - 40, 170, 80, 30, 'Σ1 (e)', 2, size=12, bold=True)
b += arrow([(cx[4], 54), (cx[4], 170)])
b += box(530, 240, 190, 30, 'T1 = h + Ch + Σ1 + Wt + Kt', 3, size=12, bold=True)
b += arrow([(cx[4] + 140, 130), (cx[4] + 140, 240)])
b += arrow([(cx[4], 200), (cx[4] + 30, 240)])
b += arrow([(cx[7], 54), (cx[7], 255), (720, 255)])
b += box(900, 205, 70, 28, 'Wt', 4, bold=True)
b += arrow([(900, 219), (820, 219), (820, 248), (720, 248)])
b += box(900, 275, 70, 28, 'Kt', 4, bold=True)
b += arrow([(900, 289), (820, 289), (820, 264), (720, 264)])
b += box(60, 240, 200, 30, 'T2 = Σ0(a) + Maj(a, b, c)', 3, size=12, bold=True)
b += arrow([(cx[0], 200), (cx[0] + 20, 240)])
b += arrow([(cx[0] + 60, 130), (cx[0] + 60, 240)])
b += circ(155, 340, 17, '+', 2)
b += arrow([(155, 270), (155, 323)])
b += arrow([(625, 270), (625, 340), (172, 340)], 'T1', 560, 330, bold=True)
b += arrow([(155, 357), (155, 410)])
b += circ(cx[4], 380, 17, '+', 2)
b += arrow([(cx[3], 54), (cx[3], 380), (cx[4] - 17, 380)], 'd', cx[3] + 14, 372)
b += arrow([(625, 340), (625, 380), (cx[4] + 17, 380)])
b += arrow([(cx[4], 397), (cx[4], 410)])
newl = ["a'\n= T1 + T2", "b' = a", "c' = b", "d' = c", "e'\n= d + T1", "f' = e", "g' = f", "h' = g"]
for i, n in enumerate(newl):
    b += box(cx[i] - 40, 410, 80, 40, n, 1 if i in (0, 4) else 0, size=12, bold=True)
b += text(20, 470, 'outputs (input to the next round)', 12, anchor='start', bold=True)
b += text(700, 475, 'all additions are modulo 2^64', 12)
reg('fig-sha-round', 'One SHA-512 round: registers a to h, Ch, Maj, Σ0, Σ1, Wt and Kt. Only a and e get new values; the others shift.', 980, 490, b)

# ------------------------------------------------------------ HMAC
b = text(12, 16, 'Inner hash', 14, anchor='start', bold=True)
b += box(10, 40, 90, 34, 'K+  (b bits)', 0, size=12, bold=True)
b += arrow([(100, 57), (138, 57)])
b += circ(155, 57, 17, '⊕', 2, size=16)
b += arrow([(155, 18), (155, 40)], 'ipad', 190, 20, bold=True)
b += arrow([(172, 57), (210, 57)])
b += box(210, 40, 70, 34, 'Si (b bits)', 1, size=12, bold=True)
b += box(300, 40, 300, 34, 'message M  =  Y0, Y1, … , YL-1', 3, size=12)
b += arrow([(245, 74), (245, 110)])
b += box(200, 110, 130, 40, 'H\n(with IV)', 4, bold=True)
b += arrow([(450, 74), (450, 122), (330, 122)])
b += text(100, 130, 'IV (n bits)', 12)
b += arrow([(135, 132), (200, 132)])
b += arrow([(330, 142), (410, 142)], 'H(Si ‖ M)', 370, 158, bold=True)
b += box(410, 124, 150, 36, 'inner hash (n bits)', 1, size=12, bold=True)
b += text(12, 195, 'Outer hash', 14, anchor='start', bold=True)
b += box(10, 219, 90, 34, 'K+  (b bits)', 0, size=12, bold=True)
b += arrow([(100, 236), (138, 236)])
b += circ(155, 236, 17, '⊕', 2, size=16)
b += arrow([(155, 197), (155, 219)], 'opad', 190, 200, bold=True)
b += arrow([(172, 236), (210, 236)])
b += box(210, 219, 70, 34, 'So (b bits)', 1, size=12, bold=True)
b += box(300, 219, 300, 34, 'inner hash, padded with zeros to b bits', 3, size=12)
b += arrow([(245, 253), (245, 289)])
b += box(200, 289, 130, 40, 'H\n(with IV)', 4, bold=True)
b += arrow([(450, 253), (450, 301), (330, 301)])
b += text(100, 309, 'IV (n bits)', 12)
b += arrow([(135, 311), (200, 311)])
b += arrow([(330, 321), (410, 321)])
b += box(410, 303, 200, 36, 'HMAC(K, M)  (n bits)', 3, size=13, bold=True)
b += arrow([(560, 142), (640, 142), (640, 236), (600, 236)], 'pad', 664, 190, size=11, dash=True)
reg('fig-hmac', 'HMAC structure: HMAC(K, M) = H[(K+ ⊕ opad) ‖ H[(K+ ⊕ ipad) ‖ M]].', 700, 355, b)


# ------------------------------------------------------------ CMAC
def cmac_row(y0, title, lastlab, keylab, note):
    ys = y0 + 120
    r = text(12, y0, title, 14, anchor='start', bold=True)
    for x, w, lab in [(20, 100, 'M1'), (240, 100, 'M2'), (600, 150, lastlab)]:
        r += box(x, y0 + 30, w, 32, lab, 0, size=12, bold=True)
    r += arrow([(70, y0 + 62), (70, ys)])
    r += box(20, ys, 100, 32, 'E(K, ·)', 4, bold=True)
    r += arrow([(120, ys + 16), (160, ys + 16), (160, y0 + 90), (274, y0 + 90)], 'C1', 140, ys + 4, size=11)
    r += circ(290, y0 + 90, 15, '⊕', 2, size=15)
    r += arrow([(290, y0 + 62), (290, y0 + 75)])
    r += arrow([(290, y0 + 105), (290, ys)])
    r += box(240, ys, 100, 32, 'E(K, ·)', 4, bold=True)
    r += arrow([(340, ys + 16), (400, ys + 16)])
    r += text(450, ys + 16, '…', 22)
    r += arrow([(480, ys + 16), (540, ys + 16), (540, y0 + 90), (659, y0 + 90)], 'C(n-1)', 520, ys + 4, size=11)
    r += circ(675, y0 + 90, 15, '⊕', 2, size=15)
    r += arrow([(675, y0 + 62), (675, y0 + 75)])
    r += box(770, y0 + 76, 90, 28, keylab, 2, size=12, bold=True)
    r += arrow([(770, y0 + 90), (690, y0 + 90)])
    r += arrow([(675, y0 + 105), (675, ys)])
    r += box(625, ys, 100, 32, 'E(K, ·)', 4, bold=True)
    r += arrow([(725, ys + 16), (770, ys + 16)])
    r += box(770, ys, 150, 32, 'MAC T (Tlen bits)', 3, size=12, bold=True)
    r += text(450, ys + 52, note, 12, italic=True)
    return r


b = cmac_row(20, '(a) message length is a multiple of the block size n: the last block Mn is complete', 'Mn  (complete)', 'subkey K1',
             'last block: Mn ⊕ K1 (no padding), then encrypt')
b += cmac_row(228, '(b) message length is not a multiple of n: the last block is padded with 1 0 0 … 0', 'Mn ‖ 10…0 (padded)', 'subkey K2',
              'last block: (Mn ‖ 10…0) ⊕ K2, then encrypt')
b += text(470, 425, 'The same key K is used for every E. Subkeys: L = E(K, 0^n), K1 = L·x, K2 = K1·x (doubling in GF(2^n)). The first block has no chaining value (initial value 0^n).', 12, italic=True)
reg('fig-cmac', 'Cipher-based MAC (CMAC) for a message of blocks M1 … Mn.', 940, 445, b)

# ------------------------------------------------------------ MAC use
b = text(12, 18, 'MAC with a shared secret key K: authentication, but no digital signature', 14, anchor='start', bold=True)
b += box(10, 50, 60, 34, 'M', 0, bold=True)
b += arrow([(70, 67), (110, 67)])
b += box(110, 40, 120, 54, 'MAC algorithm\nC(K, M)', 4, bold=True)
b += arrow([(170, 130), (170, 94)], 'K', 185, 112, bold=True)
b += arrow([(230, 67), (320, 67)], 'MAC', 275, 56, bold=True)
b += box(320, 46, 230, 42, 'M ‖ MAC  (sent to B)', 3, bold=True)
b += arrow([(550, 67), (610, 67)])
b += box(610, 40, 150, 54, 'B recomputes\nC(K, M)', 4, bold=True)
b += arrow([(685, 130), (685, 94)], 'K', 700, 112, bold=True)
b += arrow([(760, 67), (800, 67)])
b += circ(820, 67, 20, '=?', 3)
b += arrow([(820, 20), (820, 47)], 'received MAC', 780, 14, size=11)
b += text(820, 112, 'equal: accept', 12, bold=True, fill=GREEN)
reg('fig-mac', 'Message authentication using a MAC: the sender computes C(K, M); the receiver recomputes and compares.', 900, 150, b)

# ------------------------------------------------------------ digital signature model
b = text(12, 18, 'Signing (Alice)', 14, anchor='start', bold=True)
b += box(10, 44, 60, 34, 'M', 0, bold=True)
b += arrow([(70, 61), (112, 61)])
b += circ(130, 61, 18, 'H', 1)
b += arrow([(148, 61), (212, 61)], 'h', 180, 50, bold=True)
b += circ(230, 61, 18, 'E', 4)
b += arrow([(230, 105), (230, 79)])
b += text(230, 118, "Alice's private key PRa", 12, bold=True)
b += arrow([(248, 61), (300, 61)])
b += box(300, 44, 170, 34, 'signature E(PRa, h)', 3, size=12, bold=True)
b += arrow([(470, 61), (520, 61)])
b += box(520, 44, 240, 34, 'M ‖ signature  (sent)', 3, bold=True)
b += arrow([(40, 78), (40, 150), (560, 150), (560, 78)], 'M is sent with the signature', 300, 141, size=11, dash=True)
b += arrow([(700, 78), (700, 243)], 'network', 730, 160, dash=True, size=11)
b += text(12, 228, 'Verifying (Bob, or any third party)', 14, anchor='start', bold=True)
b += box(520, 243, 80, 34, 'M', 0, bold=True)
b += box(600, 243, 160, 34, 'signature', 3, size=12, bold=True)
b += arrow([(560, 277), (560, 330), (488, 330)])
b += circ(470, 330, 18, 'H', 1)
b += arrow([(452, 330), (322, 330)], "h' (recomputed)", 387, 318, bold=True)
b += arrow([(680, 277), (680, 420), (488, 420)])
b += circ(470, 420, 18, 'D', 4)
b += arrow([(470, 466), (470, 438)])
b += text(470, 478, 'PUa (Alice’s public key)', 12, bold=True)
b += arrow([(452, 420), (300, 420), (300, 348)], 'h', 380, 408, bold=True)
b += circ(300, 330, 20, '=?', 3)
b += text(260, 300, 'equal: signature valid', 13, bold=True, fill=GREEN, anchor='end')
reg('fig-ds', "Digital signature model: hash the message, encrypt the hash with the signer's private key; verify with the public key.", 780, 495, b)

# ------------------------------------------------------------ ElGamal flow
b = box(10, 30, 280, 150, '', 0)
b += text(150, 48, '1. Key generation (user A)', 14, bold=True)
b += text(22, 78, 'choose prime q and primitive root α', 13, anchor='start')
b += text(22, 102, 'choose private key XA, 1 < XA < q − 1', 13, anchor='start')
b += text(22, 126, 'public key YA = α^XA mod q', 13, anchor='start')
b += text(22, 156, 'publish (q, α, YA); keep XA secret', 13, anchor='start', bold=True)
b += box(310, 30, 300, 150, '', 2)
b += text(460, 48, '2. Signing (A, message hash m)', 14, bold=True)
b += text(322, 76, 'choose random k, 1 ≤ k ≤ q − 1,', 13, anchor='start')
b += text(322, 94, 'with gcd(k, q − 1) = 1', 13, anchor='start')
b += text(322, 118, 'S1 = α^k mod q', 13, anchor='start')
b += text(322, 140, 'S2 = k⁻¹ (m − XA·S1) mod (q − 1)', 13, anchor='start')
b += text(322, 164, 'signature = (S1, S2)', 13, anchor='start', bold=True)
b += box(630, 30, 290, 150, '', 3)
b += text(775, 48, '3. Verification (B, uses YA)', 14, bold=True)
b += text(642, 80, 'V1 = α^m mod q', 13, anchor='start')
b += text(642, 106, 'V2 = (YA)^S1 · (S1)^S2 mod q', 13, anchor='start')
b += text(642, 136, 'valid if V1 = V2', 13, anchor='start', bold=True)
b += text(642, 160, 'otherwise reject', 13, anchor='start')
b += arrow([(290, 105), (310, 105)])
b += arrow([(610, 105), (630, 105)])
b += text(620, 196, 'm, (S1, S2)', 11)
b += text(465, 222, 'Why it works: V2 = α^(XA·S1) · α^(k·S2) = α^(XA·S1 + k·S2) = α^m (mod q), because k·S2 ≡ m − XA·S1 (mod q − 1).', 13, italic=True)
reg('fig-elgamal', 'ElGamal digital signature: key generation, signing and verification.', 930, 240, b)

# ------------------------------------------------------------ public-key distribution
b = circ(120, 150, 34, 'A', 0, 18) + circ(580, 150, 34, 'B', 0, 18)
b += arrow([(154, 135), (546, 135)], 'PUa', 350, 123, bold=True)
b += arrow([(546, 165), (154, 165)], 'PUb', 350, 183, bold=True)
b += box(250, 20, 200, 44, 'everyone else: news group,\nmailing list, web page', 3, size=12)
b += arrow([(140, 118), (262, 66)], 'PUa', 185, 82, bold=True)
b += arrow([(560, 118), (438, 66)], 'PUb', 520, 82, bold=True)
b += box(235, 230, 230, 40, 'forger Z: "I am A, my key is PUz"', 3, size=12, dash=True)
b += arrow([(350, 230), (350, 196)], 'fake key', 400, 213, dash=True, size=11)
b += text(350, 292, 'Weakness: anyone can forge the announcement and read A’s mail until it is discovered.', 12, italic=True)
reg('fig-pk-announce', 'Uncontrolled public-key distribution (public announcement).', 700, 310, b)

b = circ(80, 230, 34, 'A', 0, 18) + circ(620, 230, 34, 'B', 0, 18)
b += box(240, 70, 220, 80, 'Public-key directory\n{name, public key} entries\n(run by a trusted authority)', 1, bold=True)
b += arrow([(95, 197), (250, 160)], 'register PUa', 110, 160, bold=True, anchor='end')
b += arrow([(605, 197), (450, 160)], 'register PUb', 590, 160, bold=True, anchor='start')
b += arrow([(265, 172), (118, 212)], 'look up PUb', 140, 232, dash=True, size=11, anchor='start')
b += arrow([(435, 172), (582, 212)], 'look up PUa', 560, 232, dash=True, size=11, anchor='end')
b += text(350, 285, 'Registration in person or over an authenticated channel; keys can be replaced at any time.', 12, italic=True)
b += text(350, 303, 'Weakness: tampering with the directory, or theft of the authority’s private key.', 12, italic=True)
reg('fig-pk-dir', 'Publicly available directory of public keys.', 700, 320, b)

b = ''
for x, n, f in [(100, 'Initiator A', 0), (400, 'Public-key authority', 1), (700, 'Responder B', 0)]:
    b += box(x - 80, 10, 160, 32, n, f, bold=True)
    b += line(x, 42, x, 400, dash=True)
msgs = [(100, 400, 70, '(1) Request ‖ T1'), (400, 100, 105, '(2) E(PRauth, [PUb ‖ Request ‖ T1])'),
        (100, 700, 150, '(3) E(PUb, [IDA ‖ N1])'), (700, 400, 195, '(4) Request ‖ T2'),
        (400, 700, 230, '(5) E(PRauth, [PUa ‖ Request ‖ T2])'), (700, 100, 295, '(6) E(PUa, [N1 ‖ N2])'),
        (100, 700, 345, '(7) E(PUb, N2)')]
for x1, x2, y, l in msgs:
    d = 6 if x2 > x1 else -6
    b += arrow([(x1 + d, y), (x2 - d, y)], l, 250 if (x1, x2) in ((100, 700), (700, 100)) else (x1 + x2) / 2, y - 9, bold=True)
b += text(400, 388, 'Messages 1 to 5 are rare because keys are cached. Messages 6 and 7 are the nonce handshake.', 12, italic=True)
reg('fig-pk-auth', 'Public-key distribution scenario using a public-key authority (7 messages).', 800, 410, b)

b = box(300, 45, 240, 50, 'Certificate Authority (CA)\nholds PRauth; everyone knows PUauth', 1, size=12, bold=True)
b += text(30, 20, '(a) Obtaining certificates from the CA', 14, anchor='start', bold=True)
b += circ(100, 190, 34, 'A', 0, 18) + circ(700, 190, 34, 'B', 0, 18)
b += arrow([(125, 168), (300, 90)], 'PUa', 190, 112, bold=True)
b += arrow([(675, 168), (540, 90)], 'PUb', 650, 112, bold=True)
b += text(250, 238, 'CA = E(PRauth, [T1 ‖ IDA ‖ PUa]) returned to A', 11)
b += text(560, 238, 'CB = E(PRauth, [T2 ‖ IDB ‖ PUb]) returned to B', 11)
b += text(30, 272, '(b) Exchanging certificates (no contact with the CA needed)', 14, anchor='start', bold=True)
b += circ(100, 330, 34, 'A', 0, 18) + circ(700, 330, 34, 'B', 0, 18)
b += arrow([(136, 316), (664, 316)], '(1) CA', 400, 304, bold=True)
b += arrow([(664, 346), (136, 346)], '(2) CB', 400, 364, bold=True)
b += text(400, 400, 'Receiver checks with PUauth: D(PUauth, CA) = (T1 ‖ IDA ‖ PUa). The timestamp T shows the certificate is current.', 12, italic=True)
reg('fig-pk-cert', 'Exchange of public-key certificates.', 800, 420, b)

# ------------------------------------------------------------ certificate creation and use
b = box(10, 20, 210, 130, '', 0)
b += text(115, 38, 'Unsigned certificate', 13, bold=True)
b += text(115, 66, "Bob's ID information", 12) + text(115, 90, "Bob's public key", 12) + text(115, 114, 'CA information', 12) + text(115, 136, '(serial no., validity …)', 11)
b += arrow([(220, 85), (270, 85)])
b += text(245, 62, 'hash', 11)
b += circ(288, 85, 18, 'H', 1)
b += arrow([(306, 85), (368, 85)])
b += circ(386, 85, 18, 'E', 4)
b += arrow([(386, 140), (386, 103)])
b += text(386, 152, 'CA private key', 12, bold=True)
b += arrow([(404, 85), (470, 85)])
b += box(470, 20, 220, 130, '', 3)
b += text(580, 38, 'Signed certificate', 13, bold=True)
b += text(580, 66, "Bob's ID information", 12) + text(580, 90, "Bob's public key", 12) + text(580, 114, 'CA information', 12) + text(580, 136, '+ signature E(PRca, hash)', 11, bold=True)
b += text(30, 190, 'Recipient checks the certificate', 14, anchor='start', bold=True)
b += arrow([(520, 150), (520, 250), (458, 250)])
b += circ(440, 250, 18, 'H', 1)
b += arrow([(422, 250), (318, 250)], 'hash recomputed', 370, 238, size=11)
b += arrow([(640, 150), (640, 340), (458, 340)])
b += circ(440, 340, 18, 'D', 4)
b += arrow([(440, 395), (440, 358)])
b += text(440, 408, 'CA public key', 12, bold=True)
b += arrow([(422, 340), (300, 340), (300, 268)], 'hash from signature', 360, 328, size=11)
b += circ(300, 250, 18, '=?', 3)
b += text(150, 250, 'equal: genuine,\ntrust Bob’s key', 13, bold=True, fill=GREEN)
reg('fig-cert-flow', 'Generating and verifying a signed X.509 public-key certificate.', 720, 425, b)


# ------------------------------------------------------------ X.509 formats
def brace(y1, y2, label, x=300):
    return (f'<path d="M{x} {y1} L{x + 10} {y1} L{x + 10} {y2} L{x} {y2}" fill="none" stroke="{S}" stroke-width="1.3"/>'
            + text(x + 16, (y1 + y2) / 2, label, 12, anchor='start'))


b = text(150, 14, '(a) X.509 certificate', 14, bold=True)
rows = [('Version', 0), ('Serial number', 0), ('Signature algorithm identifier\n(algorithm, parameters)', 2), ('Issuer name', 0),
        ('Period of validity\n(not before, not after)', 0), ('Subject name', 0), ("Subject's public-key info\n(algorithm, parameters, key)", 1),
        ('Issuer unique identifier', 3), ('Subject unique identifier', 3), ('Extensions', 4), ('Signature\n(algorithm, parameters, value)', 2)]
yy = 24
pos = {}
for t, f in rows:
    h = 40 if '\n' in t else 26
    b += box(20, yy, 260, h, t, f, size=12)
    pos[t.split('\n')[0]] = (yy, h)
    yy += h + 2
b += brace(pos['Version'][0], pos["Subject's public-key info"][0] + 40, 'Version 1 fields')
b += brace(pos['Issuer unique identifier'][0], pos['Subject unique identifier'][0] + 26, 'added in\nVersion 2')
b += brace(pos['Extensions'][0], pos['Extensions'][0] + 26, 'added in\nVersion 3')
b += brace(pos['Signature'][0], pos['Signature'][0] + 40, 'all versions')
reg('fig-x509', 'X.509 certificate format (versions 1, 2 and 3).', 440, yy + 8, b)

b = text(160, 14, '(b) Certificate revocation list (CRL)', 14, bold=True)
yy = 24
for t, f in [('Signature algorithm identifier\n(algorithm, parameters)', 2), ('Issuer name', 0), ('This update date', 0), ('Next update date', 0)]:
    h = 40 if '\n' in t else 26
    b += box(20, yy, 280, h, t, f, size=12)
    yy += h + 2
for k in range(2):
    b += box(20, yy, 280, 58, 'Revoked certificate entry\nUser certificate serial number\nRevocation date', 3, size=12)
    yy += 60
b += text(160, yy + 8, '⋮  one entry for every revoked certificate', 12)
yy += 22
b += box(20, yy, 280, 40, 'Signature of the issuer\n(algorithm, parameters, value)', 2, size=12)
yy += 42
reg('fig-crl', 'X.509 certificate revocation list (CRL) format.', 340, yy + 8, b)

# ------------------------------------------------------------ X.509 hierarchy
nodes = {'U': (110, 50), 'V': (330, 50), 'W': (220, 150), 'Y': (440, 150), 'X': (130, 250), 'Z': (430, 250)}
b = ''.join(line(*nodes[a], *nodes[c]) for a, c in [('U', 'V'), ('V', 'W'), ('V', 'Y'), ('W', 'X'), ('Y', 'Z'), ('X', 'Z')])
for n, (x, y) in nodes.items():
    b += circ(x, y, 22, n, 1, 16)
b += text(220, 34, 'U<<V>>  V<<U>>', 11)
b += text(268, 108, 'V<<W>>  W<<V>>', 11, anchor='end')
b += text(412, 100, 'V<<Y>>  Y<<V>>', 11, anchor='start')
b += text(160, 205, 'W<<X>>  X<<W>>', 11, anchor='end')
b += text(470, 205, 'Y<<Z>>  Z<<Y>>', 11, anchor='start')
b += text(280, 268, 'X<<Z>>  Z<<X>>', 11)
b += circ(60, 340, 20, 'C', 0, 15) + circ(200, 340, 20, 'A', 0, 15) + circ(430, 340, 20, 'B', 0, 15)
b += line(122, 270, 68, 322) + line(138, 270, 192, 322) + line(430, 272, 430, 320)
b += text(60, 378, 'X<<C>>', 11) + text(205, 378, 'X<<A>>', 11) + text(430, 378, 'Z<<B>>', 11)
b += text(520, 320, 'A gets B’s public key through the chain\nX<<W>>  W<<V>>  V<<Y>>  Y<<Z>>  Z<<B>>', 12, anchor='start')
b += text(520, 372, 'CAs: U, V, W, X, Y, Z.   Users: A, B, C.', 12, anchor='start', italic=True)
reg('fig-x509-hier', 'X.509 hierarchy: a hypothetical example with forward and reverse certificates.', 900, 400, b)

# ------------------------------------------------------------ unit story
b = ''
items = [('Hash function\nH(M)', 0), ('Applications\n+ 6 methods', 1), ('SHA-512', 2), ('MAC: HMAC,\nCMAC', 3), ('Digital\nsignature,\nElGamal', 4), ('Public-key\ndistribution', 0), ('X.509\ncertificates', 1)]
x = 10
for i, (t, f) in enumerate(items):
    b += box(x, 40, 120, 70, t, f, bold=True)
    if i < len(items) - 1:
        b += arrow([(x + 120, 75), (x + 140, 75)])
    x += 140
b += text(490, 150, 'one fixed-size fingerprint  →  authenticate messages  →  sign them  →  trust the public key that checks the signature', 13, italic=True)
reg('fig-story', 'The story of Unit 3.', 980, 170, b)
