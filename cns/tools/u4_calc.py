# Unit 4 numericals: SSL record sizes, SSL MAC layout, TLS PRF, SSH packets, 802.11i keys. Every number in the guide comes from here.
import math, hmac, hashlib

def ceil_div(a, b): return -(-a // b)

print("== N1: SSL record, 40000-byte message, no compression, HMAC-SHA-1 (20), AES-CBC (block 16)")
msg, MAXF, mac, blk, hdr = 40000, 2**14, 20, 16, 5
frags = []
left = msg
while left > 0:
    f = min(MAXF, left); frags.append(f); left -= f
print("fragments:", frags, "count", len(frags), "2^14 =", MAXF)
tot_enc = tot_rec = 0
for f in frags:
    body = f + mac + 1                      # data + MAC + padding_length byte
    enc = ceil_div(body, blk) * blk         # SSL: minimum padding to a block multiple
    padbytes = enc - f - mac - 1
    rec = enc + hdr
    tot_enc += enc; tot_rec += rec
    print(f"  frag {f}: +MAC {f+mac}, +len byte {body}, encrypted {enc} (pad {padbytes} + 1 length byte = {padbytes+1}), record {rec}")
print("total encrypted", tot_enc, "total on wire", tot_rec, "overhead", tot_rec - msg, "= %.2f%%" % (100*(tot_rec-msg)/msg))

print("== N2: small message 100 bytes, 3DES (block 8) + MD5 (16) vs RC4 (stream) + MD5")
for name, m, b in (("3DES-CBC", 16, 8), ("RC4", 16, 0)):
    d = 100
    if b:
        body = d + m + 1; enc = ceil_div(body, b) * b; pad = enc - d - m - 1
        print(f"  {name}: {d}+{m}={d+m}, +1={body}, enc {enc}, pad {pad}(+1 length byte), record {enc+5}")
    else:
        print(f"  {name}: {d}+{m}={d+m}, no padding, record {d+m+5}")
print("  MD5 variant padding with 18-byte data, 3DES:", 18+16+1, ceil_div(18+16+1, 8)*8, ceil_div(18+16+1, 8)*8-18-16-1)

print("== N3: SSL MAC layout, SHA-1 MAC (secret 20), fragment 100 bytes")
secret, pad1, seq, typ, ln, frag = 20, 40, 8, 1, 2, 100
inner_in = secret + pad1 + seq + typ + ln + frag
inner_out = 20
outer_in = secret + pad1 + inner_out  # pad_2 also 40
print("pad_1/pad_2 length: MD5 48, SHA-1 40; inner input", inner_in, "bytes; inner hash", inner_out, "; outer input", outer_in, "; MAC 20")
sha_blocks = lambda n: ceil_div(n + 9, 64)
print("SHA-1 blocks (64B incl. 1+8 bytes padding): inner", sha_blocks(inner_in), "outer", sha_blocks(outer_in))
print("MD5 case: pad 48; secret 16; inner input", 16+48+8+1+2+100, "outer input", 16+48+16)

print("== N4: key_block size and P_hash iterations")
mac_len, key_len, iv_len = 20, 16, 16   # SHA-1, AES-128 (IV only in SSLv3/TLS1.0 style)
kb = 2*mac_len + 2*key_len + 2*iv_len
print("key block", kb, "bytes = 2*20 + 2*16 + 2*16")
for name, hl in (("P_MD5", 16), ("P_SHA-1", 20), ("P_SHA-256", 32), ("P_SHA-384", 48)):
    it = ceil_div(kb, hl)
    print(f"  {name}: hash {hl} -> {it} iterations = {it*hl} bytes, discard {it*hl-kb}, HMAC calls {2*it}")
print("  split halves: S1,S2 each", ceil_div(kb*0+48, 2), "bytes for a 48-byte secret (master)")
print("  master secret 48 bytes: P_MD5", ceil_div(48,16), "iters; P_SHA-1", ceil_div(48,20), "iters; P_SHA-256", ceil_div(48,32))
print("  book example 80 bytes: P_SHA256", ceil_div(80,32), "iters (96 bytes, 16 discarded); P_MD5", ceil_div(80,16), "iters (80 bytes exactly)")
off = 0
for nm, ln in (("client_write_MAC", 20), ("server_write_MAC", 20), ("client_write_key", 16), ("server_write_key", 16), ("client_write_IV", 16), ("server_write_IV", 16)):
    print(f"  {nm}: bytes {off}..{off+ln-1}"); off += ln

print("== N5: SSH packet length and padding")
def ssh(payload, block, mac_len):
    b = max(8, block)
    base = 4 + 1 + payload
    pad = (-base) % b
    if pad < 4: pad += b
    pl = 1 + payload + pad
    total = 4 + pl
    return pl, pad, total, total + mac_len
for payload, block, m, name in ((45, 16, 20, "AES-128-CBC + HMAC-SHA1"), (43, 16, 20, "AES-128-CBC min-padding case"), (100, 0, 20, "stream cipher + HMAC-SHA1"), (12, 8, 16, "3DES + HMAC-MD5")):
    pl, pad, total, wire = ssh(payload, block, m)
    print(f"  payload {payload}, block {block}, MAC {m} ({name}): padding {pad}, packet_length {pl}, enc part {total}, on wire {wire}")

print("== N6: SSH key generation sizes")
H = 20  # SHA-1 digest
for name, ivl, kl, il in (("AES-128 + HMAC-SHA1", 16, 16, 20), ("AES-256 + HMAC-SHA1", 16, 32, 20), ("3DES + HMAC-SHA1", 8, 24, 20)):
    print(f"  {name}: IV {ivl}, enc key {kl}, MAC key {il}; HASH blocks needed: IV {ceil_div(ivl,H)}, key {ceil_div(kl,H)}, MAC {ceil_div(il,H)}")
print("  six values (A..F) per session; 6 hash calls minimum; AES-256 key = K1||K2 truncated to 32 (2 hash calls, 40 bytes)")

print("== N7: 802.11i PTK sizes and PRF iterations")
for name, L, parts in (("CCMP", 384, (("KCK",128),("KEK",128),("TK",128))), ("TKIP", 512, (("KCK",128),("KEK",128),("TK",256)))):
    it = ceil_div(L + 159, 160) if False else (L + 159)//160
    s = sum(p for _, p in parts)
    print(f"  {name}: PTK {L} bits ({L//8} bytes) = {' + '.join(f'{n} {b}' for n,b in parts)} = {s}; PRF iterations {it} (i=0..{it-1}), generated {it*160} bits, discard {it*160-L}")
print("  GTK PRF-256: iterations", (256+159)//160, "generated", ((256+159)//160)*160, "discard", ((256+159)//160)*160-256)
print("  nonce PRF-256 same 2 iterations; TKIP TK 256 = 128 RC4 + 64 Tx MIC + 64 Rx MIC")
print("  PTK B input length: 6+6+32+32 =", 6+6+32+32, "bytes (two MACs + two 32-byte nonces)")
print("  HMAC input per iteration: A(22 'Pairwise key expansion')+1+B(76)+1 counter =", len("Pairwise key expansion")+1+76+1, "bytes")

print("== N8: 4-way handshake trace, illustrative PTK (PMK = 00..1f, made-up MACs/nonces)")
def prf(K, A, B, L):
    R = b""
    for i in range((L + 159)//160):
        R += hmac.new(K, A + b"\x00" + B + bytes([i]), hashlib.sha1).digest()
    return R[:L//8]
PMK = bytes(range(32))
AA = bytes.fromhex("00aabbccdd01"); SPA = bytes.fromhex("001122334455")
Anonce = bytes([0xA0 + i % 16 for i in range(32)]); Snonce = bytes([0x10 + i % 16 for i in range(32)])
B = min(AA, SPA) + max(AA, SPA) + min(Anonce, Snonce) + max(Anonce, Snonce)
print("  min addr", min(AA,SPA).hex(), "max addr", max(AA,SPA).hex(), "min nonce first byte", min(Anonce,Snonce)[0], "max first byte", max(Anonce,Snonce)[0])
ptk = prf(PMK, b"Pairwise key expansion", B, 384)
print("  PTK (CCMP, 384 bits) bytes", len(ptk))
print("  KCK", ptk[:16].hex()); print("  KEK", ptk[16:32].hex()); print("  TK ", ptk[32:48].hex())
ptk5 = prf(PMK, b"Pairwise key expansion", B, 512)
print("  PTK (TKIP, 512 bits) bytes", len(ptk5), "TK", ptk5[32:64].hex()[:16] + "...")
print("  first 128 bits equal between 384 and 512 PRF runs:", ptk[:48] == ptk5[:48])

print("== extras used in the guide")
kb2 = 2*20 + 2*16
print("TLS 1.1+ CBC (no IVs from key block): key block", kb2, "bytes; P_SHA-256 iterations", ceil_div(kb2, 32), "P_MD5", ceil_div(kb2,16), "P_SHA-1", ceil_div(kb2,20))
print("SSH AES-128 total key material", 2*(16+16+20), "calls", 6, "generated", 6*20)
print("SSH AES-256 total key material", 2*(16+32+20), "calls", 1+1+2+2+1+1, "generated", (1+1+2+2+1+1)*20)
print("N2 difference 3DES vs RC4:", 125-121, "bytes")
print("N1 overhead per record: 5 header + 20 MAC + 12 padding+len =", 5+20+12, "x3 =", 3*(5+20+12))
print("N7 B string:", (min(AA,SPA)+max(AA,SPA)+min(Anonce,Snonce)+max(Anonce,Snonce)).hex()[:60] + "...")
print("ANonce first 4 bytes", Anonce[:4].hex(), "SNonce first 4 bytes", Snonce[:4].hex(), "PMK", PMK.hex()[:16]+"...")

print("== forecast numericals")
m2 = 30000; fr = []
while m2 > 0:
    f = min(2**14, m2); fr.append(f); m2 -= f
t = 0
for f in fr:
    E = ceil_div(f + 20 + 1, 16) * 16
    print(" fragment", f, "E", E, "pad incl length byte", E - f - 20, "record", E + 5); t += E + 5
print(" total", t, "overhead", t - 30000)
print(" SSH payload 70 AES: ", ssh(70, 16, 20))
print(" PTK: CCMP", 384, ceil_div(384,160), "TKIP", 512, ceil_div(512,160))
