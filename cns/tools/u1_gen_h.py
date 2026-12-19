# Generates the D+ practice section (fresh values) into cns/draft/parts/unit-1-h.html using the verified cipher functions.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from u1_lib import *
OUT = os.path.join(os.path.dirname(__file__), '..', 'draft', 'parts', 'unit-1-h.html')
H = []
def add(s): H.append(s)
def pcard(i, marks, wording, ans):
    add('<div class="card" id="p1-q%d"><div class="q"><span class="meta">Practice (exam-style, not from a paper) · %s marks</span><span class="wording">%s</span></div><div class="ans">%s</div></div>' % (i, marks, wording, ans))
def pf_full(plain, key, d=1, note=''):
    M = pf_matrix(key); pairs = pf_pairs(plain) if d == 1 else [clean(plain)[i:i+2] for i in range(0, len(clean(plain)), 2)]
    return M, pairs, tbl(['Pair', 'Positions', 'Rule', 'Result'], pf_rows(pairs, M, d))
def uniq(key):
    u = []
    for c in clean(key).replace('J', 'I'):
        if c not in u: u.append(c)
    return u

add('<h2 class="sec" id="prac">D+ · Exam-style practice (Unit 1)</h2>')
add('<div class="box flag"><span class="tag">Read this first</span><p>Every question here is practice I wrote in the paper\'s style, <b>not from any paper</b>. All numbers are fresh (different from the paper and the question bank) and every answer was checked by <code>cns/tools/u1_calc.py</code>. The marks splits follow the faculty format: Formula 1 · Substitution 2 · Working 2 · Final answer 1. Cover the answer, solve, then compare.</p></div>')

# q1 Playfair encrypt
M, pairs, t = pf_full('MEET AT THE GATE', 'HOSTEL'); ct = playfair('MEETATTHEGATE', 'HOSTEL', show=False); assert ct == 'UDHECOEOOMCOSZ'
pcard(1, 6, 'Apply the Playfair cipher to encrypt "MEET AT THE GATE" using the key "HOSTEL". Construct the 5×5 matrix and show the rule used for each pair.',
 '<p><b>Formula / rules (1 mark).</b> Same row → right; same column → below; rectangle → swap columns. I/J share a cell; X is the filler.</p>'
 '<p><b>Matrix (2 marks).</b> Keyword HOSTEL without repeats: H O S T E L, then the rest of the alphabet.</p>' + mat_table(M, key_bold(M, 'HOSTEL')) +
 '<p>Pairs: <b>%s</b> (the last single E gets X).</p><p><b>Working (2 marks).</b></p>' % ' '.join(pairs) + t +
 '<p><b>Final answer (1 mark).</b> Therefore the ciphertext is <b>UD HE CO EO OM CO SZ = UDHECOEOOMCOSZ</b>.</p><p class="small">Total: 6 marks.</p>')

# q2 Playfair decrypt
ct2 = 'HCHUOUSHCHFLLERZ'; assert playfair(ct2, 'KARNATAKA', show=False, d=-1) == 'CAMPUSPLACEMENTX'
M, pairs, t = pf_full(ct2, 'KARNATAKA', d=-1)
pcard(2, 6, 'The ciphertext HCHUOUSHCHFLLERZ was produced with the Playfair cipher and the key "KARNATAKA". Decrypt it and state the rules you apply for decryption.',
 '<p><b>Rules (1 mark).</b> Decryption reverses encryption: same row → letter on the <b>left</b>; same column → letter <b>above</b>; rectangle → swap columns. Remove fillers at the end.</p>'
 '<p><b>Matrix (2 marks).</b> Keyword KARNATAKA without repeats: K A R N T, then the other letters.</p>' + mat_table(M, key_bold(M, 'KARNATAKA')) +
 '<p>Pairs of the ciphertext: <b>%s</b>.</p><p><b>Working (2 marks).</b></p>' % ' '.join(pairs) + t +
 '<p><b>Final answer (1 mark).</b> Plaintext = CA MP US PL AC EM EN TX = CAMPUSPLACEMENTX. Dropping the padding X, the message is <b>CAMPUS PLACEMENT</b>.</p><p class="small">Total: 6 marks.</p>')

# q3 Vigenere
pt3 = 'send money tomorrow'; c3 = vig(pt3, 'BANK'); assert c3 == 'TEANNOAOZTBWPREYX' and vig(c3, 'BANK', dec=True) == 'SENDMONEYTOMORROW'
p3 = clean(pt3); rows = [(i+1, c, n(c), 'BANK'[i % 4], n('BANK'[i % 4]), (n(c)+n('BANK'[i % 4])) % 26, '<b>%s</b>' % c3[i]) for i, c in enumerate(p3)]
pcard(3, 6, 'Apply the Vigenère cipher to encrypt "send money tomorrow" using the keyword "BANK". Then show how the receiver decrypts the first four letters.',
 '<p><b>Formula (1 mark).</b> $C_i = (p_i + k_{i \\bmod 4}) \\bmod 26$; decryption $p_i = (C_i - k_{i \\bmod 4}) \\bmod 26$.</p>'
 '<p><b>Substitution (2 marks).</b> Plaintext SENDMONEYTOMORROW (17 letters); key letters B = 1, A = 0, N = 13, K = 10 repeated: BANK BANK BANK BANK B.</p><p><b>Working (2 marks).</b></p>' + tbl(['#', 'P', 'p', 'K', 'k', '(p + k) mod 26', 'C'], rows) +
 '<p>Decryption of TEAN: T = 19, 19 − 1 = 18 = S; E = 4, 4 − 0 = 4 = E; A = 0, 0 − 13 = −13 ≡ 13 = N; N = 13, 13 − 10 = 3 = D → SEND ✓.</p><p><b>Final answer (1 mark).</b> Therefore the ciphertext is <b>TEANNOAOZTBWPREYX</b>.</p><p class="small">Total: 6 marks.</p>')

# q4 Hill 2x2 encrypt + decrypt
K4 = [[3, 3], [2, 5]]; c4 = hill('HELP', K4); assert c4 == 'DPLE' and inv2(K4) == [[15, 17], [20, 9]] and hill(c4, inv2(K4)) == 'HELP'
pcard(4, 6, 'Encrypt the plaintext "HELP" with the 2×2 Hill cipher using the key $K = \\begin{bmatrix}3&3\\\\2&5\\end{bmatrix}$. Find $K^{-1}$ and decrypt the ciphertext to check your answer.',
 '<p><b>Formula (1 mark).</b> $C = PK \\bmod 26$, $P = CK^{-1} \\bmod 26$ (row vectors).</p>'
 '<p><b>Substitution (2 marks).</b> HELP → HE = (7, 4), LP = (11, 15). $\\det K = 3 \\cdot 5 - 3 \\cdot 2 = 9$, $\\gcd(9, 26) = 1$ ✓.</p>'
 '<p><b>Working (2 marks).</b></p><ul><li>HE: $(7, 4)K = (7 \\cdot 3 + 4 \\cdot 2,\\ 7 \\cdot 3 + 4 \\cdot 5) = (29, 41) \\equiv (3, 15)$ = DP.</li><li>LP: $(11, 15)K = (11 \\cdot 3 + 15 \\cdot 2,\\ 11 \\cdot 3 + 15 \\cdot 5) = (63, 108) \\equiv (11, 4)$ = LE.</li>'
 '<li>Inverse: $9^{-1} = 3$ (since $9 \\times 3 = 27 \\equiv 1$); $K^{-1} = 3\\begin{bmatrix}5&-3\\\\-2&3\\end{bmatrix} = \\begin{bmatrix}15&-9\\\\-6&9\\end{bmatrix} \\equiv \\begin{bmatrix}15&17\\\\20&9\\end{bmatrix}$.</li>'
 '<li>Check: $(3, 15)K^{-1} = (45 + 300,\\ 51 + 135) = (345, 186) \\equiv (7, 4)$ = HE ✓; $(11, 4)K^{-1} = (165 + 80,\\ 187 + 36) = (245, 223) \\equiv (11, 15)$ = LP ✓.</li></ul>'
 '<p><b>Final answer (1 mark).</b> Therefore HELP → <b>DPLE</b>, and $K^{-1} = \\begin{bmatrix}15&17\\\\20&9\\end{bmatrix}$ returns HELP.</p><p class="small">Total: 6 marks.</p>')

# q5 Hill break
K5 = [[2, 3], [5, 7]]; c5 = hill('HELP', K5); assert c5 == 'IXTI'
X5 = [[7, 4], [11, 15]]; assert det2(X5) % 26 == 9 and inv2(X5) == [[19, 14], [19, 21]] and matmul(inv2(X5), [[8, 23], [19, 8]]) == K5
pcard(5, 6, 'A 2×2 Hill cipher encrypts the plaintext "HELP" to the ciphertext "IXTI". Deduce the key matrix. Show that your key is valid.',
 '<p><b>Formula (1 mark).</b> $Y = XK \\Rightarrow K = X^{-1}Y \\bmod 26$, where the rows of $X$ and $Y$ are the plaintext and ciphertext blocks.</p>'
 '<p><b>Substitution (2 marks).</b> HE = (7, 4), LP = (11, 15); IX = (8, 23), TI = (19, 8). $X = \\begin{bmatrix}7&4\\\\11&15\\end{bmatrix}$, $Y = \\begin{bmatrix}8&23\\\\19&8\\end{bmatrix}$.</p>'
 '<p><b>Working (2 marks).</b> $\\det X = 7 \\cdot 15 - 4 \\cdot 11 = 61 \\equiv 9$; $\\gcd(9, 26) = 1$ so $X$ is invertible; $9^{-1} = 3$. $X^{-1} = 3\\begin{bmatrix}15&-4\\\\-11&7\\end{bmatrix} = \\begin{bmatrix}45&-12\\\\-33&21\\end{bmatrix} \\equiv \\begin{bmatrix}19&14\\\\19&21\\end{bmatrix}$. '
 '$K = X^{-1}Y = \\begin{bmatrix}19 \\cdot 8 + 14 \\cdot 19 & 19 \\cdot 23 + 14 \\cdot 8\\\\19 \\cdot 8 + 21 \\cdot 19 & 19 \\cdot 23 + 21 \\cdot 8\\end{bmatrix} = \\begin{bmatrix}418&549\\\\551&605\\end{bmatrix} \\equiv \\begin{bmatrix}2&3\\\\5&7\\end{bmatrix}$.</p>'
 '<p><b>Final answer (1 mark).</b> Therefore $K = \\begin{bmatrix}2&3\\\\5&7\\end{bmatrix}$. Check: $\\det K = 14 - 15 = -1 \\equiv 25$, $\\gcd(25, 26) = 1$ ✓, and $(7, 4)K = (34, 49) \\equiv (8, 23)$ = IX ✓.</p><p class="small">Total: 6 marks.</p>')

# q6 Hill 3x3
K6 = [[2, 4, 5], [9, 2, 1], [3, 17, 7]]; c6 = hill('ACT', K6); assert c6 == 'XPF'; Ki6 = inv3(K6); assert Ki6 == [[11, 25, 22], [12, 21, 7], [7, 20, 22]] and hill(c6, Ki6) == 'ACT'
assert det3(K6) == 489 and det3(K6) % 26 == 21 and inv26(21) == 5
pcard(6, 8, 'Encrypt the block "ACT" with the 3×3 Hill cipher using $K = \\begin{bmatrix}2&4&5\\\\9&2&1\\\\3&17&7\\end{bmatrix}$. Show that $K$ is a valid key and find $K^{-1}$.',
 '<p><b>Formula (1 mark).</b> $C = PK \\bmod 26$; valid if $\\gcd(\\det K, 26) = 1$; $K^{-1} = (\\det K)^{-1}\\operatorname{adj}K$.</p>'
 '<p><b>Substitution (2 marks).</b> ACT = (0, 2, 19). $\\det K = 2(2 \\cdot 7 - 1 \\cdot 17) - 4(9 \\cdot 7 - 1 \\cdot 3) + 5(9 \\cdot 17 - 2 \\cdot 3) = 2(-3) - 4(60) + 5(147) = -6 - 240 + 735 = 489$. $489 = 18 \\times 26 + 21$, so $\\det K \\equiv 21$ and $\\gcd(21, 26) = 1$ ✓.</p>'
 '<p><b>Working (4 marks).</b> $(0, 2, 19)K = (0 \\cdot 2 + 2 \\cdot 9 + 19 \\cdot 3,\\ 0 \\cdot 4 + 2 \\cdot 2 + 19 \\cdot 17,\\ 0 \\cdot 5 + 2 \\cdot 1 + 19 \\cdot 7) = (75, 327, 135) \\equiv (23, 15, 5)$ = <b>XPF</b>. '
 '$21^{-1} = 5$ ($21 \\times 5 = 105 = 4 \\times 26 + 1$), so $K^{-1} = 5\\operatorname{adj}K \\bmod 26 = ' + bm(Ki6) + '$. Check: $(23, 15, 5)K^{-1} = (253 + 180 + 35,\\ 575 + 315 + 100,\\ 506 + 105 + 110) = (468, 990, 721) \\equiv (0, 2, 19)$ = ACT ✓.</p>'
 '<p><b>Final answer (1 mark).</b> Therefore ACT → <b>XPF</b>.</p><p class="small">Total: 8 marks.</p>')

# q7 Rail fence depth 4
rr, c7 = rail('meet me at the library gate', 4); assert c7 == 'MAIGEETLBYAEMTERRTTHAE' and rail_dec(c7, 4) == 'MEETMEATTHELIBRARYGATE'
pcard(7, 6, 'Apply the rail fence cipher with depth 4 to encrypt "meet me at the library gate". List the letters on each rail and explain how the receiver decrypts.',
 '<p><b>Rule (1 mark).</b> Write the letters in a zig-zag over 4 rails (the zig-zag repeats every $2(4 - 1) = 6$ letters) and read rail 1, rail 2, rail 3, rail 4.</p>'
 '<p><b>Layout (2 marks).</b> MEETMEATTHELIBRARYGATE (22 letters). Positions 1 to 22 go to rails 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, …</p>'
 '<p><b>Working (2 marks).</b></p><ul><li>Rail 1 (positions 1, 7, 13, 19): <b>%s</b></li><li>Rail 2 (positions 2, 6, 8, 12, 14, 18, 20): <b>%s</b></li><li>Rail 3 (positions 3, 5, 9, 11, 15, 17, 21): <b>%s</b></li><li>Rail 4 (positions 4, 10, 16, 22): <b>%s</b></li></ul>' % tuple(''.join(r) for r in rr) +
 '<p><b>Final answer (1 mark).</b> Therefore the ciphertext is <b>MAIGEETLBYAEMTERRTTHAE</b>. Decryption: the rails hold 4, 7, 7, 4 letters; cut the ciphertext into those lengths, put them back on the zig-zag and read it left to right.</p><p class="small">Total: 6 marks.</p>')

# q8 columnar and double
k8 = [3, 1, 4, 2]; r8, c8 = columnar('sendhelptothehostelatnine', k8); r8b, c8b = columnar(c8, k8)
assert c8 == 'EEOHENXDPHSANXSHTETTENLTOLIX' and c8b == 'ENHXENLHDAHTTXEEPNTEOOXSSTLI' and columnar_dec(columnar_dec(c8b, k8), k8) == 'SENDHELPTOTHEHOSTELATNINEXXX'
g1 = '<div class="tw"><table><tbody><tr><th>Key</th>' + ''.join('<th>%d</th>' % k for k in k8) + '</tr>' + ''.join('<tr><td></td>' + ''.join('<td>%s</td>' % c for c in r) + '</tr>' for r in r8) + '</tbody></table></div>'
g2 = '<div class="tw"><table><tbody><tr><th>Key</th>' + ''.join('<th>%d</th>' % k for k in k8) + '</tr>' + ''.join('<tr><td></td>' + ''.join('<td>%s</td>' % c for c in r) + '</tr>' for r in r8b) + '</tbody></table></div>'
order = sorted(range(4), key=lambda i: k8[i])
pcard(8, 8, 'Encrypt "send help to the hostel at nine" with a row transposition cipher using the key 3142 (pad with X). Then apply a second pass with the same key (double transposition) and give the final ciphertext.',
 '<p><b>Rule (1 mark).</b> Write the plaintext in rows of 4 (key length); read the column labelled 1, then 2, 3, 4.</p>'
 '<p><b>Grid (2 marks).</b> SENDHELPTOTHEHOSTELATNINE has 25 letters; pad with XXX to 28 = 7 rows of 4.</p>' + g1 +
 '<p><b>Pass 1 (2 marks).</b> ' + '; '.join('column %d: <b>%s</b>' % (k8[i], ''.join(r[i] for r in r8)) for i in order) + '. Ciphertext 1 = <b>%s</b>.</p>' % c8 +
 '<p><b>Pass 2 (2 marks).</b> Write ciphertext 1 in rows of 4:</p>' + g2 + '<p>' + '; '.join('column %d: <b>%s</b>' % (k8[i], ''.join(r[i] for r in r8b)) for i in order) + '.</p>'
 '<p><b>Final answer (1 mark).</b> Therefore pass 1 gives <b>%s</b> and the double transposition gives <b>%s</b>.</p><p class="small">Total: 8 marks.</p>' % (c8, c8b))

# q9 brute-force
y = 2**55 / 1e9 / (3600*24*365)
pcard(9, 4, 'A cipher uses a 56-bit key. An attacker tests $10^9$ keys per second. Estimate the average time to find the key by brute force. Is the cipher computationally secure against this attacker?',
 '<p><b>Formula (1 mark).</b> Average tries $= X/2$ with $X = 2^{56}$; time $= (X/2)/\\text{rate}$.</p>'
 '<p><b>Substitution (1 mark).</b> $X/2 = 2^{55} = 3.6 \\times 10^{16}$ keys; rate $= 10^9$ keys per second.</p>'
 '<p><b>Working (1 mark).</b> Time $= 3.6 \\times 10^{16} / 10^{9} = 3.6 \\times 10^{7}$ s. One year is $3.15 \\times 10^{7}$ s, so $\\approx %.2f$ years.</p>' % y +
 '<p><b>Final answer (1 mark).</b> Therefore about <b>1.14 years</b> on average. For a single attacker with a $10^9$ keys/s machine this is slow, but with many machines in parallel the time falls linearly, so a 56-bit key is no longer computationally secure; longer keys (128 bits) are used.</p><p class="small">Total: 4 marks.</p>')

# q10 Autokey
a10, k10 = autokey('NETWORKSECURITY', 'SAFE'); assert a10 == 'FEYABVDOSTEJMVS'
rows = [(c, k10[i], n(c), n(k10[i]), (n(c)+n(k10[i])) % 26, '<b>%s</b>' % a10[i]) for i, c in enumerate('NETWORKSECURITY')]
pcard(10, 6, 'Encrypt "NETWORK SECURITY" with the autokey cipher using the priming keyword "SAFE". Compare it with Vigenère using the same keyword.',
 '<p><b>Formula (1 mark).</b> Key = SAFE followed by the plaintext itself; $C_i = (p_i + k_i) \\bmod 26$.</p>'
 '<p><b>Substitution (2 marks).</b> Plaintext NETWORKSECURITY (15 letters). Key: SAFE NETWORKSECU (the first 15 letters of SAFE + plaintext).</p><p><b>Working (2 marks).</b></p>' + tbl(['P', 'K', 'p', 'k', '(p + k) mod 26', 'C'], rows) +
 '<p><b>Final answer (1 mark).</b> Therefore the autokey ciphertext is <b>FEYABVDOSTEJMVS</b>. With Vigenère (key SAFE repeated) the key would repeat every 4 letters: %s. Autokey avoids that repetition, but the key still contains plaintext, so it can be attacked with frequency analysis.</p><p class="small">Total: 6 marks.</p>' % vig('NETWORKSECURITY', 'SAFE'))

# q11 Caesar
c11 = caesar('LET US MEET AT THE CANTEEN', 5); assert c11 == 'QJY ZX RJJY FY YMJ HFSYJJS'
pcard(11, 4, 'Encrypt "LET US MEET AT THE CANTEEN" using a Caesar cipher with key $k = 5$, and decrypt "YMJ HFJXFW" by trying keys.',
 '<p><b>Formula (1 mark).</b> $C = (p + 5) \\bmod 26$; $p = (C - k) \\bmod 26$.</p>'
 '<p><b>Working (2 marks).</b> L(11) → 16 = Q; E(4) → 9 = J; T(19) → 24 = Y; U(20) → 25 = Z; S(18) → 23 = X; M(12) → 17 = R; A(0) → 5 = F; H(7) → 12 = M; C(2) → 7 = H; N(13) → 18 = S. So the whole message is <b>%s</b>.</p>' % c11 +
 '<p><b>Decryption and final answer (1 mark).</b> For YMJ HFJXFW try $k = 1, 2, \\ldots$: $k = 5$ gives THE CAESAR. Therefore the plaintext is <b>THE CAESAR</b> (key 5).</p><p class="small">Total: 4 marks.</p>')

# q12 Vernam
assert format(0b10110110 ^ 0b01101001, '08b') == '11011111' and ''.join(ch(n(a)+n(b)) for a, b in zip('CRYPTO', 'MNBVCX')) == 'OEZKVL'
pcard(12, 4, 'Use the Vernam cipher to encrypt the 8-bit plaintext 10110110 with the key 01101001. Then use a one-time pad to encrypt CRYPTO with the pad MNBVCX.',
 '<p><b>Formula (1 mark).</b> $c_i = p_i \\oplus k_i$; for letters $C = (p + k) \\bmod 26$.</p>'
 '<p><b>Working (2 marks).</b></p><pre style="margin:6px 0">P : 1 0 1 1 0 1 1 0\nK : 0 1 1 0 1 0 0 1\nC : 1 1 0 1 1 1 1 1</pre><p>Check: XOR with K again gives 10110110 ✓. Letters: C + M = 2 + 12 = 14 = O; R + N = 17 + 13 = 30 ≡ 4 = E; Y + B = 24 + 1 = 25 = Z; P + V = 15 + 21 = 36 ≡ 10 = K; T + C = 19 + 2 = 21 = V; O + X = 14 + 23 = 37 ≡ 11 = L.</p>'
 '<p><b>Final answer (1 mark).</b> Therefore the Vernam ciphertext is <b>11011111</b> and the one-time-pad ciphertext is <b>OEZKVL</b>.</p><p class="small">Total: 4 marks.</p>')

# theory practice
pcard(13, 8, 'Distinguish between a security service and a security mechanism in the X.800 architecture. Explain how <b>nonrepudiation</b> and <b>availability</b> are provided, naming the mechanisms used.',
 '<p><b>Definitions (2 marks).</b> A <b>service</b> is a processing or communication service that enhances the security of data processing and information transfer; a <b>mechanism</b> is a process or device designed to detect, prevent or recover from an attack. Services say <i>what</i> is protected; mechanisms are <i>how</i>.</p>'
 '<p><b>Difference (2 marks).</b> Services: 5 categories, 14 specific services (authentication, access control, confidentiality, integrity, nonrepudiation). Mechanisms: 8 specific (encipherment, digital signature, access control, data integrity, authentication exchange, traffic padding, routing control, notarization) and 5 pervasive. One service may use several mechanisms, and one mechanism may support several services.</p>'
 '<p><b>Nonrepudiation (2 marks).</b> Prevents sender or receiver denying a message. Provided by <b>digital signature</b> (proves origin and integrity), <b>data integrity</b> and <b>notarization</b> (a trusted third party vouches for the exchange). Example: a signed UPI payment request cannot be denied later.</p>'
 '<p><b>Availability (2 marks).</b> The resource is usable on demand by an authorised entity; it counters denial of service. Provided by <b>data integrity</b> and <b>authentication exchange</b> mechanisms (Table in <a href="#t6a">1.6</a>), together with access control and resource management.</p><p class="small">Total: 8 marks.</p>')
pcard(14, 4, 'A monoalphabetic cipher has $26! \\approx 4 \\times 10^{26}$ keys, yet it is easy to break. Explain why. Name two ciphers that overcome the weakness.',
 '<p><b>Reason (2 marks).</b> A monoalphabetic cipher replaces each plaintext letter by one fixed ciphertext letter, so the letter frequencies of the language survive. The most frequent ciphertext letter is probably E, then T, A, O …; common digrams (TH, HE) and trigrams (THE, AND) complete the break. Brute force is not needed.</p>'
 '<p><b>Better ciphers (2 marks).</b> <b>Playfair</b> encrypts digrams (676 units instead of 26 letters). <b>Vigenère</b> (polyalphabetic) uses several alphabets, and <b>Hill</b> mixes several letters with a matrix, hiding single-letter frequencies.</p><p class="small">Total: 4 marks.</p>')

open(OUT, 'w', encoding='utf-8').write('\n'.join(H) + '\n')
print('written', OUT, sum(len(h) for h in H))
