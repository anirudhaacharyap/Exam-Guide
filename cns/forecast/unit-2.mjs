// Unit 2 exam forecast: written by Claude from the Jan 2026 paper, the question bank and the slides. Not part of the student's guide.
// Maths: $inline$ and $$display$$ in KaTeX syntax. Text may use <b>, <i>, <sub>, <sup>.
export default {
  unit: 2,
  pattern: String.raw`<p>Unit 2 (symmetric and asymmetric key ciphers) carried 8 + 6 + 6 marks in the Jan 2026 paper, with an OR choice: Q3a and Q4a are 8-mark "illustrate with a diagram" theory questions (DES round, Feistel decryption), and Q3b, Q3c, Q4b and Q4c are 6-mark numericals (RSA, AES key expansion, Diffie–Hellman, AES State). The numericals always use small values, so expect the same methods with new numbers: RSA with different primes, Diffie–Hellman with a different $q$ (check the primitive root, or find $X$ from $Y$), AES key expansion with another key, and S-DES from the slides. For theory, the question bank repeats the Feistel network and DES round, the strength and design principles of DES, and the public-key set (six ingredients, encryption versus authentication). Questions 1 to 6 below are the Jan 2026 questions; 7 to 10 are the most likely question-bank theory questions; 11 to 15 are numericals with new values, all checked in <code>cns/tools/u2_calc.py</code>.</p>`,
  questions: [
    {
      q: String.raw`Illustrate the single round of DES with a neat diagram. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['PYQ Jan 2026 Q3a (8 marks)', 'Question bank Q2'],
      why: String.raw`It was asked in Jan 2026 and is question 2 of the question bank, so it is the most repeated theory question of the unit. Faculty marking is likely to be introduction 1 + equations 1 + diagram 2 + F calculation 3 + example or output 1.`,
      see: 'p26-3a',
      draw: String.raw`Two 32-bit boxes $L_{i-1}$ and $R_{i-1}$. $R_{i-1}$ goes down through "Expansion E (32 to 48)", an XOR circle with $K_i$ (48 bits) coming in from the side, "S-boxes S1 to S8 (48 to 32)", "Permutation P", then an XOR circle with $L_{i-1}$ to give $R_i$. $R_{i-1}$ also goes straight across to become $L_i$. Label all bit widths.`,
      points: [
        String.raw`<b>Definition.</b> DES is a Feistel block cipher with a 64-bit block, a 56-bit key and 16 identical rounds.`,
        String.raw`<b>Overall structure.</b> 64-bit plaintext, initial permutation IP, 16 rounds, 32-bit swap, inverse permutation IP<sup>-1</sup>, 64-bit ciphertext.`,
        String.raw`<b>Subkeys.</b> Each round $i$ uses its own 48-bit subkey $K_i$, produced from the 56-bit key by PC-1, left shifts of the two 28-bit halves, and PC-2.`,
        String.raw`<b>Round equations.</b> $$L_i = R_{i-1}, \qquad R_i = L_{i-1} \oplus F(R_{i-1}, K_i)$$ The left half is simply copied across; all the work is in $F$.`,
        String.raw`<b>Diagram.</b> Draw the figure described in the "draw" note above, with every box and arrow labelled with its bit width.`,
        String.raw`<b>Expansion E.</b> The 32-bit $R_{i-1}$ is expanded to 48 bits by reordering and repeating 16 bits. Repeated bits feed two S-boxes, which gives diffusion.`,
        String.raw`<b>Key mixing.</b> The 48 bits are XORed with the subkey $K_i$. This is the only place where the key enters the round.`,
        String.raw`<b>S-box substitution.</b> The 48 bits are split into eight 6-bit groups. Each S-box maps 6 bits to 4 bits: the outer two bits select the row (0 to 3) and the middle four bits select the column (0 to 15). The output is 32 bits.`,
        String.raw`<b>Why S-boxes matter.</b> They are the only nonlinear step and give confusion; without them DES would be a linear system that could be solved.`,
        String.raw`<b>Permutation P.</b> A fixed 32-bit permutation that spreads the output of each S-box over the inputs of several S-boxes in the next round (diffusion). So $F(R, K) = P(S(E(R) \oplus K))$.`,
        String.raw`<b>Output of the round.</b> $F$ is XORed with $L_{i-1}$ to give $R_i$, and the old $R_{i-1}$ becomes $L_i$.`,
        String.raw`<b>Example.</b> Textbook round 1: $R_0 = 3CF03C0F$, $K_1 = 1E030F03080D2930$, $F = E0D27245$, so $R_1 = 5A005A00 \oplus E0D27245 = BAD22845$.`
      ]
    },
    {
      q: String.raw`Using a diagram of the Feistel encryption and decryption process, show that the output of the first round of decryption equals a 32-bit swap of the input to the sixteenth round of encryption. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['PYQ Jan 2026 Q4a (8 marks)', 'Question bank Q1'],
      why: String.raw`It was asked in Jan 2026 as the OR choice of Q3a, and the Feistel network is question 1 of the bank. The proof is short and scores well if the two lines with $LD_1$ and $RD_1$ are written out.`,
      see: 'p26-4a',
      draw: String.raw`Two columns. Left "Encryption": $LE_0 \Vert RE_0$ down through rounds 1 to 16 with $K_1 \dots K_{16}$, then a "32-bit swap" to the ciphertext. Right "Decryption": ciphertext in, then a swap giving $LD_0 = RE_{16}$, $RD_0 = LE_{16}$, rounds 1 to 16 with $K_{16} \dots K_1$, then a swap to the plaintext. Each round box shows $F$ and the XOR.`,
      points: [
        String.raw`<b>Feistel round.</b> $L_i = R_{i-1}$ and $R_i = L_{i-1} \oplus F(R_{i-1}, K_i)$. The plaintext is split into halves $LE_0$ and $RE_0$.`,
        String.raw`<b>Encryption output.</b> After round 16 the halves are swapped, so the ciphertext is $RE_{16} \Vert LE_{16}$.`,
        String.raw`<b>Decryption method.</b> The same algorithm is used with the ciphertext as input and the subkeys in reverse order $K_{16}, K_{15}, \dots, K_1$.`,
        String.raw`<b>Diagram.</b> Draw the two columns described in the "draw" note above, side by side.`,
        String.raw`<b>Input of decryption.</b> $LD_0 = RE_{16}$ and $RD_0 = LE_{16}$. This is the encryption output of round 16, $LE_{16} \Vert RE_{16}$, with its halves swapped.`,
        String.raw`<b>Round 16 of encryption.</b> $LE_{16} = RE_{15}$ and $RE_{16} = LE_{15} \oplus F(RE_{15}, K_{16})$.`,
        String.raw`<b>Round 1 of decryption, left half.</b> $LD_1 = RD_0 = LE_{16} = RE_{15}$.`,
        String.raw`<b>Round 1 of decryption, right half.</b> $RD_1 = LD_0 \oplus F(RD_0, K_{16}) = RE_{16} \oplus F(LE_{16}, K_{16})$.`,
        String.raw`<b>Substitute.</b> $RD_1 = [LE_{15} \oplus F(RE_{15}, K_{16})] \oplus F(RE_{15}, K_{16})$, because $LE_{16} = RE_{15}$.`,
        String.raw`<b>Cancel.</b> Since $A \oplus B \oplus B = A$, $RD_1 = LE_{15}$.`,
        String.raw`<b>Conclusion.</b> $LD_1 \Vert RD_1 = RE_{15} \Vert LE_{15}$, which is the input of encryption round 16 ($LE_{15} \Vert RE_{15}$) with its halves swapped.`,
        String.raw`<b>General result.</b> The same step holds in every round, so after the final swap decryption returns the plaintext. $F$ need not be invertible, which is the strength of the Feistel design.`
      ]
    },
    {
      q: String.raw`In an RSA system user Ramesh uses the primes 3 and 11 and chooses $e = 7$. Compute the decryption key. What is the ciphertext for the plaintext 2? Decrypt the ciphertext. (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['PYQ Jan 2026 Q3b (6 marks)'],
      why: String.raw`Asked in Jan 2026. The question bank has three more RSA numericals (Q12 to Q14), so RSA is the most repeated numerical. Marks: formula 1 + substitution 2 + working 2 + answer 1.`,
      see: 'N1',
      steps: [
        String.raw`<b>Formula.</b> $n = pq$, $\phi(n) = (p-1)(q-1)$, $de \equiv 1 \pmod{\phi(n)}$, $C = M^e \bmod n$, $M = C^d \bmod n$.`,
        String.raw`<b>Substitute.</b> $n = 3 \times 11 = 33$, $\phi(n) = 2 \times 10 = 20$, $\gcd(7, 20) = 1$.`,
        String.raw`<b>Find $d$.</b> $7d \equiv 1 \pmod{20}$. Trying $d = 3$: $7 \times 3 = 21 = 20 + 1$ ✓. So $d = 3$.`,
        String.raw`<b>Encrypt.</b> $C = 2^7 \bmod 33 = 128 \bmod 33$. $33 \times 3 = 99$, $128 - 99 = 29$, so $C = 29$.`,
        String.raw`<b>Decrypt.</b> $M = 29^3 \bmod 33$. $29 \equiv -4$, so $29^3 \equiv -64 \equiv -64 + 66 = 2$. So $M = 2$ ✓.`
      ],
      answer: String.raw`Therefore $d = 3$ (private key $\{3, 33\}$), $C = 29$, and decryption gives back $M = 2$.`
    },
    {
      q: String.raw`Consider a Diffie–Hellman scheme with $q = 11$ and primitive root $\alpha = 2$. (i) If A's public key is $Y_A = 9$, what is $X_A$? (ii) If B's public key is $Y_B = 3$, what is $X_B$? (iii) What is the shared secret key? (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['PYQ Jan 2026 Q4b (6 marks)', 'Question bank Q16'],
      why: String.raw`Asked in Jan 2026, and question 16 of the bank is nearly the same. Diffie–Hellman numericals reappear in the slides and in handwritten notes with $q = 7, 11, 23, 353$.`,
      see: 'N7',
      steps: [
        String.raw`<b>Formula.</b> $Y = \alpha^X \bmod q$ and $K = (Y_B)^{X_A} \bmod q = (Y_A)^{X_B} \bmod q$.`,
        String.raw`<b>Powers of 2 mod 11.</b> $2^1 = 2$, $2^2 = 4$, $2^3 = 8$, $2^4 = 16 \equiv 5$, $2^5 \equiv 10$, $2^6 \equiv 20 \equiv 9$, $2^7 \equiv 18 \equiv 7$, $2^8 \equiv 14 \equiv 3$, $2^9 \equiv 6$, $2^{10} \equiv 12 \equiv 1$.`,
        String.raw`<b>$X_A$.</b> $2^{X_A} \equiv 9$ gives $X_A = 6$.`,
        String.raw`<b>$X_B$.</b> $2^{X_B} \equiv 3$ gives $X_B = 8$.`,
        String.raw`<b>Shared key.</b> $K = (Y_B)^{X_A} = 3^6 \bmod 11$. $3^2 = 9$, $3^3 = 27 \equiv 5$, $3^6 = 5^2 = 25 \equiv 3$. Check: $(Y_A)^{X_B} = 9^8 \bmod 11$: $9^2 = 81 \equiv 4$, $9^4 \equiv 16 \equiv 5$, $9^8 \equiv 25 \equiv 3$ ✓.`
      ],
      answer: String.raw`Therefore $X_A = 6$, $X_B = 8$ and the shared secret key $K = 3$.`
    },
    {
      q: String.raw`Outline the key expansion algorithm of AES. For a 128-bit key of all zeros, calculate $W(4)$, $W(5)$, $W(6)$ and $W(7)$. [$Rcon[1] = 01$ and the word after SubWord is $63\,63\,63\,63$.] (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['PYQ Jan 2026 Q3c (6 marks)'],
      why: String.raw`Asked in Jan 2026. AES key expansion is the standard small AES calculation: it needs no S-box table when the hint is given. A different key (such as 2B7E1516 ...) is a close variant.`,
      see: 'N16',
      steps: [
        String.raw`<b>Algorithm outline.</b> The key gives $W(0)$ to $W(3)$. For $i \ge 4$: if $i \bmod 4 = 0$ then $W(i) = W(i-4) \oplus g(W(i-1))$ where $g$ = RotWord, SubWord, XOR $Rcon[i/4]$; otherwise $W(i) = W(i-4) \oplus W(i-1)$.`,
        String.raw`<b>$g(W(3))$.</b> $W(3) = 00\,00\,00\,00$. RotWord gives $00\,00\,00\,00$. SubWord gives $63\,63\,63\,63$. XOR $Rcon[1] = 01\,00\,00\,00$ gives $62\,63\,63\,63$.`,
        String.raw`<b>$W(4)$.</b> $W(0) \oplus g(W(3)) = 00\,00\,00\,00 \oplus 62\,63\,63\,63 = 62\,63\,63\,63$.`,
        String.raw`<b>$W(5)$.</b> $W(1) \oplus W(4) = 62\,63\,63\,63$.`,
        String.raw`<b>$W(6)$ and $W(7)$.</b> $W(6) = W(2) \oplus W(5) = 62\,63\,63\,63$ and $W(7) = W(3) \oplus W(6) = 62\,63\,63\,63$.`
      ],
      answer: String.raw`Therefore $W(4) = W(5) = W(6) = W(7) = 62\,63\,63\,63$.`
    },
    {
      q: String.raw`For AES-128 with plaintext $00\,01\,02\,\dots\,0F$ and key $01\,01\,\dots\,01$: (I) show the State matrices of the plaintext and the key, (II) the State after the initial AddRoundKey, (III) the State after ShiftRows. (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['PYQ Jan 2026 Q4c (6 marks)', 'Slides U2 problem 5.4'],
      why: String.raw`Asked in Jan 2026. The question skips SubBytes, which the slide version includes, so answer the literal version and add the SubBytes remark. Marks: 2 + 2 + 2.`,
      see: 'N17',
      steps: [
        String.raw`<b>Rule.</b> The State is filled column by column: $s_{r,c} = in_{r+4c}$. AddRoundKey is a byte-wise XOR. ShiftRows rotates row $r$ left by $r$.`,
        String.raw`<b>I. Plaintext State.</b> Rows: $00\,04\,08\,0C$ / $01\,05\,09\,0D$ / $02\,06\,0A\,0E$ / $03\,07\,0B\,0F$. Key State: every byte $01$.`,
        String.raw`<b>II. After AddRoundKey.</b> Each byte XOR $01$: rows $01\,05\,09\,0D$ / $00\,04\,08\,0C$ / $03\,07\,0B\,0F$ / $02\,06\,0A\,0E$.`,
        String.raw`<b>III. After ShiftRows (as asked).</b> Row 0 unchanged; row 1 left by 1: $04\,08\,0C\,00$; row 2 left by 2: $0B\,0F\,03\,07$; row 3 left by 3: $0E\,02\,06\,0A$.`,
        String.raw`<b>Remark.</b> In a real round SubBytes comes first. With SubBytes the State after ShiftRows is rows $7C\,6B\,01\,D7$ / $F2\,30\,FE\,63$ / $2B\,76\,7B\,C5$ / $AB\,77\,6F\,67$. Quote both.`
      ],
      answer: String.raw`Therefore after AddRoundKey the rows are $01\,05\,09\,0D$ / $00\,04\,08\,0C$ / $03\,07\,0B\,0F$ / $02\,06\,0A\,0E$, and after ShiftRows $01\,05\,09\,0D$ / $04\,08\,0C\,00$ / $0B\,0F\,03\,07$ / $0E\,02\,06\,0A$.`
    },
    {
      q: String.raw`With neat diagrams, differentiate encryption and authentication in public-key cryptography. (10 marks)`,
      marks: '8 or 10',
      type: 'theory',
      from: ['Question bank Q8', 'Question bank Q10'],
      why: String.raw`Questions 8 and 10 of the bank both ask for the two uses of the key pair, and the diagrams are easy marks. The Jan 2026 paper had no public-key theory, so it is due. Marks: confidentiality 3 + authentication 3 + comparison 3 + both 1.`,
      see: 'qb-8',
      draw: String.raw`Figure 1 (confidentiality): A box "Encrypt with $PU_b$" to a channel to B box "Decrypt with $PR_b$", with $X$ in and out and $Y$ on the channel. Figure 2 (authentication): the same but encrypt with $PR_a$ and decrypt with $PU_a$. Label every key.`,
      points: [
        String.raw`<b>Key pair.</b> Each user has a public key $PU$ (published) and a private key $PR$ (secret); what one key encrypts the other decrypts.`,
        String.raw`<b>Encryption (confidentiality).</b> A encrypts $X$ with B's public key: $Y = E(PU_b, X)$.`,
        String.raw`<b>Decryption by B.</b> B recovers $X = D(PR_b, Y)$. Only B has $PR_b$, so only B can read the message.`,
        String.raw`<b>Limitation of encryption.</b> Anyone knows $PU_b$, so B cannot tell who sent the message: no authentication.`,
        String.raw`<b>Authentication.</b> A encrypts with its own private key: $Y = E(PR_a, X)$.`,
        String.raw`<b>Verification.</b> Anyone decrypts $X = D(PU_a, Y)$ with A's public key. Only A could have produced $Y$.`,
        String.raw`<b>What it gives.</b> Source authentication, integrity (any change breaks the decryption) and nonrepudiation: a digital signature.`,
        String.raw`<b>Limitation of authentication.</b> Everyone has $PU_a$, so there is no confidentiality.`,
        String.raw`<b>Diagrams.</b> Draw the two figures described in the "draw" note above.`,
        String.raw`<b>Comparison.</b> Encryption: receiver's public key to encrypt, receiver's private key to decrypt, only the receiver can read. Authentication: sender's private key to encrypt, sender's public key to decrypt, anyone can read.`,
        String.raw`<b>Both together.</b> $Z = E(PR_a, X)$ then $Y = E(PU_b, Z)$. B computes $Z = D(PR_b, Y)$ then $X = D(PU_a, Z)$.`,
        String.raw`<b>Practical note.</b> Public-key operations are slow, so in practice only a hash is signed, and a symmetric session key is encrypted instead of the whole message.`
      ]
    },
    {
      q: String.raw`Describe and analyze what parameters govern the strength of DES. (10 marks)`,
      marks: '8 or 10',
      type: 'theory',
      from: ['Question bank Q4', 'Slides U2 (strength of DES)'],
      why: String.raw`This is a bank "analyze" question, which is the style of the 8-mark theory part. The slides give three headings, which map cleanly to marks.`,
      see: 'qb-4',
      points: [
        String.raw`<b>Introduction.</b> Concerns about the strength of DES fall into three areas: the use of a 56-bit key, the nature of the algorithm, and timing attacks.`,
        String.raw`<b>Key size.</b> $2^{56} \approx 7.2 \times 10^{16}$ possible keys. The key length is the most serious weakness.`,
        String.raw`<b>Brute-force time.</b> On average half the keys are tried, $2^{55}$. At one encryption per microsecond this takes about 1142 years; at $10^6$ encryptions per microsecond it takes about 10 hours.`,
        String.raw`<b>Real attacks.</b> Special-purpose hardware and parallel machines have broken DES in days or hours, so 56 bits is no longer safe.`,
        String.raw`<b>Recognising the plaintext.</b> A brute-force attack needs a way to recognise the correct plaintext: easy for English text, harder for compressed or binary data.`,
        String.raw`<b>Nature of the algorithm.</b> Attention centres on the S-boxes, because the rest of DES is linear.`,
        String.raw`<b>Hidden weakness.</b> The design criteria for the S-boxes were not public, so a trap door was suspected. Some regularities have been found but no fatal weakness.`,
        String.raw`<b>Differential and linear cryptanalysis.</b> The S-boxes and 16 rounds resist differential cryptanalysis; with fewer rounds the attack would beat brute force.`,
        String.raw`<b>Timing attacks.</b> They use the fact that encryption or decryption time depends slightly on the data and key. DES appears resistant but implementations must be careful.`,
        String.raw`<b>Avalanche.</b> A one-bit change spreads to about half of the output bits after a few rounds, which helps DES resist statistical attacks.`,
        String.raw`<b>Other parameters.</b> Block size of 64 bits, number of rounds (16) and the key schedule also affect strength.`,
        String.raw`<b>Conclusion.</b> The short key is the main reason DES was replaced by Triple DES and AES (128, 192 or 256-bit keys).`
      ]
    },
    {
      q: String.raw`With a neat diagram, describe the six ingredients of public-key cryptography. (10 marks)`,
      marks: '8 or 10',
      type: 'theory',
      from: ['Question bank Q7', 'Question bank Q9'],
      why: String.raw`Question 7 of the bank, and it also supplies the base for Q9 (conventional versus public-key). The diagram and the six named parts make it easy to mark.`,
      see: 'qb-7',
      draw: String.raw`Bob's plaintext $X$, an "Encryption algorithm" box fed by Alice's public key $PU_a$ from a "Public-key ring", the ciphertext $Y$ on the channel, then a "Decryption algorithm" box fed by Alice's private key $PR_a$, and the plaintext $X$ out. Label the six ingredients.`,
      points: [
        String.raw`<b>Background.</b> Public-key cryptography uses a pair of related keys, one to encrypt and one to decrypt. It solves key distribution and allows digital signatures.`,
        String.raw`<b>Diagram.</b> Draw the figure described in the "draw" note above.`,
        String.raw`<b>Ingredient 1: plaintext.</b> The readable message that is the input of the algorithm.`,
        String.raw`<b>Ingredient 2: encryption algorithm.</b> Performs transformations on the plaintext.`,
        String.raw`<b>Ingredient 3: public key.</b> One key of the pair, published for everyone to use.`,
        String.raw`<b>Ingredient 4: private key.</b> The other key of the pair, known only to its owner.`,
        String.raw`<b>Ingredient 5: ciphertext.</b> The scrambled message, which depends on the plaintext and on the key used.`,
        String.raw`<b>Ingredient 6: decryption algorithm.</b> Takes the ciphertext and the matching key and recovers the plaintext.`,
        String.raw`<b>Steps.</b> Each user generates a key pair, publishes the public key and keeps the private key secret. Bob encrypts with Alice's public key and Alice decrypts with her private key.`,
        String.raw`<b>Key point.</b> Private keys are never distributed, so as long as a user keeps the private key secret the incoming communication is secure.`,
        String.raw`<b>Requirements.</b> Key pairs are easy to generate, encryption and decryption are easy, and it is infeasible to find the private key from the public key. A trap-door one-way function provides this.`,
        String.raw`<b>Examples.</b> RSA (factoring), Diffie–Hellman (discrete logarithm), elliptic-curve cryptography.`
      ]
    },
    {
      q: String.raw`Describe the classical Feistel network with a neat diagram, and list its design parameters. (10 marks)`,
      marks: '8 or 10',
      type: 'theory',
      from: ['Question bank Q1', 'Question bank Q5'],
      why: String.raw`Question 1 of the bank; the design parameters are also the starting point of Q5 (design principles). If Q4a is not chosen in the paper, this is the Feistel alternative.`,
      see: 'qb-1',
      draw: String.raw`The encryption column of the Feistel figure: $L_0 \Vert R_0$ at the top, $n$ identical rounds each with $F$, key $K_i$, an XOR and a crossing of the halves, then a final swap to the ciphertext.`,
      points: [
        String.raw`<b>Ideal block cipher.</b> An $n$-bit block cipher can use any of the $2^n!$ reversible substitutions, but its key is a table of $n \times 2^n$ bits: impractical for $n = 64$.`,
        String.raw`<b>Feistel's idea.</b> Approximate the ideal cipher with a product cipher: alternate substitution and permutation, as in Shannon's confusion and diffusion.`,
        String.raw`<b>Confusion and diffusion.</b> Confusion makes the key–ciphertext relation complex (substitution); diffusion spreads plaintext statistics over the ciphertext (permutation).`,
        String.raw`<b>Structure.</b> The block is split into halves $L_0$ and $R_0$ and passes through $n$ rounds, each with its own subkey $K_i$.`,
        String.raw`<b>Round equations.</b> $L_i = R_{i-1}$ and $R_i = L_{i-1} \oplus F(R_{i-1}, K_i)$.`,
        String.raw`<b>Diagram.</b> Draw the figure described in the "draw" note above.`,
        String.raw`<b>Parameters: block size.</b> Larger blocks give more security but slow the cipher (64 or 128 bits).`,
        String.raw`<b>Parameters: key size and rounds.</b> Larger keys are more secure; 16 rounds is typical, since one round alone is weak.`,
        String.raw`<b>Parameters: subkey generation and F.</b> A complex key schedule and round function make cryptanalysis harder.`,
        String.raw`<b>Other.</b> Fast software encryption and ease of analysis.`,
        String.raw`<b>Decryption.</b> The same algorithm with the subkeys in reverse order $K_n, \dots, K_1$.`,
        String.raw`<b>Proof idea.</b> The decryption round gives $LD_1 \Vert RD_1 = RE_{15} \Vert LE_{15}$, since $A \oplus B \oplus B = A$; so $F$ need not be invertible.`
      ]
    },
    {
      q: String.raw`Using RSA, take $p = 7$, $q = 11$ and $e = 13$. Find the private key $d$, encrypt $M = 8$ and decrypt the result. (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['Question bank Q12 to Q14 (variant with new values)', 'PYQ Jan 2026 Q3b (variant)'],
      why: String.raw`RSA appeared in Jan 2026 and in three question-bank numericals, each with new primes, so a fresh set of primes is the likeliest form. This one needs the extended Euclid algorithm and a repeated-squaring table.`,
      see: 'p2-q3',
      steps: [
        String.raw`<b>Formula.</b> $n = pq$, $\phi(n) = (p-1)(q-1)$, $de \equiv 1 \pmod{\phi}$, $C = M^e \bmod n$, $M = C^d \bmod n$.`,
        String.raw`<b>Substitute.</b> $n = 77$, $\phi(n) = 6 \times 10 = 60$, $\gcd(13, 60) = 1$.`,
        String.raw`<b>Find $d$ (extended Euclid).</b> $60 = 4 \times 13 + 8$; $13 = 1 \times 8 + 5$; $8 = 1 \times 5 + 3$; $5 = 1 \times 3 + 2$; $3 = 1 \times 2 + 1$. Back-substituting gives $13 \times (-23) + 60 \times 5 = 1$, so $d = -23 + 60 = 37$. Check: $37 \times 13 = 481 = 8 \times 60 + 1$ ✓.`,
        String.raw`<b>Encrypt.</b> $8^{13} \bmod 77$ with $13 = 1101_2$: $8^2 = 64$; $8^4 = 4096 \equiv 4096 - 53 \times 77 = 15$; $8^8 \equiv 225 \equiv 71$; so $8^{13} = 8^8 \cdot 8^4 \cdot 8 \equiv 71 \times 15 \times 8$. $71 \times 15 = 1065 \equiv 1065 - 13 \times 77 = 64$; $64 \times 8 = 512 \equiv 512 - 6 \times 77 = 50$. So $C = 50$.`,
        String.raw`<b>Decrypt.</b> $50^{37} \bmod 77$ by square-and-multiply (verified in the script) gives $M = 8$ ✓.`
      ],
      answer: String.raw`Therefore $n = 77$, $\phi(n) = 60$, $d = 37$ (private key $\{37, 77\}$), $C = 50$, and decryption returns $M = 8$.`
    },
    {
      q: String.raw`Users A and B use the Diffie–Hellman technique with $q = 19$ and primitive root $\alpha = 2$. If $X_A = 5$ and $X_B = 7$, find $Y_A$, $Y_B$ and the shared secret key. (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['Question bank Q15 (variant with new values)', 'Slides U2 (DH example)'],
      why: String.raw`Question 15 of the bank has this exact form (find $Y_A$, $Y_B$, $K$) with $q = 71$; the examiner is likely to change $q$.`,
      see: 'p2-q6',
      steps: [
        String.raw`<b>Formula.</b> $Y_A = \alpha^{X_A} \bmod q$, $Y_B = \alpha^{X_B} \bmod q$, $K = (Y_B)^{X_A} \bmod q$.`,
        String.raw`<b>$Y_A$.</b> $2^5 = 32 = 19 + 13$, so $Y_A = 13$.`,
        String.raw`<b>$Y_B$.</b> $2^7 = 128 = 6 \times 19 + 14$, so $Y_B = 14$.`,
        String.raw`<b>$K$ by A.</b> $14^2 = 196 \equiv 6$; $14^4 \equiv 36 \equiv 17$; $14^5 \equiv 17 \times 14 = 238 \equiv 10$.`,
        String.raw`<b>Check by B.</b> $13^7 \bmod 19$: $13^2 = 169 \equiv 17$; $13^4 \equiv 289 \equiv 4$; $13^7 = 13^4 \cdot 13^2 \cdot 13 \equiv 4 \times 17 \times 13 = 884 \equiv 10$ ✓.`
      ],
      answer: String.raw`Therefore $Y_A = 13$, $Y_B = 14$ and the shared secret key $K = 10$.`
    },
    {
      q: String.raw`In a Diffie–Hellman scheme with $q = 13$ and $\alpha = 2$, $Y_A = 3$ and $Y_B = 7$. Show that 2 is a primitive root of 13, find $X_A$, $X_B$ and the shared key. (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['PYQ Jan 2026 Q4b (variant)', 'Question bank Q16 (variant)'],
      why: String.raw`Both the Jan 2026 question and bank Q16 ask for $X$ from $Y$, and Q16 also asks to show that 2 is a primitive root. This combines both.`,
      see: 'p2-q7',
      steps: [
        String.raw`<b>Formula.</b> $Y = \alpha^X \bmod q$ (discrete logarithm); $K = (Y_B)^{X_A} \bmod q$.`,
        String.raw`<b>Primitive root.</b> Powers of 2 mod 13: $2, 4, 8, 3, 6, 12, 11, 9, 5, 10, 7, 1$. All twelve values 1 to 12 appear once, so 2 is a primitive root.`,
        String.raw`<b>$X_A$.</b> $2^4 = 16 \equiv 3$, so $X_A = 4$.`,
        String.raw`<b>$X_B$.</b> $2^{11} \equiv 7$ (the 11th power in the list), so $X_B = 11$.`,
        String.raw`<b>$K$.</b> $K = 7^4 \bmod 13$: $7^2 = 49 \equiv 10$, $7^4 \equiv 100 \equiv 9$. Check: $3^{11} \bmod 13$, with $3^3 = 27 \equiv 1$, gives $3^9 \cdot 3^2 \equiv 9$ ✓.`
      ],
      answer: String.raw`Therefore 2 is a primitive root of 13, $X_A = 4$, $X_B = 11$ and the shared secret key $K = 9$.`
    },
    {
      q: String.raw`Using S-DES with the key $1100011110$, find the subkeys $K_1$ and $K_2$ and encrypt the plaintext $01101011$. (8 marks)`,
      marks: '6 or 8',
      type: 'numerical',
      from: ['Slides U2 problems 1 and 2 (variant with a new key)'],
      why: String.raw`The slides give two S-DES problems (key generation, and encryption of $10100101$ with the key $0010010111$), which the instructor is likely to repeat with new bits. Both need the P10, P8, IP, E/P, P4 tables, which are given in the question.`,
      see: 'p2-q9',
      steps: [
        String.raw`<b>Formula.</b> $K_1 = P8(LS_1(P10(K)))$, $K_2 = P8(LS_2(LS_1(P10(K))))$ and $C = IP^{-1}(f_{K_2}(SW(f_{K_1}(IP(P)))))$.`,
        String.raw`<b>P10 and halves.</b> $P10(1100011110) = 0011001111$, so $L = 00110$ and $R = 01111$.`,
        String.raw`<b>$K_1$.</b> LS-1 gives $01100$ and $11110$; P8 gives $K_1 = 11101001$.`,
        String.raw`<b>$K_2$.</b> LS-2 of those halves gives $10001$ and $11011$; P8 gives $K_2 = 10100111$.`,
        String.raw`<b>Encrypt.</b> IP, then $f_{K_1}$ (E/P, XOR $K_1$, S0 and S1, P4, XOR with L), SW, $f_{K_2}$, IP<sup>-1</sup>; the intermediate values are tabulated in the guide.`
      ],
      answer: String.raw`Therefore $K_1 = 11101001$, $K_2 = 10100111$ and the ciphertext is $10000001$ (decrypting returns $01101011$).`
    },
    {
      q: String.raw`AES-128 uses the key $2B7E1516\ 28AED2A6\ ABF71588\ 09CF4F3C$. Calculate $W(4)$, $W(5)$, $W(6)$ and $W(7)$. (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['PYQ Jan 2026 Q3c (variant with a new key)'],
      why: String.raw`The Jan 2026 question used the all-zero key and gave the SubWord value as a hint. A different key needs the real S-box lookups, so expect the hint or the S-box table to be supplied; this is the textbook (FIPS-197) key.`,
      see: 'p2-q11',
      steps: [
        String.raw`<b>Formula.</b> $W(4) = W(0) \oplus g(W(3))$; $W(i) = W(i-4) \oplus W(i-1)$ for $i = 5, 6, 7$; $g$ = RotWord, SubWord, XOR $Rcon[1]$.`,
        String.raw`<b>RotWord.</b> $W(3) = 09\,CF\,4F\,3C$ becomes $CF\,4F\,3C\,09$.`,
        String.raw`<b>SubWord.</b> S-box: $CF \to 8A$, $4F \to 84$, $3C \to EB$, $09 \to 01$, giving $8A\,84\,EB\,01$.`,
        String.raw`<b>XOR Rcon.</b> $8A\,84\,EB\,01 \oplus 01\,00\,00\,00 = 8B\,84\,EB\,01$.`,
        String.raw`<b>Words.</b> $W(4) = 2B\,7E\,15\,16 \oplus 8B\,84\,EB\,01 = A0\,FA\,FE\,17$. $W(5) = 28\,AE\,D2\,A6 \oplus A0\,FA\,FE\,17 = 88\,54\,2C\,B1$. $W(6) = AB\,F7\,15\,88 \oplus 88\,54\,2C\,B1 = 23\,A3\,39\,39$. $W(7) = 09\,CF\,4F\,3C \oplus 23\,A3\,39\,39 = 2A\,6C\,76\,05$.`
      ],
      answer: String.raw`Therefore $W(4) = A0\,FA\,FE\,17$, $W(5) = 88\,54\,2C\,B1$, $W(6) = 23\,A3\,39\,39$, $W(7) = 2A\,6C\,76\,05$.`
    }
  ]
};
