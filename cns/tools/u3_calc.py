"""Unit 3 calculations: ElGamal signature, SHA-512 padding and rounds, HMAC, CMAC subkeys.
Run: py cns/tools/u3_calc.py   (every number in unit-3.html comes from here)"""
import hashlib, hmac, math
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

def sec(t): print("\n=== " + t + " ===")

# ---------- ElGamal digital signature ----------
def is_prim_root(a, q):
    return len({pow(a, i, q) for i in range(1, q)}) == q - 1

def elgamal(q, a, xa, m, k, label):
    sec(label)
    print(f"q={q}, alpha={a}, XA={xa}, m=H(m)={m}, k={k}")
    print("alpha is primitive root of q:", is_prim_root(a, q))
    ya = pow(a, xa, q)
    print("YA = alpha^XA mod q =", ya)
    g = math.gcd(k, q - 1)
    print(f"gcd(k, q-1) = gcd({k},{q-1}) =", g, "(must be 1)")
    if g != 1:
        print("k NOT valid"); return None
    s1 = pow(a, k, q)
    kinv = pow(k, -1, q - 1)
    print("S1 = alpha^k mod q =", s1)
    print("K^-1 mod (q-1) =", kinv, " check k*kinv mod (q-1) =", (k * kinv) % (q - 1))
    inner = (m - xa * s1)
    print("m - XA*S1 =", inner, " mod (q-1) =", inner % (q - 1))
    s2 = (kinv * inner) % (q - 1)
    print("S2 = kinv*(m - XA*S1) mod (q-1) =", s2)
    v1 = pow(a, m, q)
    ya_s1 = pow(ya, s1, q); s1_s2 = pow(s1, s2, q)
    v2 = (ya_s1 * s1_s2) % q
    print("V1 = alpha^m mod q =", v1)
    print("YA^S1 mod q =", ya_s1, "; S1^S2 mod q =", s1_s2, "; V2 =", v2)
    print("valid:", v1 == v2)
    return ya, s1, kinv, s2, v1, v2

elgamal(467, 2, 123, 321, 101, "QB: q=467 alpha=2 XA=123 H=321 k=101")
elgamal(19, 10, 16, 14, 5, "Stallings example q=19 alpha=10")
elgamal(23, 5, 6, 10, 3, "Practice P1 q=23 alpha=5")
elgamal(29, 2, 5, 11, 5, "Practice P2 q=29 alpha=2")
elgamal(31, 3, 8, 20, 7, "Practice P3 q=31 alpha=3")
elgamal(467, 2, 123, 321, 100, "Bad k: k=100")
# tamper test with P1
sec("Tamper test on P1 (signature (S1,S2) from m=10, check m'=11)")
q, a, xa = 23, 5, 6
ya = pow(a, xa, q)
r = elgamal(23, 5, 6, 10, 3, "P1 again")
s1, s2 = r[1], r[3]
print("m'=11: V1 =", pow(a, 11, q), " V2 =", (pow(ya, s1, q) * pow(s1, s2, q)) % q)

# ---------- SHA-512 ----------
sec("SHA-512 padding and blocks")
def pad_info(L):
    p = (896 - L) % 1024
    if p == 0: p = 1024
    total = L + p + 128
    return p, total // 1024
for L in [0, 24, 40, 888, 895, 896, 897, 1000, 1023, 1024, 2000, 2048]:
    p, n = pad_info(L)
    print(f"L={L} bits: padding={p} bits (1 then {p-1} zeros), total={L+p+128}, blocks N={n}")

M64 = (1 << 64) - 1
def rotr(x, n): return ((x >> n) | (x << (64 - n))) & M64
def Ch(e, f, g): return (e & f) ^ (~e & M64 & g)
def Maj(a, b, c): return (a & b) ^ (a & c) ^ (b & c)
def S0(a): return rotr(a, 28) ^ rotr(a, 34) ^ rotr(a, 39)
def S1(e): return rotr(e, 14) ^ rotr(e, 18) ^ rotr(e, 41)
def s0(x): return rotr(x, 1) ^ rotr(x, 8) ^ (x >> 7)
def s1(x): return rotr(x, 19) ^ rotr(x, 61) ^ (x >> 6)

def primes(n):
    out = []; c = 2
    while len(out) < n:
        if all(c % p for p in out): out.append(c)
        c += 1
    return out
def iroot_frac64(p, root):
    # first 64 bits of fractional part of p**(1/root), exact via integer roots
    from decimal import Decimal
    # integer root of p * 2^(64*root)
    N = p << (64 * root)
    lo, hi = 0, 1 << (64 + 8)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** root <= N: lo = mid
        else: hi = mid - 1
    return lo & M64
IV = [iroot_frac64(p, 2) for p in primes(8)]
K = [iroot_frac64(p, 3) for p in primes(80)]
H0_known = 0x6a09e667f3bcc908
assert IV[0] == H0_known and K[0] == 0x428a2f98d728ae22 and K[79] == 0x6c44198c4a475817

def sha512_trace(msg, trace_block0=False):
    L = len(msg) * 8
    p, n = pad_info(L)
    data = msg + b"\x80" + b"\x00" * ((p - 8) // 8) + L.to_bytes(16, "big")
    assert len(data) * 8 == n * 1024
    H = IV[:]
    info = {}
    for bi in range(n):
        blk = data[bi * 128:(bi + 1) * 128]
        W = [int.from_bytes(blk[i * 8:(i + 1) * 8], "big") for i in range(16)]
        for t in range(16, 80):
            W.append((s1(W[t - 2]) + W[t - 7] + s0(W[t - 15]) + W[t - 16]) & M64)
        a, b, c, d, e, f, g, h = H
        rounds = []
        for t in range(80):
            T1 = (h + Ch(e, f, g) + S1(e) + W[t] + K[t]) & M64
            T2 = (S0(a) + Maj(a, b, c)) & M64
            rounds.append((T1, T2, (T1 + T2) & M64, (d + T1) & M64))
            h, g, f, e, d, c, b, a = g, f, e, (d + T1) & M64, c, b, a, (T1 + T2) & M64
            if bi == 0 and t in (0, 1, 79):
                info[t] = (a, b, c, d, e, f, g, h, T1, T2)
        H = [(x + y) & M64 for x, y in zip(H, [a, b, c, d, e, f, g, h])]
        if bi == 0: info["W"] = W; info["Hafter"] = H[:]
    return b"".join(x.to_bytes(8, "big") for x in H), info, data

sec("SHA-512 of 'abc' (own implementation vs hashlib)")
dg, info, data = sha512_trace(b"abc")
print("mine   :", dg.hex()); print("hashlib:", hashlib.sha512(b"abc").hexdigest())
print("MATCH:", dg.hex() == hashlib.sha512(b"abc").hexdigest())
print("padded block (hex, 128 bytes):", data.hex())
print("IV a..h:"); [print("  ", "abcdefgh"[i], f"{v:016x}") for i, v in enumerate(IV)]
print("K0 =", f"{K[0]:016x}", " K1 =", f"{K[1]:016x}", " K79 =", f"{K[79]:016x}")
W = info["W"]
print("W0 =", f"{W[0]:016x}", " W1..W14 = 0 ?", all(W[i] == 0 for i in range(1, 15)), " W15 =", f"{W[15]:016x}")
for t in (16, 17, 18, 19):
    print(f"W{t} =", f"{W[t]:016x}")
print("W17 parts: s1(W15) =", f"{s1(W[15]):016x}", " W10 =", f"{W[10]:016x}", " s0(W2) =", f"{s0(W[2]):016x}", " W1 =", f"{W[1]:016x}")
print("W16 parts: s1(W14)=", f"{s1(W[14]):016x}", " W9=0, s0(W1)=", f"{s0(W[1]):016x}", " W0=", f"{W[0]:016x}")
# round 0 detail
a, b, c, d, e, f, g, h = IV
print("--- round 0 ---")
print("Ch(e,f,g) =", f"{Ch(e,f,g):016x}")
print("S1(e)     =", f"{S1(e):016x}")
print("S0(a)     =", f"{S0(a):016x}")
print("Maj(a,b,c)=", f"{Maj(a,b,c):016x}")
print("T1 =", f"{info[0][8]:016x}", " T2 =", f"{info[0][9]:016x}")
print("after round 0 (a..h):", [f"{x:016x}" for x in info[0][:8]])
print("after round 1 (a..h):", [f"{x:016x}" for x in info[1][:8]])
print("after round 79 (a..h):", [f"{x:016x}" for x in info[79][:8]])
print("H1 = IV + final regs:", [f"{x:016x}" for x in info["Hafter"]])
# other messages
for msg, label in [(b"a" * 111, "111 bytes (888 bits)"), (b"a" * 112, "112 bytes (896 bits)"), (b"a" * 125, "125 bytes (1000 bits)"), (b"a" * 250, "250 bytes (2000 bits)")]:
    mine, _, _ = sha512_trace(msg)
    print(label, "matches hashlib:", mine == hashlib.sha512(msg).digest(), " blocks:", pad_info(len(msg) * 8)[1])

# ---------- HMAC mini example (SHA-256, b = 64 bytes) ----------
sec("HMAC-SHA-256 mini example (key 'bank', message)")
key = b"BANK-KEY"; msg = b"PAY 5000 TO ACC 1234"
B = 64
Kp = key.ljust(B, b"\x00")
ipad = bytes([0x36]) * B; opad = bytes([0x5C]) * B
Si = bytes(x ^ y for x, y in zip(Kp, ipad)); So = bytes(x ^ y for x, y in zip(Kp, opad))
print("key hex:", key.hex(), "len", len(key)); print("msg:", msg, msg.hex())
print("K+ first 16 bytes:", Kp[:16].hex(), "... then zeros to", B, "bytes")
print("ipad byte 36, opad byte 5c")
print("Si = K+ xor ipad first 16 bytes:", Si[:16].hex(), " rest = 36 x", B - len(key))
print("So = K+ xor opad first 16 bytes:", So[:16].hex(), " rest = 5c x", B - len(key))
inner = hashlib.sha256(Si + msg).digest()
print("inner = H(Si || M):", inner.hex())
outer = hashlib.sha256(So + inner).digest()
print("HMAC = H(So || inner):", outer.hex())
print("python hmac        :", hmac.new(key, msg, hashlib.sha256).hexdigest())
print("MATCH:", outer.hex() == hmac.new(key, msg, hashlib.sha256).hexdigest())
print("Per-byte: 'B'=0x42 xor 0x36 =", hex(0x42 ^ 0x36), " 0x42 xor 0x5c =", hex(0x42 ^ 0x5c))
print("HMAC-SHA512 same key/msg:", hmac.new(key, msg, hashlib.sha512).hexdigest()[:32], "... (block b=128 bytes)")
# key longer than block
longkey = b"k" * 150
print("long key 150 bytes > 128: K = H(key) is", len(hashlib.sha512(longkey).digest()), "bytes, then padded with", 128 - 64, "zero bytes")
print("HMAC-SHA512 output length bits:", 8 * hashlib.sha512().digest_size)

# ---------- CMAC ----------
sec("CMAC subkeys (AES-128, key 2b7e151628aed2a6abf7158809cf4f3c)")
def aes_enc(key, blk):
    c = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
    return c.update(blk) + c.finalize()
def shl1(b):
    n = int.from_bytes(b, "big") << 1
    return (n & ((1 << (8 * len(b))) - 1)).to_bytes(len(b), "big")
def dbl(b, Rb):
    r = shl1(b)
    if b[0] & 0x80:
        r = r[:-1] + bytes([r[-1] ^ Rb])
    return r
ckey = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")
Lk = aes_enc(ckey, bytes(16))
K1 = dbl(Lk, 0x87); K2 = dbl(K1, 0x87)
print("L = E(K, 0^128) =", Lk.hex(), " MSB(L) =", Lk[0] >> 7)
print("L << 1          =", shl1(Lk).hex())
print("K1 =", K1.hex(), " MSB(K1) =", K1[0] >> 7)
print("K1 << 1         =", shl1(K1).hex())
print("K2 =", K2.hex())
print("Rb(128) = 0^120 || 10000111 = 0x87")
print("RFC 4493 expected K1 = fbeed618357133667c85e08f7236a8de, K2 = f7ddac306ae266ccf90bc11ee46d513b")
print("MATCH:", K1.hex() == "fbeed618357133667c85e08f7236a8de" and K2.hex() == "f7ddac306ae266ccf90bc11ee46d513b")
def cmac(key, msg):
    n = max(1, -(-len(msg) // 16))
    complete = len(msg) > 0 and len(msg) % 16 == 0
    blocks = [msg[i * 16:(i + 1) * 16] for i in range(n)] if msg else [b""]
    last = blocks[-1]
    if complete: last = bytes(x ^ y for x, y in zip(last, K1))
    else:
        last = last + b"\x80" + bytes(15 - len(last)); last = bytes(x ^ y for x, y in zip(last, K2))
    X = bytes(16)
    for b in blocks[:-1]:
        X = aes_enc(key, bytes(x ^ y for x, y in zip(X, b)))
    return aes_enc(key, bytes(x ^ y for x, y in zip(X, last)))
m16 = bytes.fromhex("6bc1bee22e409f96e93d7e117393172a")
print("CMAC(16-byte msg) =", cmac(ckey, m16).hex(), "expected 070a16b46b4d4144f79bdd9dd04a287c")
print("CMAC(empty)       =", cmac(ckey, b"").hex(), "expected bb1d6929e95937287fa37d129b756746")
m_a = bytes.fromhex("6bc1bee22e409f96e93d7e117393172aae2d8a571e03ac9c9eb76fac45af8e5130c81c46a35ce411")
print("CMAC(40-byte msg) =", cmac(ckey, m_a).hex(), "expected dfa66747de9ae63030ca32611497c827")
# 3-block message padding example
sec("CMAC: which subkey? (block size n=128 bits)")
for bits in [128, 100, 256, 300, 40]:
    complete = bits % 128 == 0
    print(f"message {bits} bits: blocks={-(-bits//128)}, last block complete={complete} -> use {'K1' if complete else 'K2 (pad 10..0)'}", "" if complete else f"padding bits = {128 - bits % 128}")
# DAA: truncated
print("\nDone.")

# ---------- square-and-multiply helper tables for the hand-worked ElGamal numericals ----------
sec("Square tables (base^(2^i) mod q) used in N1 and N2")
def sq_table(base, q, maxbit):
    t = []; v = base % q
    for i in range(maxbit + 1):
        t.append(v); v = (v * v) % q
    return t
def combine(base, q, e):
    t = sq_table(base, q, e.bit_length())
    bits = [i for i in range(e.bit_length()) if (e >> i) & 1]
    r = 1; parts = []
    for i in bits:
        r = (r * t[i]) % q; parts.append((2 ** i, t[i], r))
    return t, bits, parts
for base, q, exps in [(2, 467, [123, 101, 321]), (125, 467, [378]), (378, 467, [461]), (10, 19, [16, 5, 14]), (4, 19, [3]), (3, 19, [4])]:
    t = sq_table(base, q, max(exps).bit_length())
    print(f"base {base} mod {q}: base^(2^i) for i=0..{len(t)-1}: {t}")
    for e in exps:
        _, bits, parts = combine(base, q, e)
        print(f"   {base}^{e}: binary bits set (2^i) i={bits}; running product:", parts, "result", pow(base, e, q))
print("Euclid for 101 and 466:")
a, b = 466, 101
while b:
    print(f"  {a} = {a//b} x {b} + {a % b}"); a, b = b, a % b
print("  101 x 263 =", 101 * 263, "= 57 x 466 + ", 101 * 263 - 57 * 466)
print("Euclid for 5 and 18: 18 = 3x5+3; 5 = 1x3+2; 3 = 1x2+1; inverse 11: 5x11 =", 5 * 11, "= 3x18 +", 55 - 54)
print("sigma1(0x18) =", f"{s1(0x18):016x}")
print("a after round 79 + IV a =", f"{(0x73a54f399fa4b1b2 + IV[0]) & M64:016x}")
print("HMAC check: 0x42^0x36 etc:", [hex(c ^ 0x36) for c in key], [hex(c ^ 0x5c) for c in key])
print("x2 bytes of L:", [hex(x) for x in Lk[:4]], "-> shifted:", [hex(x) for x in shl1(Lk)[:4]])
print("last byte K1<<1:", shl1(K1)[-1:].hex(), " xor 0x87 =", hex(shl1(K1)[-1] ^ 0x87))

sec("Practice P8: HMAC-SHA-512 block counts, M = 20 bytes, key 20 bytes")
b_bytes = 128
print("K+ = 20 key bytes + ", b_bytes - 20, "zero bytes")
inner_len = (b_bytes + 20) * 8
print("inner hash input bits:", inner_len, "-> padding, blocks:", pad_info(inner_len))
outer_len = (b_bytes + 64) * 8
print("outer hash input bits:", outer_len, "-> padding, blocks:", pad_info(outer_len))
print("plain H(M) for M=20 bytes blocks:", pad_info(160)[1])
print("compressions with HMAC:", pad_info(inner_len)[1] + pad_info(outer_len)[1])
