// Unit 4 exam forecast (Cryptography and Network Security, 22AMG73): written by Claude from the Jan 2026 paper and the Unit 4 question bank. Not part of the student's guide.
// Maths: $inline$ and $$display$$ in KaTeX syntax. Text may use <b>, <i>, <sub>, <sup>.
export default {
  unit: 4,
  pattern: String.raw`<p>Unit 4 (transport-level and wireless network security) is examined as <b>8 + 12 marks</b> with an OR choice: Jan 2026 Q7a (8) mobile device security architecture and Q7b (12) the SSH protocol stack, or Q8a (8) the SSL Record Protocol and Q8b (12) the IEEE 802.11i phases of operation. The 12-mark part is an "Illustrate and analyze" or "Analyze" question that needs a <b>neat diagram</b> and 5 to 7 parts. The 8-mark part is an "Interpret" or "Illustrate" theory answer, again with a diagram. The paper had <b>no numerical</b> in this unit, and the question bank has none either, so the three numerical entries below (questions 13 to 15) are size-and-counting exercises I wrote, to be treated as low-probability practice. The bank has 22 questions grouped as: web security (QB 1 to 3), SSL (QB 4 to 8), TLS (QB 5, 9), HTTP vs HTTPS (QB 10), SSH (QB 11 to 14), wireless and mobile security (QB 15 to 18) and IEEE 802.11 / 802.11i (QB 19 to 22). Questions 1 to 4 are the Jan 2026 questions; 5 to 12 are the most likely other bank questions and variants; 13 to 15 are numericals.</p>`,
  questions: [
    {
      q: String.raw`Analyze the IEEE 802.11i security architecture and its phases of operation. Explain the role of each phase in authentication, key management and encryption, and show how they work together. Include a clear diagram. (12 marks)`,
      marks: '12',
      type: 'theory',
      from: ['PYQ Jan 2026 Q8b', 'QB 21', 'Internals bank Q10'],
      why: String.raw`This is the Jan 2026 12-mark question for the Q8 choice, and the same "analyze the phases of 802.11i with a neat diagram" appears twice in the banks. It needs a diagram plus 5 to 7 parts, so it is the single most predictable long answer.`,
      see: 'p26-8b',
      draw: String.raw`Three vertical lifelines STA, AP, AS. Five horizontal bands: Phase 1 Discovery (Probe request/response, open system authentication, association), Phase 2 Authentication (EAP request/response, RADIUS Access-Request/Challenge/Accept, EAP-Success), Phase 3 Key management (4-way handshake, group key handshake), Phase 4 Protected data transfer (TKIP/CCMP), Phase 5 Connection termination. Label every arrow.`,
      points: [
        String.raw`<b>Architecture.</b> 802.11i is the Robust Security Network (RSN), the standard behind WPA2. Services: authentication, access control, and privacy with message integrity. It secures only the STA to AP link.`,
        String.raw`<b>Actors.</b> Station (STA, the supplicant), access point (AP, the authenticator) and authentication server (AS, usually RADIUS).`,
        String.raw`<b>Phase 1 Discovery.</b> The AP advertises its security policy in Beacons and Probe Responses (RSN information element). The STA picks an AP, does open system authentication (no security), then an Association Request naming one AKM suite, one pairwise cipher suite and one group cipher suite.`,
        String.raw`<b>Cipher suites in discovery.</b> WEP (40 or 104 bit), TKIP, CCMP or vendor-specific. AKM suites: IEEE 802.1X, pre-shared key, vendor-specific.`,
        String.raw`<b>Phase 2 Authentication.</b> IEEE 802.1X with EAP. The controlled port is blocked, the uncontrolled port carries EAP only. STA and AS authenticate each other.`,
        String.raw`<b>EAP exchange.</b> EAP-Request/Identity, EAP-Response/Identity as RADIUS Access-Request, Access-Challenge, EAP-Response, Access-Accept, EAP-Success. EAPOL STA to AP; RADIUS AP to AS.`,
        String.raw`<b>Result of phase 2.</b> The AS creates the master session key (MSK, the AAA key) and delivers it. Role: authentication.`,
        String.raw`<b>Phase 3 Key management.</b> PMK = PSK or truncated MSK (256 bits). The 4-way handshake derives the PTK (KCK + KEK + TK) from the PMK, both MAC addresses and ANonce and SNonce; the group key handshake distributes the GTK. Role: key management.`,
        String.raw`<b>Phase 4 Protected data transfer.</b> TKIP (RC4 + Michael MIC) or CCMP (AES-CTR + CBC-MAC) protect frames between STA and AP only, not end to end. Role: encryption and integrity.`,
        String.raw`<b>Phase 5 Termination.</b> AP and STA tear down the secure connection, delete keys and return to the original state; the controlled port is blocked again.`,
        String.raw`<b>Working together.</b> Discovery fixes the policy, authentication creates trust and the master key, key management makes fresh session keys, the data phase uses them. Failure in one phase stops the next.`,
        String.raw`<b>Diagram and conclusion.</b> Draw the five-phase figure with STA, AP, AS and label every message; conclude that the layered phases give mutual authentication, unique per-session keys and protected frames.`
      ]
    },
    {
      q: String.raw`Illustrate and analyze how the different layers of the SSH protocol stack interact with each other to ensure secure, reliable and confidential communication over a network. (12 marks)`,
      marks: '12',
      type: 'theory',
      from: ['PYQ Jan 2026 Q7b', 'QB 11'],
      why: String.raw`This is the Jan 2026 12-mark question for the Q7 choice. QB 11 asks for the same SSH stack diagram, and QB 12 to 14 are the details of each layer, so the stack plus interaction is the core of the SSH topic.`,
      see: 'p26-7b',
      draw: String.raw`TCP at the bottom, the SSH Transport Layer Protocol above it, and the User Authentication Protocol and the Connection Protocol side by side on top. Beside each box write its role. Add arrows showing the order of use: transport first, then user authentication, then connection channels.`,
      points: [
        String.raw`<b>What SSH is.</b> A protocol for secure remote login, file transfer and X tunnelling; SSH2 fixes the flaws of SSH1.`,
        String.raw`<b>Stack.</b> Three protocols on TCP: Transport Layer, User Authentication, Connection.`,
        String.raw`<b>TCP.</b> Reliable, in-order byte stream under SSH; SSH adds security on top.`,
        String.raw`<b>Transport layer services.</b> Server authentication (host key), confidentiality (encryption), integrity (MAC), forward secrecy, optional compression.`,
        String.raw`<b>Transport layer steps.</b> Identification strings, KEXINIT algorithm negotiation, Diffie-Hellman key exchange, NEWKEYS, SERVICE_REQUEST.`,
        String.raw`<b>Packet protection.</b> Packet length, padding length, payload, random padding, MAC over sequence number and packet; encrypted after the MAC; keys $HASH(K \Vert H \Vert X \Vert session\_id)$, $X = A \ldots F$.`,
        String.raw`<b>User Authentication Protocol.</b> Authenticates the client to the server using publickey, password or hostbased methods; messages USERAUTH_REQUEST, FAILURE, SUCCESS.`,
        String.raw`<b>Why it relies on transport.</b> It runs inside the encrypted tunnel, so a password is never exposed in clear text.`,
        String.raw`<b>Connection Protocol.</b> Multiplexes logical channels (session, x11, forwarded-tcpip, direct-tcpip) over one connection with window flow control; OPEN, CONFIRMATION, DATA, CLOSE; also port forwarding.`,
        String.raw`<b>Interaction.</b> TCP gives reliability; transport gives server authentication, confidentiality and integrity; user authentication proves the user over that channel; then channels are opened, every message being a payload of an encrypted and MACed transport packet.`,
        String.raw`<b>Analysis.</b> Each layer depends on the one below and adds one service: server authentication, user authentication, multiplexing. Compromise of a later key does not affect earlier sessions (forward secrecy).`,
        String.raw`<b>Conclusion.</b> Reliable (TCP), confidential and integrity-protected (transport), authenticated (host key and user) and efficient (many channels over one connection).`
      ]
    },
    {
      q: String.raw`Illustrate the main operations of the SSL Record Protocol and show how each operation helps maintain secure communication between parties. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['PYQ Jan 2026 Q8a', 'QB 7', 'Internals bank Q5'],
      why: String.raw`This is the Jan 2026 8-mark question for the Q8 choice and appears in both banks. The faculty's scheme is a diagram, the five operations and the MAC formula.`,
      see: 'p26-8a',
      draw: String.raw`A left-to-right chain: Application data, Fragment, Compress, Add MAC, Encrypt, Append SSL record header. Under each box show how the data changes (fragments of at most $2^{14}$ bytes, then compressed fragment, then fragment + MAC, then ciphertext, then header + ciphertext). Add the reverse chain at the receiver.`,
      points: [
        String.raw`<b>Definition.</b> The Record Protocol gives confidentiality and message integrity to higher-layer protocols and data such as HTTP.`,
        String.raw`<b>Overall flow.</b> Fragment, compress (optional), add MAC, encrypt, append header, send in a TCP segment.`,
        String.raw`<b>Fragmentation.</b> Blocks of at most $2^{14} = 16384$ bytes.`,
        String.raw`<b>Compression.</b> Optional, lossless; may not grow the data by more than 1024 bytes.`,
        String.raw`<b>MAC.</b> Computed over the compressed data with the MAC secret; integrity and replay protection (sequence number).`,
        String.raw`<b>MAC formula.</b> $H(K_{MAC} \Vert pad\_2 \Vert H(K_{MAC} \Vert pad\_1 \Vert seq \Vert type \Vert length \Vert fragment))$, pad_1 = 0x36 and pad_2 = 0x5C repeated 48 (MD5) or 40 (SHA-1) times.`,
        String.raw`<b>Encryption.</b> Compressed data plus MAC (plus padding for block ciphers) is encrypted with a symmetric cipher: IDEA, RC2-40, DES-40, DES, 3DES, RC4-40, RC4-128, Fortezza. Confidentiality.`,
        String.raw`<b>Padding.</b> Padding bytes plus a one-byte padding length for block ciphers; hides the true length.`,
        String.raw`<b>Header.</b> Content type (20 change_cipher_spec, 21 alert, 22 handshake, 23 application_data), major and minor version, compressed length.`,
        String.raw`<b>Receiver.</b> Decrypt, verify MAC, decompress, reassemble, deliver. A bad MAC causes a fatal bad_record_mac alert.`,
        String.raw`<b>Diagram.</b> Draw the sender chain and the receiver chain with the data shape under each step.`,
        String.raw`<b>Conclusion.</b> Together the steps give confidentiality, integrity, replay protection and orderly delivery over TCP.`
      ]
    },
    {
      q: String.raw`Interpret the role of components in the mobile device security architecture, and illustrate how encryption, firewalls, configuration servers and access control servers contribute to secure communication. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['PYQ Jan 2026 Q7a', 'QB 18', 'Internals bank Q6'],
      why: String.raw`This is the Jan 2026 8-mark question for the Q7 choice, and the "classify the security elements of mobile devices" question appears in both banks. Parts map directly to the four named components.`,
      see: 'p26-7a',
      draw: String.raw`Mobile device on the left with an SSL / IPsec VPN tunnel to a firewall, then the application/database server. A mobile device configuration server and an authentication/access control server linked to the device and the firewall. Label the three categories: device, traffic and barrier security.`,
      points: [
        String.raw`<b>Why it is needed.</b> Mobile devices are outside the organisation's control; there are seven major concerns (NIST SP 800-14).`,
        String.raw`<b>Three categories.</b> Device security, client/server traffic security, barrier security.`,
        String.raw`<b>Configuration server.</b> Configures the device with security settings that conform to enterprise policy (BYOD or company-issued).`,
        String.raw`<b>Device controls.</b> Auto-lock, PIN or password, encryption of data, remote wipe, SSL enabled, updates, antivirus, no rooted devices, app whitelisting or sandbox.`,
        String.raw`<b>Encryption.</b> All traffic encrypted using SSL or IPsec; a VPN carries traffic from the device.`,
        String.raw`<b>Contribution of encryption.</b> Defeats eavesdropping and man-in-the-middle on untrusted Wi-Fi and cellular networks.`,
        String.raw`<b>Access control (authentication) server.</b> Verifies device and user and sets limits on access.`,
        String.raw`<b>Two-layer authentication.</b> Authenticate the device first, then the user of the device.`,
        String.raw`<b>Firewall.</b> Barrier security: firewall policies for mobile traffic limit the scope of data and application access; IDS/IPS with tighter rules.`,
        String.raw`<b>Contribution of firewall.</b> Even a compromised device can reach only the servers it is permitted to.`,
        String.raw`<b>Diagram.</b> Draw the mobile device, VPN tunnel, firewall, application/database server, configuration server and authentication server with labelled links.`,
        String.raw`<b>Conclusion.</b> Device, traffic and barrier security together protect the data on the device, in transit and inside the network.`
      ]
    },
    {
      q: String.raw`Examine the steps involved in the SSL Handshake Protocol. Identify and analyze the potential points of failure during the handshake that could compromise the security of the communication. (12 marks)`,
      marks: '12 or 8',
      type: 'theory',
      from: ['QB 8', 'Internals bank Q7'],
      why: String.raw`Appears in the question bank and again in the internals bank, and "analyze the steps" fits the 12-mark pattern of Unit 4. The four-phase diagram with all messages is the core.`,
      see: 'qb-8',
      draw: String.raw`Two vertical lines Client and Server. Four phases with every message: client_hello, server_hello; certificate, server_key_exchange, certificate_request, server_done; certificate, client_key_exchange, certificate_verify; change_cipher_spec and finished each way. Mark optional messages.`,
      points: [
        String.raw`<b>Purpose.</b> Authenticate client and server and negotiate encryption and MAC algorithms and keys.`,
        String.raw`<b>Message format.</b> Type (1 byte), length (3 bytes), content.`,
        String.raw`<b>Phase 1.</b> client_hello (version, random, session ID, CipherSuites, compression) and server_hello (chosen values).`,
        String.raw`<b>Key exchange methods.</b> RSA, fixed DH, ephemeral DH, anonymous DH (and Fortezza).`,
        String.raw`<b>Phase 2.</b> certificate (X.509 chain), server_key_exchange (if needed), certificate_request (optional), server_done.`,
        String.raw`<b>Phase 3.</b> client certificate (if requested), client_key_exchange (48-byte pre_master_secret under the server's public key, or DH value), certificate_verify.`,
        String.raw`<b>Phase 4.</b> change_cipher_spec and finished from the client, then from the server; application data follows.`,
        String.raw`<b>Secrets.</b> master_secret = PRF(pre_master, "master secret", CR ‖ SR), 48 bytes; key block from "key expansion".`,
        String.raw`<b>Failure points 1.</b> No common CipherSuite; downgrade to weak suites; replay of hellos (fresh randoms counter).`,
        String.raw`<b>Failure points 2.</b> Bad certificates (expired, revoked, untrusted CA, wrong name); anonymous DH allows man-in-the-middle.`,
        String.raw`<b>Failure points 3.</b> Weak RSA or DH parameters or poor randomness; finished mismatch reveals tampering; bad MAC or illegal parameter gives fatal alerts.`,
        String.raw`<b>Conclusion.</b> The handshake is only as strong as its certificate checks, chosen suites and random numbers; finished binds all messages together.`
      ]
    },
    {
      q: String.raw`Examine how the SSH Transport Layer Protocol manages the exchange of packets in a sequenced manner, and infer how it forms packets for secure communication. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['QB 12', 'QB 13'],
      why: String.raw`QB 12 and QB 13 are the two detail questions on the SSH Transport Layer; they could be asked alone or merged as the "analyze" part. The SSH stack question (Jan 2026 Q7b) shows SSH is examined.`,
      see: 'qb-12',
      draw: String.raw`Left: client and server lines with the five exchanges (identification strings, KEXINIT, key exchange, NEWKEYS, SERVICE_REQUEST). Right: the packet as boxes: packet length, padding length, payload, random padding, MAC, with arrows for compress, MAC, encrypt.`,
      points: [
        String.raw`<b>Start.</b> TCP connection first (not part of SSH); packets then travel in TCP data.`,
        String.raw`<b>Step 1.</b> Identification string exchange: SSH-protoversion-softwareversion SP comments CR LF.`,
        String.raw`<b>Step 2.</b> Algorithm negotiation: SSH_MSG_KEXINIT lists; first client choice that the server supports wins.`,
        String.raw`<b>Step 3.</b> Key exchange (Diffie-Hellman): $e = g^x \bmod p$; server returns $K_S$, $f$ and a signature of $H$; both get $K$ and $H$.`,
        String.raw`<b>Step 4 and 5.</b> SSH_MSG_NEWKEYS in both directions; then SSH_MSG_SERVICE_REQUEST.`,
        String.raw`<b>Order.</b> Fixed sequence plus reliable in-order delivery by TCP.`,
        String.raw`<b>Sequence number.</b> Implicit 32-bit number from 0, +1 per packet, not sent, included in the MAC input.`,
        String.raw`<b>Packet fields.</b> Packet length (4 bytes), padding length (1 byte), payload, random padding, MAC.`,
        String.raw`<b>Padding.</b> Makes the total (without MAC) a multiple of the block size (8 for stream ciphers), at least 4 bytes in the RFC.`,
        String.raw`<b>Formation.</b> Compress, add padding and lengths, compute MAC over seq ‖ packet, encrypt (not the MAC), append MAC.`,
        String.raw`<b>Confidentiality and integrity.</b> Encryption with keys $HASH(K \Vert H \Vert X \Vert session\_id)$; MAC detects change, replay, reordering.`,
        String.raw`<b>Conclusion.</b> Sequenced exchange and sequence-numbered MACs ensure order and integrity; encryption and padding ensure confidentiality.`
      ]
    },
    {
      q: String.raw`Analyze the differences between SSL and TLS. What improvements does TLS offer, and why might an organization upgrade from SSL to TLS? (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['QB 5', 'Internals bank Q2'],
      why: String.raw`Appears in both question banks and is a classic comparison table. Close variants: TLS PRF and HTTP vs HTTPS.`,
      see: 'qb-5',
      points: [
        String.raw`<b>Status.</b> TLS is the IETF standard version of SSL (RFC 5246), very similar to SSLv3.`,
        String.raw`<b>Version number.</b> Same record format; TLS 1.2 uses major 3, minor 3; SSLv3 is 3.0.`,
        String.raw`<b>MAC algorithm.</b> TLS uses HMAC (RFC 2104); SSLv3 concatenates padding with the key instead of XORing.`,
        String.raw`<b>MAC scope.</b> TLS MAC also covers the protocol version.`,
        String.raw`<b>PRF.</b> TLS has a formal PRF built on P_hash (HMAC with MD5 and SHA-1; one hash in TLS 1.2); SSLv3 used an ad hoc MD5/SHA-1 construction.`,
        String.raw`<b>Alert codes.</b> TLS supports all SSLv3 alerts except no_certificate and adds many more.`,
        String.raw`<b>Cipher suites.</b> TLS drops the Fortezza schemes.`,
        String.raw`<b>Client certificate types.</b> TLS: rsa_sign, dss_sign, rsa_fixed_dh, dss_fixed_dh; SSLv3 also had ephemeral DH and Fortezza types.`,
        String.raw`<b>certificate_verify and finished.</b> TLS hashes only handshake_messages in certificate_verify; finished uses the PRF.`,
        String.raw`<b>Padding.</b> SSL: minimum padding; TLS: any amount up to 255 bytes, hiding length.`,
        String.raw`<b>Why upgrade.</b> SSL 3.0 is deprecated and attackable (POODLE); TLS is the maintained standard.`,
        String.raw`<b>Conclusion.</b> TLS gives stronger MAC and key derivation, richer alerts and better padding; organisations upgrade for security and compliance.`
      ]
    },
    {
      q: String.raw`Analyze how TLS uses the Pseudorandom Function (PRF) in key exchange. Evaluate its strengths and weaknesses. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['QB 9'],
      why: String.raw`QB 9 is a distinctive "analyze and evaluate" question and TLS is a heavily tested part of the unit; the PRF is also the common thread with the 802.11i PRF (QB 22).`,
      see: 'qb-9',
      draw: String.raw`The P_hash chain: seed = A(0), HMAC gives A(1), A(2), A(3); under each A(i) an HMAC with the seed giving block i. Beside it: PRF = P_MD5(S1, label ‖ seed) XOR P_SHA-1(S2, label ‖ seed).`,
      points: [
        String.raw`<b>Purpose.</b> Expand a small shared secret into long data, safe against attacks on hashes and MACs.`,
        String.raw`<b>P_hash.</b> $HMAC(secret, A(1) \Vert seed) \Vert HMAC(secret, A(2) \Vert seed) \Vert \cdots$.`,
        String.raw`<b>A function.</b> $A(0) = seed$, $A(i) = HMAC(secret, A(i-1))$.`,
        String.raw`<b>Iterations.</b> $\lceil L/h \rceil$; each iteration needs two HMAC runs; extra output is cut off.`,
        String.raw`<b>PRF.</b> TLS 1.0/1.1: P_MD5 on $S_1$ XOR P_SHA-1 on $S_2$; TLS 1.2: single P_hash with SHA-256.`,
        String.raw`<b>Master secret.</b> $PRF(pre\_master, \text{"master secret"}, CR \Vert SR)$ gives 48 bytes.`,
        String.raw`<b>Key block.</b> $PRF(master, \text{"key expansion"}, SR \Vert CR)$ gives MAC secrets, keys, IVs.`,
        String.raw`<b>Finished.</b> $PRF(master, \text{"client/server finished"}, MD5(hm) \Vert SHA\text{-}1(hm))$ checks the handshake.`,
        String.raw`<b>Strengths.</b> HMAC based; two hashes (secure unless both fail); randoms act as salt so keys differ per session; any length from a small secret.`,
        String.raw`<b>Weaknesses.</b> Depends on the hash (MD5, SHA-1 are weak); deterministic, so a leaked pre_master_secret reveals all keys; depends on key exchange and randomness.`,
        String.raw`<b>Contribution.</b> Unpredictable, session-specific, direction-specific keys.`,
        String.raw`<b>Conclusion.</b> The PRF is the key-derivation core of TLS; its strength rests on the hash and the secrecy of the pre_master_secret.`
      ]
    },
    {
      q: String.raw`Identify the various web security threats and their consequences, list the countermeasures, and analyze the impact of a compromised web server. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['QB 3', 'QB 2', 'Internals bank Q8, Q11'],
      why: String.raw`QB 2 and QB 3 each appear in both banks. The threat table (Stallings Table 17.1) is a direct reproduction question and is the introduction of the whole unit.`,
      see: 'qb-3',
      points: [
        String.raw`<b>Grouping.</b> Passive (eavesdropping, access to restricted data) vs active (impersonation, altering messages, altering a site); or by location: server, browser, traffic.`,
        String.raw`<b>Integrity.</b> Modification of user data, Trojan browser, memory or traffic modification; consequence: loss of information and machine compromise; countermeasure: cryptographic checksums.`,
        String.raw`<b>Confidentiality.</b> Eavesdropping, theft of data from server or client, network configuration info; consequence: loss of information and privacy; countermeasure: encryption, Web proxies.`,
        String.raw`<b>Denial of service.</b> Killing threads, bogus request flooding, filling disk or memory, DNS attacks; consequence: disruption; countermeasure: difficult to prevent.`,
        String.raw`<b>Authentication.</b> Impersonation of users, data forgery; consequence: misrepresentation and false information believed; countermeasure: cryptographic techniques.`,
        String.raw`<b>Why web needs special tools.</b> Complex software, server as launching pad, untrained users.`,
        String.raw`<b>Compromised server impacts.</b> Data theft, defacement, malware distribution, DoS, reputation and legal damage.`,
        String.raw`<b>Propagating attacks.</b> Lateral movement, backdoors and malware, credential theft, internal sniffing, attacks from inside the firewall.`,
        String.raw`<b>Causes.</b> Software complexity, misconfiguration, unpatched flaws, weak input validation, no segmentation, over-privileged accounts.`,
        String.raw`<b>Approaches.</b> IPsec, SSL/TLS above TCP, application-level security.`,
        String.raw`<b>Mitigation.</b> DMZ, least privilege, patching, hardening, monitoring, HTTPS.`,
        String.raw`<b>Conclusion.</b> HTTPS handles network-path threats; server hardening handles the rest; DoS has no complete answer.`
      ]
    },
    {
      q: String.raw`Explain the IEEE 802.11i pairwise and group key hierarchy and the four-way handshake with a neat diagram. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['PYQ Jan 2026 Q8b (key management part)', 'QB 22 (PRF)'],
      why: String.raw`The Jan 2026 Q8b names key management as one required role, and the key hierarchy and 4-way handshake are the detailed content of that phase. It is the most likely 8-mark variant of the 802.11i topic.`,
      see: 'p4-q7',
      draw: String.raw`Left: PSK or MSK to PMK to PTK splitting into KCK, KEK, TK; right: GMK to GTK. Below or beside: STA and AP lifelines with messages 1 to 4 (ANonce; SNonce + MIC; GTK + MIC; ACK) and the 2-message group key handshake.`,
      points: [
        String.raw`<b>Master key.</b> PSK (installed out of band) or MSK/AAAK (from 802.1X EAP), 256 bits.`,
        String.raw`<b>PMK.</b> PSK itself, or MSK truncated if needed.`,
        String.raw`<b>PTK.</b> $PRF(PMK, \text{"Pairwise key expansion"}, \min/\max \text{ addresses} \Vert \min/\max \text{ nonces}, Len)$.`,
        String.raw`<b>PTK size.</b> 384 bits for CCMP; 512 bits for TKIP.`,
        String.raw`<b>PTK parts.</b> KCK (integrity of EAPOL frames), KEK (encrypts keys), TK (protects data).`,
        String.raw`<b>Why addresses and nonces.</b> Addresses prevent hijacking and impersonation; nonces give freshness.`,
        String.raw`<b>Group keys.</b> GMK gives the GTK; generated by the AP only; changed when a device leaves.`,
        String.raw`<b>4-way handshake purpose.</b> Confirm the PMK exists, verify the cipher suite, derive a fresh PTK.`,
        String.raw`<b>Messages 1 and 2.</b> AP sends ANonce; STA sends SNonce with a MIC, so the AP derives the same PTK.`,
        String.raw`<b>Messages 3 and 4.</b> AP sends the same data with a MIC (and the encrypted GTK); STA acknowledges with a MIC.`,
        String.raw`<b>Group key handshake.</b> AP sends the GTK encrypted with RC4 or AES under the KEK plus MIC; STA acknowledges with a MIC.`,
        String.raw`<b>Diagram.</b> Draw the hierarchy and the message sequence with every key and message labelled.`
      ]
    },
    {
      q: String.raw`Analyze the threats faced by wireless networks (passive and active) and categorize the wireless security measures. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['QB 15', 'QB 16'],
      why: String.raw`QB 15 and QB 16 together form the opening of the wireless part of the unit and are list-style questions with high recall value, likely as the 8-mark part of the Q8 or Q7 choice if the paper changes.`,
      see: 'qb-15',
      points: [
        String.raw`<b>Risk factors.</b> Channel (broadcast), mobility, resources, accessibility.`,
        String.raw`<b>Accidental association.</b> A user joins a neighbour's overlapping access point.`,
        String.raw`<b>Malicious association.</b> A fake access point steals passwords.`,
        String.raw`<b>Ad hoc and nontraditional networks.</b> No central control; Bluetooth, barcode readers, PDAs risk eavesdropping and spoofing.`,
        String.raw`<b>MAC spoofing, man-in-the-middle.</b> Identity theft by copying a MAC address; traffic routed through the attacker.`,
        String.raw`<b>DoS and network injection.</b> Bombarding an access point; bogus reconfiguration commands to routers and switches.`,
        String.raw`<b>Passive vs active.</b> Passive listens only (eavesdropping); active alters, injects or impersonates.`,
        String.raw`<b>Transmission measures.</b> Signal hiding (no SSID broadcast, low power, interior placement, antennas, shielding) and encryption.`,
        String.raw`<b>Access point measures.</b> IEEE 802.1X port-based access control stops rogue access points.`,
        String.raw`<b>Network measures.</b> Encryption, antivirus/antispyware/firewall, turn off identifier broadcast, change default SSID and admin password.`,
        String.raw`<b>MAC filtering.</b> Allow only listed computers, but MAC addresses can be spoofed.`,
        String.raw`<b>Conclusion.</b> Layered measures cover the air interface, the access point and the network behind it.`
      ]
    },
    {
      q: String.raw`Illustrate the IEEE 802.11 network components and architecture model with a neat figure, and show the MAC protocol data unit (MPDU) format. (8 marks)`,
      marks: '8',
      type: 'theory',
      from: ['QB 19', 'QB 20'],
      why: String.raw`QB 19 and QB 20 are both "illustrate with a neat diagram" questions, a style that Unit 4 examiners use (Jan 2026 Q7, Q8). BSS/ESS/DS and the MPDU are the standard diagrams.`,
      see: 'qb-20',
      draw: String.raw`Two BSS ovals each with stations and an AP, joined by a distribution system bar, a portal to a wired LAN, and a dashed IBSS. Separately draw the MPDU: MAC control, destination address, source address, MSDU, CRC.`,
      points: [
        String.raw`<b>BSS.</b> Stations running the same MAC and competing for the same medium; a cell.`,
        String.raw`<b>AP.</b> Bridge and relay; stations never talk directly inside a BSS.`,
        String.raw`<b>DS.</b> A switch, wired or wireless network linking BSSs.`,
        String.raw`<b>ESS.</b> Two or more BSSs joined by a DS; one logical LAN to LLC.`,
        String.raw`<b>IBSS.</b> Ad hoc network with no AP.`,
        String.raw`<b>Portal and integration.</b> Connects an 802.x wired LAN; address translation.`,
        String.raw`<b>Distribution example.</b> STA 2 to AP 1 to DS to AP 2 to STA 7.`,
        String.raw`<b>Services.</b> Association, reassociation, disassociation, distribution, integration, MSDU delivery, authentication, deauthentication, privacy.`,
        String.raw`<b>Transitions.</b> No transition, BSS transition, ESS transition.`,
        String.raw`<b>Protocol stack.</b> Physical, MAC, LLC; MAC assembles MSDU into an MPDU.`,
        String.raw`<b>MPDU.</b> MAC control, destination MAC address, source MAC address, MSDU, CRC (FCS over the entire MPDU).`,
        String.raw`<b>Diagram.</b> Draw both figures with every field and component labelled.`
      ]
    },
    {
      q: String.raw`An application sends a 30 000-byte message over SSL with no compression, a SHA-1 MAC (20 bytes) and AES-CBC (16-byte blocks). Find the number of records, the encrypted length of each and the total bytes sent. (8 marks)`,
      marks: '8',
      type: 'numerical',
      from: ['Practice, same method as N1'],
      why: String.raw`Not asked in Jan 2026 and not in the bank, so this is a low-probability exercise. It tests fragmentation, MAC and padding in the Record Protocol (Q8a). Re-run <code>cns/tools/u4_calc.py</code> with new numbers if you want other values.`,
      see: 'N1',
      steps: [
        String.raw`<b>Fragments.</b> $\lceil 30000/16384 \rceil = \lceil 1.83 \rceil = 2$ records: $16384$ and $30000 - 16384 = 13616$ bytes.`,
        String.raw`<b>Formula.</b> $E = 16\lceil (d + 20 + 1)/16 \rceil$, record $= 5 + E$.`,
        String.raw`<b>Fragment 1.</b> $d + 21 = 16405$; $16405/16 = 1025.3$, so $E = 1026 \times 16 = 16416$; padding $= 16416 - 16404 = 12$ including the length byte (11 + 1); record $= 16421$.`,
        String.raw`<b>Fragment 2.</b> $d + 21 = 13637$; $13637/16 = 852.3$, so $E = 853 \times 16 = 13648$; padding $= 13648 - 13636 = 12$; record $= 13653$.`,
        String.raw`<b>Total.</b> $16421 + 13653 = 30074$ bytes; overhead $74$ bytes.`
      ],
      answer: String.raw`Therefore 2 records of 16 421 and 13 653 bytes (encrypted parts 16 416 and 13 648), 30 074 bytes in total, an overhead of 74 bytes.`
    },
    {
      q: String.raw`An SSH packet carries a 70-byte payload with AES-128-CBC and HMAC-SHA1 (20 bytes). Find the padding length, the packet_length field and the total bytes sent. (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['Practice, same method as N5'],
      why: String.raw`Not in the paper or bank; a low-probability exercise on SSH packet formation (QB 13) that tests the padding rule.`,
      see: 'N5',
      steps: [
        String.raw`<b>Rule.</b> $4 + 1 + P + pad \equiv 0 \pmod{16}$ and $pad \ge 4$.`,
        String.raw`<b>Base.</b> $4 + 1 + 70 = 75$.`,
        String.raw`<b>Padding.</b> Next multiple of 16 above 75 is 80, so $pad = 5 \ge 4$.`,
        String.raw`<b>Length field.</b> $\text{packet\_length} = 1 + 70 + 5 = 76$.`,
        String.raw`<b>Total.</b> Encrypted part $= 4 + 76 = 80$; plus MAC $20$ gives $100$ bytes.`
      ],
      answer: String.raw`Therefore padding is 5 bytes, packet_length is 76, and 100 bytes are sent (80 encrypted + 20 MAC).`
    },
    {
      q: String.raw`For IEEE 802.11i with CCMP, find the PTK length, the number of HMAC-SHA-1 runs of the PRF and the split into KCK, KEK and TK. Repeat the run count for the 512-bit TKIP PTK. (6 marks)`,
      marks: '6',
      type: 'numerical',
      from: ['Practice, same method as N7'],
      why: String.raw`Not in the paper or bank; a low-probability counting exercise linking the PTK (QB 21) and the PRF (QB 22), and it is one of the few places in Unit 4 where a number is computed.`,
      see: 'N7',
      steps: [
        String.raw`<b>Parts.</b> CCMP: KCK 128 + KEK 128 + TK 128 bits.`,
        String.raw`<b>Length.</b> $Len = 128 + 128 + 128 = 384$ bits $= 48$ bytes.`,
        String.raw`<b>Runs.</b> Each run of HMAC-SHA-1 gives 160 bits: $\lceil 384/160 \rceil = \lceil 2.4 \rceil = 3$ runs ($i = 0, 1, 2$), 480 bits made, 96 discarded.`,
        String.raw`<b>Split.</b> KCK = bytes 0 to 15, KEK = bytes 16 to 31, TK = bytes 32 to 47.`,
        String.raw`<b>TKIP.</b> $Len = 128 + 128 + 256 = 512$; $\lceil 512/160 \rceil = \lceil 3.2 \rceil = 4$ runs, 640 bits made, 128 discarded.`
      ],
      answer: String.raw`Therefore the CCMP PTK is 384 bits (48 bytes) from 3 runs, split 128 + 128 + 128; the TKIP PTK is 512 bits and needs 4 runs.`
    }
  ]
};
