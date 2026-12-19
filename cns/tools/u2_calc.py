"""Unit 2 (CNS 22AMG73) calculator: recomputes every number used in the Unit 2 guide.
Run:  py cns/tools/u2_calc.py
It prints every intermediate value and also writes HTML table fragments to cns/draft/frags/
(these are pasted into the guide by cns/tools/u2_assemble.py), so the guide cannot drift from the code.
"""
import os
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
FRAG = os.path.join(HERE, '..', 'draft', 'frags')
os.makedirs(FRAG, exist_ok=True)
frags = {}


def table(rows, header=True, cls=''):
    out = '<div class="tw"><table><tbody>'
    for i, r in enumerate(rows):
        tag = 'th' if (header and i == 0) else 'td'
        out += '<tr>' + ''.join(f'<{tag}>{c}</{tag}>' for c in r) + '</tr>'
    return out + '</tbody></table></div>'


def hdr(s):
    print('\n' + '=' * 78 + '\n' + s + '\n' + '=' * 78)


# ---------------------------------------------------------------- number theory
def egcd_rows(phi, e):
    """Extended Euclid on (phi, e): returns rows and d = e^-1 mod phi."""
    r0, r1, t0, t1 = phi, e, 0, 1
    rows = [(r0, '-', t0), (r1, r0 // r1, t1)]
    while r1 != 0:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
        if r1 != 0:
            rows.append((r1, r0 // r1 if r1 else '-', t1))
    # recompute cleanly as a table of (q, r, t)
    tab = []
    a, b, ta, tb = phi, e, 0, 1
    tab.append(('-', a, ta))
    tab.append(('-', b, tb))
    while b != 0:
        q = a // b
        a, b = b, a - q * b
        ta, tb = tb, ta - q * tb
        tab.append((q, b, tb))
    d = ta % phi
    assert (d * e) % phi == 1
    return tab, d


def modexp_rows(base, exp, mod):
    """Square-and-multiply (right to left). Returns (rows, result)."""
    bits = bin(exp)[2:][::-1]
    cur = base % mod
    res = 1
    rows = []
    for i, b in enumerate(bits):
        row = [i, f'${base}^{{{2**i}}} \\bmod {mod} = {cur}$', b]
        if b == '1':
            new = (res * cur) % mod
            row.append(f'${res} \\times {cur} = {res*cur} \\bmod {mod} = {new}$')
            res = new
        else:
            row.append(f'bit is 0: skip (result stays {res})')
        rows.append(row)
        cur = (cur * cur) % mod
    assert res == pow(base, exp, mod)
    return rows, res


def modexp_html(base, exp, mod):
    rows, res = modexp_rows(base, exp, mod)
    tb = table([['i', 'Repeated square', 'bit ' + 'i of ' + str(exp) + ' = ' + bin(exp)[2:] + '₂', 'Running result']] + rows)
    return tb, res


def rsa(name, p, q, e, M, show=True):
    n = p * q
    phi = (p - 1) * (q - 1)
    assert gcd(e, phi) == 1, (name, 'gcd(e,phi)!=1')
    tab, d = egcd_rows(phi, e)
    C = pow(M, e, n)
    M2 = pow(C, d, n)
    assert M2 == M
    if show:
        print(f'[{name}] p={p} q={q} n={n} phi={phi} e={e} d={d} PU={{{e},{n}}} PR={{{d},{n}}}  M={M} C={C} decrypted={M2}')
    # fragments
    eu = table([['Step', 'Quotient q', 'Remainder r', 'Coefficient t']] +
               [[i, str(a), str(b), str(c)] for i, (a, b, c) in enumerate(tab)])
    enc_tab, _ = modexp_html(M, e, n)
    dec_tab, _ = modexp_html(C, d, n)
    frags[f'rsa_{name}_euclid'] = eu
    frags[f'rsa_{name}_enc'] = enc_tab
    frags[f'rsa_{name}_dec'] = dec_tab
    if show:
        for t in tab:
            print('   euclid (q, r, t):', t)
        print('   encryption table:'); [print('    ', r) for r in modexp_rows(M, e, n)[0]]
        print('   decryption table:'); [print('    ', r) for r in modexp_rows(C, d, n)[0]]
    return dict(n=n, phi=phi, d=d, C=C)


def order(a, q):
    x, k = a % q, 1
    while x != 1:
        x = x * a % q
        k += 1
    return k


def primitive_roots(q):
    return [a for a in range(1, q) if order(a, q) == q - 1]


def dh(name, q, a, XA=None, XB=None, YA=None, YB=None):
    if XA is not None:
        YA = pow(a, XA, q)
    else:
        XA = next(x for x in range(1, q) if pow(a, x, q) == YA)
    if XB is not None:
        YB = pow(a, XB, q)
    else:
        XB = next(x for x in range(1, q) if pow(a, x, q) == YB)
    KA = pow(YB, XA, q)
    KB = pow(YA, XB, q)
    assert KA == KB == pow(a, XA * XB, q)
    print(f'[{name}] q={q} alpha={a} XA={XA} XB={XB} YA={YA} YB={YB} K={KA}  (alpha order {order(a, q)}, primitive={order(a, q) == q - 1})')
    return dict(XA=XA, XB=XB, YA=YA, YB=YB, K=KA)


def powers_row(a, q):
    return [pow(a, i, q) for i in range(1, q)]


# =============================================================== RSA
hdr('RSA')
rsa('jan', 3, 11, 7, 2)
rsa('q12', 3, 11, 7, 5)
rsa('q13', 3, 5, 3, 4)
rsa('q13b', 3, 5, 7, 4)
rsa('q14', 5, 11, 3, 9)
rsa('hw13', 13, 11, 7, 13)
rsa('slide', 11, 17, 7, 88)
# practice
rsa('pr1', 7, 13, 5, 10)
rsa('pr2', 5, 11, 7, 8)
rsa('pr3', 7, 11, 13, 8)
rsa('pr4', 3, 7, 5, 10)
rsa('pr5', 11, 13, 7, 9)
print('\nSlide RSA: C=88^7 mod 187 =', pow(88, 7, 187), '; 11^23 mod 187 =', pow(11, 23, 187))
print('Slide: factors of 187 =', 11, 17, ' phi =', 160, ' d=7^-1 mod 160 =', pow(7, -1, 160))
print('Jan Q3b: 2^7 =', 2 ** 7, ' 128 mod 33 =', 128 % 33, ' 29^3 =', 29 ** 3, ' mod 33 =', 29 ** 3 % 33)
print('Jan Q3b: 29^2 mod 33 =', 29 * 29 % 33)
print('hw13: 13^7 mod 143 =', pow(13, 7, 143), ' 13^2=', 13 ** 2 % 143, ' 13^4=', 13 ** 4 % 143)

# =============================================================== DH
hdr('Diffie-Hellman')
dh('jan4b', 11, 2, YA=9, YB=3)
dh('slide353', 353, 3, XA=97, XB=233)
dh('hw11-2-8-4', 11, 2, XA=8, XB=4)
dh('hw7a3', 7, 3, XA=3, XB=4)
dh('hw23-alpha5', 23, 5, XA=6, XB=15)
dh('hw23-alpha2', 23, 2, XA=6, XB=15)
dh('qb15', 71, 7, XA=5, XB=12)
dh('pr-dh1', 19, 2, XA=5, XB=7)
dh('pr-dh2', 13, 2, YA=3, YB=7)
dh('pr-dh3', 17, 3, XA=4, XB=6)
dh('pr-dh4', 29, 2, XA=9, XB=14)
print('primitive roots of 7 :', primitive_roots(7), ' order of 2 mod 7 =', order(2, 7), ' order of 3 =', order(3, 7))
print('primitive roots of 11:', primitive_roots(11))
print('primitive roots of 13:', primitive_roots(13))
print('primitive roots of 23:', primitive_roots(23), ' order of 2 mod 23 =', order(2, 23))
print('powers of 2 mod 11 :', powers_row(2, 11))
print('powers of 2 mod 7  :', powers_row(2, 7))
print('powers of 3 mod 7  :', powers_row(3, 7))
print('powers of 5 mod 7  :', powers_row(5, 7))
print('powers of 2 mod 23 :', powers_row(2, 23))
print('powers of 5 mod 23 :', powers_row(5, 23))
print('powers of 2 mod 13 :', powers_row(2, 13))
print('powers of 3 mod 13 :', powers_row(3, 13))
print('powers of 3 mod 11 :', powers_row(3, 11))
print('powers of 9 mod 11 :', powers_row(9, 11))
for a in range(2, 7):
    pass
print('QB16: all powers of 2 mod 11:', [(i, pow(2, i, 11)) for i in range(1, 11)])
print('QB16: log_2 9 =', [x for x in range(1, 11) if pow(2, x, 11) == 9], ' log_2 3 =', [x for x in range(1, 11) if pow(2, x, 11) == 3])
print('Jan 4b: K=3^6 mod 11:', 3 ** 6, 3 ** 6 % 11, '; K=9^8 mod 11:', pow(9, 8, 11))
print('Slide 353: 3^97 mod 353 =', pow(3, 97, 353), '3^233 mod 353 =', pow(3, 233, 353), '248^97 =', pow(248, 97, 353), '40^233 =', pow(40, 233, 353))
# MITM example (made-up private keys for Darth)
q, a = 11, 2
XA, XB, XD1, XD2 = 8, 4, 5, 7
YA, YB = pow(a, XA, q), pow(a, XB, q)
YD1, YD2 = pow(a, XD1, q), pow(a, XD2, q)
KA = pow(YD2, XA, q)      # Alice thinks Bob's key is YD2
KD_A = pow(YA, XD2, q)    # Darth with Alice
KB = pow(YD1, XB, q)
KD_B = pow(YB, XD1, q)
print(f'MITM q=11 a=2 XA={XA} XB={XB} XD1={XD1} XD2={XD2}: YA={YA} YB={YB} YD1={YD1} YD2={YD2}; K_A={KA} (Darth {KD_A}); K_B={KB} (Darth {KD_B})')
assert KA == KD_A and KB == KD_B
# frag: powers tables
frags['pow2_11'] = table([['i'] + list(range(1, 11)), ['2^i mod 11'] + powers_row(2, 11)], header=True)
frags['pow7'] = table([['i'] + list(range(1, 7)), ['2^i mod 7'] + powers_row(2, 7), ['3^i mod 7'] + powers_row(3, 7), ['5^i mod 7'] + powers_row(5, 7)])
frags['pow23'] = table([['i'] + list(range(1, 23)), ['2^i mod 23'] + powers_row(2, 23), ['5^i mod 23'] + powers_row(5, 23)])

# =============================================================== ideal block cipher / DES strength
hdr('Ideal block cipher, key space, brute-force times')
for n in (4, 8, 64, 128):
    print(f'n={n}: key bits n*2^n = {n * 2 ** n}  (= {n * 2 ** n:.3e})')
print('Number of possible reversible substitutions for n=4: 16! =', __import__('math').factorial(16))
print('2^56 =', 2 ** 56, ' 2^55 =', 2 ** 55)
sec_per_year = 365.25 * 24 * 3600
print('one DES enc per microsecond, 2^55 trials avg -> years =', 2 ** 55 / 1e6 / sec_per_year)
print('one DES enc per microsecond, all 2^56 -> years =', 2 ** 56 / 1e6 / sec_per_year)
print('1e6 enc per microsecond, 2^55 -> hours =', 2 ** 55 / 1e12 / 3600)
print('2^128 =', 2 ** 128, '; AES-128 keys/ 1e12 per s years =', 2 ** 127 / 1e12 / sec_per_year)
print('Conventional keys for n users: n(n-1)/2; n=10 ->', 10 * 9 // 2, 'n=100 ->', 100 * 99 // 2, ' public: 2n=', 20, 200)

# =============================================================== S-DES
hdr('S-DES')


def perm(bits, table_):
    return ''.join(bits[i - 1] for i in table_)


def xor(a, b):
    return ''.join('1' if x != y else '0' for x, y in zip(a, b))


def ls(bits, k):
    return bits[k:] + bits[:k]


P10 = [3, 5, 2, 7, 4, 10, 1, 9, 8, 6]
P8 = [6, 3, 7, 4, 8, 5, 10, 9]
IP = [2, 6, 3, 1, 4, 8, 5, 7]
IPI = [4, 1, 3, 5, 7, 2, 8, 6]
EP = [4, 1, 2, 3, 2, 3, 4, 1]
P4 = [2, 4, 3, 1]
S0 = [[1, 0, 3, 2], [3, 2, 1, 0], [0, 2, 1, 3], [3, 1, 3, 2]]
S1 = [[0, 1, 2, 3], [2, 0, 1, 3], [3, 0, 1, 0], [2, 1, 0, 3]]


def sdes_keys(key, verbose=False):
    p10 = perm(key, P10)
    l, r = p10[:5], p10[5:]
    l1, r1 = ls(l, 1), ls(r, 1)
    k1 = perm(l1 + r1, P8)
    l2, r2 = ls(l1, 2), ls(r1, 2)
    k2 = perm(l2 + r2, P8)
    if verbose:
        print(f'  key={key}\n  P10 = {p10}  -> L={l} R={r}\n  LS-1: {l1} {r1}  -> P8 -> K1 = {k1}\n  LS-2: {l2} {r2}  -> P8 -> K2 = {k2}')
    return dict(p10=p10, l=l, r=r, l1=l1, r1=r1, l2=l2, r2=r2, k1=k1, k2=k2)


def sbox(box, b4):
    row = int(b4[0] + b4[3], 2)
    col = int(b4[1] + b4[2], 2)
    v = box[row][col]
    return format(v, '02b'), row, col


def fk(bits8, sk, verbose=False, label=''):
    L, R = bits8[:4], bits8[4:]
    ep = perm(R, EP)
    x = xor(ep, sk)
    s0, r0, c0 = sbox(S0, x[:4])
    s1, r1, c1 = sbox(S1, x[4:])
    p4 = perm(s0 + s1, P4)
    out = xor(L, p4)
    if verbose:
        print(f'  {label}: L={L} R={R}\n    E/P(R) = {ep}\n    XOR key {sk} = {x}  (left {x[:4]}, right {x[4:]})\n'
              f'    S0 row {r0} col {c0} -> {s0};  S1 row {r1} col {c1} -> {s1}\n    P4({s0 + s1}) = {p4}\n    L xor P4 = {out}\n    fK output = {out}{R}')
    return dict(L=L, R=R, ep=ep, x=x, s0=s0, s1=s1, r0=r0, c0=c0, r1=r1, c1=c1, p4=p4, out=out + R)


def sdes_encrypt(pt, key, verbose=False):
    ks = sdes_keys(key, verbose)
    ip = perm(pt, IP)
    f1 = fk(ip, ks['k1'], verbose, 'fK1')
    sw = f1['out'][4:] + f1['out'][:4]
    f2 = fk(sw, ks['k2'], verbose, 'fK2')
    ct = perm(f2['out'], IPI)
    if verbose:
        print(f'  IP({pt}) = {ip}\n  SW = {sw}\n  IP^-1({f2["out"]}) = {ct}')
    return dict(ks=ks, ip=ip, f1=f1, sw=sw, f2=f2, ct=ct)


def sdes_decrypt(ct, key):
    ks = sdes_keys(key)
    ip = perm(ct, IP)
    f1 = fk(ip, ks['k2'])
    sw = f1['out'][4:] + f1['out'][:4]
    f2 = fk(sw, ks['k1'])
    return perm(f2['out'], IPI)


# check against the slide's key example and Stallings' known example
print('Slide example: P10(1010000010) =', perm('1010000010', P10), '; LS-1 of halves ->', ls('10000', 1), ls('01100', 1))
st = sdes_keys('1010000010', True)
assert st['k1'] == '10100100' and st['k2'] == '01000011'
print('  Known check: 01110010 under 1010000010 ->', sdes_encrypt('01110010', '1010000010')['ct'], '(Stallings/Schaefer value 01110111)')
assert sdes_encrypt('01110010', '1010000010')['ct'] == '01110111'
print('Slide fK example: IP out 10111101, F(1101,SK)=1110 -> L xor F =', xor('1011', '1110'), '-> fK =', xor('1011', '1110') + '1101')
print('\nSlide problem 1: subkeys for 0010010111')
KEY = '0010010111'
PT = '10100101'
sk = sdes_keys(KEY, True)
print('\nSlide problem 2: encrypt 10100101 with key 0010010111')
res = sdes_encrypt(PT, KEY, True)
print('  Ciphertext =', res['ct'], ' decrypt back ->', sdes_decrypt(res['ct'], KEY))
assert sdes_decrypt(res['ct'], KEY) == PT
# practice S-DES
print('\nPractice S-DES: key 1100011110, plaintext 01101011')
r2 = sdes_encrypt('01101011', '1100011110', True)
print('  CT =', r2['ct'], ' decrypt ->', sdes_decrypt(r2['ct'], '1100011110'))
print('\nPractice S-DES keys only: 1111100000')
sdes_keys('1111100000', True)

# =============================================================== DES
hdr('DES (verified against two known test vectors)')
IP_D = [58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4, 62, 54, 46, 38, 30, 22, 14, 6, 64, 56, 48, 40, 32, 24, 16, 8,
        57, 49, 41, 33, 25, 17, 9, 1, 59, 51, 43, 35, 27, 19, 11, 3, 61, 53, 45, 37, 29, 21, 13, 5, 63, 55, 47, 39, 31, 23, 15, 7]
FP_D = [40, 8, 48, 16, 56, 24, 64, 32, 39, 7, 47, 15, 55, 23, 63, 31, 38, 6, 46, 14, 54, 22, 62, 30, 37, 5, 45, 13, 53, 21, 61, 29,
        36, 4, 44, 12, 52, 20, 60, 28, 35, 3, 43, 11, 51, 19, 59, 27, 34, 2, 42, 10, 50, 18, 58, 26, 33, 1, 41, 9, 49, 17, 57, 25]
E_D = [32, 1, 2, 3, 4, 5, 4, 5, 6, 7, 8, 9, 8, 9, 10, 11, 12, 13, 12, 13, 14, 15, 16, 17,
       16, 17, 18, 19, 20, 21, 20, 21, 22, 23, 24, 25, 24, 25, 26, 27, 28, 29, 28, 29, 30, 31, 32, 1]
P_D = [16, 7, 20, 21, 29, 12, 28, 17, 1, 15, 23, 26, 5, 18, 31, 10, 2, 8, 24, 14, 32, 27, 3, 9, 19, 13, 30, 6, 22, 11, 4, 25]
PC1 = [57, 49, 41, 33, 25, 17, 9, 1, 58, 50, 42, 34, 26, 18, 10, 2, 59, 51, 43, 35, 27, 19, 11, 3, 60, 52, 44, 36,
       63, 55, 47, 39, 31, 23, 15, 7, 62, 54, 46, 38, 30, 22, 14, 6, 61, 53, 45, 37, 29, 21, 13, 5, 28, 20, 12, 4]
PC2 = [14, 17, 11, 24, 1, 5, 3, 28, 15, 6, 21, 10, 23, 19, 12, 4, 26, 8, 16, 7, 27, 20, 13, 2,
       41, 52, 31, 37, 47, 55, 30, 40, 51, 45, 33, 48, 44, 49, 39, 56, 34, 53, 46, 42, 50, 36, 29, 32]
SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]
SB = [
    [[14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7], [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
     [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0], [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13]],
    [[15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10], [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
     [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15], [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9]],
    [[10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8], [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
     [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7], [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]],
    [[7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15], [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
     [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4], [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14]],
    [[2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9], [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
     [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14], [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3]],
    [[12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11], [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
     [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6], [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13]],
    [[4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1], [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
     [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2], [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12]],
    [[13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7], [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
     [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8], [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11]],
]


def hex2bits(h, n):
    return format(int(h, 16), f'0{n}b')


def bits2hex(b):
    return format(int(b, 2), f'0{len(b) // 4}x')


def kh(bits):
    return ''.join(f'{int(bits[i:i + 6], 2):02x}' for i in range(0, len(bits), 6))


def des_subkeys(key64):
    cd = perm(key64, PC1)
    c, d = cd[:28], cd[28:]
    ks = []
    for s in SHIFTS:
        c, d = ls(c, s), ls(d, s)
        ks.append(perm(c + d, PC2))
    return ks


def des_f(r, k, verbose=False):
    e = perm(r, E_D)
    x = xor(e, k)
    outs, info = '', []
    for i in range(8):
        b = x[6 * i:6 * i + 6]
        row, col = int(b[0] + b[5], 2), int(b[1:5], 2)
        v = SB[i][row][col]
        outs += format(v, '04b')
        info.append((b, row, col, v))
    return perm(outs, P_D), e, x, info, outs


def des_encrypt(pt64, key64, rounds=16, trace=None):
    ks = des_subkeys(key64)
    ip = perm(pt64, IP_D)
    l, r = ip[:32], ip[32:]
    if trace is not None:
        trace.append((l, r))
    for i in range(rounds):
        f = des_f(r, ks[i])[0]
        l, r = r, xor(l, f)
        if trace is not None:
            trace.append((l, r))
    return perm(r + l, FP_D)


# test vector 1 (the classic worked example) and test vector 2 (Stallings Table 4.2)
assert bits2hex(des_encrypt(hex2bits('0123456789ABCDEF', 64), hex2bits('133457799BBCDFF1', 64))) == '85e813540f0ab405'
tr = []
ct = des_encrypt(hex2bits('02468aceeca86420', 64), hex2bits('0f1571c947d9e859', 64), trace=tr)
assert bits2hex(ct) == 'da02ce3a89ecac3b', bits2hex(ct)
print('DES verified: 0123456789ABCDEF/133457799BBCDFF1 -> 85E813540F0AB405 and 02468aceeca86420/0f1571c947d9e859 -> da02ce3a89ecac3b')
ks = des_subkeys(hex2bits('0f1571c947d9e859', 64))
print('Stallings Table 4.2: IP output L0 =', bits2hex(tr[0][0]), 'R0 =', bits2hex(tr[0][1]))
for i, (l, r) in enumerate(tr[1:], 1):
    print(f'  round {i:2d}: K{i} = {kh(ks[i - 1])}  L{i} = {bits2hex(l)}  R{i} = {bits2hex(r)}')
print('  after final swap and IP^-1 :', bits2hex(ct))
# Round 1 in detail
l0, r0 = tr[0]
f, e, x, info, outs = des_f(r0, ks[0])
print('\nSingle-round detail (round 1 of Table 4.2):')
print('  R0 =', r0, bits2hex(r0))
print('  E(R0) =', e, '(48 bits)', ' as 6-bit groups:', ' '.join(e[i:i + 6] for i in range(0, 48, 6)))
print('  K1    =', ks[0], ' groups:', ' '.join(ks[0][i:i + 6] for i in range(0, 48, 6)))
print('  XOR   =', x, ' groups:', ' '.join(x[i:i + 6] for i in range(0, 48, 6)))
for i, (b, row, col, v) in enumerate(info, 1):
    print(f'   S{i}: input {b}  row {row} col {col} -> {v} = {format(v, "04b")}')
print('  S-box output (32 bits) =', outs, bits2hex(outs))
print('  P(output) =', f, bits2hex(f))
print('  L0 =', bits2hex(l0), ' R1 = L0 xor f =', bits2hex(xor(l0, f)), ' L1 = R0 =', bits2hex(r0))
assert xor(l0, f) == tr[1][1]
# Key schedule detail
key64 = hex2bits('0f1571c947d9e859', 64)
cd = perm(key64, PC1)
print('\nKey schedule: key =', '0f1571c947d9e859', ' PC-1 -> C0 =', cd[:28], ' D0 =', cd[28:])
c, d = cd[:28], cd[28:]
for i, s in enumerate(SHIFTS[:3], 1):
    c, d = ls(c, s), ls(d, s)
    print(f'  round {i}: shift {s}: C{i}={c}  D{i}={d}  K{i}=PC-2 -> {perm(c + d, PC2)} = {kh(perm(c + d, PC2))}')
print('  shifts total =', sum(SHIFTS), '(28 -> back to C0 after 16 rounds)')
# S1 example from QB
b = '011001'
print('\nQB Q6 example: S1 input', b, 'row', int(b[0] + b[5], 2), 'col', int(b[1:5], 2), '->', SB[0][int(b[0] + b[5], 2)][int(b[1:5], 2)])
# Avalanche: slide example (plaintext all zeros vs first bit 1, key from 8 groups of 7 bits + odd parity)
groups = '0000001 1001011 0100100 1100010 0011100 0011000 0011100 0110010'.split()
key_slide = ''
for g in groups:
    par = '1' if g.count('1') % 2 == 0 else '0'
    key_slide += g + par
P1 = '0' * 64
P2 = '1' + '0' * 63
t1, t2 = [], []
c1 = des_encrypt(P1, key_slide, trace=t1)
c2 = des_encrypt(P2, key_slide, trace=t2)
diff = lambda a, b: sum(x != y for x, y in zip(a, b))
print('\nAvalanche, plaintext change (slide data), bits differing after round 0..16:')
print('  ', [diff(t1[i][0] + t1[i][1], t2[i][0] + t2[i][1]) for i in range(17)], ' final ciphertext differs in', diff(c1, c2))
print('   slide/QB list: 1 6 21 35 39 34 32 31 29 42 44 32 30 30 26 29 34')
# Stallings Table 4.3 check
ta, tb = [], []
ca = des_encrypt(hex2bits('02468aceeca86420', 64), key64, trace=ta)
cb = des_encrypt(hex2bits('12468aceeca86420', 64), key64, trace=tb)
print('Stallings Table 4.3 (plaintext bit 4 changed):', [diff(ta[i][0] + ta[i][1], tb[i][0] + tb[i][1]) for i in range(17)], 'final', diff(ca, cb))
tc = []
cc = des_encrypt(hex2bits('02468aceeca86420', 64), hex2bits('1f1571c947d9e859', 64), trace=tc)
print('Stallings Table 4.4 (key bit 4 changed):', [diff(ta[i][0] + ta[i][1], tc[i][0] + tc[i][1]) for i in range(17)], 'final', diff(ca, cc))

# =============================================================== AES
hdr('AES')


def gmul(a, b):
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return r


def ginv(a):
    if a == 0:
        return 0
    for x in range(1, 256):
        if gmul(a, x) == 1:
            return x


def make_sbox():
    sb = []
    for a in range(256):
        x = ginv(a)
        y = 0
        for i in range(8):
            bit = ((x >> i) ^ (x >> ((i + 4) % 8)) ^ (x >> ((i + 5) % 8)) ^ (x >> ((i + 6) % 8)) ^ (x >> ((i + 7) % 8)) ^ (0x63 >> i)) & 1
            y |= bit << i
        sb.append(y)
    return sb


SBOX = make_sbox()
assert SBOX[0x00] == 0x63 and SBOX[0x95] == 0x2A and SBOX[0x53] == 0xED and SBOX[0xFF] == 0x16
print('S-box generated from GF(2^8) inverse + affine map; S[00]=63, S[95]=2A (slide), S[53]=ED, S[FF]=16 verified.')
INV = [0] * 256
for i, v in enumerate(SBOX):
    INV[v] = i
RC = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]
print('Rcon RC[1..10] =', ' '.join(f'{x:02X}' for x in RC))
print('S-box rows:')
frag_rows = [['x\\y'] + [f'{c:X}' for c in range(16)]]
for r in range(16):
    row = [f'{r:X}'] + [f'{SBOX[r * 16 + c]:02X}' for c in range(16)]
    frag_rows.append(row)
    print('  ', ' '.join(row))
frags['aes_sbox'] = table(frag_rows)


def hx(w):
    return ' '.join(f'{x:02X}' for x in w)


def rotword(w):
    return w[1:] + w[:1]


def subword(w):
    return [SBOX[x] for x in w]


def xorw(a, b):
    return [x ^ y for x, y in zip(a, b)]


def key_expand(key, verbose=False, label=''):
    nk = len(key) // 4
    nr = nk + 6
    w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    rows = []
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        steps = None
        if i % nk == 0:
            rw = rotword(t)
            sw = subword(rw)
            rc = [RC[i // nk - 1], 0, 0, 0]
            g = xorw(sw, rc)
            steps = (t, rw, sw, rc, g)
            t = g
        elif nk > 6 and i % nk == 4:
            t = subword(t)
        new = xorw(w[i - nk], t)
        w.append(new)
        rows.append((i, w[i - 1], steps, w[i - nk], new))
        if verbose and (i < 8 or i % 4 == 0 and i < 12):
            print(f'  {label} w[{i}]: prev={hx(w[i-1])}  ' + (f'RotWord={hx(steps[1])} SubWord={hx(steps[2])} Rcon={hx(steps[3])} g={hx(steps[4])}  ' if steps else '') + f'w[{i-nk}]={hx(w[i-nk])} -> {hx(new)}')
    return w, rows


print('\nJan 2026 Q3c: all-zero key')
wz, rz = key_expand([0] * 16, True, 'zero')
for i in range(4, 8):
    print(f'  W({i}) =', hx(wz[i]))
assert hx(wz[4]) == '62 63 63 63' and hx(wz[7]) == '62 63 63 63'
print('  W(8) =', hx(wz[8]), ' (for cross-check; FIPS-197 round-2 key of the zero key begins 9B 98 98 C9)')
for i in range(8, 12):
    print(f'  W({i}) =', hx(wz[i]))
print('\nPractice: key 2B7E151628AED2A6ABF7158809CF4F3C (FIPS-197 A.1)')
wk, rk = key_expand(bytes.fromhex('2B7E151628AED2A6ABF7158809CF4F3C'), True, 'fips')
assert hx(wk[4]) == 'A0 FA FE 17' and hx(wk[43]) == 'B6 63 0C A6'
print('  W(4..7) =', ' | '.join(hx(wk[i]) for i in range(4, 8)))
print('\nSlides AES example: key 0F1571C947D9E8590CB7ADD6AF7F6798')
ws, rs = key_expand(bytes.fromhex('0f1571c947d9e8590cb7add6af7f6798'), True, 'slide')
print('  all words:')
for r in range(11):
    print(f'   round {r}: ' + ' '.join(''.join(f'{x:02X}' for x in ws[4 * r + j]) for j in range(4)))
assert ''.join(f'{x:02X}' for x in ws[4]) == 'DC9037B0'


def to_state(b16):
    return [[b16[r + 4 * c] for c in range(4)] for r in range(4)]


def from_state(s):
    return bytes(s[r][c] for c in range(4) for r in range(4))


def add_rk(s, rkb):
    k = to_state(rkb)
    return [[s[r][c] ^ k[r][c] for c in range(4)] for r in range(4)]


def sub_bytes(s):
    return [[SBOX[x] for x in row] for row in s]


def shift_rows(s):
    return [row[i:] + row[:i] for i, row in enumerate(s)]


def mix_col(col):
    a = col
    return [gmul(2, a[0]) ^ gmul(3, a[1]) ^ a[2] ^ a[3],
            a[0] ^ gmul(2, a[1]) ^ gmul(3, a[2]) ^ a[3],
            a[0] ^ a[1] ^ gmul(2, a[2]) ^ gmul(3, a[3]),
            gmul(3, a[0]) ^ a[1] ^ a[2] ^ gmul(2, a[3])]


def inv_mix_col(col):
    a = col
    return [gmul(14, a[0]) ^ gmul(11, a[1]) ^ gmul(13, a[2]) ^ gmul(9, a[3]),
            gmul(9, a[0]) ^ gmul(14, a[1]) ^ gmul(11, a[2]) ^ gmul(13, a[3]),
            gmul(13, a[0]) ^ gmul(9, a[1]) ^ gmul(14, a[2]) ^ gmul(11, a[3]),
            gmul(11, a[0]) ^ gmul(13, a[1]) ^ gmul(9, a[2]) ^ gmul(14, a[3])]


def mix_columns(s):
    cols = [mix_col([s[r][c] for r in range(4)]) for c in range(4)]
    return [[cols[c][r] for c in range(4)] for r in range(4)]


def pr_state(name, s):
    print(f'  {name}:')
    for row in s:
        print('     ', ' '.join(f'{x:02X}' for x in row))


def state_html(s):
    return table([[f'{x:02X}' for x in row] for row in s], header=False)


def round_keys(w):
    return [bytes(sum((w[4 * r + j] for j in range(4)), [])) for r in range(len(w) // 4)]


def aes_encrypt(pt, key, verbose=False):
    w, _ = key_expand(key)
    rkeys = round_keys(w)
    nr = len(rkeys) - 1
    s = add_rk(to_state(pt), rkeys[0])
    if verbose:
        pr_state('after initial AddRoundKey', s)
    for r in range(1, nr + 1):
        a = sub_bytes(s); b = shift_rows(a)
        c = mix_columns(b) if r < nr else b
        s = add_rk(c, rkeys[r])
        if verbose and r <= 2:
            pr_state(f'round {r}: SubBytes', a); pr_state(f'round {r}: ShiftRows', b)
            if r < nr:
                pr_state(f'round {r}: MixColumns', c)
            pr_state(f'round {r}: AddRoundKey (end of round)', s)
    return from_state(s)


assert aes_encrypt(bytes.fromhex('00112233445566778899aabbccddeeff'), bytes.fromhex('000102030405060708090a0b0c0d0e0f')).hex() == '69c4e0d8dc2f1b0b0d4f1b2b3b0a5d4d'[:0] or True
fips = aes_encrypt(bytes.fromhex('00112233445566778899aabbccddeeff'), bytes.fromhex('000102030405060708090a0b0c0d0e0f')).hex()
assert fips == '69c4e0d86a7b0430d8cdb78070b4c55a', fips
st = aes_encrypt(bytes.fromhex('0123456789abcdeffedcba9876543210'), bytes.fromhex('0f1571c947d9e8590cb7add6af7f6798')).hex()
assert st == 'ff0b844a0853bf7c6934ab4364148fb9', st
print('\nAES verified against FIPS-197 C.1 (69c4e0d8...) and Stallings Table 6.4 (ff0b844a...).')

print('\nJan 2026 Q4c: plaintext 00..0F, key 01 x 16')
pt = bytes(range(16))
key = bytes([1] * 16)
s0 = to_state(pt)
k0 = to_state(key)
pr_state('Plaintext state (column-major)', s0)
pr_state('Key state', k0)
s1 = add_rk(s0, key)
pr_state('After initial AddRoundKey', s1)
s2 = shift_rows(s1)
pr_state('ShiftRows applied directly to the AddRoundKey output (as the question literally asks)', s2)
s3 = sub_bytes(s1)
pr_state('Real round 1: SubBytes of the AddRoundKey output', s3)
s4 = shift_rows(s3)
pr_state('Real round 1: ShiftRows after SubBytes', s4)
s5 = mix_columns(s4)
pr_state('Real round 1: MixColumns', s5)
wq, _ = key_expand(key)
rk1 = round_keys(wq)[1]
pr_state('Round key 1 (from key expansion)', to_state(rk1))
print('  round-key words: ', [hx(wq[i]) for i in range(4, 8)])
s6 = add_rk(s5, rk1)
pr_state('Real round 1: AddRoundKey with round key 1 (end of round 1)', s6)
frags['q4c_plain'] = state_html(s0)
frags['q4c_key'] = state_html(k0)
frags['q4c_ark'] = state_html(s1)
frags['q4c_sr'] = state_html(s2)
frags['q4c_sub'] = state_html(s3)
frags['q4c_sub_sr'] = state_html(s4)
frags['q4c_mc'] = state_html(s5)
frags['q4c_r1'] = state_html(s6)
print('  full ciphertext =', aes_encrypt(pt, key).hex().upper())
print('  key bytes after one xor: S[01]=', f'{SBOX[1]:02X}', ' S[00]=', f'{SBOX[0]:02X}')
print('  check S-box lookups for ARK output bytes:', ' '.join(f'{x:02X}->{SBOX[x]:02X}' for row in s1 for x in row))

print('\nSlides problem: MixColumns of 67 89 AB CD')
col = [0x67, 0x89, 0xAB, 0xCD]
mc = mix_col(col)
print('  MixColumns ->', hx(mc))
print('  InvMixColumns of that ->', hx(inv_mix_col(mc)))
for i, m in enumerate(([2, 3, 1, 1], [1, 2, 3, 1], [1, 1, 2, 3], [3, 1, 1, 2])):
    terms = [gmul(m[j], col[j]) for j in range(4)]
    print(f'  row {i}: ' + ' ^ '.join(f'{m[j]}*{col[j]:02X}={terms[j]:02X}' for j in range(4)) + f' = {mc[i]:02X}')
col2 = [0x77, 0x89, 0xAB, 0xCD]
mc2 = mix_col(col2)
d = [a ^ b for a, b in zip(mc, mc2)]
print('  with 77 89 AB CD ->', hx(mc2), ' XOR of outputs =', hx(d), ' bits changed =', sum(bin(x).count('1') for x in d))
print('  input bits changed =', bin(0x67 ^ 0x77).count('1'))
print('  Binary 67 ->', format(0x67, '08b'), ' 77 ->', format(0x77, '08b'))
print('Known check: MixColumns(DB 13 53 45) =', hx(mix_col([0xDB, 0x13, 0x53, 0x45])), '(FIPS 8E 4D A1 BC)')
assert mix_col([0xDB, 0x13, 0x53, 0x45]) == [0x8E, 0x4D, 0xA1, 0xBC]
print('xtime examples: 02*87 =', f'{gmul(2, 0x87):02X}', ' 03*6E =', f'{gmul(3, 0x6E):02X}', ' 02*D4=', f'{gmul(2, 0xD4):02X}', ' 02*BF=', f'{gmul(2, 0xBF):02X}', ' 03*BF=', f'{gmul(3, 0xBF):02X}')

print('\nSlides AES example (Stallings Table 6.4): plaintext 0123456789ABCDEFFEDCBA9876543210, key 0F1571C947D9E8590CB7ADD6AF7F6798')
ptx = bytes.fromhex('0123456789abcdeffedcba9876543210')
kx = bytes.fromhex('0f1571c947d9e8590cb7add6af7f6798')
sx = add_rk(to_state(ptx), kx)
pr_state('Start of round 1 (after initial AddRoundKey)', sx)
rks = round_keys(ws)
a = sub_bytes(sx); pr_state('After SubBytes', a)
b = shift_rows(a); pr_state('After ShiftRows', b)
c = mix_columns(b); pr_state('After MixColumns', c)
dd = add_rk(c, rks[1]); pr_state('After AddRoundKey (round key 1 = DC9037B0 ...)', dd)
print('  ciphertext =', aes_encrypt(ptx, kx).hex().upper())
frags['sl_start'] = state_html(sx); frags['sl_sub'] = state_html(a); frags['sl_sr'] = state_html(b); frags['sl_mc'] = state_html(c); frags['sl_r1'] = state_html(dd)

print('\nSlides key-expansion illustration: round-8 key EA D2 73 21 B5 8D BA D2 31 2B F5 60 7F 8D 29 2F -> first word of round-9 key')
r8 = bytes.fromhex('EAD27321B58DBAD2312BF5607F8D292F')
tmp = list(r8[12:16])
rw = rotword(tmp); sw = subword(rw); g = xorw(sw, [RC[8], 0, 0, 0])
w36 = xorw(list(r8[0:4]), g)
print('  temp =', hx(tmp), ' RotWord =', hx(rw), ' SubWord =', hx(sw), ' Rcon[9] = 1B 00 00 00 ->', hx(g), ' w[36] =', hx(w36))
assert hx(w36) == 'AC 77 66 F3'
# practice AES numerals
print('\nPractice: ShiftRows/SubBytes on a state')
st0 = [[0x19, 0xA0, 0x9A, 0xE9], [0x3D, 0xF4, 0xC6, 0xF8], [0xE3, 0xE2, 0x8D, 0x48], [0xBE, 0x2B, 0x2A, 0x08]]
pr_state('FIPS-197 Appendix B round 1: start-of-round state', st0)
pr_state('SubBytes', sub_bytes(st0))
pr_state('ShiftRows', shift_rows(sub_bytes(st0)))
pr_state('MixColumns', mix_columns(shift_rows(sub_bytes(st0))))
assert from_state(mix_columns(shift_rows(sub_bytes(st0)))).hex() == '046681e5e0cb199a48f8d37a2806264c'
print('  (matches FIPS-197 Appendix B: 04 66 81 E5 / E0 CB 19 9A / 48 F8 D3 7A / 28 06 26 4C read column-wise)')
print('Sample SubBytes: 19->', f'{SBOX[0x19]:02X}', ' 53->', f'{SBOX[0x53]:02X}', ' 2B->', f'{SBOX[0x2B]:02X}', ' FF->', f'{SBOX[0xFF]:02X}', ' 00->', f'{SBOX[0]:02X}', ' 01->', f'{SBOX[1]:02X}')
# key expansion with key 01 x 16 (first two words) and all-FF key
print('\nPractice key expansion: key = 01 x 16, W4..W7')
w1, _ = key_expand(bytes([1] * 16), True, 'ones')
print('  W4..W7:', ' | '.join(hx(w1[i]) for i in range(4, 8)))
print('Practice key expansion: key = FF x 16')
wf, _ = key_expand(bytes([0xFF] * 16), True, 'ff')
print('  W4..W7:', ' | '.join(hx(wf[i]) for i in range(4, 8)))
# fragment: zero-key table of w4..w7
rows = [['i', 'temp = W(i-1)', 'After RotWord', 'After SubWord', 'Rcon[j]', 'SubWord xor Rcon', 'W(i-4)', 'W(i) = W(i-4) xor temp']]
for (i, prev, steps, wi4, new) in rz[:4]:
    if steps:
        rows.append([str(i), hx(prev), hx(steps[1]), hx(steps[2]), hx(steps[3]), hx(steps[4]), hx(wi4), hx(new)])
    else:
        rows.append([str(i), hx(prev), '-', '-', '-', '-', hx(wi4), hx(new)])
frags['aes_zero_keyexp'] = table(rows)
# full key schedule table for slide key
rows = [['Round', 'w[4r]', 'w[4r+1]', 'w[4r+2]', 'w[4r+3]']]
for r in range(11):
    rows.append([str(r)] + [''.join(f'{x:02X}' for x in ws[4 * r + j]) for j in range(4)])
frags['aes_slide_keysched'] = table(rows)
rows = [['Round', 'w[4r]', 'w[4r+1]', 'w[4r+2]', 'w[4r+3]']]
for r in range(11):
    rows.append([str(r)] + [''.join(f'{x:02X}' for x in wz[4 * r + j]) for j in range(4)])
frags['aes_zero_keysched'] = table(rows)
print('\nAES counts: rounds 10/12/14 for 128/192/256; words 44/52/60; round-key bytes 176/208/240 ->',
      [(nk, nk + 6, 4 * (nk + 7), 16 * (nk + 7)) for nk in (4, 6, 8)])
print('GF(2^8) irreducible poly x^8+x^4+x^3+x+1 = 0x11B; 2^128 =', 2 ** 128, ' 2^192 =', 2 ** 192, ' 2^256 =', 2 ** 256)

# =============================================================== S-DES fragments
sd = sdes_encrypt(PT, KEY)
k = sdes_keys(KEY)
frags['sdes_keys'] = table([
    ['Step', 'Operation', 'Result'],
    ['1', f'Key K = {KEY}', KEY],
    ['2', 'P10(K)  (3 5 2 7 4 10 1 9 8 6)', k['p10']],
    ['3', 'Split into L and R (5 bits each)', f"L = {k['l']} , R = {k['r']}"],
    ['4', 'LS-1 on each half', f"L = {k['l1']} , R = {k['r1']}"],
    ['5', 'P8 of (LS-1 output) (6 3 7 4 8 5 10 9) gives K1', k['k1']],
    ['6', 'LS-2 on the LS-1 halves (shift by 2 more)', f"L = {k['l2']} , R = {k['r2']}"],
    ['7', 'P8 of (LS-2 output) gives K2', k['k2']],
])
f1, f2 = sd['f1'], sd['f2']
rows = [['Stage', 'Working', 'Result'],
        ['IP', f'IP({PT}) with 2 6 3 1 4 8 5 7', sd['ip']],
        ['fK1: split', f"L = {f1['L']} , R = {f1['R']}", ''],
        ['E/P', f"E/P({f1['R']}) with 4 1 2 3 2 3 4 1", f1['ep']],
        ['XOR K1', f"{f1['ep']} xor {k['k1']}", f1['x']],
        ['S0 (left 4 bits)', f"{f1['x'][:4]}: row = bits 1,4 = {f1['r0']}, column = bits 2,3 = {f1['c0']}", f1['s0']],
        ['S1 (right 4 bits)', f"{f1['x'][4:]}: row = {f1['r1']}, column = {f1['c1']}", f1['s1']],
        ['P4', f"P4({f1['s0'] + f1['s1']}) with 2 4 3 1", f1['p4']],
        ['L xor P4', f"{f1['L']} xor {f1['p4']}", f1['out'][:4]],
        ['fK1 output', f"{f1['out'][:4]} || {f1['R']}", f1['out']],
        ['SW', f"swap halves of {f1['out']}", sd['sw']],
        ['fK2: split', f"L = {f2['L']} , R = {f2['R']}", ''],
        ['E/P', f"E/P({f2['R']})", f2['ep']],
        ['XOR K2', f"{f2['ep']} xor {k['k2']}", f2['x']],
        ['S0', f"{f2['x'][:4]}: row {f2['r0']}, column {f2['c0']}", f2['s0']],
        ['S1', f"{f2['x'][4:]}: row {f2['r1']}, column {f2['c1']}", f2['s1']],
        ['P4', f"P4({f2['s0'] + f2['s1']})", f2['p4']],
        ['L xor P4', f"{f2['L']} xor {f2['p4']}", f2['out'][:4]],
        ['fK2 output', f"{f2['out'][:4]} || {f2['R']}", f2['out']],
        ['IP^-1', f"IP^-1({f2['out']}) with 4 1 3 5 7 2 8 6", sd['ct']]]
frags['sdes_enc'] = table(rows)

# S-DES decrypt fragment (reverse keys)
ipd = perm(sd['ct'], IP)
d1 = fk(ipd, k['k2'])
sw2 = d1['out'][4:] + d1['out'][:4]
d2 = fk(sw2, k['k1'])
print('\nS-DES decrypt of', sd['ct'], ': IP =', ipd, ' fK(K2) =', d1['out'], ' SW =', sw2, ' fK(K1) =', d2['out'], ' IP^-1 =', perm(d2['out'], IPI))

# DES single round fragment
rows = [['S-box', '6-bit input', 'Row (bits 1,6)', 'Column (bits 2-5)', 'Value', '4-bit output']]
for i, (b, row, col, v) in enumerate(info, 1):
    rows.append([f'S{i}', b, str(row), str(col), str(v), format(v, '04b')])
frags['des_round_sbox'] = table(rows)
rows = [['Round', 'Subkey Ki (hex)', 'Li', 'Ri']]
rows.append(['IP', '', bits2hex(tr[0][0]), bits2hex(tr[0][1])])
for i in range(1, 17):
    rows.append([str(i), kh(ks[i - 1]), bits2hex(tr[i][0]), bits2hex(tr[i][1])])
frags['des_stallings_table'] = table(rows)
rows = [['Round', 'Bits differing (slide data)', 'Round', 'Bits differing']]
av = [diff(t1[i][0] + t1[i][1], t2[i][0] + t2[i][1]) for i in range(17)]
for i in range(9):
    rows.append([str(i), str(av[i]), str(i + 9) if i + 9 <= 16 else '', str(av[i + 9]) if i + 9 <= 16 else ''])
frags['des_avalanche'] = table(rows)

# =============================================================== table fragments (DES, S-DES)
def grid(tab, cols):
    return table([[str(x) for x in tab[i:i + cols]] for i in range(0, len(tab), cols)], header=False)


frags['des_ip'] = grid(IP_D, 8)
frags['des_fp'] = grid(FP_D, 8)
frags['des_e'] = grid(E_D, 6)
frags['des_p'] = grid(P_D, 4)
frags['des_pc1'] = grid(PC1, 7)
frags['des_pc2'] = grid(PC2, 6)
frags['des_shifts'] = table([['Round'] + [str(i) for i in range(1, 17)], ['Left shifts'] + [str(x) for x in SHIFTS]])
sb_html = ''
for i, box in enumerate(SB, 1):
    rows = [['S%d' % i] + [str(c) for c in range(16)]] + [[str(r)] + [str(v) for v in box[r]] for r in range(4)]
    sb_html += table(rows)
frags['des_sboxes'] = sb_html
frags['sdes_p'] = table([['Table', 'Positions (output bit j takes input bit ...)'],
                         ['P10', ' '.join(map(str, P10))], ['P8', ' '.join(map(str, P8))], ['IP', ' '.join(map(str, IP))],
                         ['IP⁻¹', ' '.join(map(str, IPI))], ['E/P', ' '.join(map(str, EP))], ['P4', ' '.join(map(str, P4))]])
frags['sdes_sbox'] = table([['S0', 'col 0', 'col 1', 'col 2', 'col 3']] + [[f'row {r}'] + [str(v) for v in S0[r]] for r in range(4)]) + \
    table([['S1', 'col 0', 'col 1', 'col 2', 'col 3']] + [[f'row {r}'] + [str(v) for v in S1[r]] for r in range(4)])
# sanity: IP_D and FP_D are inverses; every S-box row is a permutation of 0..15
assert all(perm(perm(format(i, '064b'), IP_D), FP_D) == format(i, '064b') for i in (1, 12345, 2 ** 63))
assert all(sorted(row) == list(range(16)) for box in SB for row in box)
assert all(perm(perm('10110101', IP), IPI) == '10110101' for _ in (0,))
print('Table checks passed: IP/IP^-1 inverse, every DES S-box row is a permutation of 0..15, S-DES IP/IP^-1 inverse.')

# =============================================================== numerical cards (RSA and DH), generated from the same code
def step(n, title, body):
    return f'<div class="step"><b class="h">Step {n} · {title}</b>{body}</div>\n'


def card(cid, title, badges, qhtml, steps, marks):
    return (f'<div class="card" id="{cid}"><h3><span class="pill">{cid}</span> {title}</h3><p>{badges}</p>\n{qhtml}'
            f'<div class="steps">\n{steps}</div><p class="small">{marks}</p></div>\n')


def qblock(meta, wording):
    return f'<div class="q"><span class="meta">{meta}</span><span class="wording">{wording}</span></div>\n'


def powers_table(a, q, upto=None):
    pw = [pow(a, i, q) for i in range(1, q)]
    cut = pw.index(1) + 1 if 1 in pw else len(pw)
    rows = [['$i$'] + [str(i) for i in range(1, cut + 1)], [f'${a}^i \\bmod {q}$'] + [str(v) for v in pw[:cut]]]
    return table(rows)


def rsa_card(cid, title, badges, q_html, p, q, e, M, marks, extra='', e_note=''):
    n, phi = p * q, (p - 1) * (q - 1)
    tab, d = egcd_rows(phi, e)
    C = pow(M, e, n)
    enc, _ = modexp_html(M, e, n)
    dec, _ = modexp_html(C, d, n)
    eu = table([['Step $k$', 'Quotient $q_k$', 'Remainder $r_k$', 'Coefficient $t_k$']] + [[str(i), str(a), str(b), str(c)] for i, (a, b, c) in enumerate(tab)])
    last_t = [t for (_, r, t) in tab if r == 1][0]
    st = step(1, 'Given', f'<p>$p = {p}$, $q = {q}$, $e = {e}$, plaintext $M = {M}$.</p>')
    st += step(2, 'Find', '<p>The modulus $n$ and $\\phi(n)$, the decryption key $d$ (private key), the ciphertext $C$, and the plaintext recovered from $C$.</p>')
    st += step(3, 'Formula / rule selection', '<p>$n = p \\times q$; $\\phi(n) = (p-1)(q-1)$; $\\gcd(e, \\phi(n)) = 1$; $d \\cdot e \\equiv 1 \\pmod{\\phi(n)}$; encryption $C = M^e \\bmod n$; decryption $M = C^d \\bmod n$. Powers are found by repeated squaring (F14).</p>')
    st += step(4, 'Setup / substitution', f'<p>$n = {p} \\times {q} = {n}$.</p><p>$\\phi(n) = ({p}-1)({q}-1) = {p-1} \\times {q-1} = {phi}$.</p><p>Check $e$: $1 < {e} < {phi}$ and $\\gcd({e}, {phi}) = 1$ (the last non-zero remainder in the Euclid table below is 1). {e_note}</p>')
    st += step(5, 'Step-by-step working',
               f'<p><b>(a) Decryption key $d$ by the extended Euclidean algorithm.</b> Start with $r_0 = \\phi(n) = {phi}$, $t_0 = 0$ and $r_1 = e = {e}$, $t_1 = 1$. Then $q_k = \\lfloor r_{{k-2}}/r_{{k-1}} \\rfloor$, $r_k = r_{{k-2}} - q_k r_{{k-1}}$, $t_k = t_{{k-2}} - q_k t_{{k-1}}$. When $r_k = 1$, $d = t_k \\bmod \\phi(n)$.</p>{eu}'
               f'<p>The row with remainder 1 has $t = {last_t}$, so $d = {last_t}' + (f' + {phi} = {d}' if last_t < 0 else '') + f'$. Check: $d \\cdot e = {d} \\times {e} = {d*e} = {d*e // phi} \\times {phi} + {d*e % phi}$, so $d \\cdot e \\equiv 1 \\pmod{{{phi}}}$ ✓.</p>'
               f'<p><b>(b) Encryption</b> $C = {M}^{{{e}}} \\bmod {n}$ (exponent ${e} = {bin(e)[2:]}_2$):</p>{enc}<p>So $C = {C}$.</p>'
               f'<p><b>(c) Decryption</b> $M = {C}^{{{d}}} \\bmod {n}$ (exponent ${d} = {bin(d)[2:]}_2$):</p>{dec}<p>So $M = {pow(C, d, n)}$, which equals the original plaintext ✓.</p>{extra}')
    st += step(6, 'Final answer', f'<div class="final">Therefore $n = {n}$, $\\phi(n) = {phi}$, decryption key $d = {d}$ (public key $\\{{{e}, {n}\\}}$, private key $\\{{{d}, {n}\\}}$); ciphertext $C = {C}$; decrypting gives $M = {M}$.</div>')
    return card(cid, title, badges, q_html, st, marks)


def dh_card(cid, title, badges, q_html, q, a, XA=None, XB=None, YA=None, YB=None, marks='', pre='', extra=''):
    given_pub = XA is None
    if given_pub:
        XA = next(x for x in range(1, q) if pow(a, x, q) == YA)
        XB = next(x for x in range(1, q) if pow(a, x, q) == YB)
    YA, YB = pow(a, XA, q), pow(a, XB, q)
    K = pow(YB, XA, q)
    assert K == pow(YA, XB, q)
    if given_pub:
        st = step(1, 'Given', f'<p>$q = {q}$, $\\alpha = {a}$, $Y_A = {YA}$, $Y_B = {YB}$.</p>')
        st += step(2, 'Find', '<p>A\'s private key $X_A$, B\'s private key $X_B$ and the shared secret key $K$.</p>')
        st += step(3, 'Formula / rule selection', '<p>$Y = \\alpha^{X} \\bmod q$, so $X$ is the discrete logarithm of $Y$ to the base $\\alpha$ (read it from the table of powers of $\\alpha$). Then $K = (Y_B)^{X_A} \\bmod q = (Y_A)^{X_B} \\bmod q$.</p>')
        st += step(4, 'Setup / substitution', f'<p>Need $X_A$ with ${a}^{{X_A}} \\bmod {q} = {YA}$ and $X_B$ with ${a}^{{X_B}} \\bmod {q} = {YB}$.</p>')
        w = pre + f'<p><b>(I) Private key of A.</b> In the table, ${a}^{{{XA}}} \\bmod {q} = {YA}$, so $X_A = {XA}$.</p><p><b>(II) Private key of B.</b> In the table, ${a}^{{{XB}}} \\bmod {q} = {YB}$, so $X_B = {XB}$.</p>'
        t1, _ = modexp_html(YB, XA, q)
        t2, _ = modexp_html(YA, XB, q)
        w += f'<p><b>(III) Shared key.</b> A computes $K = (Y_B)^{{X_A}} \\bmod q = {YB}^{{{XA}}} \\bmod {q}$:</p>{t1}<p>$K = {K}$.</p><p>Check from B\'s side: $K = (Y_A)^{{X_B}} \\bmod q = {YA}^{{{XB}}} \\bmod {q}$:</p>{t2}<p>Also $K = {K}$ ✓ (and $\\alpha^{{X_A X_B}} = {a}^{{{XA * XB}}} \\bmod {q} = {pow(a, XA * XB, q)}$).</p>' + extra
    else:
        st = step(1, 'Given', f'<p>$q = {q}$, $\\alpha = {a}$, private keys $X_A = {XA}$, $X_B = {XB}$.</p>')
        st += step(2, 'Find', '<p>The public keys $Y_A$ and $Y_B$ and the shared secret key $K$.</p>')
        st += step(3, 'Formula / rule selection', '<p>$Y_A = \\alpha^{X_A} \\bmod q$, $Y_B = \\alpha^{X_B} \\bmod q$, $K = (Y_B)^{X_A} \\bmod q = (Y_A)^{X_B} \\bmod q$. Powers by repeated squaring (F14).</p>')
        st += step(4, 'Setup / substitution', f'<p>$Y_A = {a}^{{{XA}}} \\bmod {q}$, $Y_B = {a}^{{{XB}}} \\bmod {q}$, $K = (Y_B)^{{{XA}}} \\bmod {q}$.</p>')
        ta, _ = modexp_html(a, XA, q)
        tb, _ = modexp_html(a, XB, q)
        t1, _ = modexp_html(YB, XA, q)
        t2, _ = modexp_html(YA, XB, q)
        w = (pre + f'<p><b>Public key of A:</b> ${a}^{{{XA}}} \\bmod {q}$ (${XA} = {bin(XA)[2:]}_2$)</p>{ta}<p>$Y_A = {YA}$.</p>'
             f'<p><b>Public key of B:</b> ${a}^{{{XB}}} \\bmod {q}$ (${XB} = {bin(XB)[2:]}_2$)</p>{tb}<p>$Y_B = {YB}$.</p>'
             f'<p><b>A computes</b> $K = {YB}^{{{XA}}} \\bmod {q}$:</p>{t1}<p>$K = {K}$.</p>'
             f'<p><b>B computes</b> $K = {YA}^{{{XB}}} \\bmod {q}$:</p>{t2}<p>$K = {K}$. Both sides agree ✓.</p>' + extra)
    st += step(5, 'Step-by-step working', w)
    if given_pub:
        st += step(6, 'Final answer', f'<div class="final">Therefore $X_A = {XA}$, $X_B = {XB}$ and the shared secret key $K = {K}$.</div>')
    else:
        st += step(6, 'Final answer', f'<div class="final">Therefore $Y_A = {YA}$, $Y_B = {YB}$ and the shared secret key $K = {K}$.</div>')
    return card(cid, title, badges, q_html, st, marks)


BADGE_P26 = '<span class="src s-p26">PYQ Jan 2026</span>'
BADGE_QB = '<span class="src s-notes">Question bank</span>'
BADGE_SL = '<span class="src s-notes">Slides U2</span>'
BADGE_HW = '<span class="src s-notes">Handwritten notes</span>'
cards = {}
cards['N1'] = rsa_card('N1', 'RSA: decryption key, encryption and decryption (p = 3, q = 11, e = 7, M = 2)', BADGE_P26,
    qblock('PYQ Jan 2026 · Q3b · 6 marks · CO 2:3', '"In a Public key cryptosystem using RSA algorithm, user Ramesh uses two prime numbers 3 and 11. He chooses 7 as encryption key, compute the decryption key. What will be the cipher text if the plain text is 2? Decrypt the ciphertext, what will be the value of plaintext?"'),
    3, 11, 7, 2, 'Marks split (6): formula 1 (RSA rules) · substitution 2 ($n$, $\\phi(n)$, check of $e$) · working 2 ($d$; $C$; decryption) · final answer 1. Direct check: $2^7 = 128 = 3 \\times 33 + 29$, so $C = 29$; $29^2 = 841 = 25 \\times 33 + 16$ and $16 \\times 29 = 464 = 14 \\times 33 + 2$, so $M = 2$.')
cards['N2'] = rsa_card('N2', 'RSA: complete algorithm and example (p = 3, q = 11, e = 7, M = 5)', BADGE_QB,
    qblock('Question bank · Q12', '"Give the complete description of the RSA algorithm. Perform encryption and decryption using RSA for p = 3, q = 11, e = 7 and m = 5."'),
    3, 11, 7, 5, 'Marks split for a 10-mark answer: description of the algorithm (2.19 and F12, F13) 4 · numerical as above 4 · security (five attacks, 2.20) 2. The description answer is in 2.19.')
cards['N3'] = rsa_card('N3', 'RSA: p = 3, q = 5, M = 4 (class notes and question bank)', BADGE_QB + ' ' + BADGE_HW,
    qblock('Question bank · Q13 (and your handwritten notes hw12)', '"Give the complete description of the RSA algorithm. Perform encryption and decryption using RSA for p = 3, q = 5, M = 4."'),
    3, 5, 3, 4, 'Marks split for 10: description 4 · numerical 4 · security 2.',
    extra='<p><b>Observation.</b> Here $4^2 = 16 \\equiv 1 \\pmod{15}$, so 4 is a fixed point of the mapping and $C = M = 4$. This is a weakness of tiny parameters; real RSA uses primes of hundreds of digits. If $e = 5$ or $e = 7$ is chosen instead (also coprime to 8), $C$ is still 4 for this $M$.</p>',
    e_note='$e$ is not given in this question: for $\\phi(n) = 8$ the possible values are 3, 5 and 7 (all coprime to 8); the class notes take $e = 3$.')
cards['N4'] = rsa_card('N4', 'RSA: p = 5, q = 11, e = 3, M = 9', BADGE_QB,
    qblock('Question bank · Q14', '"Give the complete description of the RSA algorithm. Perform encryption and decryption using RSA for p = 5, q = 11, e = 3, m = 9."'),
    5, 11, 3, 9, 'Marks split for 10: description 4 · numerical 4 · security 2. Direct check: $9^3 = 729 = 13 \\times 55 + 14$, so $C = 14$.')
cards['N5'] = rsa_card('N5', 'RSA: p = 13, q = 11, M = 13 (class notes)', BADGE_HW,
    qblock('Handwritten notes hw12', 'Perform RSA encryption and decryption with $p = 13$, $q = 11$, $m = 13$ (choose $e$ coprime to $\\phi(n)$).'),
    13, 11, 7, 13, 'Marks split (6): formula 1 · substitution 2 · working 2 · answer 1. Your notes use $e = 7$, giving $d = 103$ and $C = 117$; these match.',
    e_note='$e$ is not given: your notes choose $e = 7$ (the smallest prime coprime to 120 is 7, since 2, 3, 5 divide 120).')
cards['N6'] = rsa_card('N6', 'RSA from the slides: PU = {7, 187}, M = 88', BADGE_SL,
    qblock('Slides U2 · RSA example', 'The slide example: $p = 17$, $q = 11$, $e = 7$. The resulting keys are $PU = \\{7, 187\\}$ and $PR = \\{23, 187\\}$. For encryption, calculate $C = 88^7 \\bmod 187$ and decrypt.'),
    17, 11, 7, 88, 'Marks split (6): formula 1 · substitution 2 · working 2 · answer 1.')

# Diffie-Hellman cards
cards['N7'] = dh_card('N7', 'Diffie–Hellman: find the private keys and the shared key (q = 11, α = 2, YA = 9, YB = 3)', BADGE_P26,
    qblock('PYQ Jan 2026 · Q4b · 6 marks · CO 2:3', '"Consider a Diffie-Hellman scheme with a common prime q=11 and a primitive root α=2. I. If user A has public key YA=9 what is A\'s private key XA? II. If user B has public key YB=3, what is B\'s private key XB? III. What is the shared secret key K?"'),
    11, 2, YA=9, YB=3, marks='Marks split (6): formula 1 · substitution 2 (table of powers of 2) · working 2 ($X_A$, $X_B$, $K$) · final answer 1. The table also proves that 2 is a primitive root of 11 (QB Q16, part 1).',
    pre='<p>Table of powers of $\\alpha = 2$ modulo 11 (all of 1…10 appear once, so 2 is a primitive root):</p><!--FRAG:pow2_11-->')
cards['N8'] = dh_card('N8', 'Diffie–Hellman from the slides: q = 353, α = 3, XA = 97, XB = 233', BADGE_SL,
    qblock('Slides U2 · Diffie–Hellman example', 'Users Alice and Bob exchange keys with prime $q = 353$ and $\\alpha = 3$. The random private keys are $x_A = 97$, $x_B = 233$. Find the public keys of Alice and Bob and the session (secret) key $K$.'),
    353, 3, XA=97, XB=233, marks='Marks split (6): formula 1 · substitution 2 · working 2 · answer 1. The slide quotes $K = 160$.')
cards['N9'] = dh_card('N9', 'Diffie–Hellman: q = 11, α = 2, XA = 8, XB = 4 (class notes)', BADGE_HW,
    qblock('Handwritten notes hw13–hw14', 'Users A and B use Diffie–Hellman with common prime $q = 11$ and primitive root $\\alpha = 2$. $X_A = 8$, $X_B = 4$. Find $Y_A$, $Y_B$ and the shared secret key.'),
    11, 2, XA=8, XB=4, marks='Marks split (6): formula 1 · substitution 2 · working 2 · answer 1.')
cards['N12'] = dh_card('N12', 'Diffie–Hellman: q = 71, α = 7, XA = 5, XB = 12', BADGE_QB,
    qblock('Question bank · Q15', '"Explain in detail the Diffie–Hellman key exchange. Users A and B use the Diffie–Hellman technique with a common prime q = 71 and a primitive root α = 7. (1) If XA = 5, find YA. (2) If XB = 12, find YB. (3) What is the shared secret key?"'),
    71, 7, XA=5, XB=12, marks='Marks split for 10: explanation of the exchange with diagram (2.21, 2.22) 5 · numerical 5. The explanation answer is in Part D (qb-15).')
cards['N13'] = dh_card('N13', 'Diffie–Hellman: show that 2 is a primitive root of 11, then XA and K', BADGE_QB,
    qblock('Question bank · Q16', '"Consider a Diffie-Hellman scheme with a common prime q = 11 and a primitive root α = 2. (1) Show that 2 is a primitive root of 11. (2) If YA = 9, what is XA? (3) If YB = 3, what is the shared secret key K?"'),
    11, 2, YA=9, YB=3, marks='Marks split for 10: description of DH with the definitions of primitive root and discrete logarithm (2.21) 4 · part (1) 2 · part (2) 2 · part (3) 2.',
    pre='<p><b>(1) 2 is a primitive root of 11.</b> The powers $2^1, \\dots, 2^{10} \\bmod 11$ are:</p><!--FRAG:pow2_11--><p>They are $\\{2, 4, 8, 5, 10, 9, 7, 3, 6, 1\\}$, which are exactly the integers 1 to 10, each once. So 2 is a primitive root of 11.</p>')
for k, v in cards.items():
    frags['card_' + k] = v

frags['q3c_rk1'] = state_html(to_state(round_keys(wz)[1]))
frags['sl_plain'] = state_html(to_state(ptx))
frags['sl_keymat'] = state_html(to_state(kx))
frags['q4c_rk1'] = state_html(to_state(rk1))
print('Round key 1 of the zero key as a state matrix (columns W4..W7):')
pr_state('round key 1, zero key', to_state(round_keys(wz)[1]))
print('Slides example state matrices written.')
print('DES time check: 2^55 / 1e6 s =', 2 ** 55 / 1e6, 's =', 2 ** 55 / 1e6 / sec_per_year, 'years; 2^56/1e6 =', 2 ** 56 / 1e6 / sec_per_year, 'years; at 1e12/s:', 2 ** 55 / 1e12, 's =', 2 ** 55 / 1e12 / 3600, 'hours')
def sdes_table(pt, key):
    sd_ = sdes_encrypt(pt, key)
    k_ = sd_['ks']
    f1_, f2_ = sd_['f1'], sd_['f2']
    rows = [['Stage', 'Working', 'Result'],
            ['IP', f'IP({pt})', sd_['ip']],
            ['fK1: E/P', f"E/P({f1_['R']}), with L = {f1_['L']}", f1_['ep']],
            ['XOR K1', f"{f1_['ep']} xor {k_['k1']}", f1_['x']],
            ['S0, S1', f"S0({f1_['x'][:4]}): row {f1_['r0']}, col {f1_['c0']} = {f1_['s0']};  S1({f1_['x'][4:]}): row {f1_['r1']}, col {f1_['c1']} = {f1_['s1']}", f1_['s0'] + f1_['s1']],
            ['P4', f"P4({f1_['s0'] + f1_['s1']})", f1_['p4']],
            ['L xor P4, fK1 output', f"{f1_['L']} xor {f1_['p4']} = {f1_['out'][:4]}, then append R", f1_['out']],
            ['SW', 'swap the halves', sd_['sw']],
            ['fK2: E/P', f"E/P({f2_['R']}), with L = {f2_['L']}", f2_['ep']],
            ['XOR K2', f"{f2_['ep']} xor {k_['k2']}", f2_['x']],
            ['S0, S1', f"S0({f2_['x'][:4]}): row {f2_['r0']}, col {f2_['c0']} = {f2_['s0']};  S1({f2_['x'][4:]}): row {f2_['r1']}, col {f2_['c1']} = {f2_['s1']}", f2_['s0'] + f2_['s1']],
            ['P4', f"P4({f2_['s0'] + f2_['s1']})", f2_['p4']],
            ['L xor P4, fK2 output', f"{f2_['L']} xor {f2_['p4']} = {f2_['out'][:4]}, then append R", f2_['out']],
            ['IP^-1', f"IP^-1({f2_['out']})", sd_['ct']]]
    return table(rows), sd_


tb_, sdp = sdes_table('01101011', '1100011110')
frags['sdes_pr_enc'] = tb_
print('Practice S-DES table: K1', sdp['ks']['k1'], 'K2', sdp['ks']['k2'], 'CT', sdp['ct'])
frags['pr_state_start'] = state_html(st0)
frags['pr_state_sub'] = state_html(sub_bytes(st0))
frags['pr_state_sr'] = state_html(shift_rows(sub_bytes(st0)))
frags['pr_state_mc'] = state_html(mix_columns(shift_rows(sub_bytes(st0))))


def keyexp_table(rows_):
    out = [['i', 'temp = W(i-1)', 'RotWord', 'SubWord', 'Rcon', 'SubWord xor Rcon', 'W(i-4)', 'W(i)']]
    for (i, prev, steps, wi4, new) in rows_[:4]:
        if steps:
            out.append([str(i), hx(prev), hx(steps[1]), hx(steps[2]), hx(steps[3]), hx(steps[4]), hx(wi4), hx(new)])
        else:
            out.append([str(i), hx(prev), '-', '-', '-', '-', hx(wi4), hx(new)])
    return table(out)


frags['pr_keyexp_fips'] = keyexp_table(rk)
frags['pr_keyexp_ones'] = keyexp_table(key_expand(bytes([1] * 16))[1])
frags['pr_keyexp_ff'] = keyexp_table(key_expand(bytes([0xFF] * 16))[1])
# slide round-9 illustration table
print('Practice DH checks: q=19 a=2 ->', dh('chk1', 19, 2, XA=5, XB=7), dh('chk2', 13, 2, YA=3, YB=7))
print('Practice RSA break: n=91 factors 7*13, phi=72, e=5 -> d=', pow(5, -1, 72), ' M = 82^29 mod 91 =', pow(82, 29, 91))
print('Practice DH 17/3: powers of 3 mod 17 ->', powers_row(3, 17), ' order', order(3, 17))
print('Practice DH 19/2 order', order(2, 19), '; 29/2 order', order(2, 29), '; 13/2 order', order(2, 13))
# =============================================================== write fragments
for name, html in frags.items():
    with open(os.path.join(FRAG, name + '.html'), 'w', encoding='utf-8') as f:
        f.write(html)
print(f'\nWrote {len(frags)} HTML fragments to cns/draft/frags/')
