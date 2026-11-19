# FS-R: signing without a capacity limit (research brief)

Written by the GUI.Forms coordinator, 2026-11-19, from the owner's
direction of the same day. A research brief: it states the goal in the
owner's terms, what is already known, a first construction with its costs,
and what must be proved. "Discovering this is crucial mathematics"
(owner). It feeds `FS-filesign.md` section 4 and FS0's LMS work.

## 1. The owner's direction (2026-11-19)

- A few extra bytes on an enormous program are fine.
- **Three levels, pre-sparsified**, or some other discovered mechanism that
  keeps a persistent log which can be rotated forward and used to sign new
  fresh keys, which cannot be reused, but which has **no inherent limit**.
- "There's no capacity limit, there is only fundamental truth and ephemeral
  truth":
  - **ephemeral truths** are one time only;
  - **fundamental truth** allows persistent use;
  - **ratcheting** allows the use of a seed.
- The codebook is good for potentially **100k generations**.

### 1.1 Accepted (owner, 2026-11-19)

The owner accepted section 4's approach as "intrinsically what i wanted to
try to achieve":
- having the store does not give the power to make new *old* signatures,
  only new ones, unless it is stolen on the fly (then there are far more
  pressing problems);
- reasonable rotation forward, with a publishable root identity;
- rapid, efficient, pragmatic use.

So people can hold a long-lived secure identity, sign files and programs,
and **move signing to a new machine by transferring the store and the
private key**. The owner's further points:
- **Forks are not prevented.** If someone makes two stores, one a copy of
  the other at an older state, and signs with both, the trees diverge and
  both are genuine and valid ("a cryptocurrency problem"). The system does
  not try to stop that. Its security rests on the private key staying
  private (in a secure enclave where possible), and on each ephemeral
  product being provably **linked** to the root and provably **unique**,
  hence one time only.
- A non-rotating approach with a random secret would also be acceptable,
  except the owner suspects that several random secrets combining with the
  hidden state **at the same depth** could help recover the hidden state.
  Section 4.1 answers this, with numbers.

### 1.2 Combine the two (owner, 2026-11-19, later)

"We are not psychic or omnipotent. We cannot meaningfully enforce the theft
rule; all we can do is trust the user." So: use the stateless alternative,
**combined** with the ratchet. Doing both at once is a cryptographic
challenge, but it gives the benefit that **you can fork all you like, and
forking cannot collide**. Only someone actually stealing the codebook and
the private key can realistically endorse files, and then the key is
compromised and it is out of our hands. Section 4.2 is that construction.

## 2. Requirements, as stated for the research

| # | Requirement |
|---|---|
| R1 | No inherent limit on the number of signatures a publisher identity can make |
| R2 | A spent key can never be recovered, reused or regenerated from anything kept |
| R3 | The key that signs a file is ephemeral: fresh from noise, used once, erased |
| R4 | Forks are harmless: any number of copies of a store, used at once, produce no reuse of any one-time key and no forging power for anyone (owner, superseding "misuse is evident": the theft rule cannot be enforced) |
| R5 | The private state is small and moves only forward (a ratcheted seed) |
| R6 | A public, append-only log records every forward rotation, so anyone can follow the chain from the fundamental key to the current one |
| R7 | The codebook (the ratcheted top layer) covers about 100,000 generations before it must rotate |
| R8 | Quantum resistant throughout: hash-based, no discrete logarithm or factoring |
| R9 | Each file's signature stays verifiable by standard tools wherever the construction allows (RFC 8554 HSS, RFC 9708 CMS, RFC 9802 X.509) |
| R10 | The threat model of `FS-filesign.md` 4.5: theft of the live store lets the thief sign ahead, which R4 and revocation expose; past positions stay safe |
| R11 | Signing moves to a new machine by transferring the store and the private key (owner, 2026-11-19) |
| R12 | Forks are not prevented and need no detection: R4 makes them safe (section 4.2) |

## 3. What is already known

The pieces exist; their combination for this purpose, with ratcheted
seeds, ephemeral bottoms, a public rotation log and the theft rule, is the
research.

- **Stateful hash-based signatures** (LMS, RFC 8554; XMSS, RFC 8391; NIST
  SP 800-208): one-time keys in Merkle trees. Each tree's capacity is
  finite, 2^h. HSS and XMSS^MT stack trees: an upper leaf signs a lower
  tree's root, so the capacity is the product of the levels' (RFC 8554
  allows up to 8 levels), large but still finite.
- **Forward-secure signatures** (Bellare and Miner, 1999): the key evolves
  through periods and old keys are erased, so a thief cannot sign for past
  periods: R2.
- **Unbounded forward security** (Malkin, Micciancio and Miner, "Efficient
  generic forward-secure signatures with an unbounded number of time
  periods", Eurocrypt 2002; the "MMM" scheme): composes signature schemes so
  the number of periods need not be fixed in advance; new subtrees are
  generated only when needed, and the cost grows with the logarithm of the
  periods actually used. This is the closest known answer to R1 with R2.
  Cardano's key-evolving signatures use MMM's sum composition (with a fixed
  number of periods) in production.
- **Stateless hash-based signatures** (SPHINCS+, standardised as SLH-DSA,
  FIPS 205, 2024): no state at all, so no position can be reused and there
  is no practical capacity limit (security is stated up to 2^64 signatures);
  signatures of about 7.9 KB (SLH-DSA-SHA2-128s) to 50 KB (256f). It is the
  natural form of **fundamental truth**: persistent use, nothing to ratchet.
  It has no forward security and no positions, so it cannot give R2 or R4 by
  itself.
- **Transparency logs** (Certificate Transparency, RFC 9162): an append-only
  Merkle log anyone can audit: the shape of R6.

## 4. A first construction

Three layers, matching the owner's taxonomy:

| Layer | Owner's term | Mechanism | Lifetime |
|---|---|---|---|
| Fundamental | fundamental truth | a long-lived root key, used rarely: once per codebook rotation | the publisher identity |
| Codebook | ratcheted seed | an LMS tree whose leaves are generations, its one-time keys derived from a ratcheted seed (Astra's HMAC ratchet), built pre-sparsified | about 100,000 generations, then rotate |
| Generation and ephemeral | ephemeral truth | each generation is an LMS tree derived from its codebook leaf's ratchet step; each signature uses a bottom tree drawn fresh from noise, used once, erased | one signature |

**Per file**, the signature is ordinary HSS with three levels: codebook
leaf signs the generation root, a generation leaf signs a fresh bottom
root, the bottom tree signs the file's 64-byte address. A standard RFC 8554
verifier checks it up to the codebook root.

**Rotation without a limit (R1, R6).** When a codebook nears its end, a new
codebook is enrolled from fresh noise, and its root is certified. Two ways
to certify, to be weighed by the research:
- **(A) chained:** the old codebook's reserved last leaf signs the new root.
  Pure LMS, no new primitive. The chain of codebook roots grows without
  limit, so verifiers need the log (R6) or periodic checkpoints.
- **(B) anchored:** the fundamental key is an SLH-DSA key (stateless,
  persistent, unlimited), and it issues each new codebook an X.509
  certificate (RFC 9802 for the LMS key). Every file's path is then two
  certificates long however many rotations have happened, and standard path
  validation checks it (R9). The fundamental key signs perhaps a few times a
  year, so SLH-DSA's size and speed do not matter, and it has no state to
  reuse.

Recommendation for the research's starting point: **(B)**, with (A)'s
chained signature also published in the log as a second, LMS-only link.

**Sizes and costs** (from RFC 8554's sizes; type 3 one-time keys):

| Choice | Per-file signature |
|---|---|
| One level (Astra's profile) | 2,512 bytes |
| Two levels (H10 over a fresh H5) | 4,916 bytes |
| Three levels: H20 codebook, H10 generation, fresh H5 | 7,800 bytes |
| Three levels: H15 codebook, H10 generation, fresh H5 | 7,640 bytes |

- An H20 codebook has 1,048,576 generations (H15 has 32,768); R7's 100,000
  needs H20, or H15 with three rotations as long. With H10 generations, one
  H20 codebook signs 2^30 (about a billion) files before rotating.
- Building an H20 codebook's leaves takes about 1.05 billion SHA-256 chain
  steps at enrolment: minutes on one core, seconds across the M4's cores.
- **Pre-sparsified:** all its public nodes would be 100 MB. Instead, keep
  only the upper levels (the top 12 levels are 256 KB) and rebuild the 256
  leaves of a bottom subtree when a generation needs its path (about 257,000
  chain steps, milliseconds), verifying the rebuilt nodes against the kept
  ones. The generation trees (H10) are derived on demand from their ratchet
  step; the bottom trees are fresh each time.

**Theft evidence (R4) at every level.** Two different generation roots
under one codebook leaf, two different bottom roots under one generation
leaf, or two different addresses under one bottom tree: each is a pair of
valid signatures at one position, and each voids the chain from that
codebook down. Verifiers and the catalogue check for them; the publisher
rotates under the fundamental key and revokes the voided codebook.

### 4.1 Repeated use at one depth, forks and moving a store

**The owner's suspicion is right, and the numbers show how much.** What
leaks is not the hidden seed: the hash functions keep it hidden. What leaks
is **the power to forge at that position**. A Winternitz one-time signature
(LM-OTS) reveals, on each of its 67 chains, the value at a position set by
the message's digits; anyone can hash forward from a revealed value, never
back. One signature is safe: the checksum makes every other message need a
lower position on some chain. Two signatures with the same one-time key
reveal, on each chain, the lower of two positions, and a forger then needs
a message whose digits are all at or above those. In LMS the forger chooses
the randomiser `C` freely, so each guess costs one SHA-256.

Computed for the type 3 one-time key (64 message digits and 3 checksum
digits, base 16; exact over the checksum, median of 20 random sets of
signatures each):

| Signatures with one one-time key | Chance a single forgery guess works | Work to forge |
|---|---|---|
| 1 | 2^-256 (only the signed message itself) | infeasible |
| 2 | about 2^-45 | about 2^45 SHA-256: days on a CPU, hours on a GPU |
| 3 | about 2^-29 | minutes |
| 4 | about 2^-20 | a second |
| 8 | about 2^-9 | instant |

**What that means for forks.** Two stores copied at state `j` derive the
same keys for every position from `j` on. The first position both use is a
one-time key used twice. In the three-level design that position certifies
a lower tree, so after one fork, **anyone who sees both files can, with
about 2^45 work, certify a tree of their own under the publisher's genuine
codebook leaf**: a forgery that is linked to the root. So a fork is not only
two valid branches; it hands others the power to make a third. Hence:
- **the theft rule (R4) is essential, not optional:** verifiers and the
  catalogue treat two different signatures at one position as voiding that
  codebook from that position, and the publisher rotates under the
  fundamental key;
- **the fresh bottom trees are not affected:** a key drawn fresh from noise
  is independent of the hidden state, so many of them reveal nothing about
  it; only the ratchet-derived certifying keys are at risk, and only from
  being used twice;
- the research should weigh a **few-time scheme at the certifying levels**
  (FORS, as in SLH-DSA, or HORS-family), which tolerates a small number of
  repeats at a stated security level, so that an accidental fork degrades
  gracefully instead of opening a forgery. It costs signature size.

**Moving a store (R11), as a move rather than a copy.** `stx_keys move`
writes a hand-over record signed at the current position (the store moved,
at position `j`, to a named machine), publishes it in the rotation log,
and erases the source store before the destination continues from `j + 1`.
A copy made outside the tool is still a fork, and is caught as one.

**The random-secret alternative, done right, is SLH-DSA.** A fixed secret
with keys chosen at random per signature is what SPHINCS+ (SLH-DSA) does,
and it answers the owner's concern exactly as the table suggests: it picks
each signature's position pseudorandomly in a hypertree of about 2^64
positions so repeats are rare, and its bottom keys are few-time (FORS) so a
repeat is survivable; its parameters are set so security holds after 2^64
signatures. That is why it suits the fundamental key. As the only signer it
would lose the owner's main property: with no positions there is no "past",
so a stolen secret signs anything, and no fork or theft leaves evidence.
The rotating design keeps both.

### 4.2 The combined construction (chosen): forks cannot collide

The idea in one sentence: **everything a store signs with a one-time key is
a deterministic function of the store's state, and everything that varies
from file to file is signed by a stateless key.** Two forks at the same
state then produce *bit-identical* one-time signatures, which reveal
nothing new (the table in 4.1 counts *different* messages), and their
differing files are signed by a key built to sign any number of messages.

The layers:

| Layer | Owner's term | Mechanism | Changes when |
|---|---|---|---|
| Fundamental | fundamental truth | an SLH-DSA key (stateless, persistent), offline; it certifies each codebook's root (X.509, RFC 9802) | never; rotation to a new codebook |
| Codebook | ratcheted seed | an LMS tree (H20: 1,048,576 leaves, one per epoch, the owner's "100k generations" with room); leaf `e`'s one-time key comes from the ratchet step `S_e` | rotation when it runs out |
| Epoch key | (fundamental within its epoch) | an SLH-DSA key derived **deterministically** from `S_e` (FIPS 205 key generation from seeds); codebook leaf `e` signs its public key **deterministically** (the LMS randomiser `C` derived from `S_e` and the message, not drawn fresh) | each epoch: by time or by count, the owner's choice |
| File signature | ephemeral truth | the epoch key signs the file's 64-byte address with SLH-DSA's randomised signing (fresh noise each time); optionally it signs a fresh one-time bottom tree instead, which signs the file | every file |

Why forks cannot collide:
- two stores at the same state `S_e` derive the same epoch key, the same
  certificate message and the same `C`, so codebook leaf `e` produces the
  **same signature** in both: one message, one signature, no reuse;
- they advance the ratchet the same way, so every later epoch's certificate
  is identical too, whenever each fork reaches it;
- the files they sign differ, but those are signed by the epoch's SLH-DSA
  key, which picks a pseudorandom position among about 2^64 and uses
  few-time (FORS) keys there, so even many forks signing many files stay
  within its stated security (up to 2^64 signatures a key);
- a **different** signature at a codebook leaf can only come from someone
  who builds a different epoch key for that leaf, which needs the leaf's
  secret: the stolen store. That is the owner's line: only theft of the
  codebook and private key endorses files.

What the ratchet still gives (the owner's main property):
- at the end of an epoch the store advances `S_e` to `S_{e+1}` and erases
  `S_e` and the epoch's SLH-DSA secret; a store taken later cannot sign in
  any closed epoch: **no new old signatures**;
- a fork copied before an epoch closed can still sign in it; that is the
  user's own copy, trusted by design.

Moving a store to a new machine (R11) is then simply copying it with its
private key; erasing the source afterwards is good hygiene, no longer a
safety requirement, and `stx_keys move` does both.

What it gives up: misuse can no longer be detected (honest forks are
identical by construction, so there is nothing to compare), and a thief
with the live store signs in the current and later epochs indistinguishably.
The owner accepts both.

Sizes and costs (per file, with an H20 codebook; the codebook's own
certificate from the fundamental key travels once, in the catalogue or the
file's certificate list):

| Epoch key parameter set | Per-file signature data |
|---|---|
| SLH-DSA-SHA2-128s (small, slower signing) | about 10.7 KB |
| SLH-DSA-SHA2-128f (fast signing) | about 20.0 KB |
| SLH-DSA-SHA2-192s | about 19.1 KB |
| SLH-DSA-SHA2-256s | about 32.7 KB |

(Each is the SLH-DSA signature plus the epoch public key plus the 2,828-byte
LMS codebook signature.) Deriving an epoch key costs one SLH-DSA key
generation per epoch; signing costs one SLH-DSA signature per file
(fractions of a second for the "s" sets, milliseconds for "f").

The cryptographic challenge, stated for the research:
1. **Deterministic one-time signing is safe.** RFC 8554 says the randomiser
   `C` is random; here it is a PRF of the leaf secret and the message (as
   EdDSA derives its nonce). Verifiers cannot tell. Prove that a PRF-derived
   `C` keeps LMS's security, including against multi-target attacks, and
   that identical inputs give identical bytes on every machine.
2. **Nothing else above the file layer may use randomness or machine state**
   (time, counters, host identifiers): any such input would make forks
   produce different certificate messages at one leaf, which is the
   collision this design exists to prevent. Epochs change by an input both
   forks see identically, or the certificate must not depend on which fork
   changed it.
3. **The epoch SLH-DSA key's budget is shared by all forks.** With the
   standard parameter sets (2^64) this is moot; if a smaller set with a
   lower signature limit is chosen to shrink signatures, the limit must hold
   for all forks together, with margin.
4. **Forward security across epochs and rotations:** stealing the store in
   epoch `e` gives no signature in any epoch before `e`, at any layer.
5. **The binding to the file address** is unchanged: the circular address
   construction of the specification, with the SLH-DSA epoch signature in
   the place of the per-file signature (its equation and template, the part
   zeroed in `M_0`, must be worked out for SLH-DSA as Astra did for Ed25519
   and LMS).

Sections 4 and 4.1 stay as the reasoning that led here; where they differ
(the theft rule, ratchet-derived certifying keys that differ between
forks), this section replaces them.

### 4.3 A device key in the secure enclave (adopted, 2026-11-19)

**Adopted** (owner, 2026-11-19): "adopt it, default to it if it would also
run on windows/linux hardware so we have one standard. accept on
re-enrolment." The one standard is set out at the end of this section; the
rest records how it was reached.

The owner asked whether a private key, reused at every step when the epoch
key is generated and kept in the secure enclave, can be combined with this.
**Yes**, and it adds a property worth having: the store alone stops being
enough to sign.

**The derivation.** Each epoch's seeds mix two secrets through a hash-based
key derivation (HKDF-SHA512, or HMAC-SHA512 as the ratchet already uses):
- the ratchet step `S_e`, kept in the store (forward secure, erased at the
  epoch's end);
- a device contribution `D_e = PRF_K(I || e || SHA-256(S_e))`, computed
  **inside** the enclave or TPM with the device key `K`, which never leaves
  it. `K` is the same at every epoch; its input changes.

`epoch seeds = KDF(S_e, D_e, I, e)`, and the codebook leaf's one-time key
for `e` is derived the same way. Everything stays deterministic, so two
copies of a store **on the same machine** still produce identical
certificates (forks cannot collide, section 4.2).

**What each platform's enclave can compute.** Neither runs our code; each
offers a fixed operation that can serve as the PRF:
- **Windows (TPM 2.0):** an HMAC key that cannot be exported, used with
  the TPM's own HMAC command: `D_e = HMAC-SHA256_K(...)` computed in the TPM.
  Hash-based, so it keeps the quantum-resistant footing. (Which Windows API
  reaches TPM HMAC without raw TPM commands is to check.)
- **macOS (Secure Enclave):** only P-256 keys (signing and key agreement).
  The PRF is elliptic-curve Diffie-Hellman against a point with no known
  discrete logarithm: hash the input to a P-256 point `Q` (RFC 9380
  hash-to-curve), have the enclave compute the shared secret `K · Q`
  (`SecKeyCopyKeyExchangeResult`), and hash it. It is deterministic. Taking
  `Q` from a hash matters: deriving a peer key from `S_e` instead would let
  anyone holding the store compute the same secret from the enclave's public
  key. This contribution is classical only: a quantum attacker who has the
  store and the enclave's public key could recover `K`.

**What it buys.** Because the KDF needs both inputs, the epoch keys stay
unknown while **either** secret stays unknown:
- a stolen store without the device yields nothing, not even signatures in
  the current epoch, provided the epoch's SLH-DSA secret is not kept in the
  store but re-derived through the enclave for each signature (an SLH-DSA
  key generation per signature, which rebuilds only its top tree: a small
  fraction of a second, to be measured);
- the device key alone yields nothing for a closed epoch, because `S_e` is
  gone;
- against a quantum attacker the macOS contribution falls away, and the
  design is back to section 4.2's guarantees (the store plus the hash-based
  ratchet), no worse.

**What it costs: moving to a new machine.** A key in the Secure Enclave
cannot be exported or imported; a TPM key can be duplicated only if its
policy allowed it at creation. So copying the store to another machine no
longer moves the power to sign. Two ways to keep R11:
- **re-enrolment:** the new machine creates its own device key and a new
  codebook, which the fundamental key certifies (a rotation recorded in the
  log); the public identity is unchanged, since files trace to the same
  fundamental key;
- **a portable device key:** `K` is an ordinary 32-byte secret, sealed by
  the enclave or TPM at rest and exported only under the user's explicit
  action and passphrase; it is then in process memory for each derivation.
  Portable, but weaker than a key that never leaves the hardware.

Recommendation: the hardware key with re-enrolment, the portable key as a
setting for users who must move stores. **Owner: re-enrolment.** The
portable key is not part of the standard.

**Forks across machines** become inert rather than harmless: a copy of the
store on a machine without the device key cannot sign at all.

**The one standard (owner: one mechanism on every host).** TPM HMAC is not
available in Apple's Secure Enclave, but P-256 key agreement is available in
all three, so the device contribution is the same everywhere:

`D_e = SHA-512(domain || x(K · Q_e))`, with `Q_e = hash_to_curve(I || e ||
SHA-256(S_e))` (RFC 9380, `P256_XMD:SHA-256_SSWU_RO_`), and `K` a
non-exportable P-256 key created in the device:

| Host | Where `K` lives | The operation computing `K · Q_e` |
|---|---|---|
| macOS | Secure Enclave | `SecKeyCopyKeyExchangeResult` (ECDH, standard) on a Secure Enclave key |
| Windows | TPM 2.0 | the Platform Crypto Provider's ECDH secret agreement on a TPM-resident P-256 key (`NCryptSecretAgreement`; to confirm on hardware), which issues the TPM's `ECDH_ZGen` |
| Linux | TPM 2.0 | the TPM's `TPM2_ECDH_ZGen` command through `/dev/tpmrm0`, marshalled by STXlib (no third-party TPM library) |

Consequences:
- one derivation, one set of vectors, on every host;
- the device contribution is classical (elliptic-curve Diffie-Hellman)
  everywhere, so quantum resistance rests on the store's hash-based ratchet,
  as section 4.2 already established; the device key adds protection against
  every non-quantum thief of the store;
- a machine without a Secure Enclave or a TPM 2.0 cannot sign under this
  standard; it can verify, and it can be enrolled once it has the hardware;
- moving to a new machine is re-enrolment: a new device key and a new
  codebook, certified by the fundamental key and recorded in the log.

### 4.4 Revision: no per-leaf device calls, a lazy codebook, the device wraps the store (2026-11-19, later)

Two objections to 4.3 as written, and the owner's constraints:
- **Building the codebook.** An LMS root commits to every one-time key
  under it. If each leaf's key depended on the device, building a
  million-leaf codebook would take about a million hardware operations;
  sparse storage cuts the nodes kept, not the work to make the root. The
  owner: "I do not want to generate a million leafs to begin signing or in a
  typical installation."
- **A portable hardware derivation is not established.** Apple documents
  Secure Enclave P-256 ECDH, but not that it accepts every hash-to-curve
  point or that its outputs match a TPM's. The owner: "different derivation
  outputs are tolerable if everyone can verify them the same way."

The revision meets both:

**1. The codebook is built lazily, in two levels.** Instead of one H20
tree, the codebook is HSS with two levels: a top H10 tree whose 1,024 leaves
each certify a sub-codebook, an H10 tree of 1,024 epochs, built only when
the previous one runs out. Capacity stays 1,048,576 epochs; the first build
is two trees of 1,024 leaves (about 2 million SHA-256 chain steps, well under
a second); every later sub-codebook is another 1,024 leaves. Everything is
derived from the ratchet, so copies of a store build identical
sub-codebooks and forks still cannot collide. (This is MMM's lazy
generation, section 3, with a fixed fan-out.)

**2. The device no longer enters any derivation; it wraps the store.** Every
key, certificate and signature is derived from the ratchet by hashing
alone, so verification never depends on what a device computed and is the
same everywhere. The device's job is to make the stored state unusable
without it: the store is encrypted with HPKE (RFC 9180) to the device's
non-exportable P-256 key (DHKEM(P-256, HKDF-SHA256) with ChaCha20-Poly1305).
Opening it needs one ECDH inside the device with an **ordinary** ephemeral
public point, the documented use on every platform (Secure Enclave
key agreement; TPM `ECDH_ZGen` on Windows and Linux). No hash-to-curve is
needed, and it does not matter that devices compute different values,
because nothing they compute is ever published.

What each property becomes:
- **a stolen store alone signs nothing**: without the device it cannot be
  opened (as in 4.3);
- **no new old signatures**: the ratchet, unchanged;
- **forks cannot collide**: the plaintext state is what determines every
  signature, and copies have the same state (4.2, unchanged);
- **startup cost**: two small trees, not a million leaves;
- **moving to a new machine** becomes simple without a portable key: the
  old machine opens the store and re-wraps it to the new machine's device
  key (HPKE to its public key), then erases its copy. The secret never
  leaves a device-wrapped form except in process memory during the move.
  Re-enrolment (owner's choice in 4.3) stays available and remains the
  answer when the old machine is gone;
- **quantum**: the wrapping is classical (P-256); a quantum attacker holding
  the stored blob could open it, and the design falls back to 4.2's
  guarantees, no worse. A hybrid with ML-KEM in software is possible later,
  but its key could not live in today's enclaves.

The one standard of 4.3 is replaced by this one: **the device key is a
non-exportable P-256 key used only to open the store, through HPKE's
standard ECDH**; the derivation of keys is hash-only and device-free.

## 5. What the research must establish

1. **Forward security across rotations:** with the ratchet and erasure,
   stealing the state at any time gives no signature at any spent position,
   at any level, including in earlier codebooks; extend Astra's past-leaf
   theorem to three levels and to the rotation step.
2. **Unboundedness, honestly stated:** with (B), the limit is SLH-DSA's
   stated bound on its own signatures (2^64), each of which certifies a
   codebook of about a billion file signatures; with (A), no bound but a
   growing chain. Say what each costs a verifier.
3. **Forks cannot collide:** the five points of section 4.2's challenge,
   proved, with a reference implementation that runs two forks side by side
   and shows byte-identical certificates and no reused one-time key.
4. **The ephemeral bottom gains what it claims:** the signing key of a file
   is independent of all stored state; say what this protects against
   beyond the ratchet alone (a stolen store yields no key for any signature
   already made, even at the current generation).
5. **The rotation log:** its format (a sealed append-only list in the
   catalogue), what a verifier does without it, and how a verifier detects
   a forked log.
6. **Standards fit:** which parts verify with unmodified RFC 8554, RFC 9708,
   RFC 9802 and FIPS 205 implementations, and which need ours.
7. **Whether a new mechanism beats the composition:** the owner asks for
   "some other discovered mechanism" too. Candidates to examine: MMM-style
   sum composition with lazily generated hash-based subtrees (no codebook
   size at all); few-time bottoms (FORS-like) selected by the address, to
   tolerate an accidental repeat; a ratchet that commits to the next
   codebook's root inside each generation, so rotation needs no reserved
   leaf.

## 6. Placement and who

A research thread like those that produced the squircle and the `pow`
kernel, with proofs, a reference implementation in a scripting language,
and vectors. Its result is ported to the house style in `stx_filesign`
only after the owner accepts it. FS0's LMS unit supports any number of
levels up to 3 (or RFC 8554's 8) so it does not wait on the research; an
SLH-DSA unit is added to FS0 if (B) is chosen.
