from svglib import Svg, seq

def story():
    s = Svg(980, 225, 'Unit 4 story flow')
    names = [('Web threats\n(Table 17.1)', 'p'), ('3 approaches\nIP / transport / app', 'y'), ('SSL / TLS\nrecord + handshake', 'b'), ('HTTPS and\nSSH', 'g'), ('Wireless\nthreats + measures', 'p'), ('Mobile device\nsecurity', 'y'), ('IEEE 802.11\nnetwork + MPDU', 'b'), ('IEEE 802.11i\n5 phases, keys', 'g')]
    x = 10
    for i, (n, f) in enumerate(names):
        row = 0 if i < 4 else 1
        xi = 15 + (i % 4) * 240
        y = 25 if row == 0 else 135
        s.box(xi, y, 190, 70, n, f, bold=True)
        if i % 4 < 3: s.arrow(xi + 190, y + 35, xi + 240, y + 35)
    s.text(15, 12, 'Part 1: transport-level security', anchor='start', fs=12, bold=True)
    s.text(15, 125, 'Part 2: wireless security', anchor='start', fs=12, bold=True)
    return s.render()

def approaches():
    s = Svg(900, 370, 'Three approaches to web traffic security')
    cols = [(30, '(a) Network level', ['HTTP | FTP | SMTP', 'TCP', 'IP / IPsec'], ['b', 'b', 'g']),
            (320, '(b) Transport level', ['HTTP | FTP | SMTP', 'SSL or TLS', 'TCP', 'IP'], ['b', 'g', 'b', 'b']),
            (610, '(c) Application level', ['Kerberos | SMTP + S/MIME | HTTP', 'UDP | TCP', 'IP'], ['g', 'b', 'b'])]
    for x, t, rows, fl in cols:
        s.text(x + 130, 28, t, bold=True, fs=15)
        y = 50
        for r, f in zip(rows, fl):
            s.box(x, y, 260, 52, r, f)
            y += 62
    s.text(160, 335, 'Security below TCP:\ntransparent to apps, general purpose', fs=12)
    s.text(450, 335, 'Security just above TCP:\nSSL/TLS, built into browsers and servers', fs=12)
    s.text(740, 335, 'Security inside the application:\ntailored to that application', fs=12)
    return s.render()

def ssl_stack():
    s = Svg(760, 330, 'SSL protocol stack')
    s.box(60, 20, 140, 50, 'SSL Handshake\nProtocol', 'g', bold=True)
    s.box(215, 20, 150, 50, 'SSL Change Cipher\nSpec Protocol', 'g', bold=True)
    s.box(380, 20, 120, 50, 'SSL Alert\nProtocol', 'g', bold=True)
    s.box(515, 20, 180, 50, 'HTTP (and other\napplication data)', 'y', bold=True)
    s.box(60, 100, 635, 60, 'SSL Record Protocol', 'b', bold=True, fs=16)
    s.box(60, 190, 635, 50, 'TCP', 'v', bold=True, fs=16)
    s.box(60, 270, 635, 50, 'IP', 'v', bold=True, fs=16)
    for x in (130, 290, 440, 605): s.arrow(x, 70, x, 100)
    s.arrow(377, 160, 377, 190, both=True); s.arrow(377, 240, 377, 270, both=True)
    s.text(720, 60, 'upper\nlayer\n(SSL-\nspecific)', fs=11)
    return s.render()

def record_op():
    s = Svg(940, 400, 'SSL record protocol operation')
    st = [('Application\ndata', 'y'), ('1. Fragment', 'b'), ('2. Compress\n(optional)', 'b'), ('3. Add MAC', 'g'), ('4. Encrypt', 'g'), ('5. Append SSL\nrecord header', 'p')]
    for i, (n, f) in enumerate(st):
        x = 10 + i * 155
        s.box(x, 15, 140, 56, n, f, bold=True, fs=13)
        if i: s.arrow(x - 15, 43, x, 43)
        s.line(x + 70, 71, x + 70, 95, dash=True)
    X = lambda i: 10 + i * 155
    s.box(X(0), 100, 140, 44, 'message\n(any length)', 'w', fs=12)
    for k, t in enumerate(['frag 1', 'frag 2', '...']): s.box(X(1) + k * 47, 100, 45, 44, t, 'w', fs=12)
    for k, t in enumerate(['comp 1', 'comp 2', '...']): s.box(X(2) + k * 47, 100, 45, 44, t, 'w', fs=12)
    s.box(X(3), 100, 95, 44, 'compressed\nfragment', 'w', fs=12); s.box(X(3) + 95, 100, 45, 44, 'MAC', 'g', fs=12)
    s.box(X(4), 100, 66, 44, 'fragment', 'w', fs=11); s.box(X(4) + 66, 100, 34, 44, 'MAC', 'g', fs=11); s.box(X(4) + 100, 100, 40, 44, 'pad', 'g', fs=11)
    s.box(X(4) - 2, 148, 144, 22, 'ciphertext', 'g', fs=11, dash=True)
    s.box(X(5), 100, 34, 44, 'hdr', 'p', fs=11); s.box(X(5) + 34, 100, 106, 44, 'ciphertext', 'g', fs=12)
    s.text(X(0) + 70, 168, 'upper-layer\nmessage', fs=11)
    s.text(X(1) + 70, 175, 'each at most\n2^14 = 16384 bytes', fs=11)
    s.text(X(2) + 70, 175, 'lossless; grows by\nat most 1024 bytes', fs=11)
    s.text(X(3) + 70, 175, 'MAC over the\ncompressed data', fs=11)
    s.text(X(5) + 70, 175, 'sent in a TCP\nsegment', fs=11)
    s.text(470, 222, 'MAC = hash( MAC_write_secret || pad_2 || hash( MAC_write_secret || pad_1 || seq_num || type || length || fragment ) )', fs=13, bold=True)
    s.box(40, 245, 860, 140, '', 'w', dash=True)
    s.text(470, 265, 'Receiver does the reverse', bold=True, fs=14)
    rv = ['Decrypt', 'Verify MAC', 'Decompress', 'Reassemble', 'Deliver to\nhigher layer']
    for i, n in enumerate(rv):
        x = 60 + i * 168
        s.box(x, 285, 140, 56, n, 'b' if i != 1 else 'g', bold=True)
        if i: s.arrow(x - 28, 313, x, 313)
    s.text(470, 366, 'A bad MAC raises a fatal bad_record_mac alert.', fs=12)
    return s.render()

def record_format():
    s = Svg(900, 330, 'SSL record format')
    s.text(450, 22, 'SSL record (sent inside a TCP segment)', bold=True, fs=15)
    xs = [(20, 130, 'Content type\n(8 bits)', 'p'), (150, 130, 'Major version\n(8 bits)', 'p'), (280, 130, 'Minor version\n(8 bits)', 'p'), (410, 140, 'Compressed length\n(16 bits)', 'p')]
    for x, w, t, f in xs: s.box(x, 40, w, 56, t, f, fs=13, bold=True)
    s.box(550, 40, 170, 56, 'Plaintext\n(optionally compressed)', 'b', fs=13, bold=True)
    s.box(720, 40, 90, 56, 'MAC\n(0, 16 or 20 B)', 'g', fs=12, bold=True)
    s.box(810, 40, 80, 56, 'Padding\n(block only)', 'g', fs=12, bold=True)
    s.text(285, 115, 'header (5 bytes, in clear)', fs=12)
    s.line(20, 102, 550, 102)
    s.text(720, 115, 'Encrypted: plaintext + MAC + padding', fs=12)
    s.line(550, 102, 890, 102)
    s.text(450, 150, 'Content types:  20 change_cipher_spec   21 alert   22 handshake   23 application_data', fs=13)
    s.text(450, 170, 'Version: SSLv3 = 3.0 ; TLS 1.2 = 3.3 ;  Compressed length at most 2^14 + 2048 bytes', fs=13)
    s.text(450, 200, 'Higher-layer payload formats carried inside the Record Protocol', bold=True, fs=14)
    s.box(20, 215, 150, 50, '(a) Change Cipher Spec\n[ 1 ]  1 byte', 'y', fs=12)
    s.box(190, 215, 220, 50, '(b) Alert\n[ Level 1 | Alert 1 ]  2 bytes', 'y', fs=12)
    s.box(430, 215, 280, 50, '(c) Handshake\n[ Type 1 | Length 3 | Content >= 0 ]', 'y', fs=12)
    s.box(730, 215, 160, 50, '(d) Application data\nopaque to SSL', 'y', fs=12)
    s.text(450, 300, 'Alert level: warning = 1, fatal = 2. Handshake type: one of ten messages.', fs=12)
    return s.render()
