# Generates the SVG figures for the Unit 1 guide into cns/draft/parts/fig-*.svg (joined by u1_join.py).
import os, math
OUT = os.path.join(os.path.dirname(__file__), '..', 'draft', 'parts')
os.makedirs(OUT, exist_ok=True)
INK = '#1a1d23'; BLUE = '#eef3fc'; GREEN = '#ebf6f1'; CREAM = '#fbf4e6'; PINK = '#f9edf3'; LILAC = '#f2eefb'
DEFS = '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>' % INK
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def text(x, y, s, size=14, bold=False, anchor='middle', fill=INK, italic=False):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{" font-weight=\"700\"" if bold else ""}{" font-style=\"italic\"" if italic else ""}>{esc(s)}</text>'
def box(x, y, w, h, lines, fill=BLUE, bold_first=True, rx=8, size=14, dash=False):
    if isinstance(lines, str): lines = [lines]
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="1.4"{" stroke-dasharray=\"6 4\"" if dash else ""}/>'
    lh = size + 4; y0 = y + h/2 - (len(lines)-1)*lh/2 + size*0.35
    for i, l in enumerate(lines):
        s += text(x + w/2, y0 + i*lh, l, size, bold=(bold_first and i == 0))
    return s
def arrow(x1, y1, x2, y2, label=None, lx=None, ly=None, dash=False, both=False, size=13):
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="1.6"{" stroke-dasharray=\"6 4\"" if dash else ""} marker-end="url(#ar)"{" marker-start=\"url(#ar)\"" if both else ""}/>'
    if label:
        s += text(lx if lx is not None else (x1+x2)/2, ly if ly is not None else (y1+y2)/2 - 7, label, size)
    return s
def person(x, y, name, fill=BLUE):
    return (f'<circle cx="{x}" cy="{y}" r="13" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>'
            f'<path d="M{x-18},{y+40} Q{x-18},{y+16} {x},{y+16} Q{x+18},{y+16} {x+18},{y+40} Z" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>'
            + text(x, y + 58, name, 14, bold=True))
def svg(w, h, body, label):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{DEFS}{body}</svg>'
def save(name, s): open(os.path.join(OUT, f'u1fig-{name}.svg'), 'w', encoding='utf-8').write(s)

# 1 story ------------------------------------------------------
names = [['Security', 'goals (CIA)'], ['Attacks', '(passive,', 'active)'], ['OSI security', 'architecture'], ['X.800', 'services'], ['X.800', 'mechanisms'], ['Network', 'security models'], ['Symmetric', 'cipher model'], ['Classical', 'ciphers']]
fills = [BLUE, PINK, CREAM, GREEN, GREEN, LILAC, BLUE, CREAM]
b = ''; w = 104; g = 18; x = 12
for i, (nm, f) in enumerate(zip(names, fills)):
    b += box(x, 28, w, 74, nm, f, size=13)
    if i < 7: b += arrow(x + w, 65, x + w + g, 65)
    x += w + g
b += text(490, 140, 'Unit 1: what we protect, what threatens it, what protects it, then the ciphers that do the work', 14, italic=True)
save('story', svg(990, 160, b, 'Story of Unit 1'))

# 2 CIA pentagon -----------------------------------------------
cx, cy = 380, 205
b = f'<ellipse cx="{cx}" cy="{cy}" rx="95" ry="52" fill="{GREEN}" stroke="{INK}" stroke-width="1.4"/>' + text(cx, cy-4, 'Data and', 15, True) + text(cx, cy+16, 'services', 15, True)
items = [('Confidentiality', 'no unauthorised reading', -90, BLUE), ('Integrity', 'no unauthorised change', -18, BLUE), ('Authenticity', 'genuine, verified, trusted', 54, CREAM), ('Availability', 'usable when needed', 126, BLUE), ('Accountability', 'actions traced to one entity', 198, CREAM)]
for nm, sub, ang, f in items:
    a = math.radians(ang); px = cx + 215*math.cos(a); py = cy + 150*math.sin(a)
    ex = cx + 95*math.cos(a)*0.95; ey = cy + 52*math.sin(a)*0.95
    b += f'<line x1="{ex:.0f}" y1="{ey:.0f}" x2="{px:.0f}" y2="{py:.0f}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="5 4"/>'
    b += box(round(px-92), round(py-26), 184, 52, [nm, sub], f, size=14)
b += box(10, 8, 16, 14, '', BLUE, rx=3) + text(32, 20, 'CIA triad (core goals)', 13, anchor='start')
b += box(190, 8, 16, 14, '', CREAM, rx=3) + text(212, 20, 'extra goals (Stallings)', 13, anchor='start')
save('cia', svg(760, 410, b, 'CIA triad with authenticity and accountability around data and services'))

# 3 passive vs active ------------------------------------------
def panel(oy, title, dar, lab, side):
    b = text(10, oy+22, title, 15, True, 'start')
    b += person(80, oy+105, 'Bob') + person(680, oy+105, 'Alice') + person(380, oy+52, 'Darth', PINK)
    b += f'<ellipse cx="380" cy="{oy+150}" rx="110" ry="34" fill="{CREAM}" stroke="{INK}" stroke-width="1.4"/>' + text(380, oy+155, 'Internet / communications', 13)
    b += arrow(104, oy+142, 268, oy+142) + arrow(492, oy+142, 655, oy+142, lab, 575, oy+132)
    b += arrow(430, oy+122, 420, oy+88) + text(445, oy+84, dar, 13, anchor='start')
    return b
b = panel(0, 'Passive attack: eavesdropping (the message still reaches Alice)', 'Darth copies and reads the message', 'message unchanged', 0)
b += panel(200, 'Active attack: Darth is in the path and can read, edit, forge or block', 'Darth edits or creates the message', 'altered / forged', 0)
b += text(10, 405, 'Passive: very hard to detect, so we prevent (encryption).   Active: very hard to prevent, so we detect and recover.', 13, anchor='start', italic=True)
save('passive-active', svg(780, 420, b, 'Passive attack versus active attack between Bob and Alice with Darth as the attacker'))

# 4 attack tree -------------------------------------------------
b = box(290, 10, 200, 40, 'Security attacks', BLUE)
b += box(60, 90, 160, 40, 'Passive attacks', GREEN) + box(520, 90, 160, 40, 'Active attacks', PINK)
b += arrow(340, 50, 170, 90) + arrow(440, 50, 600, 90)
b += box(20, 170, 120, 54, ['Release of', 'message contents'], GREEN, size=13) + box(150, 170, 120, 54, ['Traffic', 'analysis'], GREEN, size=13)
b += arrow(110, 130, 80, 170) + arrow(160, 130, 210, 170)
for i, nm in enumerate([['Masquerade'], ['Replay'], ['Modification', 'of messages'], ['Denial of', 'service']]):
    b += box(330 + i*110, 170, 100, 54, nm, PINK, size=13)
    b += arrow(600, 130, 380 + i*110, 170)
save('attack-tree', svg(780, 240, b, 'Classification of security attacks into passive and active'))

# 5 OSI security architecture -----------------------------------
b = box(30, 70, 180, 120, ['Security attack', 'any action that', 'compromises the security', 'of information'], PINK, size=13)
b += box(300, 70, 180, 120, ['Security service', 'a processing or', 'communication service', 'that enhances security'], GREEN, size=13)
b += box(570, 70, 180, 120, ['Security mechanism', 'a process (or device)', 'to detect, prevent or', 'recover from an attack'], CREAM, size=13)
b += arrow(300, 130, 210, 130, 'counters', 255, 120) + arrow(570, 130, 480, 130, 'implements', 525, 120)
b += text(390, 34, 'OSI security architecture (ITU-T X.800): three aspects of information security', 15, True)
b += text(120, 220, 'e.g. replay, DoS', 13, italic=True) + text(390, 220, 'e.g. authentication, integrity', 13, italic=True) + text(660, 220, 'e.g. encipherment, digital signature', 13, italic=True)
save('osi', svg(780, 245, b, 'OSI security architecture: attacks, services and mechanisms'))

# 6 network security model ---------------------------------------
b = box(270, 8, 260, 46, ['Trusted third party', 'arbiter / distributor of secret information'], LILAC, size=12)
b += box(20, 90, 220, 120, ['Sender', ''], BLUE, size=14)
b += box(560, 90, 220, 120, ['Receiver', ''], BLUE, size=14)
b += box(35, 130, 190, 34, 'Message', GREEN, False, size=13) + box(35, 172, 190, 32, 'Security-related transformation', CREAM, False, size=12)
b += box(575, 130, 190, 34, 'Message', GREEN, False, size=13) + box(575, 172, 190, 32, 'Security-related transformation', CREAM, False, size=12)
b += arrow(130, 164, 130, 172, None)
b += arrow(240, 188, 560, 188, 'Information channel (secure message)', 400, 178)
b += box(300, 235, 200, 40, 'Opponent', PINK)
b += arrow(400, 235, 400, 192, None, dash=True)
b += text(412, 222, 'attacks the channel', 12, anchor='start')
b += box(35, 255, 190, 30, 'Secret information', LILAC, False, size=13) + box(575, 255, 190, 30, 'Secret information', LILAC, False, size=13)
b += arrow(130, 255, 130, 204, None) + arrow(670, 255, 670, 204, None)
b += arrow(270, 40, 130, 90, None, dash=True) + arrow(530, 40, 670, 90, None, dash=True)
save('netmodel', svg(800, 300, b, 'Model for network security'))

# 7 network access security model --------------------------------
b = box(10, 40, 130, 60, ['Opponent', '- human (hacker)', '- software (virus, worm)'], PINK, size=12)
b += arrow(140, 95, 215, 140, None) + text(150, 135, 'access', 12, anchor='start') + text(150, 150, 'channel', 12, anchor='start')
b += f'<rect x="200" y="20" width="570" height="250" rx="10" fill="#ffffff" stroke="{INK}" stroke-width="1.6" stroke-dasharray="7 4"/>' + text(485, 42, 'Information system', 15, True)
b += box(212, 90, 90, 100, ['Gate-', 'keeper', 'function'], CREAM, size=14)
b += box(330, 60, 420, 150, [''], BLUE)
b += text(540, 84, 'Computing resources (processor, memory, I/O)', 13) + text(540, 112, 'Data', 13, True) + text(540, 134, 'Processes', 13, True) + text(540, 156, 'Software', 13, True)
b += box(330, 224, 420, 34, 'Internal security controls', GREEN, size=13)
b += arrow(302, 140, 330, 140, None)
b += text(485, 292, 'Gatekeeper: passwords, screening logic.  Internal controls: monitor activity, analyse stored data.', 12, italic=True)
save('access', svg(790, 305, b, 'Network access security model'))

# 8 symmetric cipher model ---------------------------------------
b = box(280, 8, 240, 44, ['Secret key K', 'shared by sender and recipient'], LILAC, size=13)
b += box(20, 120, 140, 50, ['Plaintext', 'input X'], GREEN, size=13)
b += box(205, 110, 150, 70, ['Encryption', 'algorithm', 'Y = E(K, X)'], BLUE, size=13)
b += box(445, 110, 150, 70, ['Decryption', 'algorithm', 'X = D(K, Y)'], BLUE, size=13)
b += box(640, 120, 140, 50, ['Plaintext', 'output X'], GREEN, size=13)
b += arrow(160, 145, 205, 145) + arrow(355, 145, 445, 145, 'ciphertext Y', 400, 134) + arrow(595, 145, 640, 145)
b += arrow(330, 52, 280, 110, None) + arrow(470, 52, 520, 110, None)
b += text(400, 80, 'secure channel for key exchange', 12, italic=True)
b += box(325, 220, 150, 44, ['Cryptanalyst', 'estimates X and K'], PINK, size=13)
b += arrow(400, 220, 400, 148, None, dash=True)
save('symm', svg(800, 285, b, 'Simplified model of symmetric encryption'))

# 9 rail fence -----------------------------------------------------
p = 'EDUCATETHEYOUNGMIND'; d = 3; sp = 38; x0 = 50; y0 = 50; dy = 52
pos = []; r = 0; s = 1
for i in range(len(p)):
    pos.append(r)
    if r == 0: s = 1
    elif r == d-1: s = -1
    r += s
b = ''
for i in range(len(p)-1):
    b += f'<line x1="{x0+i*sp}" y1="{y0+pos[i]*dy}" x2="{x0+(i+1)*sp}" y2="{y0+pos[i+1]*dy}" stroke="#9aa3b0" stroke-width="1.5" stroke-dasharray="4 3"/>'
cols = [BLUE, GREEN, CREAM]
for i, c in enumerate(p):
    b += f'<circle cx="{x0+i*sp}" cy="{y0+pos[i]*dy}" r="14" fill="{cols[pos[i]]}" stroke="{INK}" stroke-width="1.3"/>' + text(x0+i*sp, y0+pos[i]*dy+5, c, 15, True)
for k in range(3): b += text(x0 + 18*sp + 50, y0 + k*dy + 5, f'Rail {k+1}', 13, anchor='start', italic=True)
rows = ['', '', '']
for c, q in zip(p, pos): rows[q] += c
b += text(30, 190, f'Read rail 1, then rail 2, then rail 3:  {rows[0]} | {rows[1]} | {rows[2]}', 14, True, 'start')
b += text(30, 214, f'Ciphertext = {"".join(rows)}', 14, True, 'start')
save('railfence', svg(860, 230, b, 'Rail fence cipher of depth 3 zig-zag for EDUCATE THE YOUNG MIND'))

# 10 Playfair rules ------------------------------------------------
M = ['MONAR', 'CHYBD', 'EFGIK', 'LPQST', 'UVWXZ']
def grid(ox, oy, hl, title, cap):
    cs = 34; s = text(ox + 2.5*cs, oy - 10, title, 14, True)
    for r_ in range(5):
        for c_ in range(5):
            f = '#ffffff'
            for (rr, cc, col) in hl:
                if (rr, cc) == (r_, c_): f = col
            s += f'<rect x="{ox+c_*cs}" y="{oy+r_*cs}" width="{cs}" height="{cs}" fill="{f}" stroke="{INK}" stroke-width="1"/>' + text(ox+c_*cs+cs/2, oy+r_*cs+cs/2+5, M[r_][c_], 15, True)
    s += text(ox + 2.5*cs, oy + 5*cs + 20, cap, 12)
    return s
b = grid(20, 40, [(0, 3, '#f9d9e8'), (0, 4, '#f9d9e8')], 'Same row', 'AR gives RM (each letter moves right)')
b += grid(270, 40, [(0, 0, '#f9d9e8'), (4, 0, '#f9d9e8')], 'Same column', 'MU gives CM (each letter moves down)')
b += grid(520, 40, [(1, 1, '#f9d9e8'), (3, 3, '#f9d9e8'), (1, 3, '#d9f0e4'), (3, 1, '#d9f0e4')], 'Rectangle', 'HS gives BP (swap the columns)')
b += text(20, 270, 'Pink = plaintext pair.  Green = ciphertext letters (rectangle rule).  Matrix key: MONARCHY, I and J share a cell.', 12, anchor='start', italic=True)
save('playfair', svg(780, 285, b, 'The three Playfair rules shown on the MONARCHY matrix'))
print('figures written')
