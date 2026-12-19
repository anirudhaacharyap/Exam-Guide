from svglib import Svg

def mobile():
    s = Svg(900, 400, 'Mobile device security elements')
    s.box(20, 150, 150, 90, 'Mobile device', 'y', bold=True, fs=15)
    s.text(95, 262, 'Device security:\nlock, PIN, encryption,\nremote wipe, updates', fs=11)
    s.box(260, 30, 190, 60, 'Mobile device\nconfiguration server', 'g', bold=True)
    s.box(260, 290, 190, 60, 'Authentication /\naccess control server', 'g', bold=True)
    s.box(490, 150, 110, 90, 'Firewall\n(+ IDS / IPS)', 'p', bold=True)
    s.box(660, 150, 220, 90, 'Application /\ndatabase server', 'b', bold=True)
    s.arrow(170, 180, 490, 180, both=True)
    s.text(330, 168, 'Traffic security: SSL or IPsec VPN tunnel (encrypted)', fs=12)
    s.arrow(170, 215, 260, 300, label='', dash=True); s.text(120, 330, 'device + user authenticated;\nlimits on access set', fs=11, anchor='start')
    s.arrow(355, 90, 120, 150, dash=True)
    s.text(470, 55, 'configures the device to\nmatch the security policy', fs=11, anchor='start')
    s.arrow(450, 320, 545, 240, dash=True)
    s.arrow(600, 195, 660, 195, both=True)
    s.text(545, 116, 'Barrier security: firewall limits scope\nof data and application access', fs=11)
    s.text(450, 385, 'Three categories: device security, traffic security, barrier security', bold=True, fs=13)
    return s.render()

def arch802():
    s = Svg(900, 400, 'IEEE 802 protocol architecture')
    s.box(30, 40, 280, 60, 'Upper-layer protocols\n(e.g. IP, TCP)', 'y', bold=True)
    s.box(30, 120, 280, 60, 'Logical Link Control (LLC)', 'b', bold=True)
    s.box(30, 200, 280, 60, 'Media Access Control (MAC)', 'g', bold=True)
    s.box(30, 280, 280, 60, 'Physical', 'v', bold=True)
    for y in (100, 180, 260): s.arrow(170, y, 170, y + 20, both=True)
    s.text(170, 24, 'IEEE 802 reference model', bold=True)
    s.text(330, 90, 'OSI: Application ... Network', fs=11, anchor='start')
    s.text(330, 150, 'OSI: Data link (upper part)\nerror recovery: optional retransmit', fs=11, anchor='start')
    s.text(330, 230, 'OSI: Data link (lower part)\nframing, addressing, CRC, access control', fs=11, anchor='start')
    s.text(330, 310, 'OSI: Physical\nencode/decode, bits, medium, bands, antennas', fs=11, anchor='start')
    s.text(700, 40, 'Data units', bold=True, fs=14)
    s.box(610, 60, 270, 36, 'IP datagram', 'y', fs=12)
    s.box(610, 110, 270, 36, 'LLC header | IP datagram  =  MSDU', 'b', fs=12)
    s.box(610, 160, 270, 36, 'MAC hdr | MSDU | CRC  =  MPDU', 'g', fs=12)
    s.box(610, 210, 270, 36, 'bits on the radio / wire', 'v', fs=12)
    s.arrow(745, 96, 745, 110); s.arrow(745, 146, 745, 160); s.arrow(745, 196, 745, 210)
    s.text(745, 280, 'MSDU = MAC service data unit\nMPDU = MAC protocol data unit', fs=12)
    return s.render()

def mpdu():
    s = Svg(900, 400, 'IEEE 802.11 MAC protocol data unit format')
    s.text(450, 20, '(a) General IEEE 802 MPDU', bold=True, fs=14)
    items = [('MAC control', 'p', 150), ('Destination\nMAC address', 'p', 150), ('Source\nMAC address', 'p', 150), ('MAC service data unit\n(LLC data = MSDU)', 'b', 250), ('CRC\n(FCS)', 'g', 100)]
    x = 30
    for t, f, w in items:
        s.box(x, 34, w, 50, t, f, fs=12, bold=True); x += w
    s.line(30, 92, 480, 92); s.text(255, 106, 'MAC header', fs=12)
    s.line(780, 92, 880, 92); s.text(830, 106, 'MAC trailer', fs=12)
    s.text(450, 148, '(b) IEEE 802.11 MPDU (fields in octets)', bold=True, fs=14)
    f = [('Frame\ncontrol', 2, 'p'), ('Duration\n/ ID', 2, 'p'), ('Address 1\n(receiver)', 6, 'p'), ('Address 2\n(transmitter)', 6, 'p'), ('Address 3', 6, 'p'), ('Seq.\ncontrol', 2, 'p'), ('Address 4\n(optional)', 6, 'w'), ('QoS\ncontrol', 2, 'w'), ('Frame body = MSDU\n0 to 2312 octets', 0, 'b'), ('FCS', 4, 'g')]
    widths = [58, 58, 80, 86, 76, 58, 78, 52, 170, 54]
    x = 15
    for (t, n, fl), w in zip(f, widths):
        s.box(x, 162, w, 54, t, fl, fs=10, dash=(fl == 'w')); s.text(x + w / 2, 232, str(n) if n else 'var', fs=11); x += w
    s.line(15, 244, 15 + sum(widths[:8]), 244); s.text(15 + sum(widths[:8]) / 2, 260, 'MAC header (up to 30 octets)', fs=12)
    s.text(450, 300, 'Frame control: protocol version, type (management / control / data), subtype, To DS, From DS, more fragments,', fs=12)
    s.text(450, 318, 'retry, power management, more data, protected frame (encryption on), order.', fs=12)
    s.text(450, 342, 'Duration/ID: time the medium is reserved. Address fields depend on To DS / From DS. Sequence control: fragment and sequence number.', fs=12)
    s.text(450, 366, 'FCS = 32-bit CRC computed over the whole MPDU; dashed boxes appear only in some frames.', fs=12)
    return s.render()

def bss_ess():
    s = Svg(900, 460, 'IEEE 802.11 BSS ESS distribution system')
    s.box(30, 20, 330, 190, '', 'b', dash=True, rx=60); s.text(195, 40, 'BSS 1', bold=True)
    s.box(480, 20, 330, 190, '', 'g', dash=True, rx=60); s.text(645, 40, 'BSS 2', bold=True)
    for x, y, n in ((70, 70, 'STA 1'), (70, 140, 'STA 2'), (270, 140, 'STA 3')):
        s.box(x, y, 70, 38, n, 'y', fs=12)
    s.box(190, 70, 70, 50, 'AP 1', 'p', bold=True)
    s.arrow(140, 89, 190, 89, both=True); s.arrow(140, 159, 215, 120, both=True); s.arrow(270, 159, 245, 120, both=True)
    for x, y, n in ((540, 70, 'STA 4'), (540, 140, 'STA 5'), (730, 140, 'STA 6')):
        s.box(x, y, 70, 38, n, 'y', fs=12)
    s.box(650, 70, 70, 50, 'AP 2', 'p', bold=True)
    s.arrow(610, 89, 650, 89, both=True); s.arrow(610, 159, 665, 120, both=True); s.arrow(730, 159, 705, 120, both=True)
    s.box(80, 260, 740, 44, 'Distribution system (DS): switch, wired or wireless network', 'v', bold=True)
    s.arrow(225, 120, 225, 260, both=True); s.arrow(685, 120, 685, 260, both=True)
    s.box(740, 340, 120, 50, 'Portal', 'p', bold=True)
    s.arrow(790, 304, 790, 340, both=True)
    s.box(740, 405, 120, 44, 'Wired LAN\n(802.x)', 'y', fs=12)
    s.arrow(800, 390, 800, 405, both=True)
    s.text(120, 345, 'ESS = BSS 1 + BSS 2 joined by the DS\n(looks like one LAN to the upper layers)', anchor='start', fs=13, bold=True)
    s.box(80, 390, 300, 56, 'IBSS (ad hoc): stations talk directly,\nno AP, no DS', 'w', fs=12, dash=True)
    return s.render()

def elements():
    s = Svg(900, 400, 'IEEE 802.11i elements')
    s.text(450, 20, 'Robust Security Network (RSN)', bold=True, fs=15)
    s.text(450, 44, '(a) Services and protocols', bold=True, fs=13)
    s.box(140, 55, 200, 50, 'Access control', 'b', bold=True)
    s.box(360, 55, 200, 50, 'Authentication\nand key generation', 'b', bold=True)
    s.box(580, 55, 240, 50, 'Confidentiality, data origin\nauthentication, integrity,\nreplay protection', 'b', bold=True, fs=12)
    s.box(140, 120, 200, 50, 'IEEE 802.1X\nport-based access control', 'g', fs=12)
    s.box(360, 120, 200, 50, 'Extensible Authentication\nProtocol (EAP)', 'g', fs=12)
    s.box(580, 120, 110, 50, 'TKIP', 'g', bold=True); s.box(710, 120, 110, 50, 'CCMP', 'g', bold=True)
    for x in (240, 460): s.arrow(x, 105, x, 120)
    s.arrow(700, 105, 635, 120); s.arrow(700, 105, 765, 120)
    s.text(450, 205, '(b) Cryptographic algorithms', bold=True, fs=13)
    s.box(30, 220, 270, 40, 'Confidentiality', 'b', bold=True); s.box(320, 220, 270, 40, 'Integrity / data origin authentication', 'b', bold=True, fs=12); s.box(610, 220, 260, 40, 'Key generation', 'b', bold=True)
    for x, w, t in ((30, 80, 'TKIP\n(RC4)'), (115, 90, 'CCM\n(AES-CTR)'), (210, 90, 'NIST\nKey Wrap')):
        s.box(x, 275, w, 50, t, 'g', fs=12)
    for x, w, t in ((320, 64, 'HMAC-\nSHA-1'), (388, 64, 'HMAC-\nMD5'), (456, 64, 'TKIP\n(Michael)'), (524, 66, 'CCM\n(CBC-\nMAC)')):
        s.box(x, 275, w, 50, t, 'g', fs=11)
    s.box(610, 275, 120, 50, 'HMAC-SHA-1\n(the 802.11i PRF)', 'g', fs=11); s.box(740, 275, 130, 50, 'RFC 1750\n(random numbers)', 'g', fs=11)
    s.text(450, 360, 'TKIP = Temporal Key Integrity Protocol   CCMP = Counter mode CBC-MAC Protocol   CCM = Counter mode with CBC-MAC', fs=12)
    return s.render()

def phases():
    s = Svg(900, 950, 'IEEE 802.11i phases of operation')
    X = (150, 470, 790)
    for x, n, fl in zip(X, ['STA', 'AP', 'AS (authentication\nserver)'], ['y', 'b', 'g']):
        s.box(x - 65, 10, 130, 40, n, fl, bold=True, fs=13); s.line(x, 50, x, 935, dash=True)
    st = {'y': 62}
    def band(n, t):
        y = st['y']
        s.line(8, y, 892, y, dash=True)
        s.text(14, y + 14, f'Phase {n}: {t}', anchor='start', fs=13, bold=True, bg=True)
        st['y'] += 40
    def m(t, a, b, both=False):
        y = st['y']
        s.arrow(X[a] + (4 if X[b] > X[a] else -4), y, X[b] - (4 if X[b] > X[a] else -4), y, both=both)
        s.text((X[a] + X[b]) / 2, y - 10, t, fs=11, bg=True)
        st['y'] += 34
    def note(t, x=470):
        s.text(x, st['y'], t, fs=11, bg=True); st['y'] += 28
    band(1, 'Discovery')
    m('Probe request (or STA listens to Beacon)', 0, 1); m('Probe response (RSN IE = security capabilities)', 1, 0)
    m('Open system authentication request', 0, 1); m('Open system authentication response', 1, 0)
    m('Association request (chosen suites)', 0, 1); m('Association response', 1, 0)
    band(2, 'Authentication (802.1X / EAP)')
    note('802.1X controlled port blocked: only EAP frames pass')
    m('EAP-Request / Identity', 1, 0); m('EAP-Response / Identity', 0, 1)
    m('RADIUS Access-Request', 1, 2); m('RADIUS Access-Challenge  (EAP exchange: STA and AS prove identity)', 2, 0)
    m('Access-Accept + MSK (AAA key)', 2, 1); m('EAP-Success', 1, 0)
    band(3, 'Key management')
    note('PMK derived from the MSK (or PSK) on both sides')
    m('4-way handshake: messages 1-4, PTK installed', 1, 0, True)
    m('Group key handshake: GTK + MIC, then ACK', 1, 0, True)
    band(4, 'Protected data transfer')
    s.box(150, st['y'] - 10, 320, 34, 'encrypted, integrity-protected frames (TKIP / CCMP)', 'g', fs=11)
    s.arrow(470, st['y'] + 7, 650, st['y'] + 7)
    s.box(650, st['y'] - 10, 200, 34, 'end station on wired network', 'w', fs=11, dash=True)
    st['y'] += 44
    note('secure only between STA and AP, not end to end')
    band(5, 'Connection termination')
    m('Deauthentication / disassociation', 0, 1)
    note('keys deleted; 802.1X controlled port blocked again; back to original state')
    return s.render()

def key_hier():
    s = Svg(900, 540, 'IEEE 802.11i key hierarchy')
    s.text(240, 22, '(a) Pairwise keys', bold=True, fs=14); s.text(700, 22, '(b) Group keys', bold=True, fs=14)
    s.box(40, 40, 150, 50, 'PSK\n(pre-shared, 256 bit)', 'y', fs=12); s.box(250, 40, 180, 50, 'MSK / AAAK\n(from 802.1X EAP)', 'y', fs=12)
    s.box(120, 130, 220, 50, 'Pairwise Master Key (PMK)\n256 bits', 'b', bold=True, fs=12)
    s.arrow(115, 90, 190, 130); s.arrow(340, 90, 270, 130, label='truncate', lx=330, ly=110)
    s.box(80, 225, 300, 50, 'PTK = PRF(PMK, "Pairwise key expansion",\nmin/max(AP, STA MAC) || min/max(ANonce, SNonce))', 'g', fs=11)
    s.arrow(230, 180, 230, 225)
    s.box(40, 330, 120, 56, 'EAPOL-KCK\n128 bits', 'p', fs=12); s.box(175, 330, 120, 56, 'EAPOL-KEK\n128 bits', 'p', fs=12); s.box(310, 330, 130, 56, 'TK\n128 (CCMP) /\n256 (TKIP)', 'p', fs=12)
    for x in (100, 235, 375): s.arrow(230, 275, x, 330)
    s.text(100, 405, 'integrity of\nEAPOL-Key frames', fs=11); s.text(235, 405, 'encrypts GTK and\nkey data', fs=11); s.text(375, 405, 'protects user data', fs=11)
    s.text(240, 450, 'PTK = 384 bits (CCMP): KCK + KEK + TK(128)', fs=12, bold=True)
    s.text(240, 472, 'PTK = 512 bits (TKIP): KCK + KEK + TK(256)', fs=12, bold=True)
    s.text(240, 494, 'TKIP TK 256 = 128 (RC4 key) + 64 (Tx MIC) + 64 (Rx MIC)', fs=12)
    s.box(590, 70, 220, 56, 'Group Master Key (GMK)', 'b', bold=True, fs=13)
    s.box(560, 190, 280, 56, 'GTK = PRF(GMK, "Group key expansion",\nMAC || Gnonce, 256)', 'g', fs=11)
    s.arrow(700, 126, 700, 190)
    s.box(600, 300, 200, 50, 'Group Temporal Key (GTK)\n256 bits (TKIP) / 128 (CCMP)', 'p', fs=11)
    s.arrow(700, 246, 700, 300)
    s.text(700, 385, 'Made by the AP alone, sent to each STA\nencrypted with the KEK; changed whenever\na device leaves the network.', fs=12)
    return s.render()

def four_way():
    s = Svg(900, 620, 'IEEE 802.11i four-way handshake and group key handshake')
    X = (230, 670)
    s.box(X[0] - 60, 10, 120, 34, 'STA', 'y', bold=True); s.box(X[1] - 60, 10, 120, 34, 'AP', 'b', bold=True)
    s.line(X[0], 44, X[0], 480, dash=True); s.line(X[1], 44, X[1], 480, dash=True)
    s.text(60, 62, 'Both already hold the PMK;\n802.1X port blocked', fs=11, anchor='start')
    def m(y, t, d, sub=''):
        a, b = (X[0], X[1]) if d == 1 else (X[1], X[0])
        s.arrow(a + (4 if d == 1 else -4), y, b - (4 if d == 1 else -4), y)
        s.text(450, y - 27, t, fs=13, bold=True, bg=True); s.text(450, y - 11, sub, fs=11, bg=True)
    m(112, 'Message 1: EAPOL-Key (ANonce)', 2, 'AP picks ANonce')
    s.text(X[0] - 10, 132, 'STA picks SNonce, derives PTK', fs=11, anchor='end')
    m(170, 'Message 2: EAPOL-Key (SNonce, RSN IE, MIC)', 1, 'MIC uses KCK; lets AP derive the same PTK')
    s.text(X[1] + 10, 192, 'AP derives PTK, checks MIC', fs=11, anchor='start')
    m(238, 'Message 3: EAPOL-Key (ANonce, RSN IE, MIC, encrypted GTK)', 2, 'confirms cipher suite; GTK encrypted with KEK')
    m(296, 'Message 4: EAPOL-Key (MIC)', 1, 'acknowledgement; both install the PTK')
    s.line(10, 322, 890, 322, dash=True)
    s.text(450, 340, 'Group key handshake (for multicast/broadcast)', bold=True, fs=14)
    m(392, 'Message 1: EAPOL-Key (GTK encrypted with KEK, MIC)', 2, 'AP generates GTK and sends to each STA')
    m(450, 'Message 2: EAPOL-Key (MIC)', 1, 'STA acknowledges the GTK')
    s.text(450, 500, 'After the 4-way handshake the 802.1X controlled port opens', fs=13)
    s.text(450, 524, 'Purpose: confirm the PMK exists, confirm the cipher suite, derive a fresh PTK', fs=13, bold=True)
    s.text(450, 548, 'Fresh nonces from both sides and both MAC addresses go into the PTK, so replays and hijacking fail', fs=12)
    return s.render()

def prf_fig():
    s = Svg(900, 300, 'IEEE 802.11i pseudorandom function')
    s.text(450, 22, 'PRF(K, A, B, Len):  R = HMAC-SHA-1(K, A || 0 || B || i),  i = 0, 1, 2, ...', bold=True, fs=14)
    for i in range(3):
        y = 50 + i * 70
        s.box(20, y + 10, 80, 36, 'K', 'y', bold=True)
        s.box(130, y + 6, 140, 44, 'HMAC-SHA-1', 'b', bold=True)
        s.arrow(100, y + 28, 130, y + 28)
        s.box(310, y + 10, 400, 36, f'A || 0 || B || i = {i}', 'w', fs=13)
        s.arrow(310, y + 28, 270, y + 28)
        s.box(740, y + 6, 140, 44, f'160 bits\n(block {i+1})', 'g', fs=12)
        s.arrow(270, y + 28, 740, y + 28) if False else None
    s.arrow(205, 94, 205, 100) if False else None
    s.text(450, 270, 'Counter i rises by 1 each run; concatenate the blocks; truncate to Len bits. Runs = ceil(Len / 160).', fs=13, bold=True)
    for i in range(3):
        y = 50 + i * 70
        s.arrow(270, y + 28, 740, y + 28) if False else s.line(710, y + 28, 740, y + 28)
    return s.render()
