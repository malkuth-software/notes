# FS: `stx_filesign`, self-addressed signed files

Written by the GUI.Forms coordinator, 2026-11-19, for the owner and the
STXlib workers. Revision 2 (same day) takes the owner's second round of
rulings: the primitives split out (`FS0-crypto-primitives.md`), the
workstation threat model, underscore names analogous to Windows' and
macOS's tools, and pages on malkuthsoft.com. Revision 3 (same day) answers
the owner's question on ephemeral keys (section 4), records the names as
approved and renames Astra's wording. Status: the rulings below are
decided; the rest is a plan.

Source: Astra's (Codex) specification "STX Release Seal v1: Circular CMS
Endorsement with Ratcheted LMS Signing", STXlib `main` at
`ff919162626f8358d28a0d61c25f43ed14613cb1`, `docs/release-seal/` (TeX, PDF
whitepaper, JSON vectors). Astra wrote pure mathematics without the house
style. Companion note: "Circular Endorsement of Self-Hashing Files" in the
papers repository.

Wording: the owner avoids ritual words, so our code, tools and pages say
**sign**, **signed file**, **signature record** and **address**, not
"seal". Astra's title and markers are renamed (ruling 16): the format is
**STX Signed File v1**, and its markers are designed with our format in
FS1 (proposed: hash label `STXFSIG1`, front record `STXFHEAD`, end record
`STXFTAIL`). Astra's markers were an example format.

## 1. What it is, in plain words

Today a signed file carries a signature over a hash of the file *without*
the signature, kept in a region the hash skips (Authenticode's certificate
table, Apple's code-signature blob).

In an STX signed file, the last 64 bytes, the trailer `t`, are the file's
own address: the STX hash of the **entire** file, signature and
certificates included, equals `t`, and the publisher signs those 64 bytes.
One short number both names the file exactly and is what the publisher
vouched for. Making a file hash to a value written inside it used to need
brute force; this construction does it in one pass, with no search,
because the hash is built around the signature equation:
- the hash takes in everything but the signature's secret-dependent part,
  gives the value `a` a correct file must carry, and the publisher signs it;
- for a correct file, the signature check and the hash's closing condition
  are the same equation, so the finished file hashes to `a`;
- no other file can be a fixed point, and two different files with one
  address would give a collision in SHA3-512 or SHA-256.

Two signature suites: **Ed25519** (classical, small) and **LMS** (RFC 8554
hash-based signatures, resistant to quantum computers, 2,512-byte
signatures, 1,024 a key, with a private-key ratchet so that spent keys
cannot be recovered or regenerated).

Two carriers: an **envelope** (one file: optional front record, the payload
byte for byte, end record) and a **sidecar** (the records in a companion
file beside an unchanged native file, so a signed `.exe` or `.app` still
passes Windows and macOS checks; native signing, timestamping, notarisation
and stapling come first, STX signing last).

The signature is ordinary CMS (RFC 5652) with X.509 certificates: OpenJDK
verified both published fixtures, OpenSSL the Ed25519 one.

## 1.1 The format, as the owner tightened it (2026-11-19)

The owner's specification, from a discussion of 2026-11-19 ("this is the
way"): **file, hash, metadata, certificate**.

```text
signed file:      [ payload ... ][ self | size | name | version | platform | cert ][ locator ]
commitment chunk:                [ self | size | name | version | platform | cert ][ locator ]
```

- **`self`** is the circular hash of the **entire** file, from its first
  byte to the end of `cert`. It sits early in the trailer, before the
  metadata and the certificate, and the file is still genuinely
  self-referential: hashing the whole file gives `self`.
- **`cert`** is last, as is traditional, and is a conventional CMS
  SignedData container with X.509 certificates, so Windows and macOS (and
  `openssl`, `certutil -dump`, `security cms`) can parse it even where they
  do not recognise the algorithms inside. It endorses `self`.
- **The metadata** (size, name, version, platform) are discovery hints. They
  are inside the whole-file hash, so a downloaded file with altered metadata
  fails, but in a detached chunk they are not authenticated and need not be:
  "its preventing executable compromise, not metadata tampering that
  matters. metadata tampering is harmless in this concept" (owner).
- **The commitment chunk** `self ... cert` can be cut off the end of the file
  and distributed alone. It is small, and it is literally a fragment of the
  signed file, not a separate signature made for distribution.
- **An update store** is a rollup of commitment chunks. A client checks that
  each chunk's `cert` endorses its `self` under a pinned publisher identity,
  picks what it wants by the hints, fetches the file by `self` from any
  source, hashes the whole file, and accepts it only if the result is
  `self`. The file it receives ends with the same chunk.
- **The boundary** (owner): someone who can produce a valid certificate
  under the publisher's identity can replace the publisher entirely; that is
  outside what the format protects. It protects against anyone who controls
  distribution, mirrors, update servers or the network, but not the signing
  authority.

What changes from Astra's layout, and what does not:
- `self` moves from the very end to the start of the trailer, and the
  certificate becomes the last object. The mathematics is unchanged: the
  circular hash excludes `self` from its prefix label wherever it sits and
  handles it through the correction term, so its position is a format
  choice (FS1 rewrites the label and template for this order);
- the metadata join the prefix label `W`;
- the front-record option and the 88-byte fixed tail of Astra's example
  format go; the trailer is found through a small fixed locator after the
  certificate (ruling 24);
- for a native executable, the chunk is the sidecar; the OS still loads the
  unchanged native file.

In the combined construction (FS-R 4.2 and 4.4), `cert` carries the whole
chain in ordinary X.509 form: the codebook's certificate (issued by the
SLH-DSA fundamental key), the epoch key's certificate (issued
deterministically by the codebook leaf, an LMS signature), and the epoch
key's SLH-DSA signature over `self`. Sizes: about 21.8 KB a chunk with the
codebook certificate, about 13.6 KB if a rollup carries each codebook
certificate once. Deterministic issuance means the epoch certificate's
serial number and validity are derived from the epoch, never from a clock
(FS-R 4.2, challenge 2).

## 1.2 The certless form (owner, 2026-11-19)

Two forms, one construction (ruling 25):

```text
signed:     [ payload ... ][ self | size | name | version | platform | cert ][ locator ]
certless:   [ payload ... ][ self | size | name | version | platform ][ locator ]
```

- **Signed** (section 1.1): for signed builds on trusted hardware; `self`
  is endorsed by the certificate.
- **Certless:** the same trailer with no certificate. Its attestation chunk
  (`self` ... `locator`, about a hundred bytes) can be produced and sliced
  off like a signed one. It is a concise way to find a stored file, fetch it
  by its hash identity, and check that it is complete and unaltered. It
  says nothing about who made it: anyone can produce one.

**How the hash closes without a signature.** The circular hash's closing
term comes from the signature equation (the `v` and `J` of the
specification). With no signature both are fixed at zero, and the hash
reduces to: `self` is the SHA3-512 of the labelled file with the `self`
field left out, and hashing the whole file with the same function returns
`self`. It is the degenerate case of the same function, with its own suite
number in the descriptor, so:
- one verifier handles both forms;
- a certless trailer can never be read as a signed one, or a signed one
  downgraded to certless (the suite is inside the hashed label);
- `stx_verify` reports a certless file as "complete and unaltered,
  unsigned", never as verified.

**For files that cannot be changed** (a native executable that must stay
byte-identical), the certless record is a sidecar whose `self` is the
ordinary SHA3-512 of the unchanged file, marked as detached so it is not
confused with a self-referential trailer.

**Signed rollups of certless chunks.** A catalogue or update store can be
one signed file whose payload is a list of certless chunks: a single
signature then vouches for thousands of files, each still fetched by its
hash and checked for completeness on arrival.

## 2. Owner rulings

2026-11-19, first round:
1. The STXlib library is **`stx_filesign`**.
2. Astra's work is ported to the house style and linted.
3. The documentation includes a very careful exploration of the hashing and
   signing security: nothing up our sleeves.
4. A persistent facility, used with a new set of small programs that
   perform signing-equivalent tasks.
5. We sign our own files with it.
6. Demonstration mock-up dialogs compare it with signed Windows and
   Macintosh files.
7. The documentation wiki presents it as the future of file signing; it
   also makes finding files easier.
8. Released files come with a small metadata stub: name, version, public
   key, self-hash.
9. The catalogue: download a catalogue, pin a public certificate, read the
   metadata, choose a version, ask the server for the file with that
   self-hash.

2026-11-19, second round:
10. **The primitives are established independently** of the rest, and the
    owner guides a Fable instance through designing and adding them: SHA-256,
    SHA-512, SHA3-512, HMAC, Ed25519, LMS, a strict DER reader, CMS and X.509
    path validation (`FS0-crypto-primitives.md`).
11. **The LMS threat model** (section 4): the security prevents recovery,
    reuse and regeneration of spent signing keys. It is not meant to stop
    someone who obtains the private store and key from making signatures
    with the keys still ahead. The signer runs on a decently secured Mac or
    modern Windows machine (encrypted at rest, a secure device, best
    practice). Evil-maid and similar physical attacks are out of scope; they
    are for hardware people.
12. **The catalogue is accepted**, as proposed in section 6.
13. **Pages on malkuthsoft.com** present the open specification: its use,
    its benefits and its implementation references.
14. **Program names** use `_`, never `-`. They are modelled on the names of
    Microsoft's and Apple's signing programs (section 6), and avoid "seal".

2026-11-19, third round:
15. **The names of section 6 are approved** ("your proposals are good now").
16. **Astra's wording is renamed.** The markers in the published vectors are
    an example format, not the internal format we must use.
17. **Keys are ephemeral; the stored state is the power to grow new ones.**
    Signing keys come from the current state in a way that leaves them truly
    ephemeral: a spent key cannot be recovered, only the power to sign at the
    positions still ahead is kept. What is stored privately is the
    persistent state that generates new keys. Two programs signed at the
    same position are, for anyone holding both, evidence of theft and
    invalidate the whole chain. (The owner asked whether keys can also depend
    on fresh noise and be generated and used inside a secure enclave;
    section 4 answers.)

2026-11-19, fourth round:
18. **Three levels, pre-sparsified, and no capacity limit.** A few extra
    bytes on a large program are fine. The owner wants either three levels
    built pre-sparsified, or a discovered mechanism that keeps a persistent
    log, rotated forward, which signs new fresh keys that cannot be reused,
    with no inherent limit: fundamental truth (persistent use), ephemeral
    truth (one time only), and ratcheting (use of a seed); the codebook good
    for about 100,000 generations. Finding this is the research of
    `FS-R-unbounded-signing.md`.
19. **That approach is accepted** (owner): the store cannot make new old
    signatures; rotation forward with a publishable root identity; pragmatic
    use. Signing moves to a new machine by transferring the store and the
    private key. Forks (an older copy of a store used alongside the current
    one) are not prevented: security rests on the private key staying
    private, and on each ephemeral product being provably linked to the
    root and provably unique. FS-R section 4.1 quantifies what a fork
    exposes (one-time key reuse: about 2^45 work to forge after two uses)
    and how the theft rule contains it.
20. **Combine the stateless alternative with the ratchet; drop the theft
    rule.** "We are not psychic or omnipotent": the theft rule cannot be
    enforced, only the user trusted. With both combined, forks cannot
    collide; only someone who actually steals the codebook and the private
    key can endorse files, and then the key is compromised and out of our
    hands. The construction is FS-R section 4.2: deterministic one-time
    certificates of per-epoch SLH-DSA keys under a ratcheted LMS codebook,
    files signed by the epoch's SLH-DSA key, about 10.7 KB a file.
21. **The enclave device key is adopted, as one standard on every host**
    (FS-R section 4.3): each epoch's keys mix the ratchet step with
    `K · Q_e`, computed by a non-exportable P-256 key in the Secure Enclave
    (macOS) or the TPM 2.0 (Windows, Linux) on a hashed point. Moving to a
    new machine is re-enrolment under the fundamental key; there is no
    portable device key. A stolen store alone cannot sign.
22. **The format is file, hash, metadata, certificate** (section 1.1): `self`
    early in the trailer and still the hash of the whole file; a
    conventional, OS-parsable CMS certificate last; unauthenticated metadata
    hints; the trailer as a detachable commitment chunk; update stores as
    rollups of chunks.
23. **No million-leaf build, and device outputs may differ** (owner's
    constraints on ruling 21). The revision that meets them is FS-R 4.4: a
    lazy two-level codebook, and the device key used only to open the store
    (HPKE with standard ECDH), so it never enters a derivation and
    verification is identical everywhere. Proposed by the coordinator under
    those constraints; **confirmed by the owner** (2026-11-19).
24. **The trailer is found the typical way: a small fixed locator at the
    end** (owner: "whatever the typical approach is"). Formats that append
    data they cannot point to from a header end with a fixed-size record
    that says where the data starts: PDF's `startxref` offset and `%%EOF`,
    ZIP's end-of-central-directory record (whose backward search exists
    only because ZIP allows a variable comment after it), and the footers of
    self-extracting archives. So the file ends with a 16-byte locator: the
    trailer's length as an unsigned 64-bit big-endian integer, then an 8-byte
    magic (proposed `STXFTAIL`). A reader reads the last 16 bytes, checks the
    magic and the length against the file size with checked arithmetic, and
    parses the trailer forward; it never scans the payload. The certificate
    stays the last object; the locator is inside the whole-file hash and is
    part of the commitment chunk.
25. **Two forms: signed and certless** (section 1.2). Certless trailers and
    attestations carry no certificate; they are a concise way to find a
    stored file, retrieve it by hash identity and verify it is complete.

## 3. What STXlib has and lacks

Has: `stxlib::precedence` (BLAKE2s, WOTS+; its copyable `ChainState` and
save/restore stay as they are, for the precedence protocol only),
`fill_entropy` and `random::entropy_seed`, BLAKE2s, secure erasure, the
result shapes.

Lacks: the nine primitives of FS0; and `stx_filesign` itself: the carrier
reader and writer, the raw hash, verification policy, the LMS ratchet and
signer state, the programs, the stub and the catalogue.

## 4. The LMS signer: ephemeral keys, threat model and design

### 4.1 What the stored state is

The private store holds one thing: the state that generates the keys for
the positions still ahead (the epoch seed `S_j`, its position `j`, the tree
identity). Each signature advances it one way (HMAC-SHA512 from `S_j` to
`S_{j+1}`) and erases the old seed, so the key for a spent position cannot
be recovered or regenerated from anything that remains. That is the
owner's model (ruling 17), and Astra's ratchet already gives it.

One subtlety, stated plainly: for the **current** position, "the power to
sign there" and "the key" are the same thing in a hash-based scheme. The
state at position `j` can always rebuild the key for `j`, because that key
must be exactly the one whose public hash sits in the tree. What the
ratchet guarantees is that once `j` is spent, nothing kept can rebuild it.

### 4.2 Can keys also depend on fresh noise and still be correct?

**In one fixed tree, no.** The public key is the Merkle root over all 1,024
one-time public keys, fixed at enrolment. A one-time key drawn from fresh
noise at signing time has a different public hash, so the path to the root
fails and the signature is invalid. In a single tree, noise can enter only
at enrolment (the first seed and the tree identity) and in each signature's
randomiser `C`, which the scheme already draws fresh. (In Ed25519, by
contrast, the per-signature nonce is pure noise and the long-term key is
fixed.)

**With two levels, yes, and it is standard.** HSS (RFC 8554) allows more
than one level: the top tree (the ratchet's, fixed root, pinned in the
certificate) signs the public key of a lower tree, and the lower tree signs
the file. If the lower tree is generated **fresh from noise at signing
time**, used once and erased, then:
- the key that actually signs the file is random, never derivable from the
  stored state, and exists only during that signature: truly ephemeral;
- the stored state is only the top ratchet, the power to certify one fresh
  key at each position ahead;
- verification stays correct, because the top position vouches for whatever
  fresh key it certified;
- the wire format is ordinary HSS with two levels, which standard verifiers
  check.

Costs, computed from RFC 8554's sizes: the signature grows from 2,512 bytes
(one level) to 4,916 bytes (a height-10 top tree over a height-5 lower
tree, the smallest the RFC defines); generating the lower tree takes about
32,000 SHA-256 chain steps, a few milliseconds; the 31 unused lower leaves
are erased with it. Capacity stays 1,024 signatures a top tree.

**Chosen: the combined construction** (rulings 18 and 20; FS-R section
4.2), which replaced the plain three levels below. Earlier choice,
superseded in its details: **three levels, and no capacity limit** (ruling 18). The per-file
signature is ordinary HSS with three levels (a ratcheted codebook, a
generation tree, a fresh bottom tree): about 7,800 bytes. Rotation to a new
codebook, certified by a persistent fundamental key and recorded in a
public log, removes the limit. The design and what must be proved are in
`FS-R-unbounded-signing.md`.

### 4.3 Inside a secure enclave?

**Not on today's Macs and PCs.** Apple's Secure Enclave runs only Apple's
own key operations (P-256 keys that never leave it); a third party cannot
run hash-based signing inside it. A TPM likewise offers fixed RSA and ECC
operations. Intel's SGX enclaves are gone from client processors. So the
key generation and signing run in the signer's process memory, and the
enclave or TPM protects what is stored: the state file is encrypted under a
wrapping key that never leaves the enclave or TPM, unwrapped only for the
moment of advancing it, and the ephemeral keys are erased after use. The
design is ready to move inside if programmable enclaves appear.

### 4.4 Theft shows itself (superseded by ruling 20)

Ruling 20 drops this rule: it cannot be enforced, and in the combined
construction honest forks are identical, so a different signature at one
codebook leaf can only come from a stolen store. The text below is kept as
the reasoning that led there.


Every LMS signature carries its position. Two different files signed by
the same tree at the same position are, to anyone holding both, public
proof that the key was misused or stolen, and in a one-time scheme they
also let others forge. So:
- `stx_assess`, `stx_verify` and the catalogue treat any such pair as
  revocation of the **whole** chain, and say why;
- with two levels, the evidence is two different fresh keys certified at one
  top position, equally visible;
- the publisher publishes the pair as the revocation evidence, and rolls
  over to a new key under a new certificate.

### 4.5 Threat model (owner)

- Protected: recovery, reuse and regeneration of spent keys.
- Not protected: someone holding the live store and its key can sign at the
  positions ahead; revocation, the catalogue and the theft rule of 4.4
  handle it.
- Where it runs: a decently secured Mac or modern Windows machine
  (FileVault or BitLocker, the wrapping key in the keychain with the Secure
  Enclave, or in the TPM). No hardware security module. Evil-maid and
  similar physical attacks are out of scope.
- The one silent way to reuse a position, restoring an old copy of the
  store, is guarded twice: the signer refuses a position at or below the
  highest in its public journal or the publisher's catalogue, and the store
  is excluded from backups by default. In the combined construction (ruling
  20) a restored store is simply a fork, and forks are harmless.

### 4.6 The state machine

Astra's order is kept: consume (advance and persist the ratchet, erase the
old seed) before computing any signature; prepare (with two levels: draw
and build the fresh lower tree, certify it at the top position); finish
once; erase the ephemeral key; on any failure the position is burned and
nothing is emitted. The store file is replaced atomically (write, flush,
rename).

## 5. Stages

| Stage | Contents | Done when |
|---|---|---|
| FS0 | The nine primitives (`FS0-crypto-primitives.md`), owner-guided with a Fable instance | each section's own criteria |
| FS1 | Our format's markers and records (renamed from Astra's example), then the carrier reader and the raw hash (spec sections 1-3): the 88-byte tail, front-copy equality, envelopes and sidecars (two handles), the total raw hash with both probes, the correction and the malformed-input rules; the `M_0` templates (Ed25519: zero only `s`; LMS: zero only the 67 chain words) | **first acceptance**: from Astra's JSON vectors (in their example format, to prove the mathematics), rebuild each object, match its length and ordinary SHA-256, then the full STX hash against `trailer`; also `anchor_input_sha256`, `empty_raw_hash`, the LMS `candidate_k`, and the two LMS mutations; then our own vectors in the renamed format, with the CMS checked by OpenSSL and OpenJDK |
| FS2 | Verification: detached CMS on a trailer, and full verification of a file (address, signature, path to an independently configured anchor, usage, validity, revocation, publisher, product, channel, rollback floor, PQ-only policy) | a valid detached signature on a changed file fails full verification; an unauthorised root, an expired certificate, a classical issuer under PQ-only policy and a release below the floor each give their own outcome |
| FS3 | The signer, built against the verifier: fixed templates, two-phase Ed25519 and LMS, self-verification before publishing; LMS enrolment with the ratchet as specified (`public_test_ratchet` first), the public cache (98,272 bytes) checked against the root; separate keys for tests, releases and certification | emitted signatures verified by independent verifiers |
| FS4 | The workstation signer (section 4): the state encrypted under an enclave or TPM wrapping key, atomic replacement, the journal and catalogue guard, consume before sign, ephemeral lower keys (if two levels are chosen), erase after use, burn on failure, the same-position theft rule in the verifier | the failure table exercised (crash before and after consume, lost output, restored old store refused by the guard, concurrent finish refused, exhaustion) |
| FS5 | The programs, the stub and the catalogue (section 6) | each program round-trips the fixtures; a catalogue fetch by self-hash verified end to end |
| FS6 | Our own files signed; the mock-up dialogs; the malkuthsoft.com pages and the wiki page (section 7) | the acceptance matrix across both suites, both carriers and both front settings; a natively signed PE on Windows and thin, universal and bundled deliverables on macOS verified before and after the round trip |

The security document (section 8) is written alongside FS1-FS4.

## 6. The programs, the stub and the catalogue

**What Microsoft and Apple ship** (the model for our names):

| Task | Windows | macOS |
|---|---|---|
| Sign | `signtool sign` (Authenticode); PowerShell `Set-AuthenticodeSignature` | `codesign --sign`; `productsign` (installer packages) |
| Verify a signature | `signtool verify`; `Get-AuthenticodeSignature` | `codesign --verify`; `pkgutil --check-signature` |
| Would the system allow it | SmartScreen, App Control (WDAC) policies | `spctl --assess` (Gatekeeper) |
| Show signature details | `signtool verify /v`; Sysinternals `sigcheck` | `codesign --display` |
| Hash a file | `certutil -hashfile` | `shasum` |
| A signed list of file hashes | catalog files: `makecat`, then `signtool sign` on the `.cat` | none |
| Keys and certificates | `certutil`, `certmgr` | `security` (keychain, `security cms`) |
| Notarisation, tickets | none | `notarytool`, `stapler` |

Windows' catalog files are the closest existing idea to our catalogue: a
signed list of hashes that vouches for files that carry no signature of
their own.

**Our programs** (approved 2026-11-19; `_` only, no "seal"):

| Program | Like | Task |
|---|---|---|
| `stx_sign` | `signtool sign`, `codesign --sign` | sign a file as an envelope or with a sidecar |
| `stx_verify` | `signtool verify`, `codesign --verify` | verify a signed file, or a native file with its sidecar |
| `stx_assess` | `spctl --assess` | judge a file against a policy: pinned publishers, channels, rollback floors, revocation |
| `stx_inspect` | `codesign --display`, `sigcheck` | show a file's address, publisher, certificates, suite, leaf index |
| `stx_filehash` | `certutil -hashfile`, `shasum` | print a file's address, without trust checks |
| `stx_catalog` | `makecat` | write metadata stubs and catalogues, and check them |
| `stx_keys` | `certutil`, `security` | enrol a key, show its public state and leaves left, burn, rotate |
| `stx_fetch` | none | fetch a file from a catalogue by self-hash and verify it |
| `stx_unpack` | `pkgutil --expand` | take the native payload out of a verified envelope |

**The metadata stub** is the commitment chunk of section 1.1 (ruling 22):
self-hash, size, name, version, platform and the certificate, cut from the
end of the signed file. The public key travels in the certificate.

**The catalogue (accepted):** a rollup of commitment chunks, hosted on
malkuthsoft.com; since each chunk carries its own proof, the rollup itself
needs no separate signature (it may still be a signed file for
convenience). A client pins a publisher certificate, downloads and
verifies the catalogue, picks a version, and asks the server for the file
with that self-hash; what arrives must hash to that self-hash and verify
under the pinned key. Any server or mirror can then serve any file, and no
file name or URL has to be trusted: the "finding files easier" part.

## 7. Using it ourselves, and showing it

- **Our files:** the SDK and the products' release files get a sidecar
  after native signing; our install scripts verify it before use.
  Development and test keys are separate from release keys.
- **Mock-up dialogs:** GUI.Forms dialogs for verified publisher, product,
  version, channel and address; a changed file; an unknown publisher; a
  revoked certificate; a rollback. Each beside a description of what Windows
  (SmartScreen, the publisher prompt) and macOS (Gatekeeper) show in the same
  case. Drawn in our design language; the platforms are described, not
  imitated.
- **malkuthsoft.com pages** (owner): the open specification, how to use it,
  its benefits, and implementation references (the specification and its
  vectors, `stx_filesign`, the programs). Claims held to what the security
  document shows.
- **The wiki page:** the future of file signing, linking those pages.

## 8. The security document: nothing up our sleeves

It explains, for a careful reader:
- every constant and its origin: SHA-2's (fractional parts of square and
  cube roots of primes), SHA-3's round constants (a linear feedback shift
  register), Ed25519's curve and base point, the LMS type numbers, and our
  domain strings, plain ASCII with no tuning;
- what each primitive is trusted for, and what breaks if it falls (SHA3-512
  and SHA-256 collisions: the file binding; SHA-256 one-wayness of chain
  words: past LMS leaves; HMAC as a pseudorandom function: the ratchet);
- the circular construction and its theorems, in plain words beside the
  proofs;
- the threat model of section 4 (owner), and the index guard against a
  restored store;
- the honest limits: the LMS suite's file binding inherits SHA-256's
  collision bound; no concrete quantum security level is claimed for
  SHA-256; LMS signatures show their leaf index; the ratcheted key derivation
  is allowed by RFC 8554 but is not NIST SP 800-208's single-seed method, so
  no SP 800-208 conformance is claimed; Ed25519 is classical only;
- side channels: how constant time was achieved and checked;
- what was verified independently and what was not (Windows admission and
  notarisation are not yet tested).

## 9. Placement

STXlib work, beside the GUI.Forms push to 1.0; it does not gate GUI.Forms
1.0. FS0 is owner-guided. GUI.Forms and the products may use it later (the
installers, Plan Paint checking downloads) through the stx pin.

## 10. Open questions

None as of 2026-11-19.
