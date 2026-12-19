# Generates Part C (solved numericals) HTML into cns/draft/parts/unit-1-f.html. All numbers come from the verified cipher functions.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from u1_lib import *
OUT = os.path.join(os.path.dirname(__file__), '..', 'draft', 'parts', 'unit-1-f.html')
H = []
def add(s): H.append(s)

PF_RULE = ('<ul><li><b>Same row:</b> replace each letter by the letter on its right (wrap round).</li>'
           '<li><b>Same column:</b> replace each letter by the letter below it (wrap round).</li>'
           '<li><b>Rectangle:</b> each letter takes the column of the other letter, keeping its own row.</li>'
           '<li>Matrix: keyword without repeats, then the rest of the alphabet; I and J share a cell. Pairs: a doubled letter gets X between; an odd last letter gets X.</li></ul>')

def playfair_steps(plain, key, note=''):
    M = pf_matrix(key); pairs = pf_pairs(plain)
    ct = playfair(plain, key, show=False)
    rows = pf_rows(pairs, M)
    kb = key_bold(M, key)
    uniq = []
    for c in clean(key).replace('J', 'I'):
        if c not in uniq: uniq.append(c)
    rest = [c for c in A.replace('J', '') if c not in uniq]
    s4 = ('<p>Keyword <b>%s</b> without repeated letters: <b>%s</b>. Then the unused letters in order: %s.</p>' % (clean(key), ' '.join(uniq), ' '.join(rest)) +
          mat_table(M, kb) + '<p>(Keyword letters are in bold. I and J share a cell.)</p>' +
          '<p>Plaintext without spaces: <b>%s</b>. Split into pairs%s: <b>%s</b></p>' % (clean(plain), note, ' '.join(pairs)))
    s5 = tbl(['Pair', 'Positions (row, column)', 'Rule', 'Cipher'], rows) + '<p>Ciphertext: <b>%s</b> → <b>%s</b></p>' % (' '.join(ct[i:i+2] for i in range(0, len(ct), 2)), ct)
    return M, pairs, ct, s4, s5

# ---------------- C1 ----------------
add('<h2 class="sec" id="partC">Part C · Numericals (6-step method, all values Python-checked)</h2>')
add('<p>Every number below was recomputed by <code>cns/tools/u1_calc.py</code> (and the tables here are generated from the same verified functions). Conventions are in Section 0: A = 0 … Z = 25; Playfair with I/J merged and filler X; Hill with row vectors, $C = PK$.</p>')
add('<div class="grp-h"><h3 id="nc1">C1 · The Jan 2026 numericals</h3></div>')

# N1 Playfair SMART LEARN / CYBERNET
M, pairs, ct, s4, s5 = playfair_steps('SMART LEARN', 'CYBERNET', ' (no doubled letters, even length, so no X is needed)')
assert ct == 'MOFBFHBDCF'
add(card('N1', 'Playfair: SMART LEARN with key CYBERNET', '<span class="src s-p26">PYQ Jan 2026 Q1b</span>',
 'PYQ Jan 2026 · Q1b · 6 marks · CO 1:3', '"Apply the Playfair cipher algorithm to encrypt the message "SMART LEARN" using the key "CYBERNET". Construct the 5x5 matrix based on the given keyword and explain the rules applied at each step of the encryption process."',
 ['<ul><li>Plaintext: SMART LEARN (10 letters). Key: CYBERNET.</li></ul>',
  'The ciphertext, with the 5×5 matrix and the rule applied to each pair.',
  PF_RULE, s4,
  s5 + '<p>Note on SM: S and M are both in row 4 (M O P Q S). S is the last letter of the row, so it wraps round to M; M moves right to O. So S → M and M → O, giving <b>MO</b>.</p>'],
 'Matrix 2 · pairs and rules stated 2 · encryption of the 5 pairs 1 · final ciphertext 1.', 'Therefore the ciphertext is <b>MO FB FH BD CF = MOFBFHBDCF</b>.'))

# N2 Vigenere
pt = 'skills are valued'; key = 'crypro'
p = clean(pt); k = clean(key); cts = vig(pt, key)
assert cts == 'UBGACGCICKRZWVB'
rows = []
for i, c in enumerate(p):
    kk = k[i % len(k)]; rows.append((i+1, c, n(c), kk, n(kk), n(c)+n(kk), (n(c)+n(kk)) % 26, '<b>%s</b>' % ch(n(c)+n(kk))))
add(card('N2', 'Vigenère: "skills are valued" with key "crypro"', '<span class="src s-p26">PYQ Jan 2026 Q1c</span>',
 'PYQ Jan 2026 · Q1c · 6 marks · CO 1:3', '"Apply the Vigenere Cipher to encrypt the message "skills are valued" using the keyword "crypro" and show all steps of your encryption process."',
 ['<ul><li>Plaintext: skills are valued. Keyword: crypro (length $m = 6$).</li></ul>', 'The ciphertext.',
  '$$C_i = (p_i + k_{i \\bmod m}) \\bmod 26$$<p>Each key letter gives the Caesar shift (c = 2, r = 17, y = 24, p = 15, o = 14).</p>',
  '<p>Remove spaces: <b>SKILLSAREVALUED</b> (15 letters). Repeat the keyword under it:</p><pre style="margin:6px 0;overflow-x:auto">plain: S K I L L S A R E V A L U E D\nkey  : C R Y P R O C R Y P R O C R Y</pre>',
  tbl(['#', 'P', 'p', 'K', 'k', 'p + k', 'mod 26', 'C'], rows) + '<p>Example: S = 18, C = 2, 18 + 2 = 20 = U. For K: 10 + 17 = 27, 27 mod 26 = 1 = B.</p>'],
 'Formula 1 · key written under plaintext 2 · letter-by-letter working 2 · final ciphertext 1.', 'Therefore the ciphertext is <b>UBGACGCICKRZWVB</b> (UBGAC GCICK RZWVB).'))

# N3 Hill break
Xm = [[0, 19], [19, 0]]; Ym = [[5, 10], [12, 5]]
Xi = inv2(Xm); Km = matmul(Xi, Ym)
assert Xi == [[0, 11], [11, 0]] and Km == [[2, 3], [3, 6]] and hill('ATTACK', Km) == 'FKMFIO'
add(card('N3', 'Break a 2×2 Hill cipher from ATTACK → FKMFIO', '<span class="src s-p26">PYQ Jan 2026 Q2b</span>',
 'PYQ Jan 2026 · Q2b · 6 marks · CO 1:3', '"Apply the Hill Cipher technique to deduce the encryption key by breaking the 2x2 Hill Cipher with the plaintext-ciphertext pair (ATTACK, FKMFIO). Outline the calculations."',
 ['<p>Plaintext ATTACK = AT, TA, CK. Ciphertext FKMFIO = FK, MF, IO. Numbers: AT = (0, 19), TA = (19, 0), CK = (2, 10); FK = (5, 10), MF = (12, 5), IO = (8, 14).</p>',
  'The 2×2 key matrix $K$ (convention $C = PK$, row vectors).',
  '$$Y = XK \\ \\Rightarrow\\ K = X^{-1}Y \\bmod 26 \\qquad X^{-1} = (\\det X)^{-1}\\begin{bmatrix} d & -b \\\\ -c & a \\end{bmatrix}$$<p>$X$ holds two plaintext blocks as rows, $Y$ the two matching ciphertext blocks. $X$ must be invertible mod 26, i.e. $\\gcd(\\det X, 26) = 1$.</p>',
  '<p><b>Which pair of blocks?</b> Check each choice of two plaintext blocks:</p>' + tbl(['Blocks used', '$X$', '$\\det X$', 'mod 26', 'gcd with 26', 'Usable?'],
    [['AT, TA', '$\\begin{bmatrix}0&19\\\\19&0\\end{bmatrix}$', '$0 - 361 = -361$', '3', '1', '<b>Yes</b>'],
     ['AT, CK', '$\\begin{bmatrix}0&19\\\\2&10\\end{bmatrix}$', '$0 - 38 = -38$', '14', '2', 'No (even)'],
     ['TA, CK', '$\\begin{bmatrix}19&0\\\\2&10\\end{bmatrix}$', '$190 - 0 = 190$', '8', '2', 'No (even)']]) +
    '<p>We therefore use <b>AT and TA</b>: $X = \\begin{bmatrix}0&19\\\\19&0\\end{bmatrix}$ and $Y = \\begin{bmatrix}5&10\\\\12&5\\end{bmatrix}$. The third block CK is kept to verify the key.</p>',
  '<ol><li>$\\det X = (0)(0) - (19)(19) = -361$. Since $361 = 13 \\times 26 + 23$, $-361 \\equiv -23 \\equiv 3 \\pmod{26}$.</li>'
  '<li>$3^{-1} \\bmod 26 = 9$ because $3 \\times 9 = 27 \\equiv 1$.</li>'
  '<li>$\\operatorname{adj}X = \\begin{bmatrix}0&-19\\\\-19&0\\end{bmatrix}$, so $X^{-1} = 9\\begin{bmatrix}0&-19\\\\-19&0\\end{bmatrix} = \\begin{bmatrix}0&-171\\\\-171&0\\end{bmatrix}$. As $-171 = -7 \\times 26 + 11$, $-171 \\equiv 11$. So $X^{-1} = \\begin{bmatrix}0&11\\\\11&0\\end{bmatrix}$.</li>'
  '<li>$K = X^{-1}Y = \\begin{bmatrix}0&11\\\\11&0\\end{bmatrix}\\begin{bmatrix}5&10\\\\12&5\\end{bmatrix} = \\begin{bmatrix}132&55\\\\55&110\\end{bmatrix} \\equiv \\begin{bmatrix}2&3\\\\3&6\\end{bmatrix} \\pmod{26}$ (132 = 5 × 26 + 2, 55 = 2 × 26 + 3, 110 = 4 × 26 + 6).</li>'
  '<li><b>Check with CK:</b> $(2, 10)K = (2 \\cdot 2 + 10 \\cdot 3,\\ 2 \\cdot 3 + 10 \\cdot 6) = (34, 66) \\equiv (8, 14) = $ IO ✓. Also AT: $(0, 19)K = (57, 114) \\equiv (5, 10)$ = FK ✓. $\\det K = 12 - 9 = 3$, invertible ✓.</li></ol>'],
 'Formula 1 · set-up (X, Y and the invertibility check of the pairs) 2 · inverse and multiplication 2 · key and verification 1.',
 'Therefore the key is $K = \\begin{bmatrix}2&3\\\\3&6\\end{bmatrix}$ (letters $\\begin{bmatrix}C&D\\\\D&G\\end{bmatrix}$). It is symmetric, so the same matrix is obtained in the column-vector convention too.'))

# N4 rail fence
rows_, ctr = rail('educate the young mind', 3)
assert ctr == 'EAHUIDCTTEONMNUEYGD' and rail_dec(ctr, 3) == 'EDUCATETHEYOUNGMIND'
pl = clean('educate the young mind')
pos = []; r = 0; s = 1
for i in range(len(pl)):
    pos.append(r)
    if r == 0: s = 1
    elif r == 2: s = -1
    r += s
zz = ''
for rr in range(3):
    zz += '<tr><th>Rail %d</th>' % (rr+1) + ''.join('<td>%s</td>' % (pl[i] if pos[i] == rr else '') for i in range(len(pl))) + '</tr>'
zzt = '<div class="tw"><table><tbody><tr><th></th>' + ''.join('<th>%d</th>' % (i+1) for i in range(len(pl))) + '</tr>' + zz + '</tbody></table></div>'
add(card('N4', 'Rail fence cipher, depth 3: "educate the young mind"', '<span class="src s-p26">PYQ Jan 2026 Q2c</span>',
 'PYQ Jan 2026 · Q2c · 6 marks · CO 1:3', '"Apply the Rail Fence Cipher with a depth of 3 to encrypt the message "educate the young mind", showing all steps of your encryption process. Identify the approach used for decrypting the ciphertext to get the plaintext."',
 ['<ul><li>Plaintext: educate the young mind. Depth (rails) = 3.</li></ul>', 'The ciphertext, and the method of decryption.',
  '<p>Write the letters in a zig-zag over 3 rails (down 1, 2, 3, then up 2, 1, …) and read the rails one after another. The zig-zag repeats every $2(d - 1) = 4$ letters.</p>',
  '<p>Remove spaces: <b>EDUCATETHEYOUNGMIND</b> (19 letters). Number them 1 to 19 and place them on rails 1, 2, 3, 2, 1, 2, 3, 2, 1, …</p>' + zzt + '<p>See Figure 10 for the zig-zag picture.</p>',
  '<ol><li>Rail 1 (positions 1, 5, 9, 13, 17): <b>%s</b></li><li>Rail 2 (positions 2, 4, 6, 8, 10, 12, 14, 16, 18): <b>%s</b></li><li>Rail 3 (positions 3, 7, 11, 15, 19): <b>%s</b></li><li>Join: EAHUI + DCTTEONMN + UEYGD.</li></ol>' % tuple(''.join(pl[i] for i in range(len(pl)) if pos[i] == q) for q in range(3)) +
  '<p><b>Decryption approach (the second part of the question):</b> the receiver knows the key (depth 3) and the ciphertext length 19. The rails hold 5, 9 and 5 letters. Cut the ciphertext into EAHUI | DCTTEONMN | UEYGD, write them back along the zig-zag (rail 1 at the top peaks, rail 3 at the bottom troughs, rail 2 in between), then <b>read the zig-zag from left to right</b>. This gives EDUCATETHEYOUNGMIND, i.e. "educate the young mind". In general: rebuild the rail pattern, fill the rails in order, read in zig-zag order.</p>'],
 'Zig-zag with rails shown 2 · reading the rails 2 · decryption approach 1 · final ciphertext 1.', 'Therefore the ciphertext is <b>EAHUIDCTTEONMNUEYGD</b>. Decryption: rebuild the zig-zag from the rail lengths 5, 9, 5 and read it left to right.'))

# ---------------- C2 ----------------
add('<div class="grp-h"><h3 id="nc2">C2 · Question-bank ciphers</h3></div>')

# N5 Caesar
txt = 'meet me after the toga party'
rows = [(c.upper(), n(c.upper()), (n(c.upper())+3), '<b>%s</b>' % ch(n(c.upper())+3)) for c in clean(txt)[:8]]
add(card('N5', 'Caesar cipher with an example', '<span class="src s-comp">Question bank Q11</span>',
 'Question bank · Q11 · 10 marks (worked)', '"Briefly define Caesar cipher with an example."',
 ['<ul><li>Plaintext: meet me after the toga party. Key $k = 3$.</li></ul>', 'The ciphertext, and the way it is broken.',
  '$$C = (p + k) \\bmod 26 \\qquad p = (C - k) \\bmod 26$$',
  '<p>Alphabet shifted by 3:</p><pre style="margin:6px 0;overflow-x:auto">plain : a b c d e f g h i j k l m n o p q r s t u v w x y z\ncipher: D E F G H I J K L M N O P Q R S T U V W X Y Z A B C</pre>',
  tbl(['Letter', 'p', 'p + 3', 'Cipher'], rows) + '<p>…and so on. Wrap-around example: Y = 24, 24 + 3 = 27 ≡ 1 = B.</p><p>Whole message: <b>%s</b></p><p><b>Decrypt check:</b> subtract 3 from each letter: PHHW → MEET ✓.</p><p><b>Cryptanalysis:</b> try all 25 keys. For WKLV LV D WHVW: k = 1 → VJKU…, k = 2 → UIJT…, <b>k = 3 → THIS IS A TEST</b>. The shift leaps out because the algorithm is known, only 25 keys exist and the language is recognisable.</p>' % caesar(txt, 3)],
 'Definition and formula 3 · worked example 4 · cryptanalysis 3 (for 10 marks).', 'Therefore <i>meet me after the toga party</i> encrypts to <b>PHHW PH DIWHU WKH WRJD SDUWB</b>.'))

# N6 Playfair RENAISSANCE / NITTE
M, pairs, ct, s4, s5 = playfair_steps('RENAISSANCE', 'NITTE', ' (RE NA IS SA NC: no pair has two equal letters; the single last letter E gets X)')
assert ct == 'STINEQUEIBTY' and ' '.join(pairs) == 'RE NA IS SA NC EX'
add(card('N6', 'Playfair: RENAISSANCE with key NITTE', '<span class="src s-comp">Question bank Q12</span>',
 'Question bank · Q12 · 10 marks (worked)', '"Describe in detail the Playfair cipher. Encrypt the plaintext RENAISSANCE using the key NITTE."',
 ['<ul><li>Plaintext: RENAISSANCE (11 letters). Key: NITTE.</li></ul>', 'The ciphertext.', PF_RULE,
  s4 + '<p>The double letters SS are split across two pairs (IS | SA), so no X is needed inside a pair.</p>',
  s5],
 'Theory of Playfair 5 (see Q12 in Part D) · matrix 1 · pairs 1 · encryption 2 · final 1.', 'Therefore the ciphertext is <b>ST IN EQ UE IB TY = STINEQUEIBTY</b>.'))

# N7 Playfair long
plain7 = 'NITTE MEENAKSHI INSTITUTE OF TECHNOLOGY'
M, pairs, ct, s4, s5 = playfair_steps(plain7, 'YELAHANKA', ' (X inserted in TT, II and at the end)')
assert ' '.join(pairs) == 'NI TX TE ME EN AK SH IX IN ST IT UT EO FT EC HN OL OG YX'
assert ct == 'BFSZQHGAYKECTAMWFBTPORZPHGOPAKYDIHFIAU'
back = playfair(ct, 'YELAHANKA', show=False, d=-1)
add(card('N7', 'Playfair: NITTE MEENAKSHI INSTITUTE OF TECHNOLOGY with key YELAHANKA', '<span class="src s-comp">Question bank Q13</span>',
 'Question bank · Q13 · 10 marks (worked)', '"Describe in detail the Playfair cipher. Encrypt the plaintext NITTE MEENAKSHI INSTITUTE OF TECHNOLOGY using the key YELAHANKA."',
 ['<ul><li>Plaintext: NITTE MEENAKSHI INSTITUTE OF TECHNOLOGY (35 letters). Key: YELAHANKA.</li></ul>', 'The ciphertext.', PF_RULE,
  s4 + '<p>Where doubles occur: N I T <b>T</b> E → NI TX TE (the second T starts the next pair); A K S H I <b>I</b> N → SH IX IN; the last Y is alone → YX.</p>',
  s5 + '<p><b>Decryption check</b> (reverse the rules, then remove the X fillers): %s → NITTEMEENAKSHIINSTITUTEOFTECHNOLOGY.</p>' % back],
 'Theory of Playfair 5 (see Q13 in Part D) · matrix 1 · pairs 1 · encryption 2 · final 1.', 'Therefore the ciphertext is <b>BFSZQHGAYKECTAMWFBTPORZPHGOPAKYDIHFIAU</b>.'))

# N8 Hill 3x3
K3 = [[17, 17, 5], [21, 18, 21], [2, 2, 19]]
msg = 'PAYMOREMONEY'
blocks = [msg[i:i+3] for i in range(0, 12, 3)]
rows = []
for b in blocks:
    v = [n(c) for c in b]; raw = [sum(v[k]*K3[k][j] for k in range(3)) for j in range(3)]
    working = '; '.join('%d×%d + %d×%d + %d×%d = %d' % (v[0], K3[0][j], v[1], K3[1][j], v[2], K3[2][j], raw[j]) for j in range(3))
    rows.append((b, str(v), working, str([x % 26 for x in raw]), '<b>%s</b>' % ''.join(ch(x) for x in [y % 26 for y in raw])))
ct8 = hill(msg, K3); assert ct8 == 'RRLMWBKASPDH'
dt = det3(K3); assert dt == -939 and dt % 26 == 23 and inv26(23) == 17
adj = adj3(K3); Ki = inv3(K3)
assert Ki == [[4, 9, 15], [15, 17, 6], [24, 0, 17]] and matmul(K3, Ki) == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
cof = [[None]*3 for _ in range(3)]
for i in range(3):
    for j in range(3):
        m_ = [[K3[r_][c_] for c_ in range(3) if c_ != j] for r_ in range(3) if r_ != i]
        cof[i][j] = ((-1)**(i+j)) * det2(m_)
assert adj == [[cof[j][i] for j in range(3)] for i in range(3)]
drows = []
for b in [ct8[i:i+3] for i in range(0, 12, 3)]:
    v = [n(c) for c in b]; raw = [sum(v[k]*Ki[k][j] for k in range(3)) for j in range(3)]
    drows.append((b, str(v), str(raw), str([x % 26 for x in raw]), '<b>%s</b>' % ''.join(ch(x) for x in raw)))
assert ''.join(r_[4].replace('<b>', '').replace('</b>', '') for r_ in drows) == msg
add(card('N8', 'Hill cipher 3×3: PAY MORE MONEY (encryption and decryption)', '<span class="src s-comp">Question bank Q14</span> <span class="src s-notes">Class notes p.6–7</span>',
 'Question bank · Q14 · 10 marks (worked); also your class-notes example', '"Describe the technique of Hill cipher. Encrypt the plaintext PAY MORE MONEY using the key K." (K = the 3×3 matrix in your notes)',
 ['<p>Plaintext PAYMOREMONEY (12 letters). Key $K = ' + bm(K3) + '$.</p>', 'The ciphertext $C = PK \\bmod 26$, and the decryption using $K^{-1}$.',
  '$$C = PK \\bmod 26 \\qquad P = CK^{-1} \\bmod 26$$<p>The key is 3×3, so the message is split into blocks of 3 letters. $K$ must be invertible mod 26.</p>',
  '<p>Letter numbers: P = 15, A = 0, Y = 24, M = 12, O = 14, R = 17, E = 4, N = 13. Blocks: <b>PAY, MOR, EMO, NEY</b>. Row vector of the first block: $P_1 = [15\\ \\ 0\\ \\ 24]$.</p>',
  '<h4 style="margin:6px 0">Encryption</h4>' + tbl(['Block', 'Numbers', 'Dot products with the columns of K', 'mod 26', 'Cipher'], rows) +
  '<p>First block in matrix form: $[15\\ 0\\ 24]' + bm(K3) + ' = [303\\ \\ 303\\ \\ 531] \\equiv [17\\ \\ 17\\ \\ 11]$ = RRL (as in your notes).</p>' +
  '<h4 style="margin:10px 0 6px">Decryption: find $K^{-1}$</h4><ol>'
  '<li>$\\det K = 17(18 \\cdot 19 - 21 \\cdot 2) - 17(21 \\cdot 19 - 21 \\cdot 2) + 5(21 \\cdot 2 - 18 \\cdot 2) = 17(300) - 17(357) + 5(6) = 5100 - 6069 + 30 = -939$. Since $939 = 36 \\times 26 + 3$, $-939 \\equiv -3 \\equiv 23 \\pmod{26}$ (your notes show the remainder 3).</li>'
  '<li>$\\gcd(23, 26) = 1$, so $K$ is invertible. $23^{-1} \\bmod 26 = 17$ because $23 \\times 17 = 391 = 15 \\times 26 + 1$.</li>'
  '<li>Cofactors $C_{ij}$ of $K$: $' + bm(cof) + '$. The adjugate is the transpose: $\\operatorname{adj}K = ' + bm(adj) + '$.</li>'
  '<li>$K^{-1} = 17 \\cdot \\operatorname{adj}K \\bmod 26 = ' + bm(Ki) + '$ (for example $17 \\times 300 = 5100 = 196 \\times 26 + 4$, so the first entry is 4).</li>'
  '<li><b>Check:</b> $KK^{-1} = I \\pmod{26}$ ✓ (verified by script).</li></ol>'
  '<h4 style="margin:10px 0 6px">Decrypt each block, $P = CK^{-1}$</h4>' + tbl(['Cipher block', 'Numbers', 'Before mod 26', 'mod 26', 'Plain'], drows) +
  '<p>First block: $[17\\ 17\\ 11]K^{-1} = [587\\ \\ 442\\ \\ 544] \\equiv [15\\ \\ 0\\ \\ 24]$ = PAY ✓ (587 = 22 × 26 + 15, 442 = 17 × 26 + 0, 544 = 20 × 26 + 24).</p>'],
 'Formula and theory 3 · key and blocks 1 · encryption of 4 blocks 3 · decryption (inverse and check) 3 (10 marks).', 'Therefore the ciphertext is <b>RRL MWB KAS PDH = RRLMWBKASPDH</b>, and with $K^{-1} = ' + bm(Ki) + '$ it decrypts back to PAYMOREMONEY.'))

# N9 Hill MEET ME AT USUAL PLACE
K2 = [[9, 4], [5, 7]]
msg9 = 'MEETMEATUSUALPLACE'
rows = []
for i in range(0, 18, 2):
    b = msg9[i:i+2]; v = [n(c) for c in b]; raw = [v[0]*K2[0][j] + v[1]*K2[1][j] for j in range(2)]
    rows.append((b, str(v), '%d×9 + %d×5 = %d' % (v[0], v[1], raw[0]), '%d×4 + %d×7 = %d' % (v[0], v[1], raw[1]), str([x % 26 for x in raw]), '<b>%s</b>' % ''.join(ch(x) for x in raw)))
ct9 = hill(msg9, K2); assert ct9 == 'YYBTYYRDKYYCSTVSMK'
Ki2 = inv2(K2); assert Ki2 == [[5, 12], [15, 25]] and hill(ct9, Ki2) == msg9
add(card('N9', 'Hill cipher 2×2: MEET ME AT USUAL PLACE', '<span class="src s-comp">Question bank Q15</span>',
 'Question bank · Q15 · 10 marks (worked)', '"Describe the technique of Hill cipher. Encrypt the message MEET ME AT USUAL PLACE using the key K = [[9, 4], [5, 7]]."',
 ['<ul><li>Plaintext MEETMEATUSUALPLACE (18 letters). $K = ' + bm(K2) + '$.</li></ul>', 'The ciphertext $C = PK \\bmod 26$.',
  '$$C = PK \\bmod 26 \\qquad (c_1, c_2) = (9p_1 + 5p_2,\\ 4p_1 + 7p_2)$$<p>First check that the key is valid: $\\det K = 9 \\cdot 7 - 4 \\cdot 5 = 43 \\equiv 17 \\pmod{26}$ and $\\gcd(17, 26) = 1$ ✓ (so the key is invertible).</p>',
  '<p>18 letters is an even number, so no padding. Blocks (digrams): <b>ME ET ME AT US UA LP LA CE</b>.</p><p>Inverse (for decryption): $17^{-1} = 23$, $K^{-1} = 23\\begin{bmatrix}7&-4\\\\-5&9\\end{bmatrix} = ' + bm(Ki2) + '$.</p>',
  tbl(['Block', 'P', '$c_1 = 9p_1 + 5p_2$', '$c_2 = 4p_1 + 7p_2$', 'mod 26', 'Cipher'], rows) + '<p>Decryption check: $(24, 24)K^{-1} = (24 \\cdot 5 + 24 \\cdot 15,\\ 24 \\cdot 12 + 24 \\cdot 25) = (480, 888) \\equiv (12, 4)$ = ME ✓. The whole ciphertext decrypts to MEETMEATUSUALPLACE (script).</p>'],
 'Formula and theory 3 · key check 1 · blocks 1 · encryption of 9 blocks 4 · final 1 (10 marks).', 'Therefore the ciphertext is <b>YYBTYYRDKYYCSTVSMK</b>.'))

# N10 Vigenere deceptive + autokey
pl10 = 'wearediscoveredsaveyourself'
v10 = vig(pl10, 'deceptive'); assert v10 == 'ZICVTWQNGRZGVTWAVZHCQYGLMGJ'
ak, kk = autokey(pl10, 'deceptive'); assert ak == 'ZICVTWQNGKZEIIGASXSTSLVVWLA'
p10 = clean(pl10); rows = []
for i, c in enumerate(p10):
    kv = 'DECEPTIVE'[i % 9]
    rows.append((c, kv, n(c), n(kv), (n(c)+n(kv)) % 26, '<b>%s</b>' % v10[i], kk[i], '<b>%s</b>' % ak[i]))
add(card('N10', 'Vigenère and autokey example', '<span class="src s-comp">Question bank Q16 (part A)</span>',
 'Question bank · Q16 · 10 marks (worked)', '"Describe in detail the Vigenère and Vernam cipher with an example for each." (Vigenère part; Vernam is N11)',
 ['<ul><li>Key: deceptive. Plaintext: we are discovered save yourself (27 letters).</li></ul>', 'Vigenère ciphertext, and the autokey ciphertext for comparison.',
  '$$C_i = (p_i + k_{i \\bmod m}) \\bmod 26$$ <p>Autokey: key = deceptive followed by the plaintext itself.</p>',
  '<pre style="margin:6px 0;overflow-x:auto">key (Vigenère): deceptivedeceptivedeceptive\nplaintext     : wearediscoveredsaveyourself\nkey (autokey) : deceptivewearediscoveredsav</pre>',
  tbl(['P', 'Vigenère key', 'p', 'k', '(p+k) mod 26', 'Vigenère C', 'Autokey key', 'Autokey C'], rows) + '<p>Example: w = 22, d = 3, 22 + 3 = 25 = Z. The group VTW repeats at positions 6 and 15 of the Vigenère ciphertext: a hint to the key length (Kasiski).</p>'],
 'Definition and formula 3 · key aligned 2 · letter-by-letter working 3 · final and comment 2 (10 marks).', 'Therefore Vigenère gives <b>ZICVTWQNGRZGVTWAVZHCQYGLMGJ</b> and autokey gives <b>ZICVTWQNGKZEIIGASXSTSLVVWLA</b>.'))

# N11 Vernam
pb = '01001000'; kb = '10110010'; cb = format(int(pb, 2) ^ int(kb, 2), '08b'); assert cb == '11111010'
bx = tbl(['Bit position', '1', '2', '3', '4', '5', '6', '7', '8'],
  [('Plaintext (H)',) + tuple(pb), ('Key',) + tuple(kb), ('Ciphertext = P XOR K',) + tuple(cb), ('Ciphertext XOR K',) + tuple(format(int(cb, 2) ^ int(kb, 2), '08b'))])
otp = ''.join(ch(n(a)+n(b)) for a, b in zip('HELLO', 'XMCKL')); assert otp == 'EQNVZ'
add(card('N11', 'Vernam cipher and the one-time pad', '<span class="src s-comp">Question bank Q16 (part B)</span>',
 'Question bank · Q16 (Vernam) · 10 marks (worked)', '"…the Vigenère and Vernam cipher with an example for each." (Vernam part)',
 ['<ul><li>Plaintext H = 01001000 (ASCII). Key = 10110010.</li></ul>', 'The ciphertext, and the decryption.', '$$c_i = p_i \\oplus k_i \\qquad p_i = c_i \\oplus k_i$$<p>XOR: equal bits give 0, different bits give 1.</p>',
  '<p>Write the key under the plaintext, bit by bit.</p>', bx + '<p>The last row equals the plaintext, so the same operation decrypts.</p><p><b>One-time pad with letters (extra):</b> add letter numbers mod 26, key as long as the message and random: HELLO + XMCKL gives <b>EQNVZ</b> (H + X = 7 + 23 = 30 ≡ 4 = E). Subtract to decrypt.</p><p><b>Why it is unconditionally secure:</b> with a truly random key used once, every plaintext of the same length is equally likely for a given ciphertext. The practical problems are producing and distributing that much random key; reusing the key breaks it.</p>'],
 'Formula and definition 3 · example encryption 3 · decryption 2 · OTP and security comment 2 (10 marks).', 'Therefore H encrypts to <b>11111010</b> and decrypts back to <b>01001000 = H</b>.'))

# N12 row transposition + double
key12 = [4, 3, 1, 2, 5, 6, 7]
P12 = 'attackpostponeduntiltwoamxyz'
rows1, c1 = columnar(P12, key12); rows2, c2 = columnar(c1, key12)
assert c1 == 'TTNAAPTMTSUOAODWCOIXKNLYPETZ' and c2 == 'NSCYAUOPTTWLTMDNAOIEPAXTTOKZ' and columnar_dec(columnar_dec(c2, key12), key12) == P12.upper()
def gridt(rows, up=False):
    t = '<div class="tw"><table><tbody><tr><th>Key</th>' + ''.join('<th>%d</th>' % k for k in key12) + '</tr>'
    for i, r_ in enumerate(rows): t += '<tr><th>Row %d</th>' % (i+1) + ''.join('<td>%s</td>' % (c.upper() if up else c.lower()) for c in r_) + '</tr>'
    return t + '</tbody></table></div>'
def cols_read(rows):
    order = sorted(range(7), key=lambda i: key12[i])
    return ''.join('<li>Column labelled %d (grid column %d): <b>%s</b></li>' % (key12[i], i+1, ''.join(r_[i] for r_ in rows)) for i in order)
add(card('N12', 'Row transposition and double transposition (key 4312567)', '<span class="src s-comp">Question bank Q17</span> <span class="src s-sb">Stallings §3.4</span>',
 'Question bank · Q17 · 10 marks (worked)', '"Describe in detail the transposition techniques. Analyze how double transposition is difficult to cryptanalyze with an example."',
 ['<ul><li>Plaintext: attack postponed until two am (padded with xyz to 28 letters). Key: 4312567.</li></ul>', 'The ciphertext after one pass and after two passes.',
  '<p>Write the plaintext in rows under the key (7 columns). Read the column labelled 1, then 2, 3, … 7. For double transposition, repeat with the first ciphertext as the new plaintext.</p>',
  '<p>$28 / 7 = 4$ rows. Pass 1 grid:</p>' + gridt(rows1),
  '<p><b>Pass 1 columns in key order:</b></p><ol>' + cols_read(rows1) + '</ol><p>Ciphertext 1: <b>TTNA APTM TSUO AODW COIX KNLY PETZ</b>.</p><p><b>Pass 2</b> (the same key; ciphertext 1 written in rows):</p>' + gridt(rows2, True) + '<ol>' + cols_read(rows2) + '</ol><p>Ciphertext 2: <b>NSCY AUOP TTWL TMDN AOIE PAXT TOKZ</b>.</p>'
  '<p><b>Why double transposition is harder.</b> Number the plaintext positions 1 to 28. After pass 1 they appear as 03, 10, 17, 24, 04, 11, 18, 25, 02, 09, 16, 23, 01, … (a regular step of 7 can be seen). After pass 2: 17, 09, 05, 27, 24, 16, 12, 07, 10, 02, 22, 20, … no pattern. Digram and trigram tables no longer help; the attacker would have to search both key orders together. Letter frequencies do not change, so it still looks like a transposition, but that does not help him.</p>'
  '<p><b>Decryption:</b> undo pass 2 (cut the ciphertext into columns of 4 and refill the grid in key order), then undo pass 1 the same way. Script check: it gives back ATTACKPOSTPONEDUNTILTWOAMXYZ.</p>'],
 'Rail fence and row transposition theory 4 · pass 1 2 · pass 2 2 · analysis of double transposition 2 (10 marks).', 'Therefore pass 1 gives <b>TTNAAPTMTSUOAODWCOIXKNLYPETZ</b> and pass 2 gives <b>NSCYAUOPTTWLTMDNAOIEPAXTTOKZ</b>.'))

# ---------------- C3 ----------------
add('<div class="grp-h"><h3 id="nc3">C3 · Examples from your class notes</h3></div>')
M = pf_matrix('MONARCHY')
a_pairs = pf_pairs('MOSQUE'); b_pairs = pf_pairs('BALLOON')
assert playfair('MOSQUE', 'MONARCHY', show=False) == 'ONTSML' and playfair('BALLOON', 'MONARCHY', show=False) == 'IBSUPMNA'
add(card('N13', 'Playfair with MONARCHY: MOSQUE and BALLOON', '<span class="src s-notes">Class notes p.3–4</span> <span class="src s-sb">Stallings Fig 3.6</span>',
 'Class notes · Playfair examples (hw3, hw4)', '"Encrypt MOSQUE and BALLOON using the Playfair cipher with the keyword MONARCHY."',
 ['<ul><li>Keyword MONARCHY; plaintexts MOSQUE and BALLOON.</li></ul>', 'Both ciphertexts.', PF_RULE,
  '<p>Matrix (keyword in bold):</p>' + mat_table(M, key_bold(M, 'MONARCHY')) + '<p>MOSQUE → pairs <b>MO SQ UE</b>. BALLOON → the doubled LL would be one pair, so put X between: <b>BA LX LO ON</b>.</p>',
  '<p><b>MOSQUE</b></p>' + tbl(['Pair', 'Positions', 'Rule', 'Cipher'], pf_rows(a_pairs, M)) +
  '<div class="box warn"><span class="tag">Correction to your notes</span><p>Your notes show SQ → ST. S and Q are both in row 4 (L P Q S T). Each moves one place right: S → T and Q → S, so SQ → <b>TS</b> (not ST). Ciphertext = ON TS ML = <b>ONTSML</b>.</p></div>' +
  '<p><b>BALLOON</b></p>' + tbl(['Pair', 'Positions', 'Rule', 'Cipher'], pf_rows(b_pairs, M))],
 'Matrix 1 · pairs 1 · working 3 · answer 1 (per word).', 'Therefore MOSQUE → <b>ONTSML</b> and BALLOON → <b>IBSUPMNA</b>.'))

t14 = 'Hide the gold under the carpet'
M, pairs, ct, s4, s5 = playfair_steps(t14, 'NESOACADEMY', ' (the last single T gets X)')
assert ct == 'IKGDQKDPNRCVECOPQKNDOTVDRZ'
ya = playfair('YOUAREAWESOME', 'NESOACADEMY', show=False); assert ya == 'IYZNPOSZSOSYOV'
yp = pf_pairs('YOUAREAWESOME')
add(card('N14', 'Playfair with NESO ACADEMY: "Hide the gold under the carpet" and YOUAREAWESOME', '<span class="src s-notes">Class notes p.4–5</span>',
 'Class notes · Playfair examples (hw4, hw5)', '"Encrypt the plaintext message "Hide the gold under the carpet" using the keyword "Neso Academy"."',
 ['<ul><li>Keyword NESOACADEMY (NESO ACADEMY without the space). Plaintext: Hide the gold under the carpet (25 letters).</li></ul>', 'The ciphertext.', PF_RULE,
  s4, s5 + '<p><b>Second example from your notes:</b> YOUAREAWESOME with the same keyword. Pairs: <b>%s</b> (13 letters, so a final X is added). Same matrix: IY ZN PO SZ SO SY OV → <b>%s</b>.</p>' % (' '.join(yp), ya)],
 'Matrix 2 · pairs 1 · working 2 · answer 1.', 'Therefore "Hide the gold under the carpet" → <b>IKGDQKDPNRCVECOPQKNDOTVDRZ</b>; YOUAREAWESOME → <b>IYZNPOSZSOSYOV</b>.'))

M = pf_matrix('MONARCHY')
cpairs = ['GA', 'TL', 'MZ', 'CL', 'RQ', 'TX']
dec = playfair('GATLMZCLRQTX', 'MONARCHY', show=False, d=-1); assert dec == 'INSTRUMENTSZ'
assert playfair('GATLMZCLROTX', 'MONARCHY', show=False, d=-1) == 'INSTRUMEAMSZ'
add(card('N15', 'Playfair decryption: GATLMZCLRQTX with key MONARCHY', '<span class="src s-notes">Class notes p.5</span>',
 'Class notes · Playfair decryption (hw5)', '"Decrypt GATLMZCLROTX using the keyword MONARCHY." (in your notes the fifth pair is written like RO, but the working uses RQ)',
 ['<ul><li>Ciphertext GATLMZCLRQTX (12 letters), keyword MONARCHY.</li></ul>', 'The plaintext.',
  '<p>Decryption reverses encryption: <b>same row → letter to the left</b>; <b>same column → letter above</b>; <b>rectangle → swap the columns</b> (same as encryption). Then remove the X fillers.</p>',
  '<p>Matrix as in N13. Pairs: <b>GA TL MZ CL RQ TX</b>.</p>',
  tbl(['Pair', 'Positions', 'Rule', 'Plain'], pf_rows(cpairs, M, d=-1)) + '<p>Plaintext: IN ST RU ME NT SZ = INSTRUMENTSZ. The final Z is padding, so the word is <b>INSTRUMENTS</b>.</p>'
  '<div class="box warn"><span class="tag">Note on RO and RQ</span><p>If the fifth pair were really RO, both letters lie in row 1 (M O N A R), so the left-shift gives AM and the text would read INSTRUMEAMSZ, which is not a word. With RQ (R in row 1, Q in row 4, a rectangle) the result is NT. The working in your notes uses RQ, so the Q was written like an O in the question line.</p></div>'],
 'Matrix 1 · pairs 1 · rules and working 3 · plaintext 1.', 'Therefore the plaintext is <b>INSTRUMENTS</b> (INSTRUMENTSZ with padding Z).'))

open(OUT, 'w', encoding='utf-8').write('\n'.join(H) + '\n')
print('written', OUT, sum(len(h) for h in H))
