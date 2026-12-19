"""Unit 5 numericals: recompute every number used in the guide (anti-replay, ESP padding and sizes,
radix-64, PGP size estimate, SPD/SAD trace, DH/MITM and cookie). Run: py cns/tools/u5_calc.py"""
import base64, hashlib, ipaddress, math

print("=== N1 anti-replay window (W=8) ===")
W = 8
N = 20                      # highest authenticated sequence number
marked = {16, 18, 19, 20}   # received earlier (inside window 13..20)
print(f"start: N={N}, window={N-W+1}..{N}, marked={sorted(marked)}")
arrivals = [(21, True), (15, True), (18, True), (12, True), (26, True), (17, True), (23, True), (23, True), (24, False)]
for seq, icv_ok in arrivals:
    lo = N - W + 1
    if seq < lo:
        res = f"LEFT of window ({lo}..{N}) -> reject"
    elif seq <= N:
        if seq in marked:
            res = "inside window, already marked -> reject (replay)"
        elif not icv_ok:
            res = "inside window, new, ICV FAILS -> reject, not marked"
        else:
            marked.add(seq); res = "inside window, new, ICV ok -> accept, mark"
    else:
        if not icv_ok:
            res = "right of window, ICV fails -> reject"
        else:
            N = seq; marked.add(seq)
            marked = {m for m in marked if m >= N - W + 1}
            res = f"RIGHT of window, ICV ok -> accept, slide: N={N}, window={N-W+1}..{N}"
    print(f"seq {seq:>3}: {res}   marked now={sorted(marked)}")
print(f"final N={N}, window={N-W+1}..{N}, marked={sorted(marked)}")

print("\n=== N2 ESP padding and packet sizes (AES-CBC: block 16, IV 16, ICV 12) ===")
def pad_len(payload, block=16):
    # plaintext = payload + padding + pad length (1) + next header (1) must be a multiple of block (and of 4)
    return (-(payload + 2)) % block
def esp_size(payload, block=16, iv=16, icv=12):
    p = pad_len(payload, block)
    enc = payload + p + 2
    return p, enc, 4 + 4 + iv + enc + icv
for label, payload in [("transport, TCP segment", 150), ("tunnel, inner IP packet 20+150", 170), ("edge: payload 62", 62), ("edge: payload 14", 14)]:
    p, enc, tot = esp_size(payload)
    print(f"{label}: payload={payload} pad={p} pad-length-field={p} encrypted={enc} (mult of 16: {enc%16==0}) ESP total={tot}")
p_t, enc_t, tot_t = esp_size(150)
print("transport ESP overhead =", tot_t - 150, " (IP header unchanged, so IP packet = 20 +", tot_t, "=", 20 + tot_t, ")")
p_u, enc_u, tot_u = esp_size(170)
print("tunnel ESP + outer IPv4 header 20 =", tot_u + 20, " overhead over inner packet =", tot_u + 20 - 170)
print("pad bytes for pad 8:", list(range(1, p_t + 1)))
print("pad bytes for pad 4:", list(range(1, p_u + 1)))
print("with 4-byte alignment only (block 4): payload 150 ->", pad_len(150, 4), "; payload 170 ->", pad_len(170, 4))

print("\n=== N3 radix-64 and PGP size estimate ===")
def r64(n): return 4 * math.ceil(n / 3)
for n in (1, 2, 3, 4, 6, 1000, 3000, 3280, 6280):
    print(f"{n} bytes -> {r64(n)} chars, growth {100*(r64(n)-n)/n:.2f}%")
print("base64('Man') =", base64.b64encode(b"Man").decode(), "| base64(b'Ma') =", base64.b64encode(b"Ma").decode(), "| base64(b'M') =", base64.b64encode(b"M").decode())
print("python check, 1000 bytes ->", len(base64.b64encode(bytes(1000))), "; 3280 ->", len(base64.b64encode(bytes(3280))), "; 6280 ->", len(base64.b64encode(bytes(6280))))
bits = "".join(f"{b:08b}" for b in b"Man"); print("'Man' bits:", bits, [bits[i:i+6] for i in range(0, 24, 6)], [int(bits[i:i+6], 2) for i in range(0, 24, 6)])
msg, sig, skey = 6000, 140, 140
comp = msg // 2
print(f"message {msg}, compressed (assume 50%) {comp}")
bin_total = comp + sig + skey
print("binary block =", bin_total, "-> radix-64 chars =", r64(bin_total), "+ 4 CRC chars =", r64(bin_total) + 4)
bin_nc = msg + sig + skey
print("without compression: binary =", bin_nc, "-> chars =", r64(bin_nc), "+ 4 CRC =", r64(bin_nc) + 4)
print("radix-64 only on raw 6000-byte message:", r64(msg), "chars")
tot = r64(bin_total) + 4
print("segments at 2000-char limit:", math.ceil(tot / 2000), "; sizes:", [min(2000, tot - 2000 * i) for i in range(math.ceil(tot / 2000))])
print("saving vs no compression:", r64(bin_nc) + 4 - tot, "chars")

print("\n=== N4 SPD lookup (Stallings Table 20.2 host SPD) ===")
SPD = [  # proto, local, lport, remote, rport, action
    ("UDP", "1.2.3.101/32", 500, "0.0.0.0/0", 500, "BYPASS (IKE)"),
    ("ICMP", "1.2.3.101/32", None, "0.0.0.0/0", None, "BYPASS"),
    (None, "1.2.3.101/32", None, "1.2.3.0/24", None, "BYPASS"),
    ("TCP", "1.2.3.101/32", None, "1.2.4.10/32", 80, "PROTECT ESP transport"),
    ("TCP", "1.2.3.101/32", None, "1.2.4.10/32", 443, "BYPASS (TLS)"),
    (None, "1.2.3.101/32", None, "1.2.4.0/24", None, "BYPASS"),
    (None, "1.2.3.101/32", None, "0.0.0.0/0", None, "DISCARD"),
]
def spd_lookup(proto, src, sport, dst, dport):
    for i, (pr, loc, lp, rem, rp, act) in enumerate(SPD, 1):
        if pr not in (None, proto): continue
        if ipaddress.ip_address(src) not in ipaddress.ip_network(loc): continue
        if lp not in (None, sport): continue
        if ipaddress.ip_address(dst) not in ipaddress.ip_network(rem): continue
        if rp not in (None, dport): continue
        return i, act
    return None, "no match -> discard"
tests = [("TCP", "1.2.3.101", 49152, "1.2.4.10", 80), ("TCP", "1.2.3.101", 49153, "1.2.4.10", 443), ("UDP", "1.2.3.101", 40000, "8.8.8.8", 53),
         ("UDP", "1.2.3.101", 500, "203.0.113.5", 500), ("ICMP", "1.2.3.101", None, "1.2.3.50", None), ("TCP", "1.2.3.101", 50000, "1.2.4.99", 22), ("TCP", "1.2.3.101", 50001, "1.2.4.10", 8080)]
for t in tests:
    print(t, "->", spd_lookup(*t))
# SAD trace values (assumed): outbound SA SPI 0x1001 (chosen by receiver), seq counter 41 -> next packet carries 42
spi_out, seq_ctr = 0x1001, 41
print(f"outbound SAD hit: SPI={spi_out:#06x} ({spi_out}); seq counter {seq_ctr} -> packet seq {seq_ctr+1}")
print("inbound SPI example 0x2002 =", 0x2002)

print("\n=== N5 DH (q=23, alpha=5) with MITM, and cookie ===")
q, a = 23, 5
assert sorted({pow(a, k, q) for k in range(1, q)}) == list(range(1, q)), "5 must be a primitive root of 23"
XA, XB = 6, 15
YA, YB = pow(a, XA, q), pow(a, XB, q)
K = pow(YB, XA, q); assert K == pow(YA, XB, q)
print(f"plain DH: YA={YA}, YB={YB}, K={K}")
XD1, XD2 = 9, 5   # Darth's two private values (assumed)
YD1, YD2 = pow(a, XD1, q), pow(a, XD2, q)
K_AD = pow(YD2, XA, q); K_AD2 = pow(YA, XD2, q)
K_DB = pow(YD1, XB, q); K_DB2 = pow(YB, XD1, q)
print(f"MITM: Darth sends Bob YD1={YD1} (in place of YA), sends Alice YD2={YD2} (in place of YB)")
print(f"Alice computes K1 = YD2^XA = {K_AD}; Darth gets same = YA^XD2 = {K_AD2}")
print(f"Bob computes K2 = YD1^XB = {K_DB}; Darth gets same = YB^XD1 = {K_DB2}")
print("K1 != K2:", K_AD != K_DB, "; K1 != K:", K_AD != K)
# clogging cost model (assumed figures)
req, modexp_ms, hash_us = 1000, 1.0, 2.0
print(f"clogging: {req} forged requests x {modexp_ms} ms modexp = {req*modexp_ms/1000} s CPU per second of attack; with cookies {req} x {hash_us} us hash = {req*hash_us/1000} ms")
src, dst, sp, dp, secret = "198.51.100.7", "203.0.113.9", 500, 500, "s3cr3t"
cookie = hashlib.md5(f"{src}|{dst}|{sp}|{dp}|{secret}".encode()).hexdigest()[:16]
print("cookie (first 64 bits of MD5 over IPs, ports, local secret):", cookie, "->", len(cookie) * 4, "bits")
print("IKE header size: 8+8+1+1+1+1+4+4 =", 8 + 8 + 1 + 1 + 1 + 1 + 4 + 4, "bytes; generic payload header = 4 bytes")

print("\n=== F6 / F8 extra numbers ===")
print("max ESP sequence number 2^32 - 1 =", 2**32 - 1)
m_, n_ = 50, 30
print(f"host-to-host between sites of {m_} and {n_} hosts: {m_*n_} host pairs -> {2*m_*n_} one-way SAs (ESP); gateway tunnel: 2 SAs")
print("ESP min size with no payload, block 16, IV 16, ICV 12:", esp_size(0)[2], "(pad", esp_size(0)[0], ")")
