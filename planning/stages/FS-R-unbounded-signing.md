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

## 2. Requirements, as stated for the research

| # | Requirement |
|---|---|
| R1 | No inherent limit on the number of signatures a publisher identity can make |
| R2 | A spent key can never be recovered, reused or regenerated from anything kept |
| R3 | The key that signs a file is ephemeral: fresh from noise, used once, erased |
| R4 | Misuse is evident: two different signatures at one position, at any level, prove theft and void the chain |
| R5 | The private state is small and moves only forward (a ratcheted seed) |
| R6 | A public, append-only log records every forward rotation, so anyone can follow the chain from the fundamental key to the current one |
| R7 | The codebook (the ratcheted top layer) covers about 100,000 generations before it must rotate |
| R8 | Quantum resistant throughout: hash-based, no discrete logarithm or factoring |
| R9 | Each file's signature stays verifiable by standard tools wherever the construction allows (RFC 8554 HSS, RFC 9708 CMS, RFC 9802 X.509) |
| R10 | The threat model of `FS-filesign.md` 4.5: theft of the live store lets the thief sign ahead, which R4 and revocation expose; past positions stay safe |
| R11 | Signing moves to a new machine by transferring the store and the private key (owner, 2026-11-19) |
| R12 | Forks (two stores from one, used at once) are not prevented; their consequences are stated, detected and contained (section 4.1) |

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

## 5. What the research must establish

1. **Forward security across rotations:** with the ratchet and erasure,
   stealing the state at any time gives no signature at any spent position,
   at any level, including in earlier codebooks; extend Astra's past-leaf
   theorem to three levels and to the rotation step.
2. **Unboundedness, honestly stated:** with (B), the limit is SLH-DSA's
   stated bound on its own signatures (2^64), each of which certifies a
   codebook of about a billion file signatures; with (A), no bound but a
   growing chain. Say what each costs a verifier.
3. **Theft evidence is complete:** every reuse of a one-time key at any level
   yields a publicly checkable pair, and no honest behaviour produces one;
   and the forgery work after r reuses at a certifying level (section 4.1,
   from about 2^45 at r = 2), with and without a few-time scheme there.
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
