"""Generates the Unit 5 SVG figures. Output: cns/draft/parts/figs.json (id -> <div class="fig">..</div>). Used by u5_build.py."""
import json, os

BL, GR, AM, PK, PU, WH = '#eef3fc', '#ebf6f1', '#fbf4e6', '#f9edf3', '#f2eefb', '#ffffff'
INK = '#1a1d23'
DEFS = '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#1a1d23"/></marker></defs>'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def T(x, y, s, fs=13, anchor='middle', b=False, fill=INK, it=False):
    lines = s.split('\n')
    out = []
    for i, ln in enumerate(lines):
        yy = y + i * (fs + 3)
        out.append(f'<text x="{x}" y="{yy}" text-anchor="{anchor}" font-size="{fs}" font-family="inherit" fill="{fill}"'
                   f'{" font-weight=\"700\"" if b else ""}{" font-style=\"italic\"" if it else ""}>{esc(ln)}</text>')
    return ''.join(out)


def R(x, y, w, h, s='', fill=BL, fs=13, b=False, dash=False, rx=6, sw=1.4):
    r = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"{" stroke-dasharray=\"5 4\"" if dash else ""}/>'
    if s:
        n = len(s.split('\n'))
        ty = y + h / 2 - (n - 1) * (fs + 3) / 2 + fs * 0.35
        r += T(x + w / 2, ty, s, fs, b=b)
    return r


def C(cx, cy, r, s='', fill=WH, fs=14):
    out = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>'
    if s:
        out += T(cx, cy + fs * 0.35, s, fs, b=True)
    return out


def A(x1, y1, x2, y2, dash=False, both=False):
    mk = ' marker-start="url(#ar)"' if both else ''
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="1.5" marker-end="url(#ar)"{mk}'
            f'{" stroke-dasharray=\"6 4\"" if dash else ""}/>')


def L(x1, y1, x2, y2, dash=False, sw=1.5):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="{sw}"{" stroke-dasharray=\"6 4\"" if dash else ""}/>'


def P(pts, arrow=True, dash=False):
    d = 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.5"{" marker-end=\"url(#ar)\"" if arrow else ""}'
            f'{" stroke-dasharray=\"6 4\"" if dash else ""}/>')


def D(cx, cy, w, h, s, fill=AM, fs=12):
    pts = f'{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}'
    return f'<polygon points="{pts}" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>' + T(cx, cy - (len(s.split("\n")) - 1) * (fs + 3) / 2 + fs * 0.35, s, fs)


def fig(fid, w, h, body, label, cap, num):
    return (f'<div class="fig" id="{fid}"><svg class="wide" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{DEFS}'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="#fff"/>{body}</svg><figcaption>Figure {num} · {cap}</figcaption></div>')


FIGS = {}
NUM = [0]


def add(fid, w, h, body, label, cap):
    NUM[0] += 1
    FIGS[fid] = fig(fid, w, h, body, label, cap, NUM[0])


# ---------- story ----------
b = ''
items = [('PGP', 'e-mail:\nsign, encrypt,\ncompress, radix-64', BL), ('S/MIME', 'MIME + PKCS\nenveloped, signed,\nclear-signed', GR),
         ('IPsec', 'applications,\nbenefits, AH / ESP,\ntransport / tunnel', AM), ('SA, SAD, SPD', 'one-way SA,\npolicy, outbound\nand inbound steps', PK),
         ('ESP', 'format, padding,\nanti-replay, packet\nlayouts', PU), ('Combining SAs', 'bundles, four\nbasic cases', BL), ('IKE', 'DH, cookies,\nnonces, IKEv2,\nheader, payloads', GR)]
x = 10
for i, (h, s, f) in enumerate(items):
    b += R(x, 20, 124, 100, '', f)
    b += T(x + 62, 42, h, 14, b=True) + T(x + 62, 64, s, 12)
    if i < len(items) - 1:
        b += A(x + 124, 70, x + 138, 70)
    x += 138
b += T(490, 150, 'Unit 5 in one line: protect e-mail (PGP, S/MIME), then protect IP itself (IPsec), with keys set up by IKE.', 13, it=True)
add('fig-story', 980, 170, b, 'Story of Unit 5', 'The story of Unit 5, from e-mail security to IPsec and IKE.')

# ---------- PGP auth ----------
def row_boxes(y, defs, h=46):
    """defs: list of (label, w, fill, dashed). returns svg, list of (xleft, xright) per box. Boxes placed left to right with 34px gaps."""
    s, pos, x = '', [], 20
    for lab, w, f, d in defs:
        s += R(x, y, w, h, lab, f, 12, dash=d)
        pos.append((x, x + w))
        x += w + 34
    for i in range(len(pos) - 1):
        s += A(pos[i][1], y + h / 2, pos[i + 1][0], y + h / 2)
    return s, pos


b = T(20, 24, 'Source A (sender)', 14, 'start', True)
s, p = row_boxes(40, [('Message\nM', 70, WH, False), ('SHA-1\nH(M)', 80, BL, False), ('RSA encrypt\nEP(PRa, ·)', 110, GR, False), ('Prepend\nsig ‖ M', 90, AM, False), ('Compress\nZ', 80, PK, False), ('Radix-64\nR64', 80, PU, False)])
b += s
b += P([(55, 40), (55, 28), (p[3][0] + 45, 28), (p[3][0] + 45, 40)])      # M goes to the concatenation too
b += T(p[2][0] + 55, 112, 'sender\'s private key PRa', 12, fill='#5f6670') + A(p[2][0] + 55, 100, p[2][0] + 55, 86)
b += A(p[5][1], 63, p[5][1] + 60, 63) + T(p[5][1] + 30, 56, 'to e-mail', 12, fill='#5f6670')
b += T(20, 160, 'Destination B (receiver)', 14, 'start', True)
s, q = row_boxes(176, [('R64⁻¹\nradix-64 decode', 110, PU, False), ('Decompress\nZ⁻¹', 90, PK, False), ('Split\nsig | M', 80, AM, False), ('RSA decrypt\nDP(PUa, sig)', 112, GR, False), ('Compare\nH = H′ ?', 90, WH, False)])
b += s
b += R(q[3][0], 240, 112, 40, 'SHA-1 of M\nH′ = H(M)', BL, 12)
b += P([(q[2][1] - 40, 222), (q[2][1] - 40, 260), (q[3][0], 260)]) + P([(q[3][1] + 17, 260), (q[4][0] + 45, 260), (q[4][0] + 45, 222)])
b += T(q[3][0] + 56, 166, 'sender\'s public key PUa', 12, fill='#5f6670') + A(q[3][0] + 56, 170, q[3][0] + 56, 176)
b += T(q[4][1] + 80, 195, 'match: authentic,\nelse reject', 12, fill='#5f6670') + A(q[4][1], 199, q[4][1] + 40, 199)
add('fig-pgp-auth', 760, 300, b, 'PGP authentication only', 'PGP authentication only (digital signature). H = SHA-1 hash, EP/DP = RSA with the sender\'s private/public key, ‖ = concatenation, Z = ZIP.')

# ---------- PGP confidentiality ----------
b = T(20, 24, 'Source A (sender)', 14, 'start', True)
s, p = row_boxes(40, [('Message\nM', 70, WH, False), ('Compress\nZ', 80, PK, False), ('CAST-128 / IDEA / 3DES\nEC(Ks, ·)', 160, GR, False), ('Prepend\nEP(PUb,Ks) ‖ ·', 118, AM, False), ('Radix-64\nR64', 80, PU, False)])
b += s
b += R(p[2][0] + 30, 118, 100, 36, 'random 128-bit\nsession key Ks', BL, 12) + A(p[2][0] + 80, 118, p[2][0] + 80, 86)
b += R(p[3][0] + 4, 118, 110, 36, 'RSA encrypt Ks\nEP(PUb, Ks)', GR, 12)
b += P([(p[2][0] + 130, 136), (p[3][0] + 4, 136)]) + A(p[3][0] + 59, 118, p[3][0] + 59, 86)
b += T(p[3][0] + 59, 174, 'with receiver\'s public key PUb', 12, fill='#5f6670')
b += A(p[4][1], 63, p[4][1] + 60, 63) + T(p[4][1] + 30, 56, 'to e-mail', 12, fill='#5f6670')
b += T(20, 206, 'Destination B (receiver)', 14, 'start', True)
s, q = row_boxes(222, [('R64⁻¹\ndecode', 90, PU, False), ('Split\nkey block | data', 100, AM, False), ('RSA decrypt\nDP(PRb, ·) → Ks', 130, GR, False), ('Decrypt data\nDC(Ks, ·)', 120, GR, False), ('Decompress\nZ⁻¹', 90, PK, False), ('Message\nM', 70, WH, False)])
b += s
b += P([(q[1][1] - 20, 268), (q[1][1] - 20, 290), (q[3][0] + 60, 290), (q[3][0] + 60, 268)])
b += T(q[1][1] + 70, 305, 'encrypted message part', 12, fill='#5f6670')
b += T(q[2][0] + 65, 212, 'receiver\'s private key PRb', 12, fill='#5f6670') + A(q[2][0] + 65, 215, q[2][0] + 65, 222)
add('fig-pgp-conf', 860, 320, b, 'PGP confidentiality only', 'PGP confidentiality only. A fresh session key Ks encrypts the compressed message; Ks is encrypted with the receiver\'s public key and prepended.')

# ---------- PGP both ----------
b = T(20, 22, 'Source A', 14, 'start', True)
s, p = row_boxes(34, [('M', 44, WH, False), ('SHA-1\nH', 66, BL, False), ('EP\nPRa', 62, GR, False), ('sig ‖ M', 70, AM, False), ('Z', 44, PK, False), ('EC\nKs', 56, GR, False), ('EP(PUb,Ks)\n‖ ·', 96, AM, False), ('R64', 56, PU, False)], 46)
b += s
b += P([(42, 34), (42, 24), (p[3][0] + 35, 24), (p[3][0] + 35, 34)])
b += R(p[5][0] - 12, 112, 80, 36, 'random Ks', BL, 12) + A(p[5][0] + 28, 112, p[5][0] + 28, 80) + T(p[2][0] + 31, 124, 'PRa', 12, fill='#5f6670') + A(p[2][0] + 31, 112, p[2][0] + 31, 80)
b += R(p[6][0], 112, 98, 36, 'EP(PUb, Ks)', GR, 12) + A(p[5][0] + 68, 130, p[6][0], 130) + A(p[6][0] + 49, 112, p[6][0] + 49, 80)
b += T(p[6][0] + 49, 166, 'PUb', 12, fill='#5f6670')
b += A(p[7][1], 57, p[7][1] + 50, 57)
b += T(430, 200, 'Order: sign (on uncompressed M) → compress → encrypt → radix-64.  Receiver undoes it in reverse: R64⁻¹ → decrypt → decompress → verify signature.', 12, it=True)
b += T(20, 232, 'Destination B', 14, 'start', True)
s, q = row_boxes(244, [('R64⁻¹', 66, PU, False), ('DC(Ks)', 70, GR, False), ('Z⁻¹', 50, PK, False), ('Split', 56, AM, False), ('DP(PUa)', 76, GR, False), ('H′ = H(M)', 86, BL, False), ('Compare', 80, WH, False)], 46)
b += s
b += T(q[1][0] + 35, 306, 'Ks recovered earlier with DP(PRb, key block)', 11, 'start', fill='#5f6670')
add('fig-pgp-both', 900, 320, b, 'PGP confidentiality and authentication', 'PGP confidentiality and authentication together: sign first, compress, encrypt with Ks, then encrypt Ks with the receiver\'s public key.')

# ---------- PGP transmission & reception flow ----------
b = T(20, 22, '(a) Transmission at A', 14, 'start', True)
b += R(20, 36, 86, 46, 'Message M', WH, 12)
b += D(168, 59, 92, 50, 'Signature\nrequired?', AM, 11)
b += A(106, 59, 122, 59)
b += R(238, 36, 140, 46, 'SHA-1: H(M)\nEP(PRa, H) ‖ M', GR, 12) + A(214, 59, 238, 59) + T(226, 50, 'yes', 11)
b += P([(168, 84), (168, 100), (452, 100), (452, 84)]) + T(172, 112, 'no', 11, 'start')
b += R(406, 36, 80, 46, 'Compress\nZ', PK, 12) + A(378, 59, 406, 59)
b += D(560, 59, 120, 56, 'Confidentiality\nrequired?', AM, 11) + A(486, 59, 500, 59)
b += R(636, 36, 140, 46, 'random Ks; EC(Ks, ·)\nprepend EP(PUb, Ks)', GR, 12) + A(620, 59, 636, 59) + T(628, 50, 'yes', 11)
b += R(806, 36, 80, 46, 'Radix-64\nR64', PU, 12) + A(776, 59, 806, 59)
b += P([(560, 84), (560, 118), (846, 118), (846, 82)]) + T(564, 112, 'no', 11, 'start')
b += T(846, 18, 'to e-mail', 12, fill='#5f6670') + A(846, 22, 846, 34) if False else ''
b += A(886, 59, 900, 59)
b += T(20, 160, '(b) Reception at B', 14, 'start', True)
b += R(20, 176, 86, 46, 'Radix-64\ndecode R64⁻¹', PU, 12)
b += D(190, 199, 100, 50, 'Encrypted?', AM, 11) + A(106, 199, 140, 199)
b += R(256, 176, 140, 46, 'DP(PRb, key) → Ks\nDC(Ks, data)', GR, 12) + A(240, 199, 256, 199) + T(248, 190, 'yes', 11)
b += P([(190, 224), (190, 242), (464, 242), (464, 224)]) + T(194, 254, 'no', 11, 'start')
b += R(424, 176, 80, 46, 'Decompress\nZ⁻¹', PK, 12) + A(396, 199, 424, 199)
b += D(576, 199, 100, 50, 'Signed?', AM, 11) + A(504, 199, 526, 199)
b += R(646, 176, 160, 46, 'DP(PUa, sig) → H\nH′ = H(M); H = H′ ?', GR, 12) + A(626, 199, 646, 199) + T(636, 190, 'yes', 11)
b += R(828, 176, 70, 46, 'Message\nM', WH, 12) + A(806, 199, 828, 199)
b += P([(576, 224), (576, 262), (863, 262), (863, 222)]) + T(580, 256, 'no', 11, 'start')
add('fig-pgp-flow', 910, 290, b, 'PGP transmission and reception flow', 'Transmission and reception of PGP messages. Signature and encryption are optional; the order is sign → compress → encrypt → radix-64 at A and the reverse at B.')

# ---------- MIME / S/MIME overview ----------
b = T(20, 22, 'RFC 5322 message with MIME', 14, 'start', True)
b += R(20, 34, 300, 160, '', WH)
b += T(30, 54, 'From: asha@college.edu', 12, 'start') + T(30, 71, 'To: ravi@company.in', 12, 'start') + T(30, 88, 'Subject: Offer letter', 12, 'start') + T(30, 105, 'Date: ...    Message-ID: ...', 12, 'start')
b += R(28, 112, 284, 66, '', BL)
b += T(34, 126, 'MIME-Version: 1.0', 12, 'start', True) + T(34, 141, 'Content-Type: multipart/mixed ...', 12, 'start', True) + T(34, 156, 'Content-Transfer-Encoding: base64', 12, 'start', True) + T(34, 171, 'Content-ID, Content-Description', 12, 'start', True)
b += T(30, 188, '(blank line)  then the body', 12, 'start', it=True)
b += T(20, 216, 'MIME adds five header fields (blue) to the RFC 5322 header.', 12, 'start', fill='#5f6670')
b += T(360, 22, 'S/MIME processing of a MIME entity', 14, 'start', True)
b += R(360, 40, 130, 46, 'MIME entity\n(message or part)', WH, 12)
b += R(520, 40, 150, 46, 'S/MIME: sign,\nencrypt, or both', GR, 12) + A(490, 63, 520, 63)
b += R(700, 40, 120, 46, 'PKCS object\n(binary)', AM, 12) + A(670, 63, 700, 63)
b += T(595, 100, '+ algorithm IDs, certificates', 11, fill='#5f6670')
b += R(700, 130, 220, 56, 'new MIME entity:\napplication/pkcs7-mime\n(base64 encoded)', PU, 12) + A(760, 86, 760, 130)
b += R(360, 130, 190, 56, 'three forms:\nenvelopedData, signedData,\nclear-signed (multipart/signed)', BL, 11) + A(595, 86, 500, 130)
b += P([(850, 186), (850, 210), (430, 210), (430, 188)], dash=True) if False else ''
b += T(810, 208, 'then sent inside a normal RFC 5322 message', 12, it=True)
add('fig-mime-smime', 940, 240, b, 'MIME and S/MIME overview', 'MIME and S/MIME overview: S/MIME turns a MIME entity into a PKCS object and wraps it as a new MIME entity.')

# ---------- IPsec scenario (Fig 20.1) ----------
b = ''
def lan(x, y, name):
    s = R(x, y, 200, 110, '', WH, dash=True) + T(x + 100, y + 20, name, 13, b=True)
    s += R(x + 14, y + 36, 80, 28, 'Server', BL, 12) + R(x + 106, y + 36, 80, 28, 'Workstation', BL, 12)
    s += R(x + 14, y + 74, 172, 26, 'LAN: plain IP traffic', '#f6f8fb', 12)
    return s
b += lan(10, 20, 'Corporate LAN (HQ)') + lan(770, 20, 'Branch LAN')
b += R(250, 40, 110, 70, 'Router / firewall\nwith IPsec', GR, 12) + R(640, 40, 110, 70, 'Router / firewall\nwith IPsec', GR, 12)
b += L(210, 75, 250, 75) + L(750, 75, 770, 75)
b += R(390, 22, 220, 106, '', '#f6f8fb', rx=40) + T(500, 70, 'Internet or private WAN', 14, b=True) + T(500, 92, 'IPsec-protected traffic', 12)
b += L(360, 75, 390, 75) + L(610, 75, 640, 75)
b += R(20, 190, 340, 40, 'IP header | IPsec header | secure IP payload', AM, 13)
b += T(190, 184, 'what travels across the WAN', 12, fill='#5f6670')
b += R(390, 215, 220, 44, 'Roaming user (laptop)\nIPsec client in the workstation', BL, 12) + L(500, 215, 500, 128)
b += T(500, 284, 'Gateways encrypt/decrypt for the LANs (transparent to hosts). A dial-in user must run IPsec on his own machine.', 12, it=True)
add('fig-ipsec-scenario', 980, 300, b, 'Typical IPsec scenario', 'A typical IPsec scenario (Stallings Fig 20.1): two LANs joined through IPsec gateways, plus a remote user.')

# ---------- transport vs tunnel ----------
b = T(20, 22, 'Transport mode: host to host', 14, 'start', True)
b += R(30, 40, 110, 44, 'Host A', BL) + R(660, 40, 110, 44, 'Host B', BL)
b += R(140, 52, 520, 20, '', '#f6f8fb', rx=10) + T(400, 67, 'Internet routers: see the real IP header only', 11) + L(140, 62, 140, 62)
b += T(400, 112, 'One ESP/AH SA between the two hosts (end-to-end)', 12, fill='#5f6670')
segs = [('IP header\n(original)', 110, WH), ('ESP\nheader', 70, AM), ('TCP + data', 150, GR), ('ESP\ntrailer', 70, AM), ('ESP\nauth', 60, PK)]
x = 160
for s_, w, f in segs:
    b += R(x, 126, w, 40, s_, f, 11); x += w
b += L(160 + 110 + 70, 172, 160 + 110 + 70 + 150 + 70, 172, sw=3) + T(160 + 110 + 70 + 110, 188, 'encrypted: TCP segment + trailer', 11)
b += T(20, 226, 'Tunnel mode: gateway to gateway (VPN)', 14, 'start', True)
b += R(10, 244, 80, 40, 'Host A', BL) + R(110, 244, 100, 40, 'Gateway 1', GR) + R(590, 244, 100, 40, 'Gateway 2', GR) + R(710, 244, 80, 40, 'Host B', BL)
b += L(90, 264, 110, 264) + L(690, 264, 710, 264)
b += R(210, 252, 380, 24, '', '#f6f8fb', rx=12) + T(400, 269, 'tunnel through the Internet (outer IP header only is visible)', 11)
b += T(400, 306, 'Hosts need no IPsec; one SA protects all traffic between the two sites', 12, fill='#5f6670')
segs = [('New IP\nheader', 90, WH), ('ESP\nheader', 66, AM), ('Original IP\nheader', 100, BL), ('TCP + data', 110, GR), ('ESP\ntrailer', 66, AM), ('ESP\nauth', 56, PK)]
x = 160
for s_, w, f in segs:
    b += R(x, 322, w, 40, s_, f, 11); x += w
b += L(160 + 90 + 66, 368, 160 + 90 + 66 + 100 + 110 + 66, 368, sw=3) + T(160 + 90 + 66 + 138, 384, 'encrypted: inner IP packet + trailer', 11)
add('fig-modes', 820, 400, b, 'Transport mode and tunnel mode', 'Transport mode protects the payload end to end; tunnel mode wraps the whole IP packet between gateways.')

# ---------- SPD / SAD processing ----------
b = T(20, 20, 'Outbound IP packet', 14, 'start', True)
b += R(60, 30, 200, 34, 'Outbound IP packet (from TCP/UDP)', WH, 12) + A(160, 64, 160, 84)
b += R(60, 84, 200, 36, 'Search SPD for a match\n(selectors)', BL, 12) + A(160, 120, 160, 142)
b += D(160, 172, 160, 56, 'Policy found?', AM, 12)
b += T(98, 224, 'no match', 11, 'end') + P([(80, 172), (30, 172), (30, 250)]) + R(0, 250, 100, 30, 'Discard + error', PK, 12)
b += A(160, 200, 160, 226) + R(100, 226, 120, 30, 'Determine policy', BL, 12)
b += A(160, 256, 160, 276)
b += T(172, 272, '', 11)
b += R(0, 296, 90, 30, 'DISCARD', PK, 12) + R(110, 296, 100, 30, 'BYPASS', BL, 12) + R(230, 296, 110, 30, 'PROTECT', GR, 12)
b += L(160, 276, 160, 284) + L(45, 284, 285, 284) + A(45, 284, 45, 296) + A(160, 284, 160, 296) + A(285, 284, 285, 296)
b += A(160, 326, 160, 350) + T(168, 346, 'forward', 11, 'start')
b += A(285, 326, 285, 346) + R(220, 346, 160, 36, 'Search SAD for SA\n(none: start IKE, add entry)', GR, 11) + A(285, 382, 285, 404) + R(220, 404, 160, 36, 'Process: AH / ESP\n(encrypt, authenticate)', GR, 12) + A(285, 440, 285, 462) + R(220, 462, 160, 28, 'Forward to network', WH, 12)
b += T(500, 20, 'Inbound IP packet', 14, 'start', True)
b += R(500, 30, 200, 34, 'Inbound IP packet (from network)', WH, 12) + A(600, 64, 600, 84)
b += D(600, 124, 200, 70, 'IP Protocol / Next Header\n= ESP or AH ?', AM, 11)
b += A(600, 159, 600, 190) + T(608, 180, 'yes (secured)', 11, 'start')
b += R(500, 190, 200, 36, 'Search SAD: SPI, dest\naddress, protocol', GR, 12) + A(600, 226, 600, 246)
b += D(600, 272, 160, 50, 'SA found?', AM, 12)
b += P([(520, 272), (430, 272), (430, 300)]) + T(500, 262, 'no', 11, 'end') + R(380, 300, 100, 28, 'Discard', PK, 12)
b += A(600, 297, 600, 322) + T(608, 316, 'yes', 11, 'start') + R(500, 322, 200, 36, 'AH / ESP processing:\nreplay check, ICV, decrypt', GR, 12) + A(600, 358, 600, 380)
b += R(500, 380, 200, 36, 'Strip IP header;\ndeliver to TCP / UDP', WH, 12)
b += P([(700, 124), (790, 124), (790, 160)]) + T(745, 116, 'no (plain)', 11) + R(730, 160, 150, 36, 'Search SPD for packet', BL, 12) + A(805, 196, 805, 216)
b += R(730, 216, 150, 60, 'BYPASS: strip header,\ndeliver to TCP / UDP\nPROTECT / DISCARD /\nno match: discard', AM, 11)
add('fig-spd-sad', 900, 500, b, 'SPD and SAD processing', 'IPsec processing model: outbound (left) and inbound (right) packets with the SPD and SAD lookups (after Stallings Figs 20.3 and 20.4).')

# ---------- ESP format ----------
b = T(20, 20, 'bit 0', 12, 'start', fill='#5f6670') + T(390, 20, '16', 12, fill='#5f6670') + T(620, 20, 'bit 31', 12, 'end', fill='#5f6670')
x0, W = 20, 600
rows = [('Security Parameters Index (SPI), 32 bits', 0, 1, BL), ('Sequence Number, 32 bits', 0, 1, BL)]
b += R(x0, 30, W, 30, 'Security Parameters Index (SPI), 32 bits', BL) + R(x0, 60, W, 30, 'Sequence Number, 32 bits', BL)
b += R(x0, 90, W, 76, 'Payload Data (variable)\n(IV first, if the cipher needs one)\ntransport segment, or whole IP packet in tunnel mode', GR)
b += R(x0, 166, W, 26, 'TFC padding (tunnel mode only, optional)', '#f6f8fb', 12, dash=True)
b += R(x0, 192, W, 30, 'Padding (0 to 255 bytes)', GR)
b += R(x0 + 300, 222, 150, 30, 'Pad Length (8)', GR) + R(x0 + 450, 222, 150, 30, 'Next Header (8)', GR)
b += R(x0, 222, 300, 30, '(padding continues)', WH, 12)
b += R(x0, 252, W, 30, 'Integrity Check Value (ICV), variable, optional (whole 32-bit words)', PK)
b += L(x0 + W + 14, 90, x0 + W + 14, 252, sw=3) + T(x0 + W + 24, 168, 'covered by\nencryption', 12, 'start')
b += L(x0 + W + 54 + 40, 30, x0 + W + 94, 282, sw=0) if False else ''
b += L(x0 - 12, 30, x0 - 12, 252, sw=3)
b += T(x0 + W + 24, 140, '', 12)
b += T(670, 60, 'authenticated:\nSPI to Next Header\n(the ICV is computed\nover everything above it,\nafter encryption)', 12, 'start', fill='#5f6670')
b += T(x0, 304, 'Left bar = authenticated; right bar = encrypted. SPI and Sequence Number stay in clear so the receiver can find the SA and check replay before decrypting.', 12, 'start', it=True)
add('fig-esp-format', 900, 322, b, 'ESP packet format', 'ESP packet format (Stallings Fig 20.5): header (SPI, sequence number), payload, trailer (padding, pad length, next header) and ICV.')


# ---------- packet layouts ----------
def pkt_row(y, label, segs, enc, auth, x0=20, h=34, fs=11):
    s = T(x0, y - 8, label, 12, 'start', True)
    xs, x = [], x0
    for lab, w, f in segs:
        s += R(x, y, w, h, lab, f, fs, rx=3)
        xs.append((x, x + w)); x += w
    ea, eb = xs[enc[0]][0], xs[enc[1]][1]
    aa, ab = xs[auth[0]][0], xs[auth[1]][1]
    s += L(ea, y + h + 8, eb, y + h + 8, sw=4) + T((ea + eb) / 2, y + h + 24, 'encrypted', 11)
    s += L(aa, y + h + 32, ab, y + h + 32, sw=2, dash=True) + T((aa + ab) / 2, y + h + 47, 'authenticated', 11, fill='#5f6670')
    return s


b = pkt_row(36, '(a) Transport mode, IPv4', [('orig IP\nheader', 70, WH), ('ESP\nheader', 60, AM), ('TCP', 60, GR), ('Data', 150, GR), ('ESP\ntrailer', 70, AM), ('ESP\nauth', 60, PK)], (2, 4), (1, 4))
b += pkt_row(150, '(b) Transport mode, IPv6', [('orig IP\nheader', 66, WH), ('ext hdrs\n(hop, route,\nfrag)', 76, WH), ('ESP\nheader', 56, AM), ('dest\noptions', 56, GR), ('TCP', 50, GR), ('Data', 110, GR), ('ESP\ntrailer', 62, AM), ('ESP\nauth', 54, PK)], (3, 6), (2, 6), fs=10)
b += T(20, 262, 'IPv4: the IP header is not protected by ESP. IPv6: ESP is an end-to-end payload, so routers ignore it;\nthe destination options header may sit after ESP (encrypted) or before it (clear).', 12, 'start', it=True)
add('fig-esp-transport', 700, 290, b, 'Transport mode ESP layouts', 'Transport-mode ESP packet layouts for IPv4 and IPv6 (Stallings Fig 20.8b).')

b = pkt_row(36, '(a) Tunnel mode, IPv4', [('new IP\nheader', 66, WH), ('ESP\nheader', 56, AM), ('orig IP\nheader', 66, BL), ('TCP', 50, GR), ('Data', 100, GR), ('ESP\ntrailer', 62, AM), ('ESP\nauth', 54, PK)], (2, 5), (1, 5))
b += pkt_row(150, '(b) Tunnel mode, IPv6', [('new IP\nheader', 60, WH), ('new ext\nhdrs', 52, WH), ('ESP\nheader', 52, AM), ('orig IP\nheader', 56, BL), ('orig ext\nhdrs', 52, BL), ('TCP', 44, GR), ('Data', 70, GR), ('ESP\ntrailer', 56, AM), ('ESP\nauth', 48, PK)], (3, 7), (2, 7), fs=10)
b += T(20, 262, 'The whole original IP packet (header included) is encrypted.\nRouters see only the new outer header, which names the gateways.', 12, 'start', it=True)
add('fig-esp-tunnel', 700, 290, b, 'Tunnel mode ESP layouts', 'Tunnel-mode ESP packet layouts for IPv4 and IPv6 (Stallings Fig 20.8c).')

# ---------- anti-replay ----------
b = T(20, 20, 'Before: N = 20, W = 8, window = 13 to 20 (marked: 16, 18, 19, 20)', 13, 'start', True)
cw, x0 = 40, 20
def cells(y, lo, hi, N, Wd, marked):
    s = ''
    for i, v in enumerate(range(lo, hi + 1)):
        x = x0 + i * cw
        inwin = N - Wd + 1 <= v <= N
        f = (GR if v in marked else BL) if inwin else '#eeeeee'
        s += R(x, y, cw, 34, str(v), f, 13, rx=0)
        if inwin and v in marked:
            s += T(x + cw / 2, y + 50, '✓', 13)
    xa, xb = x0 + (N - Wd + 1 - lo) * cw, x0 + (N - lo + 1) * cw
    s += L(xa, y - 6, xb, y - 6, sw=3) + T((xa + xb) / 2, y - 12, f'window {N-Wd+1} to {N}', 12)
    s += T(x0 + 2, y + 70, 'left of window: reject', 12, 'start') + T(xa + 30, y + 70, '', 12)
    s += T(xb + 6, y + 70, 'right of window: authenticate, then slide', 12, 'start')
    return s
b += cells(54, 10, 28, 20, 8, {16, 18, 19, 20})
b += T(20, 160, 'After seq 21, 15 accepted, then 26 (right edge moves to 26): window 19 to 26 (marked: 19, 20, 21, 26)', 13, 'start', True)
b += cells(194, 10, 28, 26, 8, {19, 20, 21, 26})
b += T(20, 292, 'Inside window: not marked and ICV ok → accept and mark. Marked (duplicate) or ICV bad → reject.\nA packet that falls off the left edge is dropped even if it was never seen.', 12, 'start', it=True)
add('fig-replay', 880, 316, b, 'Anti-replay window', 'Anti-replay window with W = 8: left, inside and right of the window, and how the window slides (grey cells are outside).')

# ---------- combining SAs: 4 cases ----------
b = ''
def host(x, y, t, f=BL): return R(x, y, 84, 36, t, f, 12)
def gw(x, y, t): return R(x, y, 90, 36, t, GR, 12)
# case 1
b += T(10, 20, 'Case 1: end-to-end between hosts (transport SA, or ESP-in-AH, or tunnel SA)', 13, 'start', True)
b += host(60, 30, 'Host A') + host(560, 30, 'Host B') + A(144, 48, 560, 48, both=True) + T(352, 42, 'one or two SAs (AH / ESP), hosts run IPsec', 12)
b += T(10, 104, 'Case 2: gateway to gateway only (tunnel SA); hosts run no IPsec', 13, 'start', True)
b += host(10, 114, 'Host A') + gw(140, 114, 'Gateway 1') + gw(480, 114, 'Gateway 2') + host(630, 114, 'Host B')
b += L(94, 132, 140, 132) + L(570, 132, 630, 132) + A(230, 132, 480, 132, both=True) + T(355, 126, 'tunnel SA (Internet)', 12)
b += T(10, 188, 'Case 3: case 2 plus end-to-end SA between the hosts', 13, 'start', True)
b += host(10, 198, 'Host A') + gw(140, 198, 'Gateway 1') + gw(480, 198, 'Gateway 2') + host(630, 198, 'Host B')
b += L(94, 216, 140, 216) + L(570, 216, 630, 216) + A(230, 216, 480, 216, both=True) + T(355, 210, 'gateway tunnel SA', 12)
b += L(52, 234, 52, 246) + P([(52, 246), (672, 246), (672, 234)], arrow=True) + T(360, 262, 'end-to-end SA (transport or tunnel) carried inside the gateway tunnel', 12)
b += T(10, 284, 'Case 4: remote host reaches an internal host through the firewall', 13, 'start', True)
b += host(10, 294, 'Remote host') + R(120, 294, 0, 0) + gw(400, 294, 'Firewall') + host(630, 294, 'Server')
b += A(94, 312, 400, 312, both=True) + T(250, 306, 'tunnel SA over the Internet', 12) + L(490, 312, 630, 312) + T(560, 338, 'optional 2nd SA to server', 12, fill='#5f6670')
add('fig-sa-cases', 780, 350, b, 'Four basic SA combinations', 'The four basic combinations of security associations (Stallings Fig 20.10).')

# ---------- IKEv2 exchanges ----------
b = T(330, 20, 'Initiator', 14, b=True) + T(760, 20, 'Responder', 14, b=True)
b += L(330, 28, 330, 352) + L(760, 28, 760, 352)
def msg(y, text, right=True):
    return (A(330, y, 760, y) if right else A(760, y, 330, y)) + T(545, y - 6, text, 11.5)
b += T(10, 46, '(a) Initial exchanges', 12, 'start', True)
b += msg(62, 'HDR, SAi1, KEi, Ni') + msg(88, 'HDR, SAr1, KEr, Nr, [CERTREQ]', False)
b += msg(120, 'HDR, SK{IDi, [CERT,] [CERTREQ,] [IDr,] AUTH, SAi2, TSi, TSr}') + msg(148, 'HDR, SK{IDr, [CERT,] AUTH, SAr2, TSi, TSr}', False)
b += T(780, 70, 'IKE_SA_INIT\n(algorithms, DH,\nnonces → IKE SA)', 11, 'start', fill='#5f6670') + T(780, 130, 'IKE_AUTH\n(authenticate,\nfirst IPsec SA)', 11, 'start', fill='#5f6670')
b += T(10, 190, '(b) CREATE_CHILD_SA exchange (more SAs / rekey)', 12, 'start', True)
b += msg(214, 'HDR, SK{[N], SA, Ni, [KEi], [TSi, TSr]}') + msg(242, 'HDR, SK{SA, Nr, [KEr], [TSi, TSr]}', False)
b += T(10, 284, '(c) Informational exchange (errors, status, delete)', 12, 'start', True)
b += msg(308, 'HDR, SK{[N,] [D,] [CP,] ...}') + msg(336, 'HDR, SK{[N,] [D,] [CP,] ...}', False)
b += T(10, 380, 'HDR = IKE header; SAx1 = offered/chosen algorithms and DH group; KEx = DH public value; Nx = nonce; IDx = identity; CERT/CERTREQ = certificate / request;', 11, 'start', fill='#5f6670')
b += T(10, 396, 'AUTH = authentication; SAx2 = algorithms for the IPsec SA; TSx = traffic selectors; N = Notify; D = Delete; CP = Configuration; SK{...} = encrypted and MAC-protected.', 11, 'start', fill='#5f6670')
add('fig-ike-exch', 940, 416, b, 'IKEv2 exchanges', 'IKEv2 exchanges (Stallings Fig 20.11): two initial exchanges, then CREATE_CHILD_SA and informational exchanges.')

# ---------- IKE header and generic payload header ----------
b = T(20, 18, 'bit 0', 11, 'start', fill='#5f6670') + T(180, 18, '8', 11, fill='#5f6670') + T(340, 18, '16', 11, fill='#5f6670') + T(500, 18, '24', 11, fill='#5f6670') + T(660, 18, '31', 11, 'end', fill='#5f6670')
u = 20  # px per bit
x0 = 20
def f32(y, parts, h=32):
    s, x = '', x0
    for lab, bits, f in parts:
        w = bits * u
        s += R(x, y, w, h, lab, f, 12, rx=0)
        x += w
    return s
b += f32(26, [('Initiator\'s Security Parameter Index (SPI), 64 bits', 32, BL)]) + f32(58, [('(Initiator SPI continued)', 32, BL)])
b += f32(90, [('Responder\'s SPI, 64 bits', 32, GR)]) + f32(122, [('(Responder SPI continued)', 32, GR)])
b += f32(154, [('Next Payload\n(8)', 8, AM), ('MjVer\n(4)', 4, PK), ('MnVer\n(4)', 4, PK), ('Exchange Type\n(8)', 8, AM), ('Flags (8)\nX X X I V R X X', 8, PU)], 40)
b += f32(194, [('Message ID, 32 bits', 32, BL)]) + f32(226, [('Length, 32 bits (header + all payloads, in octets)', 32, BL)])
b += T(20, 278, '(a) IKE header: 28 bytes. Flags: I = initiator, V = higher version supported, R = response; X = unused.', 12, 'start', it=True)
b += T(20, 310, 'Generic payload header (start of every IKE payload)', 13, 'start', True)
b += f32(320, [('Next Payload (8)', 8, AM), ('C', 1, PK), ('RESERVED (7)', 7, WH), ('Payload Length (16)', 16, BL)])
b += T(20, 376, '(b) 4 bytes. Next Payload = 0 for the last payload, else the type of the next one.\nC (critical) = 1: reject the whole message if this payload type is not understood; 0: skip it.', 12, 'start', it=True)
add('fig-ike-header', 700, 400, b, 'IKE header and generic payload header', 'IKE header format and generic payload header (Stallings Fig 20.12).')

# ---------- DH MITM ----------
b = T(110, 20, 'Alice', 14, b=True) + T(400, 20, 'Darth (attacker)', 14, b=True) + T(690, 20, 'Bob', 14, b=True)
b += L(110, 28, 110, 330) + L(400, 28, 400, 330) + L(690, 28, 690, 330)
b += A(110, 60, 400, 60) + T(255, 52, 'YA = 8 (Alice → Bob, intercepted)', 12)
b += A(400, 92, 690, 92) + T(545, 84, 'YD1 = 11 (fake "Alice" value)', 12)
b += A(690, 130, 400, 130) + T(545, 122, 'YB = 19 (Bob → Alice, intercepted)', 12)
b += A(400, 162, 110, 162) + T(255, 154, 'YD2 = 20 (fake "Bob" value)', 12)
b += R(10, 190, 200, 54, 'Alice: K1 = YD2^XA mod 23\n= 20^6 mod 23 = 16', BL, 12) + R(300, 190, 200, 54, 'Darth knows both:\nK1 = 16 (with Alice)\nK2 = 10 (with Bob)', PK, 12) + R(590, 190, 200, 54, 'Bob: K2 = YD1^XB mod 23\n= 11^15 mod 23 = 10', BL, 12)
b += T(400, 278, 'Alice and Bob think they share one key; in fact K1 ≠ K2 and Darth reads and re-encrypts every message.', 12, it=True)
b += T(400, 300, 'Fix: authenticate the DH values (digital signatures, certificates, pre-shared key).', 12, b=True)
add('fig-dh-mitm', 800, 340, b, 'Man-in-the-middle attack on Diffie-Hellman', 'Man-in-the-middle attack on plain Diffie-Hellman (q = 23, α = 5).')

# ---------- cookie exchange ----------
b = T(120, 20, 'Initiator (I)', 14, b=True) + T(620, 20, 'Responder (R)', 14, b=True)
b += L(120, 28, 120, 190) + L(620, 28, 620, 190)
b += A(120, 56, 620, 56) + T(370, 48, '1. message carrying cookie CKY-I', 12)
b += A(620, 96, 120, 96) + T(370, 88, '2. acknowledges CKY-I and adds its own CKY-R', 12)
b += A(120, 136, 620, 136) + T(370, 128, '3. CKY-I, CKY-R echoed + first DH message (public value, group)', 12)
b += T(660, 150, 'R computes the modular\nexponentiation only now', 12, 'start', fill='#5f6670')
b += A(620, 176, 120, 176) + T(370, 168, '4. R replies with its DH public value + nonce', 12)
b += T(20, 222, 'A forged source address never sees message 2, so it cannot send message 3:\nthe victim spends only a cheap hash, not a modular exponentiation.', 12, 'start', it=True)
b += T(20, 268, 'Cookie = fast hash (e.g. MD5) of source/destination IP, UDP ports and a local secret.', 12, 'start', b=True)
add('fig-cookie', 900, 284, b, 'Cookie exchange', 'The cookie exchange that defeats clogging attacks (schematic).')

os.makedirs(r'C:\Users\aniru\rl-study-guide\cns\draft\parts', exist_ok=True)
with open(r'C:\Users\aniru\rl-study-guide\cns\draft\parts\figs.json', 'w', encoding='utf-8') as f:
    json.dump(FIGS, f, ensure_ascii=False, indent=1)
print(len(FIGS), 'figures:', ', '.join(FIGS))
