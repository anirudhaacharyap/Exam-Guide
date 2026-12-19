# Unit 1 calculator: recomputes every cipher numerical in the Unit 1 guide. Run: py cns/tools/u1_calc.py
import math, itertools
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def n(c): return ord(c) - 65
def ch(i): return A[i % 26]
def clean(s): return ''.join(c for c in s.upper() if c.isalpha())
def sec(t): print('\n' + '=' * 8, t, '=' * 8)

# ---------- Caesar ----------
def caesar(p, k): return ''.join(ch(n(c) + k) if c.isalpha() else c for c in p.upper())

# ---------- Playfair ----------
def pf_matrix(key):
    seen = []
    for c in clean(key).replace('J', 'I') + A.replace('J', ''):
        if c not in seen: seen.append(c)
    return [seen[i*5:(i+1)*5] for i in range(5)]
def pf_pos(M):
    return {M[r][c]: (r, c) for r in range(5) for c in range(5)}
def pf_pairs(p):
    p = clean(p).replace('J', 'I'); out = []; i = 0
    while i < len(p):
        a = p[i]
        if i + 1 < len(p):
            b = p[i+1]
            if a == b: out.append(a + 'X'); i += 1
            else: out.append(a + b); i += 2
        else: out.append(a + 'X'); i += 1
    return out
def pf_pair(M, P, pr, d=1):
    a, b = pr; (r1, c1), (r2, c2) = P[a], P[b]
    if r1 == r2: return M[r1][(c1+d) % 5] + M[r2][(c2+d) % 5], 'same row'
    if c1 == c2: return M[(r1+d) % 5][c1] + M[(r2+d) % 5][c2], 'same column'
    return M[r1][c2] + M[r2][c1], 'rectangle'
def playfair(p, key, show=True, d=1):
    M = pf_matrix(key); P = pf_pos(M)
    pairs = pf_pairs(p) if d == 1 else [clean(p)[i:i+2] for i in range(0, len(clean(p)), 2)]
    if show:
        for r in M: print('   ', ' '.join(r))
        print('    pairs:', ' '.join(pairs))
    out = []
    for pr in pairs:
        c, rule = pf_pair(M, P, pr, d)
        out.append(c)
        if show: print(f'    {pr} (r{P[pr[0]][0]+1}c{P[pr[0]][1]+1}, r{P[pr[1]][0]+1}c{P[pr[1]][1]+1}) -> {c}  [{rule}]')
    return ''.join(out)

# ---------- Vigenere / autokey ----------
def vig(p, key, dec=False, show=False):
    p = clean(p); key = clean(key); out = []
    for i, c in enumerate(p):
        k = n(key[i % len(key)]); v = (n(c) - k) if dec else (n(c) + k)
        out.append(ch(v))
        if show: print(f'    {c}({n(c)}) {"-" if dec else "+"} {key[i%len(key)]}({k}) = {v%26} -> {ch(v)}')
    return ''.join(out)
def autokey(p, key, show=False):
    p = clean(p); k = (clean(key) + p)[:len(p)]
    return ''.join(ch(n(a) + n(b)) for a, b in zip(p, k)), k

# ---------- matrices mod 26 ----------
def inv26(a):
    for x in range(26):
        if (a * x) % 26 == 1: return x
    return None
def det2(M): return (M[0][0]*M[1][1] - M[0][1]*M[1][0])
def matmul(X, Y, m=26): return [[sum(X[i][k]*Y[k][j] for k in range(len(Y))) % m for j in range(len(Y[0]))] for i in range(len(X))]
def inv2(M):
    d = det2(M) % 26; di = inv26(d)
    if di is None: return None
    return [[(di*M[1][1]) % 26, (-di*M[0][1]) % 26], [(-di*M[1][0]) % 26, (di*M[0][0]) % 26]]
def det3(M):
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1]) - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0]) + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
def adj3(M):
    C = [[0]*3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            m = [[M[r][c] for c in range(3) if c != j] for r in range(3) if r != i]
            C[i][j] = ((-1) ** (i+j)) * det2(m)
    return [[C[j][i] for j in range(3)] for i in range(3)]  # transpose of cofactors
def inv3(M):
    d = det3(M) % 26; di = inv26(d)
    if di is None: return None
    return [[(di * x) % 26 for x in row] for row in adj3(M)]
def hill(p, K, show=False):
    m = len(K); p = clean(p)
    while len(p) % m: p += 'X'
    out = []
    for i in range(0, len(p), m):
        blk = [n(c) for c in p[i:i+m]]
        raw = [sum(blk[k]*K[k][j] for k in range(m)) for j in range(m)]
        res = [x % 26 for x in raw]
        if show: print(f'    {p[i:i+m]} {blk} -> raw {raw} -> mod26 {res} -> {"".join(ch(x) for x in res)}')
        out.append(''.join(ch(x) for x in res))
    return ''.join(out)

# ---------- transposition ----------
def rail(p, d):
    p = clean(p); rows = [[] for _ in range(d)]; r = 0; s = 1
    for c in p:
        rows[r].append(c)
        if d > 1:
            if r == 0: s = 1
            elif r == d-1: s = -1
            r += s
    return rows, ''.join(''.join(x) for x in rows)
def rail_dec(c, d):
    L = len(c); pat = []; r = 0; s = 1
    for i in range(L):
        pat.append(r)
        if d > 1:
            if r == 0: s = 1
            elif r == d-1: s = -1
            r += s
    idx = sorted(range(L), key=lambda i: (pat[i], i)); out = [''] * L
    for ci, pi in zip(c, idx): out[pi] = ci
    return ''.join(out)
def columnar(p, key, pad='X', show=False):
    p = clean(p); w = len(key)
    while len(p) % w: p += pad
    rows = [p[i:i+w] for i in range(0, len(p), w)]
    order = sorted(range(w), key=lambda i: key[i])
    out = ''.join(''.join(r[i] for r in rows) for i in order)
    return rows, out
def columnar_dec(c, key):
    w = len(key); h = len(c) // w; order = sorted(range(w), key=lambda i: key[i])
    cols = {}; pos = 0
    for i in order: cols[i] = c[pos:pos+h]; pos += h
    return ''.join(''.join(cols[i][r] for i in range(w)) for r in range(h))

# =============================================================
sec('Caesar: meet me after the toga party, k=3')
print('   ', caesar('meet me after the toga party', 3))
print('    back (k=3):', caesar('PHHW PH DIWHU WKH WRJD SDUWB', -3))
print('    Indian example "CHENNAI EXPRESS" k=3:', caesar('CHENNAI EXPRESS', 3))
print('    brute force on WKLV LV D WHVW:')
for k in range(1, 6): print('     k=%d' % k, caesar('WKLV LV D WHVW', -k))

sec('Q1b Jan 2026: Playfair SMART LEARN / CYBERNET')
print('   ', playfair('SMARTLEARN', 'CYBERNET'))

sec('Q1c Jan 2026: Vigenere "skills are valued" / crypro')
print('   ', vig('skills are valued', 'crypro', show=True))

sec('Q2b Jan 2026: break 2x2 Hill, ATTACK -> FKMFIO')
P = [[n('A'), n('T')], [n('T'), n('A')], [n('C'), n('K')]]
C = [[n('F'), n('K')], [n('M'), n('F')], [n('I'), n('O')]]
print('    P rows', P, 'C rows', C)
for (i, j) in [(0, 1), (0, 2), (1, 2)]:
    X = [P[i], P[j]]; d = det2(X) % 26
    print(f'    plaintext pairs {i+1},{j+1}: X={X} det={det2(X)} = {d} mod 26, gcd={math.gcd(d,26)}, inv={"none" if inv26(d) is None else inv26(d)}')
X = [P[0], P[1]]; Y = [C[0], C[1]]
Xi = inv2(X); print('    X^-1 =', Xi)
K = matmul(Xi, Y); print('    K = X^-1 Y =', K, '=', [[ch(a) for a in r] for r in K])
print('    check ATTACK ->', hill('ATTACK', K), '(target FKMFIO)')
print('    det K =', det2(K) % 26, 'inv', inv26(det2(K) % 26), 'K^-1 =', inv2(K))
print('    column-vector convention: K_col = Y^T (X^T)^-1 =', matmul([[Y[0][0], Y[1][0]], [Y[0][1], Y[1][1]]], inv2([[X[0][0], X[1][0]], [X[0][1], X[1][1]]])), '(= transpose of K)')

sec('Q2c Jan 2026: rail fence depth 3 "educate the young mind"')
rows, ct = rail('educate the young mind', 3)
for r in rows: print('   ', ''.join(r))
print('    cipher:', ct, len(ct)); print('    decrypt:', rail_dec(ct, 3))
# zigzag layout
p = clean('educate the young mind'); grid = [['.']*len(p) for _ in range(3)]; r = 0; s = 1
for i, c in enumerate(p):
    grid[r][i] = c
    if r == 0: s = 1
    elif r == 2: s = -1
    r += s
for g in grid: print('   ', ' '.join(g))
print('    row lengths', [len(x) for x in rows])

sec('QB Q12: Playfair RENAISSANCE / NITTE')
print('   ', playfair('RENAISSANCE', 'NITTE'))
sec('QB Q13: Playfair NITTE MEENAKSHI INSTITUTE OF TECHNOLOGY / YELAHANKA')
ct13 = playfair('NITTE MEENAKSHI INSTITUTE OF TECHNOLOGY', 'YELAHANKA'); print('   ', ct13)
print('    decrypt check:', playfair(ct13, 'YELAHANKA', show=False, d=-1))

sec('Handwritten Playfair')
print('  MOSQUE / MONARCHY:', playfair('MOSQUE', 'MONARCHY'))
print('  BALLOON / MONARCHY:', playfair('BALLOON', 'MONARCHY'))
print('  YOUAREAWESOME / NESOACADEMY:', playfair('YOUAREAWESOME', 'NESOACADEMY'))
print('  HIDE THE GOLD UNDER THE CARPET / NESO ACADEMY:', playfair('Hide the gold under the carpet', 'NESOACADEMY'))
print('  decrypt GATLMZCLROTX / MONARCHY:', playfair('GATLMZCLROTX', 'MONARCHY', d=-1))
print('  stallings: ar ->', playfair('AR', 'MONARCHY', show=False), ' mu ->', playfair('MU', 'MONARCHY', show=False), ' hs ->', playfair('HS', 'MONARCHY', show=False), ' ea ->', playfair('EA', 'MONARCHY', show=False))

sec('QB Q14: Hill PAY MORE MONEY, K 3x3')
K3 = [[17, 17, 5], [21, 18, 21], [2, 2, 19]]
ct14 = hill('PAYMOREMONEY', K3, show=True); print('    cipher', ct14)
print('    det K =', det3(K3), ' mod 26 =', det3(K3) % 26, ' inverse of det =', inv26(det3(K3) % 26))
print('    adj K (raw) =', adj3(K3))
Ki = inv3(K3); print('    K^-1 =', Ki)
print('    K K^-1 =', matmul(K3, Ki))
print('    decrypt:'); print('   ', hill(ct14, Ki, show=True))

sec('QB Q15: Hill MEET ME AT USUAL PLACE, K=[[9,4],[5,7]]')
K2 = [[9, 4], [5, 7]]
print('    det =', det2(K2), det2(K2) % 26, 'inv', inv26(det2(K2) % 26), ' K^-1 =', inv2(K2))
ct15 = hill('MEETMEATUSUALPLACE', K2, show=True); print('    cipher', ct15)
print('    decrypt', hill(ct15, inv2(K2)))

sec('QB Q16: Vigenere deceptive / autokey / Vernam')
print('   ', vig('wearediscoveredsaveyourself', 'deceptive'))
print('    autokey (key deceptive):', autokey('wearediscoveredsaveyourself', 'deceptive'))
print('    autokey (key deceptive) first 5 steps:', [(a, b) for a, b in zip('WEARE', 'DECEP')])
pb = 0b01001000; kb = 0b10110010
print('    Vernam: H=%s key=%s cipher=%s back=%s' % (format(pb, '08b'), format(kb, '08b'), format(pb ^ kb, '08b'), format((pb ^ kb) ^ kb, '08b')))
print('    OTP letters HELLO + XMCKL:', ''.join(ch(n(a) + n(b)) for a, b in zip('HELLO', 'XMCKL')), ' back:', ''.join(ch(n(a) - n(b)) for a, b in zip(''.join(ch(n(a) + n(b)) for a, b in zip('HELLO', 'XMCKL')), 'XMCKL')))
print('    Vernam on ASCII "HI" with key bits 1010101011001100:')
bits = ''.join(format(ord(c), '08b') for c in 'HI'); kk = '1010101011001100'
cb = ''.join(str(int(a) ^ int(b)) for a, b in zip(bits, kk)); print('     P', bits, 'K', kk, 'C', cb)

sec('QB Q17: rail fence depth 2, row transposition 4312567, double transposition')
rows, ct = rail('meet me after the toga party', 2)
for r in rows: print('   ', ''.join(r))
print('    cipher', ct)
key = [4, 3, 1, 2, 5, 6, 7]
rows, ct1 = columnar('attackpostponeduntiltwoamxyz', key)
for r in rows: print('   ', r)
print('    pass 1:', ct1, ' groups:', ' '.join(ct1[i:i+4] for i in range(0, len(ct1), 4)))
rows2, ct2 = columnar(ct1, key)
for r in rows2: print('   ', r)
print('    pass 2:', ct2)
print('    decrypt pass2 -> pass1:', columnar_dec(ct2, key) == ct1, ' -> plaintext:', columnar_dec(columnar_dec(ct2, key), key))
print('    positions after pass 1 (1..28):', [i for i in sorted(range(28), key=lambda i: (key[i % 7], i))][:0])
# numbering positions
pos = list(range(1, 29)); rowsp = [pos[i:i+7] for i in range(0, 28, 7)]
order = sorted(range(7), key=lambda i: key[i])
after1 = [r[i] for i in order for r in rowsp]; print('    first pass order:', after1)
rowsq = [after1[i:i+7] for i in range(0, 28, 7)]
after2 = [r[i] for i in order for r in rowsq]; print('    second pass order:', after2)

sec('Key-space numbers')
print('    26! =', math.factorial(26), '~', '%.2e' % math.factorial(26), ' 25 keys; 2^56 =', 2**56, ' 2^128 = %.2e' % 2**128)
print('    digrams 26*26 =', 26*26, ' playfair 25*24 =', 25*24)

# ================= PRACTICE ===================
sec('P1 Playfair: INDIAN OIL ... fresh')
print('  MEET AT THE GATE / key HOSTEL')
print('   ', playfair('MEETATTHEGATE', 'HOSTEL'))
sec('P2 Playfair decrypt: ciphertext from P1 style')
c = playfair('CAMPUSPLACEMENT', 'KARNATAKA', show=False); print('  CAMPUS PLACEMENT / KARNATAKA ->', c)
print('   ', playfair('CAMPUSPLACEMENT', 'KARNATAKA'))
print('  decrypt back:', playfair(c, 'KARNATAKA', show=False, d=-1))
sec('P3 Vigenere: "send money tomorrow" key "BANK"; decrypt')
cv = vig('send money tomorrow', 'BANK', show=True); print('   ', cv, ' dec:', vig(cv, 'BANK', dec=True))
print('  decrypt "NSSPLWZVQJ" with key "KEY":', vig('NSSPLWZVQJ', 'KEY', dec=True))
sec('P4 Hill 2x2: HELP key [[3,3],[2,5]]')
K4 = [[3, 3], [2, 5]]; print('    det', det2(K4), det2(K4) % 26, 'inv', inv26(det2(K4) % 26), 'K^-1', inv2(K4))
c4 = hill('HELP', K4, show=True); print('   ', c4, ' dec', hill(c4, inv2(K4), show=True))
sec('P5 Hill 2x2 break: key [[5,8],[17,3]]? known plaintext "HELP"->?')
K5 = [[2, 3], [5, 7]]; print('    det', det2(K5), det2(K5) % 26)
print('    encrypt "HELP":', hill('HELP', K5, show=True))
c5 = hill('HELP', K5)
X = [[n('H'), n('E')], [n('L'), n('P')]]; print('    X det', det2(X) % 26, 'inv', inv26(det2(X) % 26))
Xi = inv2(X); Y = [[n(c5[0]), n(c5[1])], [n(c5[2]), n(c5[3])]]
print('    X^-1', Xi, 'Y', Y, 'K = X^-1 Y =', matmul(Xi, Y))
# test other pair choice for a non-invertible case
sec('P5b Hill 3x3 key [[2,4,5],[9,2,1],[3,17,7]] encrypt "ACT"')
K6 = [[2, 4, 5], [9, 2, 1], [3, 17, 7]]
print('    det', det3(K6), det3(K6) % 26, 'inv', inv26(det3(K6) % 26)); print('    K^-1', inv3(K6)); print('    ', hill('ACT', K6, show=True))
print('    K K^-1', matmul(K6, inv3(K6)))
sec('P6 Rail fence depth 4 "meet me at the library gate"')
rows, ct = rail('meet me at the library gate', 4)
for r in rows: print('   ', ''.join(r))
print('   ', ct, len(ct)); print('    dec', rail_dec(ct, 4))
print('  rail fence depth 3 decrypt of "EOTEDHSLRIWEIRATNTFOHRY"? compute on fresh plaintext')
rows, ct = rail('welcome to nitte meenakshi', 3); print('   ', ct); print('   ', rail_dec(ct, 3))
sec('P7 Columnar key 3 1 4 2 "send help to the hostel at nine"; key letters ZEBRA')
rows, ct = columnar('send help to the hostel at nine', [3, 1, 4, 2])
for r in rows: print('   ', r)
print('   ', ct, ' dec', columnar_dec(ct, [3, 1, 4, 2]))
rows, ct = columnar('wearediscoveredfleeatonce', 'ZEBRAS'); print('  ZEBRAS:', rows, ct)
rowsB, ctB = columnar('wearediscoveredfleeatonce', [6, 3, 2, 4, 1, 5]); print('  key 632415:', rowsB, ctB, columnar_dec(ctB, [6, 3, 2, 4, 1, 5]))
sec('P7b double transposition key 3 1 4 2 -> second pass')
r1, c1 = columnar('sendhelptothehostelatnine', [3, 1, 4, 2]); r2, c2 = columnar(c1, [3, 1, 4, 2]); print('   ', c1, c2)
sec('P8 Caesar')
print('   ', caesar('LET US MEET AT THE CANTEEN', 5), ' k=7:', caesar('NITTE', 7), ' decrypt "YMJ HFJXFW" k=5:', caesar('YMJ HFJXFW', -5))
print('    brute force "ZNKX KIRO": ', [(k, caesar('ZNKXKIRO', -k)) for k in range(1, 10)])
sec('P9 Autokey')
print('   ', autokey('NETWORKSECURITY', 'SAFE'))
a, kk = autokey('NETWORKSECURITY', 'SAFE')
dec = ''; ks = 'SAFE'
for i, c in enumerate(a):
    k = ks[i]; p = ch(n(c) - n(k)); dec += p; ks += p
print('    dec', dec)
sec('P10 Vernam / OTP')
print('   ', ''.join(ch(n(a) + n(b)) for a, b in zip('CRYPTO', 'MNBVCX')), ' binary: ')
pbits = ''.join(format(ord(c), '08b') for c in 'OK'); kbits = '0110110010101011'
print('    P', pbits, 'K', kbits, 'C', ''.join(str(int(a) ^ int(b)) for a, b in zip(pbits, kbits)))
print('    short: P 10110110 XOR K 01101001 =', format(0b10110110 ^ 0b01101001, '08b'))
sec('P11 brute-force time')
keys = 2**56; rate = 10**9; print('    2^56 keys, 1e9 keys/s: avg tries 2^55 = %.3e, time = %.2e s = %.2f years' % (keys/2, keys/2/rate, keys/2/rate/(3600*24*365)))
print('    26! / 2 trials at 1e9/s: %.2e s = %.2e years' % (math.factorial(26)/2/1e9, math.factorial(26)/2/1e9/(3600*24*365)))
print('    2^128 keys, 1e12 keys/s avg %.2e years' % (2**127/1e12/(3600*24*365)))

sec('Handwritten decrypt, corrected ciphertext (Q looks like O)')
print('  GATLMZCLRQTX / MONARCHY ->', playfair('GATLMZCLRQTX', 'MONARCHY', d=-1))
print('  encrypt INSTRUMENTSZ back ->', playfair('INSTRUMENTSZ', 'MONARCHY', show=False))
