# FS: `stx_filesign`, self-addressed signed files

Written by the GUI.Forms coordinator, 2026-11-19, for the owner and the
STXlib workers. Revision 2 (same day) takes the owner's second round of
rulings: the primitives split out (`FS0-crypto-primitives.md`), the
workstation threat model, underscore names analogous to Windows' and
macOS's tools, and pages on malkuthsoft.com. Status: the rulings below are
decided; the rest is a plan.

Source: Astra's (Codex) specification "STX Release Seal v1: Circular CMS
Endorsement with Ratcheted LMS Signing", STXlib `main` at
`ff919162626f8358d28a0d61c25f43ed14613cb1`, `docs/release-seal/` (TeX, PDF
whitepaper, JSON vectors). Astra wrote pure mathematics without the house
style. Companion note: "Circular Endorsement of Self-Hashing Files" in the
papers repository.

Wording: the owner avoids ritual words, so our code, tools and pages say
**sign**, **signed file**, **signature record** and **address**, not
"seal". The specification's title and its wire magic are Astra's (question
1).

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

## 3. What STXlib has and lacks

Has: `stxlib::precedence` (BLAKE2s, WOTS+; its copyable `ChainState` and
save/restore stay as they are, for the precedence protocol only),
`fill_entropy` and `random::entropy_seed`, BLAKE2s, secure erasure, the
result shapes.

Lacks: the nine primitives of FS0; and `stx_filesign` itself: the carrier
reader and writer, the raw hash, verification policy, the LMS ratchet and
signer state, the programs, the stub and the catalogue.

## 4. The LMS signer: threat model and design

**What it protects.** Once a leaf is used, its one-time key cannot be
recovered, used again or regenerated from anything that remains: the
ratchet (HMAC-SHA512 from each epoch seed to the next) runs one way, and
each step erases the seed it came from. A thief who later takes the
current store cannot sign at a past leaf; the specification's past-leaf
theorem gives the bound.

**What it does not protect** (owner): a thief with the live store and its
key can sign at the leaves still ahead. That is handled outside the
mathematics: revocation of the release certificate, the catalogue (which
lists every published release), and version floors.

**Where it runs.** A best-practice workstation: FileVault or BitLocker, the
store's key held by the operating system's secure key storage (the macOS
keychain, with the Secure Enclave where it applies; Windows' TPM-backed key
storage). No hardware security module. The specification's "protected
profile" (an isolated module with rollback-resistant state) is replaced by
this workstation profile; the wire format and vectors do not change.

**The one remaining way to reuse a leaf**, and its guard. In the
workstation profile, restoring an old copy of the store (a backup, a disk
image) would bring back a spent seed, and signing twice with one LM-OTS key
can let others forge. The guard needs no hardware: every published LMS
signature shows its leaf index, so the signer keeps a public journal of the
indices it has used, and before signing checks the next index against the
higher of its journal and the publisher's catalogue; it refuses any index at
or below one already published or journalled. The store is also excluded
from backups by default.

**The state machine** keeps the specification's order: consume (advance and
persist the ratchet, erase the old seed) before computing any signature;
prepare; finish once; on any failure the leaf is burned and nothing is
emitted. Atomic replacement of the store file (write, flush, rename).

## 5. Stages

| Stage | Contents | Done when |
|---|---|---|
| FS0 | The nine primitives (`FS0-crypto-primitives.md`), owner-guided with a Fable instance | each section's own criteria |
| FS1 | The carrier reader and the raw hash (spec sections 1-3): the 88-byte tail, front-copy equality, envelopes and sidecars (two handles), the total raw hash with both probes, the correction and the malformed-input rules; the `M_0` templates (Ed25519: zero only `s`; LMS: zero only the 67 chain words) | **first acceptance**: from the JSON vectors, rebuild each object, match its length and ordinary SHA-256, then the full STX hash against `trailer`; also `anchor_input_sha256`, `empty_raw_hash`, the LMS `candidate_k`, and the two LMS mutations |
| FS2 | Verification: detached CMS on a trailer, and full verification of a file (address, signature, path to an independently configured anchor, usage, validity, revocation, publisher, product, channel, rollback floor, PQ-only policy) | a valid detached signature on a changed file fails full verification; an unauthorised root, an expired certificate, a classical issuer under PQ-only policy and a release below the floor each give their own outcome |
| FS3 | The signer, built against the verifier: fixed templates, two-phase Ed25519 and LMS, self-verification before publishing; LMS enrolment with the ratchet as specified (`public_test_ratchet` first), the public cache (98,272 bytes) checked against the root; separate keys for tests, releases and certification | emitted signatures verified by independent verifiers |
| FS4 | The workstation signer (section 4): store in the OS key storage, atomic replacement, the journal and catalogue index guard, consume before sign, burn on failure | the failure table exercised (crash before and after consume, lost output, restored old store refused by the guard, concurrent finish refused, exhaustion) |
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

**Our programs** (proposed names; `_` only, no "seal"):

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

**The metadata stub:** name, version, public key, self-hash. Proposed form:
a small text record (the key as its certificate fingerprint, the self-hash
as the 64-byte address in hex), itself signed, so the stub is self-addressed
too.

**The catalogue (accepted):** a signed list of stubs, hosted on
malkuthsoft.com. A client pins a publisher certificate, downloads and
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

1. **The specification's own wording.** Its title ("Release Seal") and its
   wire magic (`STXSEAL1` in the hash label, `STXHEAD1`, `STXTAIL1`) are
   Astra's. Renaming the magic (for example to `STXSIGN1`) changes the hash
   input, so the published vectors must be regenerated. Keep the wire magic
   as published and rename only the title and prose, or rename both and have
   Astra regenerate the vectors?
2. **The program names** in section 6.
