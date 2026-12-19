# Joins cns/draft/parts/unit-4-*.html, replacing @@FIG:key@@ with the figure block. Run: py cns/tools/u4build/build_u4.py
import re, glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from allfigs import REG
FIGS = {
 'story': ('story', 'fig-story', 'The story of Unit 4: from web threats to IEEE 802.11i.'),
 'web-approaches': ('approaches', 'fig-web-approaches', 'Three approaches to web traffic security: (a) IP level, (b) transport level, (c) application level.'),
 'ssl-stack': ('ssl_stack', 'fig-ssl-stack', 'SSL protocol stack.'),
 'ssl-record': ('record_op', 'fig-ssl-record', 'SSL Record Protocol operation (sender side, and the receiver in reverse).'),
 'ssl-format': ('record_format', 'fig-ssl-format', 'SSL record format and the payload formats of the higher-layer protocols.'),
 'handshake': ('handshake', 'fig-handshake', 'SSL Handshake Protocol: the four phases of the initial exchange.'),
 'phash': ('p_hash', 'fig-phash', 'TLS data expansion function P_hash(secret, seed).'),
 'tls-prf': ('tls_prf', 'fig-tls-prf', 'The TLS pseudorandom function (PRF) and where it is used.'),
 'https': ('https', 'fig-https', 'HTTPS: connection initiation and closure.'),
 'ssh-stack': ('ssh_stack', 'fig-ssh-stack', 'SSH protocol stack.'),
 'ssh-exchange': ('ssh_exchange', 'fig-ssh-exchange', 'SSH Transport Layer Protocol packet exchanges.'),
 'ssh-packet': ('ssh_packet', 'fig-ssh-packet', 'SSH Transport Layer Protocol packet formation.'),
 'ssh-conn': ('ssh_conn', 'fig-ssh-conn', 'Example of an SSH Connection Protocol message exchange.'),
 'port-fwd': ('port_fwd', 'fig-port-fwd', 'SSH port forwarding (tunnelling).'),
 'mobile': ('mobile', 'fig-mobile', 'Mobile device security elements.'),
 '802-arch': ('arch802', 'fig-802-arch', 'IEEE 802 protocol architecture and the data units at each layer.'),
 'mpdu': ('mpdu', 'fig-mpdu', 'MAC protocol data unit (MPDU): general IEEE 802 format and the IEEE 802.11 frame.'),
 'bss-ess': ('bss_ess', 'fig-bss-ess', 'IEEE 802.11 network components and architectural model (BSS, ESS, DS, portal, IBSS).'),
 '80211i-elements': ('elements', 'fig-80211i-elements', 'Elements of IEEE 802.11i: (a) services and protocols, (b) cryptographic algorithms.'),
 '80211i-phases': ('phases', 'fig-80211i-phases', 'IEEE 802.11i phases of operation.'),
 'keyhier': ('key_hier', 'fig-keyhier', 'IEEE 802.11i key hierarchies: pairwise keys and group keys.'),
 '4way': ('four_way', 'fig-4way', 'IEEE 802.11i four-way handshake and group key handshake.'),
 'prf': ('prf_fig', 'fig-prf', 'The IEEE 802.11i pseudorandom function PRF(K, A, B, Len).'),
}
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'draft'))
parts = sorted(glob.glob(os.path.join(root, 'parts', 'unit-4-*.html')))
txt = '\n'.join(open(p, encoding='utf8').read() for p in parts)
order = []
def sub(m):
    k = m.group(1)
    fn, fid, cap = FIGS[k]
    if k not in order: order.append(k)
    return f'<div class="fig" id="{fid}">{REG[fn]()}<figcaption>Figure {order.index(k) + 1} · {cap}</figcaption></div>'
def suba(m):
    k = m.group(1)
    fn, fid, cap = FIGS[k]
    key = 'a:' + k
    if key not in order: order.append(key)
    return f'<div class="fig" id="{fid}-a">{REG[fn]()}<figcaption>Figure {order.index(key) + 1} · {cap} (as drawn in the answer)</figcaption></div>'
out = re.sub(r'@@FIG:([a-z0-9-]+)@@', sub, txt)
out = re.sub(r'@@FIGA:([a-z0-9-]+)@@', suba, out)
out = re.sub(r'@@FIGNO:([a-z0-9-]+)@@', lambda m: str(order.index(m.group(1)) + 1), out)
open(os.path.join(root, 'unit-4.html'), 'w', encoding='utf8').write(out)
print('parts', [os.path.basename(p) for p in parts], 'figures', len(order), 'bytes', len(out.encode('utf8')))
