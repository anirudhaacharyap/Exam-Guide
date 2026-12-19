"""Generates the SVG figures for the Unit 2 guide into cns/draft/frags/fig-*.html.
Run: py cns/tools/u2_figs.py   (captions say 'Figure @ ...'; u2_assemble.py numbers them in order)."""
import os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
FRAG = os.path.join(HERE, '..', 'draft', 'frags')
os.makedirs(FRAG, exist_ok=True)
INK = '#1a1d23'
FILL = {'b': '#eef3fc', 'g': '#ebf6f1', 'y': '#fbf4e6', 'p': '#f9edf3', 'v': '#f2eefb', 'w': '#ffffff'}
SUB = {**{str(i): c for i, c in enumerate('₀₁₂₃₄₅₆₇₈₉')}, '+': '₊', '-': '₋', 'i': 'ᵢ', 'n': 'ₙ', 'j': 'ⱼ'}


def U(s):
    """L_{i-1} / L_0 -> unicode subscripts."""
    s = re.sub(r'_\{([^}]*)\}', lambda m: ''.join(SUB.get(c, c) for c in m.group(1)), s)
    s = re.sub(r'_([0-9inj])', lambda m: SUB[m.group(1)], s)
    return s


def _subs(t):
    return re.sub(r'_([A-Z][0-9]?)', lambda m: f'<tspan baseline-shift="sub" font-size="75%">{m.group(1)}</tspan>', t)


def esc(s):
    t = html.escape(U(s), quote=False)
    t = re.sub(r'\^\{([^}]*)\}', lambda m: '<tspan baseline-shift="super" font-size="75%">' + _subs(m.group(1)) + '</tspan>', t)
    return _subs(t)


class Fig:
    def __init__(self, w, h, label):
        self.w, self.h, self.label, self.items = w, h, label, []

    def add(self, s):
        self.items.append(s)

    def text(self, x, y, t, fs=14, anchor='middle', bold=False, fill=INK, italic=False):
        lines = t.split('\n')
        out = f'<text x="{x}" y="{y}" font-size="{fs}" text-anchor="{anchor}" fill="{fill}"' + (' font-weight="700"' if bold else '') + (' font-style="italic"' if italic else '') + '>'
        for i, ln in enumerate(lines):
            out += f'<tspan x="{x}" dy="{0 if i == 0 else fs + 3}">{esc(ln)}</tspan>'
        self.add(out + '</text>')

    def box(self, x, y, w, h, t='', fill='b', fs=14, bold=False, rx=6, dash=False, stroke=INK, sw=1.5):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{FILL.get(fill, fill)}" stroke="{stroke}" stroke-width="{sw}"' + (' stroke-dasharray="6 4"' if dash else '') + '/>')
        if t:
            n = len(t.split('\n'))
            y0 = y + h / 2 - (n - 1) * (fs + 3) / 2 + fs * 0.35
            self.text(x + w / 2, round(y0, 1), t, fs, 'middle', bold)

    def line(self, pts, arrow=True, dash=False, sw=1.6, color=INK):
        d = 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"' + (' stroke-dasharray="6 4"' if dash else '') + (' marker-end="url(#ar)"' if arrow else '') + '/>')

    def xor(self, cx, cy, r=11):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
        self.add(f'<path d="M{cx - r},{cy} H{cx + r} M{cx},{cy - r} V{cy + r}" stroke="{INK}" stroke-width="1.5" fill="none"/>')

    def render(self, fid, caption):
        body = ''.join(self.items)
        defs = f'<defs><marker id="ar" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>'
        svg = f'<svg viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{html.escape(self.label)}">{defs}<g font-family="inherit">{body}</g></svg>'
        out = f'<div class="fig" id="{fid}">{svg}<figcaption>Figure @ · {caption}</figcaption></div>'
        with open(os.path.join(FRAG, fid + '.html'), 'w', encoding='utf-8') as f:
            f.write(out)
        return out


# ---------------------------------------------------------------- 1. story
f = Fig(960, 150, 'Story of Unit 2')
names = [('Block vs\nstream', 'b'), ('Ideal cipher\n& Feistel', 'b'), ('S-DES', 'g'), ('DES', 'g'), ('AES', 'g'), ('Public key\n& RSA', 'y'), ('Diffie–\nHellman', 'p')]
x = 20
for i, (n, c) in enumerate(names):
    f.box(x, 40, 116, 64, n, c, 15, True)
    if i < len(names) - 1:
        f.line([(x + 116, 72), (x + 136, 72)])
    x += 136
f.text(480, 24, 'One symmetric key: S-DES → DES → AES        Two related keys: RSA and key exchange', 14, bold=False, italic=True)
f.text(480, 130, 'Symmetric part (Sections 2.1–2.15) leads into the asymmetric part (2.16–2.22)', 13)
f.render('fig-story', 'The story of Unit 2: from block ciphers to the Feistel idea, then S-DES, DES and AES, then public-key cryptography, RSA and Diffie–Hellman.')

# ---------------------------------------------------------------- 2. block vs stream
f = Fig(900, 270, 'Block cipher versus stream cipher')
f.text(215, 24, 'BLOCK CIPHER', 15, bold=True)
f.box(20, 60, 120, 56, 'Plaintext block\n(n bits)', 'b')
f.box(180, 60, 100, 56, 'Encrypt\n(key K)', 'y')
f.box(320, 60, 120, 56, 'Ciphertext block\n(n bits, same size)', 'g')
f.line([(140, 88), (180, 88)]); f.line([(280, 88), (320, 88)])
f.line([(230, 20 + 14), (230, 60)], True)
f.text(230, 150, 'whole block in, whole block out', 13)
f.box(20, 176, 120, 40, 'Next block', 'b', 13, dash=True); f.box(180, 176, 100, 40, 'Encrypt', 'y', 13, dash=True); f.box(320, 176, 120, 40, 'Next block', 'g', 13, dash=True)
f.line([(140, 196), (180, 196)]); f.line([(280, 196), (320, 196)])
f.text(230, 244, 'DES: 64-bit block · AES: 128-bit block', 13, bold=True)
f.add('<path d="M460,10 V260" stroke="#9aa3ad" stroke-width="1.5" stroke-dasharray="4 4"/>')
f.text(685, 24, 'STREAM CIPHER', 15, bold=True)
f.box(560, 50, 130, 46, 'Key-stream\ngenerator (key K)', 'y')
f.line([(625, 96), (625, 138)])
f.text(645, 120, 'kᵢ', 14, 'start')
f.box(480, 140, 80, 40, 'pᵢ (bit/byte)', 'b', 13)
f.xor(625, 160)
f.line([(560, 160), (614, 160)])
f.line([(636, 160), (700, 160)])
f.box(700, 140, 90, 40, 'cᵢ = pᵢ ⊕ kᵢ', 'g', 13)
f.text(685, 214, 'one bit or byte at a time,\nno waiting for a full block', 13)
f.text(685, 252, 'Vernam cipher · autokeyed Vigenère', 13, bold=True)
f.render('fig-blockstream', 'Block cipher (a whole block per step) versus stream cipher (one bit or byte per step, XORed with a key stream).')

# ---------------------------------------------------------------- 3. ideal block cipher (4 bit)
f = Fig(860, 300, 'Ideal 4-bit block cipher')
f.box(20, 110, 100, 60, '4-bit input\n(0000 – 1111)', 'b')
f.box(190, 40, 110, 200, '4-to-16\ndecoder\n(picks one of\n16 wires)', 'y')
f.box(560, 40, 110, 200, '16-to-4\nencoder', 'y')
f.box(740, 110, 100, 60, '4-bit output\n(ciphertext)', 'g')
f.line([(120, 140), (190, 140)]); f.line([(670, 140), (740, 140)])
for i in range(8):
    y1 = 56 + i * 24
    y2 = 56 + ((i * 5 + 3) % 8) * 24
    f.line([(300, y1), (560, y2)], arrow=False, sw=1.1, color='#5f6670')
f.box(350, 6, 160, 26, 'wiring = the key', 'p', 13, True)
f.text(430, 262, 'Any one of the 2ⁿ wires can go to any one of the 2ⁿ outputs, but each output once only (reversible).', 13)
f.text(430, 284, 'Describing the wiring for n = 64 needs about n·2ⁿ = 64·2⁶⁴ ≈ 1.2 × 10²¹ key bits: impractical.', 13, bold=True)
f.render('fig-ideal', 'General n-bit to n-bit block substitution (shown for n = 4): the secret wiring between decoder and encoder is the key, which is why the ideal block cipher needs n·2ⁿ key bits.')


# ---------------------------------------------------------------- 4. Feistel enc + dec
def feistel_col(f, x0, side):
    """draw a column of Feistel rounds. side='E' or 'D'. x0 = left x of the data box (width 240)."""
    pass


f = Fig(980, 680, 'Feistel encryption and decryption side by side')
f.text(250, 22, 'ENCRYPTION', 15, bold=True)
f.text(730, 22, 'DECRYPTION', 15, bold=True)


def rnd(f, xl, y, Lname, Rname, kname, Lnext, Rnext, first=False):
    """a round: top halves at y (box height 34) with left half xl..xl+120, right half xl+120..xl+240.
    F box below right half, xor under left. new halves at y+130."""
    pass


def column(f, x, top, lab_top, rounds, lab_bot):
    # top box
    L, R = lab_top
    f.box(x, top, 120, 34, L, 'b', 14, True, 3); f.box(x + 120, top, 120, 34, R, 'b', 14, True, 3)


# Encryption column: x=130..370
ex = 130
f.box(ex, 40, 120, 34, 'LE₀', 'b', 14, True, 3); f.box(ex + 120, 40, 120, 34, 'RE₀', 'b', 14, True, 3)
f.text(ex - 12, 62, 'plaintext', 12, 'end', italic=True)


def one_round(f, x, y, Ltxt, Rtxt, Ln, Rn, ktxt):
    # y = top of the halves above (box height 34). F box at right, xor at left.
    rx = x + 180      # centre of right half
    lx = x + 60       # centre of left half
    f.line([(rx, y + 34), (rx, y + 56)], arrow=False)
    f.line([(rx, y + 56), (rx, y + 70)])
    f.box(rx - 22, y + 70, 44, 28, 'F', 'y', 14, True, 4)
    f.line([(rx + 70, y + 84), (rx + 22, y + 84)])
    f.text(rx + 74, y + 89, ktxt, 14, 'start', True)
    f.line([(rx, y + 98), (rx, y + 118)], arrow=False)
    f.line([(rx, y + 118), (lx + 11, y + 118)])
    f.xor(lx, y + 118)
    f.line([(lx, y + 34), (lx, y + 107)], arrow=False)
    f.line([(rx, y + 56), (lx + 0, y + 56)], arrow=False, dash=True, color='#9aa3ad')  # decorative tap omitted visually
    # crossing: new left = old right ; new right = xor output
    f.line([(rx, y + 60), (rx, y + 60)], arrow=False)
    f.line([(lx, y + 129), (lx, y + 150)], arrow=False)
    return


# rather than clever crossing geometry, draw each round with explicit wires
def draw_round(f, x, y, ktxt, outL, outR, dash_in=False):
    lx, rx = x + 60, x + 180
    # input halves are above at y..y+34 (already drawn). outputs drawn at y+120..y+154
    f.line([(rx, y + 34), (rx, y + 62)], arrow=False)                 # R down to F
    f.line([(rx, y + 62), (rx, y + 68)])
    f.box(rx - 22, y + 68, 44, 26, 'F', 'y', 14, True, 4)
    f.line([(rx + 66, y + 81), (rx + 22, y + 81)])
    f.text(rx + 70, y + 86, ktxt, 14, 'start', True)
    f.line([(rx, y + 94), (rx, y + 104)], arrow=False)
    f.line([(rx, y + 104), (lx + 11, y + 104)], arrow=False)          # F output to xor
    f.xor(lx, y + 104)
    f.line([(lx, y + 34), (lx, y + 93)], arrow=False)                 # L down to xor
    f.line([(lx, y + 115), (lx, y + 124), (rx, y + 124)], arrow=False)  # xor out heads to the right half
    f.line([(rx, y + 124), (rx, y + 136)])
    f.line([(rx, y + 52), (rx + 52, y + 52), (rx + 52, y + 112)], arrow=False, dash=True, color='#9aa3ad') if False else None
    # R copied to new left (dashed), going left-down
    f.line([(rx, y + 48), (lx + 10, y + 134)], dash=True, color='#5f6670')
    f.box(x, y + 136, 120, 34, outL, 'b', 14, True, 3)
    f.box(x + 120, y + 136, 120, 34, outR, 'b', 14, True, 3)


draw_round(f, ex, 40, 'K₁', 'LE₁', 'RE₁')
f.text(ex - 10, 116, 'Round 1', 13, 'end', True)
draw_round(f, ex, 220, 'K₂', 'LE₂', 'RE₂')
f.text(ex - 10, 296, 'Round 2', 13, 'end', True)
f.text(ex + 120, 410, '⋮   (rounds 3 to 15)', 14, 'middle', True)
f.line([(ex + 120, 396), (ex + 120, 380)], arrow=False, dash=True)
f.box(ex, 420, 120, 34, 'LE₁₅', 'b', 14, True, 3); f.box(ex + 120, 420, 120, 34, 'RE₁₅', 'b', 14, True, 3)
draw_round(f, ex, 420, 'K₁₆', 'LE₁₆', 'RE₁₆')
f.text(ex - 10, 496, 'Round 16', 13, 'end', True)
# final swap
f.line([(ex + 60, 590), (ex + 60, 590)], arrow=False)
f.box(ex, 622, 120, 30, 'RE₁₆', 'g', 14, True, 3); f.box(ex + 120, 622, 120, 30, 'LE₁₆', 'g', 14, True, 3)
f.line([(ex + 60, 590), (ex + 180, 604)], arrow=False, color='#5f6670') if False else None
f.line([(ex + 60, 590), (ex + 180, 620)], dash=True, color='#5f6670')
f.line([(ex + 180, 590), (ex + 60, 620)], dash=True, color='#5f6670')
f.text(ex - 10, 636, 'ciphertext (after swap)', 12, 'end', italic=True)
f.text(ex + 250, 606, '32-bit swap', 12, 'start', italic=True)

# Decryption column: x = 610..850
dx = 610
f.box(dx, 40, 120, 34, 'LD₀ = RE₁₆', 'g', 13, True, 3); f.box(dx + 120, 40, 120, 34, 'RD₀ = LE₁₆', 'g', 13, True, 3)
f.text(dx - 10, 62, 'input = ciphertext', 12, 'end', italic=True)
draw_round(f, dx, 40, 'K₁₆', 'LD₁ = RE₁₅', 'RD₁ = LE₁₅')
f.text(dx - 10, 116, 'Round 1', 13, 'end', True)
draw_round(f, dx, 220, 'K₁₅', 'LD₂ = RE₁₄', 'RD₂ = LE₁₄')
f.text(dx - 10, 296, 'Round 2', 13, 'end', True)
f.text(dx + 120, 410, '⋮   (rounds 3 to 15)', 14, 'middle', True)
f.box(dx, 420, 120, 34, 'LD₁₅ = RE₁', 'g', 13, True, 3); f.box(dx + 120, 420, 120, 34, 'RD₁₅ = LE₁', 'g', 13, True, 3)
draw_round(f, dx, 420, 'K₁', 'LD₁₆ = RE₀', 'RD₁₆ = LE₀')
f.text(dx - 10, 496, 'Round 16', 13, 'end', True)
f.box(dx, 622, 120, 30, 'LE₀', 'b', 14, True, 3); f.box(dx + 120, 622, 120, 30, 'RE₀', 'b', 14, True, 3)
f.line([(dx + 60, 590), (dx + 180, 620)], dash=True, color='#5f6670')
f.line([(dx + 180, 590), (dx + 60, 620)], dash=True, color='#5f6670')
f.text(dx - 10, 636, 'plaintext (after swap)', 12, 'end', italic=True)
f.text(dx + 250, 606, '32-bit swap', 12, 'start', italic=True)
f.text(490, 330, 'Same F,\nsame structure,\nkeys in\nreverse order\nK₁₆ … K₁', 13, 'middle', True)
f.text(490, 190, 'Each decryption\nround output =\nencryption value\nwith halves\nswapped', 12, 'middle', False, italic=True)
f.render('fig-feistel', 'Feistel encryption (left) and decryption (right) with 16 rounds. The decryption input RE₁₆‖LE₁₆ is the 32-bit swap of the encryption round-16 output, and every decryption round undoes one encryption round with the subkeys reversed.')

# ---------------------------------------------------------------- 5. S-DES scheme
f = Fig(960, 470, 'S-DES encryption with key generation')
f.box(30, 10, 160, 40, '10-bit key K', 'p', 14, True)
f.box(30, 76, 160, 36, 'P10', 'y')
f.box(30, 138, 70, 36, 'LS-1', 'y'); f.box(120, 138, 70, 36, 'LS-1', 'y')
f.line([(110, 50), (110, 76)]); f.line([(110, 112), (110, 126)], arrow=False)
f.line([(65, 126), (65, 138)]); f.line([(155, 126), (155, 138)])
f.add(f'<path d="M110,126 H65 M110,126 H155" stroke="{INK}" stroke-width="1.6" fill="none"/>')
f.text(110, 130, '', 1)
f.line([(65, 174), (65, 200), (110, 200)], arrow=False); f.line([(155, 174), (155, 200), (110, 200)], arrow=False)
f.box(30, 206, 160, 36, 'P8', 'y')
f.line([(110, 200), (110, 206)])
f.line([(110, 242), (110, 262)]); f.text(110, 278, 'K₁ (8 bits)', 14, 'middle', True, '#0b6b4f')
f.box(30, 300, 70, 34, 'LS-2', 'y'); f.box(120, 300, 70, 34, 'LS-2', 'y')
f.line([(65, 174), (20, 174), (20, 292), (65, 292), (65, 300)], arrow=False, dash=True, color='#5f6670')
f.line([(155, 174), (205, 174), (205, 292), (155, 292), (155, 300)], arrow=False, dash=True, color='#5f6670')
f.line([(65, 334), (65, 350), (110, 350)], arrow=False); f.line([(155, 334), (155, 350), (110, 350)], arrow=False)
f.box(30, 356, 160, 36, 'P8', 'y'); f.line([(110, 350), (110, 356)])
f.line([(110, 392), (110, 410)]); f.text(110, 428, 'K₂ (8 bits)', 14, 'middle', True, '#0b6b4f')
# data path
f.box(330, 10, 160, 40, '8-bit plaintext', 'b', 14, True)
f.box(330, 76, 160, 36, 'IP', 'y'); f.line([(410, 50), (410, 76)])
f.box(330, 140, 160, 44, 'fK (uses K₁)', 'g', 14, True); f.line([(410, 112), (410, 140)])
f.box(330, 214, 160, 36, 'SW  (swap halves)', 'y'); f.line([(410, 184), (410, 214)])
f.box(330, 282, 160, 44, 'fK (uses K₂)', 'g', 14, True); f.line([(410, 250), (410, 282)])
f.box(330, 354, 160, 36, 'IP⁻¹', 'y'); f.line([(410, 326), (410, 354)])
f.box(330, 418, 160, 40, '8-bit ciphertext', 'g', 14, True); f.line([(410, 390), (410, 418)])
f.line([(110, 278), (110, 278)], arrow=False)
f.line([(190, 272), (260, 272), (260, 162), (330, 162)], dash=True)
f.line([(190, 410), (270, 410), (270, 304), (330, 304)], dash=True)
# fK detail panel
f.box(560, 10, 380, 330, '', 'w', 14, False, 8, True)
f.text(750, 34, 'Inside fK:  fK(L, R) = (L ⊕ F(R, SK), R)', 14, 'middle', True)
f.box(600, 56, 70, 34, 'L (4)', 'b', 13); f.box(760, 56, 70, 34, 'R (4)', 'b', 13)
f.line([(795, 90), (795, 112)]); f.box(715, 112, 160, 32, 'E/P  (4 → 8 bits)', 'y', 13)
f.line([(795, 144), (795, 170)], arrow=False); f.xor(795, 182); f.line([(795, 170), (795, 171)], arrow=False)
f.text(880, 187, 'SK', 14, 'start', True); f.line([(878, 182), (806, 182)])
f.line([(795, 193), (795, 210)])
f.box(715, 210, 70, 30, 'S0', 'y', 13); f.box(805, 210, 70, 30, 'S1', 'y', 13)
f.line([(750, 240), (750, 262), (795, 262)], arrow=False); f.line([(840, 240), (840, 262), (795, 262)], arrow=False)
f.box(735, 268, 120, 28, 'P4', 'y', 13); f.line([(795, 262), (795, 268)])
f.line([(795, 296), (795, 312), (635, 312)], arrow=False); f.xor(635, 312)
f.line([(635, 90), (635, 301)], arrow=False)
f.line([(635, 323), (635, 334)])
f.text(700, 334, 'new left half', 12, 'middle', italic=True)
f.text(760, 366, 'R goes through unchanged.', 13, 'middle')
f.text(760, 386, '2 + 2 bits from S0 and S1 → P4 (4 bits).', 13, 'middle')
f.text(750, 440, 'Decryption: same circuit, use K₂ first and then K₁.', 14, 'middle', True)
f.render('fig-sdes', 'S-DES: key generation on the left (P10, two LS-1 shifts, P8 → K₁; LS-2, P8 → K₂), encryption in the middle (IP, fK with K₁, SW, fK with K₂, IP⁻¹), and the inside of fK on the right.')

# ---------------------------------------------------------------- 6. DES overall
f = Fig(940, 520, 'DES overall structure')
f.box(60, 10, 200, 40, '64-bit plaintext', 'b', 14, True)
f.box(60, 72, 200, 36, 'Initial permutation IP', 'y')
f.box(60, 134, 200, 40, 'Round 1', 'g', 14, True)
f.box(60, 198, 200, 40, 'Round 2', 'g', 14, True)
f.text(160, 262, '⋮', 18, 'middle', True)
f.box(60, 278, 200, 40, 'Round 16', 'g', 14, True)
f.box(60, 342, 200, 36, '32-bit swap', 'y')
f.box(60, 402, 200, 36, 'Inverse permutation IP⁻¹', 'y')
f.box(60, 462, 200, 40, '64-bit ciphertext', 'g', 14, True)
for a, b in [(50, 72), (108, 134), (174, 198), (238, 250), (270, 278), (318, 342), (378, 402), (438, 462)]:
    f.line([(160, a), (160, b)])
f.text(300, 100, '(64 bits)', 12, 'start', italic=True)
f.text(300, 366, 'preoutput = R₁₆‖L₁₆', 12, 'start', italic=True)
# key side
f.box(600, 10, 220, 40, '64-bit key (56 + 8 parity)', 'p', 14, True)
f.box(600, 72, 220, 36, 'Permuted choice 1 (PC-1)', 'y')
f.line([(710, 50), (710, 72)])
f.text(840, 94, '56 bits', 12, 'start', italic=True)
f.box(600, 134, 220, 40, 'Left shift  →  PC-2', 'y'); f.line([(710, 108), (710, 134)])
f.box(600, 198, 220, 40, 'Left shift  →  PC-2', 'y'); f.line([(710, 174), (710, 198)])
f.text(710, 262, '⋮', 18, 'middle', True)
f.box(600, 278, 220, 40, 'Left shift  →  PC-2', 'y'); f.line([(710, 238), (710, 250)], arrow=False)
f.line([(710, 262), (710, 278)], arrow=False) if False else None
f.line([(600, 154), (270, 154)], dash=True); f.text(430, 146, 'K₁ (48 bits)', 13, 'middle', True)
f.line([(600, 218), (270, 218)], dash=True); f.text(430, 210, 'K₂', 13, 'middle', True)
f.line([(600, 298), (270, 298)], dash=True); f.text(430, 290, 'K₁₆', 13, 'middle', True)
f.text(710, 350, 'Shifts per round:\n1 1 2 2 2 2 2 2 1 2 2 2 2 2 2 1\n(total 28 → C₀, D₀ come back)', 13, 'middle')
f.text(710, 430, 'Decryption: same circuit,\nsubkeys used in order K₁₆ … K₁.', 13, 'middle', True)
f.render('fig-des', 'DES overall structure: IP, sixteen rounds, 32-bit swap, IP⁻¹, with the 56-bit key schedule producing sixteen 48-bit subkeys.')

# ---------------------------------------------------------------- 7. DES single round
f = Fig(900, 560, 'Single round of DES')
f.box(150, 10, 150, 36, 'Lᵢ₋₁ (32 bits)', 'b', 14, True); f.box(520, 10, 150, 36, 'Rᵢ₋₁ (32 bits)', 'b', 14, True)
f.line([(595, 46), (595, 90)])
f.box(490, 90, 210, 38, 'Expansion / permutation E', 'y'); f.text(710, 112, '32 → 48 bits', 12, 'start', italic=True)
f.line([(595, 128), (595, 160)])
f.xor(595, 172, 12); f.box(780, 150, 100, 44, 'Kᵢ\n(48 bits)', 'p', 13, True)
f.line([(780, 172), (607, 172)])
f.text(710, 168, '', 1)
f.line([(595, 184), (595, 214)])
f.box(440, 214, 310, 44, 'Eight S-boxes  S1 … S8\n(6 bits in, 4 bits out each)', 'y', 14, True)
f.line([(595, 258), (595, 292)])
f.text(722, 280, '48 → 32 bits', 12, 'start', italic=True)
f.box(490, 292, 210, 38, 'Permutation P', 'y')
f.line([(595, 330), (595, 392), (240, 392)], arrow=False)
f.xor(225, 392, 12)
f.line([(595, 330), (595, 330)], arrow=False)
f.line([(225, 46), (225, 380)], arrow=False)
f.line([(225, 404), (225, 450)])
f.box(150, 450, 150, 36, 'Rᵢ = Lᵢ₋₁ ⊕ F(Rᵢ₋₁, Kᵢ)', 'g', 13, True)
f.box(520, 450, 150, 36, 'Lᵢ = Rᵢ₋₁', 'g', 14, True)
f.line([(520, 28), (380, 28), (380, 430), (595, 430), (595, 450)], arrow=True, dash=True, color='#5f6670')
f.text(372, 230, 'Rᵢ₋₁ copied\nacross', 12, 'end', italic=True)
f.line([(595, 46), (595, 60), (660, 60)], arrow=False, dash=True, color='#5f6670') if False else None
f.add(f'<rect x="420" y="76" width="300" height="270" rx="10" fill="none" stroke="#5f6670" stroke-dasharray="3 5"/>')
f.text(430, 366, 'F(Rᵢ₋₁, Kᵢ) = P( S( E(Rᵢ₋₁) ⊕ Kᵢ ) )', 13, 'start', True)
f.text(450, 524, 'The right half is only copied across; all the work is done in F.', 13, 'start')
f.render('fig-desround', 'One round of DES. R passes through E (32→48), XOR with the 48-bit subkey, the eight S-boxes (48→32) and P; the result is XORed with L to form the new right half, while the old right half becomes the new left half.')

# ---------------------------------------------------------------- 8. avalanche bar chart
f = Fig(900, 300, 'Avalanche effect bars')
vals = [1, 6, 21, 35, 39, 34, 32, 31, 29, 42, 44, 32, 30, 30, 26, 29, 34]
f.text(450, 22, 'Bits (out of 64) that differ between the two intermediate blocks, by round', 14, bold=True)
x0, base, scale, bw = 60, 255, 3.3, 36
f.add(f'<path d="M50,{base} H870 M50,{base} V40" stroke="{INK}" stroke-width="1.4" fill="none"/>')
for v in (0, 16, 32, 48, 64):
    yy = base - v * scale
    f.add(f'<path d="M50,{yy} H870" stroke="#d9dde2" stroke-width="1"/>')
    f.text(44, yy + 4, str(v), 12, 'end')
for i, v in enumerate(vals):
    x = x0 + i * 48
    h = v * scale
    f.add(f'<rect x="{x}" y="{base - h}" width="{bw}" height="{h}" fill="{FILL["b"] if i != 16 else FILL["g"]}" stroke="{INK}" stroke-width="1.2"/>')
    f.text(x + bw / 2, base - h - 5, str(v), 12)
    f.text(x + bw / 2, base + 16, str(i), 12)
f.text(450, 286, 'Round number (0 = after the initial permutation)   ·   a 1-bit plaintext change reaches about half the bits by round 3–4', 13)
f.render('fig-avalanche', 'Avalanche effect in DES (data from the lecture slides): a one-bit change in the plaintext makes 21 bits differ after round 3 and 34 bits differ in the final ciphertext.')

# ---------------------------------------------------------------- 9. AES structure
f = Fig(900, 500, 'AES structure')
f.box(40, 10, 240, 36, 'Plaintext (128 bits)', 'b', 14, True)
f.box(40, 66, 240, 36, 'AddRoundKey (initial)', 'g', 14, True)
f.box(40, 122, 240, 74, 'Round 1\nSubBytes · ShiftRows\nMixColumns · AddRoundKey', 'y', 14)
f.text(160, 222, '⋮   rounds 2 – 8', 14, 'middle', True)
f.box(40, 236, 240, 74, 'Round 9\nSubBytes · ShiftRows\nMixColumns · AddRoundKey', 'y', 14)
f.box(40, 336, 240, 62, 'Round 10 (last)\nSubBytes · ShiftRows\nAddRoundKey (no MixColumns)', 'v', 14)
f.box(40, 424, 240, 36, 'Ciphertext (128 bits)', 'g', 14, True)
for a_, b_ in [(46, 66), (102, 122), (196, 210), (310, 336), (398, 424)]:
    f.line([(160, a_), (160, b_)])
f.line([(160, 228), (160, 236)], arrow=False)
f.box(560, 10, 280, 36, 'Key (128 / 192 / 256 bits)', 'p', 14, True)
f.box(560, 66, 280, 64, 'Key expansion\n44 words w[0] … w[43]\n(11 round keys for a 128-bit key)', 'y', 14)
f.line([(700, 46), (700, 66)])
f.line([(560, 98), (440, 98), (440, 440)], arrow=False, dash=True)
for y, lab in [(94, 'w[0] – w[3]'), (160, 'w[4] – w[7]'), (273, 'w[36] – w[39]'), (367, 'w[40] – w[43]')]:
    f.line([(440, y + (0)), (284, y + (0))] if False else [(440, y), (284, y)], dash=True)
    f.text(362, y - 6, lab, 12, 'middle')
f.text(700, 200, 'Nr = 10, 12 or 14 rounds\nfor a 128, 192 or 256-bit key.\n\nOnly AddRoundKey uses the key,\nso the cipher begins and ends\nwith it.', 13, 'middle')
f.text(700, 330, 'The State is a 4 × 4 matrix of bytes\n(16 bytes = 128 bits).', 13, 'middle', True)
f.render('fig-aes', 'AES-128 structure: initial AddRoundKey, nine full rounds (SubBytes, ShiftRows, MixColumns, AddRoundKey), and a final round without MixColumns; the key expansion supplies one 128-bit round key to each AddRoundKey.')

# ---------------------------------------------------------------- 10. one AES round
f = Fig(960, 300, 'One AES round')
names = [('Input State\n(4×4 bytes)', 'b'), ('SubBytes\nbyte substitution\n(S-box)', 'y'), ('ShiftRows\nrow rotation\n(permutation)', 'y'), ('MixColumns\ncolumn mixing\nin GF(2⁸)', 'y'), ('AddRoundKey\nXOR with\nround key', 'g'), ('Output State', 'b')]
x = 12
for i, (n, c) in enumerate(names):
    f.box(x, 50, 140, 80, n, c, 14, i in (1, 2, 3, 4))
    if i < 5:
        f.line([(x + 140, 90), (x + 158, 90)])
    x += 158
f.text(480, 28, 'Each stage keeps the 128-bit State; only AddRoundKey uses the key', 14, 'middle', True)
f.text(168, 160, 'confusion', 13, 'middle', italic=True); f.text(326, 160, 'diffusion\n(across columns)', 13, 'middle', italic=True); f.text(484, 160, 'diffusion\n(within columns)', 13, 'middle', italic=True); f.text(642, 160, 'key mixed in', 13, 'middle', italic=True)
f.box(300, 220, 360, 56, 'Last round: MixColumns is left out.', 'v', 14)
f.render('fig-aesround', 'A single AES round: four stages in order. The final (tenth) round skips MixColumns.')

# ---------------------------------------------------------------- 11. ShiftRows
f = Fig(820, 260, 'AES ShiftRows')
f.text(150, 24, 'Before', 14, 'middle', True); f.text(630, 24, 'After ShiftRows', 14, 'middle', True)
lab = [['s0,0', 's0,1', 's0,2', 's0,3'], ['s1,0', 's1,1', 's1,2', 's1,3'], ['s2,0', 's2,1', 's2,2', 's2,3'], ['s3,0', 's3,1', 's3,2', 's3,3']]
for r in range(4):
    for c in range(4):
        f.box(40 + c * 60, 40 + r * 44, 56, 38, lab[r][c], 'b', 12)
        f.box(520 + c * 60, 40 + r * 44, 56, 38, lab[r][(c + r) % 4], 'g', 12)
    f.text(330, 64 + r * 44, ['no shift', '1-byte left rotate', '2-byte left rotate', '3-byte left rotate'][r], 13, 'middle')
f.line([(284, 60 + 0 * 44), (300, 60)], arrow=False) if False else None
f.text(410, 232, 'Inverse (decryption): rotate the rows to the right by the same amounts.', 13)
f.render('fig-shiftrows', 'ShiftRows: row r is rotated left by r bytes (row 0 unchanged). Bytes move between columns, which is what spreads a change across the State.')

# ---------------------------------------------------------------- 12. AES key expansion
f = Fig(900, 400, 'AES key expansion')
f.text(150, 22, 'Key = w0  w1  w2  w3', 13, 'middle', True)
for i in range(4):
    f.box(20 + i * 70, 30, 64, 34, f'w{i}', 'p', 14, True)
f.box(330, 30, 90, 34, 'w[i−1]', 'b', 13, True)
f.box(450, 20, 430, 124, '', 'y', 14, False, 8, True)
f.text(665, 42, 'Function g  (used only when i is a multiple of 4)', 14, 'middle', True)
f.box(462, 58, 128, 52, 'RotWord\n[B0 B1 B2 B3] →\n[B1 B2 B3 B0]', 'w', 12)
f.box(602, 58, 128, 52, 'SubWord\nS-box applied\nto each byte', 'w', 12)
f.box(742, 58, 128, 52, 'XOR with Rcon[j]\n= (RC[j], 0, 0, 0)', 'w', 12)
f.line([(590, 84), (602, 84)]); f.line([(730, 84), (742, 84)])
f.line([(420, 47), (436, 47), (436, 84), (462, 84)])
f.text(665, 130, 'Rcon[1..10] = 01 02 04 08 10 20 40 80 1B 36 (first byte)', 12)
f.line([(665, 144), (665, 170), (240, 170), (240, 186)])
f.text(675, 164, 'g(w[i−1])', 12, 'start')
f.box(120, 186, 240, 40, 'w4 = w0 ⊕ g(w3)', 'g', 14, True)
f.box(120, 238, 240, 36, 'w5 = w1 ⊕ w4', 'g', 14, True)
f.box(120, 286, 240, 36, 'w6 = w2 ⊕ w5', 'g', 14, True)
f.box(120, 334, 240, 36, 'w7 = w3 ⊕ w6', 'g', 14, True)
f.text(410, 214, 'then w8 = w4 ⊕ g(w7), w9 = w5 ⊕ w8, w10 = w6 ⊕ w9, w11 = w7 ⊕ w10, …', 13, 'start')
f.text(410, 250, 'Every fourth word goes through g; the other three words are a plain XOR of\nthe word four places back and the word just before.', 13, 'start')
f.text(410, 306, 'In general:   w[i] = w[i−4] ⊕ w[i−1]', 14, 'start', True)
f.text(410, 330, 'but if i mod 4 = 0:   w[i] = w[i−4] ⊕ g(w[i−1])', 14, 'start', True)
f.text(410, 366, 'AES-128: 4 key words grow to 44 words = 11 round keys of 4 words (128 bits).', 13, 'start')
f.render('fig-aeskey', 'AES-128 key expansion: the key fills w0–w3; each later word is w[i−4] ⊕ w[i−1], except every fourth word, where w[i−1] first goes through g (RotWord, SubWord, XOR Rcon).')

# ---------------------------------------------------------------- 13. public key six ingredients
f = Fig(900, 340, 'Six ingredients of public-key encryption')
f.add(f'<ellipse cx="200" cy="48" rx="120" ry="32" fill="{FILL["v"]}" stroke="{INK}" stroke-width="1.5"/>')
f.text(200, 44, "Bob's public key ring", 13, 'middle', True)
f.text(200, 60, '(Joy, Mike, Alice, Ted …)', 12)
f.line([(200, 80), (200, 156)])
f.text(212, 124, "3. Alice's public key PUa", 13, 'start', True)
f.box(20, 160, 110, 56, '1. Plaintext\ninput X', 'b', 13, True)
f.box(150, 160, 120, 56, '2. Encryption\nalgorithm\n(e.g. RSA)', 'y', 13, True)
f.line([(130, 188), (150, 188)])
f.line([(270, 188), (540, 188)])
f.text(405, 176, 'Y = E(PUa, X)', 14, 'middle', True)
f.text(405, 210, '5. transmitted ciphertext', 12, 'middle')
f.box(540, 160, 130, 56, '6. Decryption\nalgorithm', 'y', 13, True)
f.box(740, 160, 120, 56, 'Plaintext\noutput X', 'b', 13, True)
f.line([(670, 188), (740, 188)])
f.text(605, 236, 'X = D(PRa, Y)', 13, 'middle', True)
f.add(f'<circle cx="605" cy="64" r="18" fill="{FILL["p"]}" stroke="{INK}" stroke-width="1.5"/>')
f.text(605, 69, 'PRa', 12, 'middle', True)
f.text(630, 40, "4. Alice's private key PRa", 13, 'start', True)
f.line([(605, 82), (605, 160)])
f.text(75, 262, 'BOB (sender)', 14, 'middle', True); f.text(700, 262, 'ALICE (receiver)', 14, 'middle', True)
f.text(450, 296, 'Public key PUa is known to everyone; private key PRa is known only to Alice.', 13)
f.text(450, 318, 'The six ingredients: plaintext · encryption algorithm · public key · private key · ciphertext · decryption algorithm.', 12)
f.render('fig-pke-six', 'The six ingredients of a public-key encryption scheme, shown for Bob sending a confidential message to Alice (after Stallings Fig. 9.1 and the handwritten notes).')


# ---------------------------------------------------------------- 14. confidentiality / authentication / both
def pk_fig(fid, label, title, caption, keyEnc, keyDec, encLabel, decLabel, mid_label, cryptan=True):
    f = Fig(900, 300, label)
    f.text(450, 22, title, 15, 'middle', True)
    f.text(150, 60, 'Source A', 14, 'middle', True); f.text(750, 60, 'Destination B', 14, 'middle', True)
    f.box(20, 90, 100, 50, 'Message\nsource X', 'b', 13)
    f.box(170, 90, 120, 50, 'Encryption\nalgorithm', 'y', 13, True)
    f.line([(120, 115), (170, 115)]); f.text(145, 108, 'X', 12)
    f.line([(290, 115), (560, 115)])
    f.text(425, 106, mid_label, 14, 'middle', True)
    f.box(560, 90, 130, 50, 'Decryption\nalgorithm', 'y', 13, True)
    f.box(750, 90, 120, 50, 'Destination', 'b', 13)
    f.line([(690, 115), (750, 115)]); f.text(720, 108, 'X', 12)
    f.box(150, 220, 160, 44, 'Key-pair source (' + ('B' if keyEnc.startswith('PUb') else 'A') + ')', 'v', 13, False, 6, False) if False else None
    f.line([(230, 220), (230, 140)]); f.text(240, 192, keyEnc, 14, 'start', True)
    f.line([(625, 220), (625, 140)]); f.text(635, 192, keyDec, 14, 'start', True)
    f.box(260, 222, 330, 40, 'Key-pair source: generates the matching PU and PR', 'v', 13)
    f.line([(260, 242), (230, 242), (230, 222)], arrow=False) if False else None
    f.line([(590, 242), (625, 242), (625, 224)], arrow=False)
    f.line([(260, 242), (230, 242), (230, 224)], arrow=False)
    if cryptan:
        f.box(380, 40, 90, 36, 'Cryptanalyst', 'p', 12)
        f.line([(425, 115), (425, 76)], dash=True)
    f.text(450, 286, encLabel + '        ' + decLabel, 14, 'middle', True)
    return f


f = pk_fig('fig-pke-conf', 'Public-key encryption for confidentiality', 'Encryption with the PUBLIC key: confidentiality (secrecy)', '', 'PUb (B’s public key)', 'PRb (B’s private key)', 'Y = E(PUb, X)', 'X = D(PRb, Y)', 'Y = E(PUb, X)')
f.render('fig-pke-conf', 'Confidentiality: A encrypts with B’s public key PUb, so only B (holding PRb) can decrypt. Anyone can send, so the sender is not authenticated.')
f = pk_fig('fig-pke-auth', 'Public-key encryption for authentication', 'Encryption with the PRIVATE key: authentication (digital signature)', '', 'PRa (A’s private key)', 'PUa (A’s public key)', 'Y = E(PRa, X)', 'X = D(PUa, Y)', 'Y = E(PRa, X)')
f.render('fig-pke-auth', 'Authentication: A encrypts with its own private key PRa. Anyone can decrypt with PUa, so there is no secrecy, but only A could have produced Y, so the source and the content are authenticated.')

f = Fig(960, 300, 'Secrecy and authentication together')
f.text(480, 22, 'Both services: encrypt twice, first with PRa (signature), then with PUb (secrecy)', 15, 'middle', True)
f.box(10, 100, 80, 50, 'Message\nX', 'b', 13)
f.box(130, 90, 110, 70, 'Encrypt\nwith PRa\n(authentication)', 'y', 12, True)
f.box(300, 90, 110, 70, 'Encrypt\nwith PUb\n(secrecy)', 'y', 12, True)
f.box(550, 90, 110, 70, 'Decrypt\nwith PRb', 'y', 12, True)
f.box(720, 90, 110, 70, 'Decrypt\nwith PUa', 'y', 12, True)
f.box(870, 100, 80, 50, 'X', 'b', 14, True)
f.line([(90, 125), (130, 125)]); f.line([(240, 125), (300, 125)]); f.line([(410, 125), (550, 125)]); f.line([(660, 125), (720, 125)]); f.line([(830, 125), (870, 125)])
f.text(270, 112, 'Z', 14, 'middle', True); f.text(480, 112, 'Y', 14, 'middle', True); f.text(690, 112, 'Z', 14, 'middle', True)
f.text(185, 205, 'Z = E(PRa, X)', 13, 'middle', True); f.text(355, 205, 'Y = E(PUb, Z)', 13, 'middle', True)
f.text(605, 205, 'Z = D(PRb, Y)', 13, 'middle', True); f.text(775, 205, 'X = D(PUa, Z)', 13, 'middle', True)
f.text(200, 60, 'Source A', 14, 'middle', True); f.text(760, 60, 'Destination B', 14, 'middle', True)
f.add(f'<path d="M140,70 H420 M550,70 H830" stroke="{INK}" stroke-width="1.2" fill="none"/>')
f.text(480, 260, 'Works because either key of a pair can be applied first (requirement 6). Cost: the public-key algorithm runs four times.', 13, 'middle')
f.render('fig-pke-both', 'Secrecy and authentication together: A signs with PRa, then encrypts with PUb; B decrypts with PRb, then verifies with PUa.')

# ---------------------------------------------------------------- 15. RSA flow
f = Fig(900, 300, 'RSA key generation, encryption and decryption')
f.box(20, 20, 400, 220, '', 'w', 14, False, 8, True)
f.text(220, 44, 'KEY GENERATION (receiver B)', 14, 'middle', True)
f.text(40, 74, '1. choose primes p, q  (p ≠ q)', 14, 'start'); f.text(40, 100, '2. n = p × q', 14, 'start'); f.text(40, 126, '3. φ(n) = (p − 1)(q − 1)', 14, 'start')
f.text(40, 152, '4. choose e: 1 < e < φ(n), gcd(e, φ(n)) = 1', 14, 'start'); f.text(40, 178, '5. d = e⁻¹ mod φ(n)   (d·e ≡ 1 mod φ(n))', 14, 'start')
f.text(40, 214, 'Public key PU = {e, n}      Private key PR = {d, n}', 14, 'start', True)
f.box(470, 20, 410, 96, '', 'w', 14, False, 8, True)
f.text(675, 44, 'ENCRYPTION (sender A, uses PU)', 14, 'middle', True)
f.text(675, 78, 'C = Mᵉ mod n    (M < n)', 16, 'middle', True)
f.box(470, 144, 410, 96, '', 'w', 14, False, 8, True)
f.text(675, 168, 'DECRYPTION (receiver B, uses PR)', 14, 'middle', True)
f.text(675, 202, 'M = Cᵈ mod n', 16, 'middle', True)
f.line([(420, 80), (470, 80)]); f.text(445, 72, 'e, n', 12)
f.line([(420, 190), (470, 190)]); f.text(445, 182, 'd, n', 12)
f.line([(675, 116), (675, 144)]); f.text(685, 134, 'C', 13, 'start', True)
f.text(450, 276, 'Security: n is public, but finding d needs φ(n), which needs the factors p and q of n.', 14, 'middle', True)
f.render('fig-rsa', 'RSA at a glance: key generation (p, q, n, φ(n), e, d), encryption with the public key and decryption with the private key.')

# ---------------------------------------------------------------- 16. DH exchange
f = Fig(900, 380, 'Diffie-Hellman key exchange')
f.text(450, 24, 'Global public elements: prime q and primitive root α (α < q)', 15, 'middle', True)
f.box(40, 50, 260, 130, '', 'b', 14, False, 8); f.box(600, 50, 260, 130, '', 'g', 14, False, 8)
f.text(170, 74, 'ALICE', 15, 'middle', True); f.text(730, 74, 'BOB', 15, 'middle', True)
f.text(170, 104, 'selects private X_A < q', 13, 'middle'); f.text(170, 134, 'computes Y_A = α^{X_A} mod q', 13, 'middle', True)
f.text(730, 104, 'selects private X_B < q', 13, 'middle'); f.text(730, 134, 'computes Y_B = α^{X_B} mod q', 13, 'middle', True)
f.line([(300, 100), (600, 100)]); f.text(450, 92, 'Y_A  (public)', 14, 'middle', True)
f.line([(600, 150), (300, 150)]); f.text(450, 172, 'Y_B  (public)', 14, 'middle', True)
f.box(40, 220, 260, 60, 'K = (Y_B)^{X_A} mod q', 'y', 14, True); f.box(600, 220, 260, 60, 'K = (Y_A)^{X_B} mod q', 'y', 14, True)
f.line([(170, 180), (170, 220)]); f.line([(730, 180), (730, 220)])
f.box(330, 226, 240, 48, 'same value K = α^{X_A · X_B} mod q', 'p', 13, True)
f.line([(300, 250), (330, 250)], arrow=False); f.line([(570, 250), (600, 250)], arrow=False)
f.text(450, 322, 'An eavesdropper sees q, α, Y_A, Y_B only.', 14, 'middle')
f.text(450, 346, 'To get K she must find X_A or X_B: a discrete logarithm problem, infeasible for large q.', 14, 'middle', True)
f.render('fig-dh', 'Diffie–Hellman key exchange: each side keeps a private exponent, publishes α raised to it, and raises the other side’s public value to its own private exponent to get the same key K.')

# ---------------------------------------------------------------- 17. MITM
f = Fig(900, 400, 'Man-in-the-middle attack on Diffie-Hellman')
f.box(20, 150, 170, 80, 'ALICE\nX_A, Y_A = α^{X_A}', 'b', 14, True)
f.box(365, 150, 170, 80, 'DARTH\n(attacker)\nX_D1, X_D2', 'p', 14, True)
f.box(710, 150, 170, 80, 'BOB\nX_B, Y_B = α^{X_B}', 'g', 14, True)
f.line([(190, 170), (365, 170)]); f.text(278, 160, '① Y_A', 14, 'middle', True)
f.line([(365, 210), (190, 210)]); f.text(278, 234, '② Y_D2 (fake)', 13, 'middle')
f.line([(535, 170), (710, 170)]); f.text(622, 160, '③ Y_D1 (fake)', 13, 'middle')
f.line([(710, 210), (535, 210)]); f.text(622, 234, '④ Y_B', 14, 'middle', True)
f.text(278, 270, 'K₁ = (Y_D2)^{X_A} = (Y_A)^{X_D2} mod q', 14, 'middle', True, '#a1264f')
f.text(622, 270, 'K₂ = (Y_D1)^{X_B} = (Y_B)^{X_D1} mod q', 14, 'middle', True, '#a1264f')
f.text(278, 292, 'shared by Alice and Darth', 13, 'middle'); f.text(622, 292, 'shared by Bob and Darth', 13, 'middle')
f.text(450, 60, 'Darth intercepts the public values and replaces them with his own.', 15, 'middle', True)
f.text(450, 84, 'Y_D2 looks like Bob’s public value to Alice; Y_D1 looks like Alice’s to Bob.', 14, 'middle')
f.text(450, 106, 'Each of them ends up sharing a different key with Darth, not with each other.', 14, 'middle')
f.text(450, 340, 'Darth decrypts with K₁, reads and changes the message, re-encrypts with K₂ and forwards it.', 14, 'middle')
f.text(450, 366, 'Fix: authenticate the public values (digital signatures or certificates).', 14, 'middle', True)
f.render('fig-mitm', 'Man-in-the-middle attack on Diffie–Hellman: the exchange is not authenticated, so Darth can set up one key with Alice and another with Bob.')

# ---------------------------------------------------------------- 18. conventional vs public-key encryption (simple)
f = Fig(900, 280, 'Conventional versus public-key encryption')
f.text(225, 22, 'CONVENTIONAL (one shared secret key K)', 14, 'middle', True)
f.box(20, 50, 90, 44, 'Plaintext X', 'b', 13); f.box(140, 50, 100, 44, 'Encrypt\nwith K', 'y', 13); f.box(270, 50, 100, 44, 'Decrypt\nwith K', 'y', 13); f.box(400, 50, 60, 44, 'X', 'b', 14)
f.line([(110, 72), (140, 72)]); f.line([(240, 72), (270, 72)]); f.line([(370, 72), (400, 72)])
f.text(255, 116, 'ciphertext Y', 12, 'middle', italic=True)
f.box(160, 140, 190, 40, 'same K on both sides', 'p', 13, True)
f.add('<path d="M470,10 V205" stroke="#9aa3ad" stroke-width="1.5" stroke-dasharray="4 4"/>')
f.text(685, 22, 'PUBLIC-KEY (a key pair PU, PR)', 14, 'middle', True)
f.box(490, 50, 90, 44, 'Plaintext X', 'b', 13); f.box(610, 50, 100, 44, 'Encrypt\nwith PU', 'y', 13); f.box(740, 50, 100, 44, 'Decrypt\nwith PR', 'y', 13)
f.line([(580, 72), (610, 72)]); f.line([(710, 72), (740, 72)])
f.text(725, 116, 'ciphertext Y', 12, 'middle', italic=True)
f.box(540, 140, 300, 40, 'different keys: PU is public, PR is secret', 'p', 13, True)
f.text(450, 228, 'Conventional: fast, but the key must be shared secretly (n users need n(n−1)/2 keys).', 13, 'middle')
f.text(450, 252, 'Public-key: slower, no secret sharing needed (n users need 2n keys), and supports digital signatures.', 13, 'middle')
f.render('fig-conv-pk', 'Conventional (symmetric) encryption uses one shared key; public-key (asymmetric) encryption uses a related pair of keys, one public and one private.')

print('figures written to', FRAG)
