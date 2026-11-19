# FS0: cryptographic primitives for STXlib (handoff)

Written by the GUI.Forms coordinator, 2026-11-19 (two-level HSS added the same day), for the owner and the
Fable instance the owner will guide through these implementations
("I want to hand-hold those implementations myself"). Each section below
stands alone: it can be designed, built and reviewed without the others,
except where it names a dependency. Design decisions (names, headers,
where each lives in STXlib) belong to that work; this note gives scope,
references, vectors and pitfalls, and suggests rather than decides.

Who needs them:
- `stx_filesign` (stage FS, `FS-filesign.md`): all nine;
- the appliance image (ROADMAP-1.0 M4): Ed25519-signed program packages and
  trusted keys in the read-only root, so Ed25519 and SHA-512 at least.

What STXlib already has, and keeps as it is: BLAKE2s (`stxlib/hash.hpp`),
`stxlib::precedence` (WOTS+ over BLAKE2s, with its reference vectors),
`fill_entropy` and `random::entropy_seed` (fail closed), secure erasure,
and the result shapes (`Status`, `Result<Value>`, `ErrorRecord`, the gate).

Rules for all nine (STXlib's own and the house style):
- no exceptions in release builds; failures are values;
- no `std::` in public headers;
- no third-party code; OpenSSL, BoringSSL, libsodium, OpenJDK and the RFC
  reference code are **test oracles only**, run beside our tests, never linked;
- constant time on secret data: no branch, table index or loop bound that
  depends on a secret; checked with a tool (a timing-leak detector such as
  dudect-style statistics, or a ctgrind-style taint run under Valgrind or
  MSan) and by reading the generated code of the inner loops;
- secrets live in named storage that is erased on every exit path and is
  not copyable;
- checked arithmetic on every length; streaming interfaces (init, update,
  final) where input can be large;
- exhaustive vector tests in the suite, and a fuzz entry point for each
  parser.

---

## 1. SHA-256

- **Standard:** FIPS 180-4, section 6.2.
- **Needed for:** LMS and LM-OTS (every hash in RFC 8554), HMAC-SHA256, the
  ordinary file digest the seal vectors check first, CMS digest fields.
- **Shape:** streaming (init, update, final) plus one-shot; a fixed 32-byte
  digest record; no allocation.
- **Vectors:** NIST CAVP byte-oriented short, long and Monte Carlo messages
  (SHAVS); the FIPS 180-4 examples ("abc", the 448-bit message, a million
  "a").
- **Pitfalls:** the length is a 64-bit **bit** count (overflow above 2^61
  bytes must be a failure, not a wrap); padding when the message fills the
  block exactly or leaves fewer than 9 bytes.
- **Speed:** a portable scalar version first. ARMv8 SHA-2 instructions and
  x86 SHA-NI later, behind STXlib's dispatch, bit-identical to scalar.
- **Done when:** all CAVP vectors pass, and a differential fuzz against an
  oracle finds nothing over random lengths and split points.

## 2. SHA-512

- **Standard:** FIPS 180-4, section 6.4.
- **Needed for:** Ed25519 (RFC 8032 hashes with SHA-512), HMAC-SHA512 (the
  LMS ratchet).
- **Shape and pitfalls:** as SHA-256, with 128-byte blocks, 80 rounds, a
  128-bit bit-length field (the high half is zero for any real input, but
  must be written).
- **Vectors:** NIST CAVP SHA-512 sets; the FIPS examples.
- **Done when:** as SHA-256.

## 3. SHA3-512

- **Standard:** FIPS 202 (Keccak-f[1600], rate 576 bits for SHA3-512,
  domain suffix `01` then pad10*1).
- **Needed for:** the seal's whole-file hash (`S = SHA3-512`).
- **Shape:** a Keccak-f[1600] permutation as its own internal unit, then the
  sponge; streaming. A permutation shared with SHAKE later is fine but not
  required.
- **Vectors:** NIST CAVP SHA3 byte-oriented sets (short, long, Monte Carlo);
  the Keccak team's known-answer tests for the permutation.
- **Pitfalls:** the SHA-3 domain bits differ from original Keccak (a classic
  mistake gives Keccak-512, which fails the vectors); lane byte order is
  little-endian.
- **Done when:** all CAVP vectors pass, plus the differential fuzz.

## 4. HMAC (SHA-256 and SHA-512)

- **Standard:** RFC 2104 and FIPS 198-1.
- **Needed for:** the LMS private-key ratchet: `HMAC-SHA512` keyed by the
  epoch seed, `HMAC-SHA256` keyed by the leaf master.
- **Shape:** generic over the hash (a template on a declared choice of
  hash, house style section 7), streaming; the key is secret storage.
- **Vectors:** RFC 4231 (HMAC-SHA256 and HMAC-SHA512, including keys longer
  than the block); NIST CAVP HMAC.
- **Pitfalls:** keys longer than the block are hashed first; the inner and
  outer pads are erased with the key; comparison of MACs (when used for
  checking) is constant time.
- **Done when:** RFC 4231 and CAVP vectors pass.

## 5. Ed25519

- **Standard:** RFC 8032 (pure Ed25519, not Ed25519ph or Ed25519ctx).
- **Depends on:** SHA-512.
- **Needed for:** the seal's classical suite and the appliance packages.
- **Scope:**
  - field arithmetic modulo 2^255 - 19 and scalar arithmetic modulo the group
    order `l`, constant time;
  - key generation from 32 secret bytes (entropy port);
  - signing and verification;
  - **strict verification**: canonical point encodings (y < p), reject the
    identity and small-order points for `A` and `R`, canonical `s` (s < l),
    and the cofactorless equation as the seal specification states it
    ([s]B - [c]A = R with points checked to be in the prime-order subgroup);
  - the **two-phase signing** the seal needs: prepare (a fresh secret nonce
    `r` and its public point `R = [r]B`, held in a one-shot handle), then
    finish on a message chosen afterwards (`s = r + c x mod l`), the handle
    consumed exactly once. A nonce is never reused; the handle cannot be
    copied.
- **Vectors:** RFC 8032 section 7.1; Project Wycheproof's Ed25519 sets (they
  catch malleability and non-canonical encodings); the "Taming the many
  EdDSAs" edge-case vectors for the verification-rule choices.
- **Pitfalls:** variable-time scalar multiplication or table lookups on the
  secret; accepting non-canonical `s`; deriving the nonce wrongly in
  ordinary signing (RFC 8032 derives it from the key hash and the message;
  the two-phase mode draws it from entropy instead, which the seal requires
  and the handle enforces).
- **Done when:** all vectors pass with the verification rules documented, and
  the constant-time check is recorded.

## 6. LMS and HSS (hash-based signatures)

- **Standard:** RFC 8554. Profiles for `stx_filesign`: HSS with L = 1,
  LMS_SHA256_M32_H10 (type 6), LMOTS_SHA256_N32_W4 (type 3), as in Astra's
  vectors; and, if the owner chooses two levels (FS-filesign section 4.2),
  HSS with L = 3 (ruling 18 in FS-filesign): an H20 or H15 codebook (types 8
  and 7), H10 generation trees (type 6) and fresh H5 bottom trees (type 5).
  Support any L from 1 to 8 (RFC 8554's range) and all five SHA-256 M32 tree
  types, so this unit does not wait on the research in
  `FS-R-unbounded-signing.md`.
- **Depends on:** SHA-256 (and HMAC for the seal's ratchet, which lives in
  `stx_filesign`, not here).
- **Scope:**
  - LM-OTS: key generation from given private elements, signing, and the
    candidate public key computation (RFC 8554 Algorithm 4b);
  - LMS: tree construction from the leaves' public keys, the authentication
    path, signing, verification (Algorithm 6a, including the root
    reconstruction);
  - HSS with any number of levels: the public key and signature encodings
    (`u32(L) || ...`), exact lengths (60-byte key; 2,512-byte signature with
    one level, 4,916 with two, about 7,800 with the three-level profile);
  - sparse public-node storage for large trees: keep the upper levels, rebuild
    a bottom subtree on demand and check it against them;
  - fresh lower-tree generation from caller-supplied entropy, for the
    two-level profile, with the tree's private material in erasable storage;
  - exposing the intermediate values the seal hashes: the candidate LM-OTS
    public key `K'` and the candidate root `T'`;
  - a signing interface that takes the leaf's private elements from the
    caller (key derivation and state are `stx_filesign`'s job), and the
    two-phase preparation (leaf index, randomiser `C`, `K_q`, siblings
    before the message);
  - **a caller-supplied randomiser `C`**: the chosen construction derives
    `C` deterministically from the leaf secret and the message, so that two
    copies of a store sign byte-identically (FS-R section 4.2); the unit
    takes `C` as an input rather than drawing it.
- **Vectors:** RFC 8554 Appendix F test cases (both); the seal's own LMS
  fixture (`docs/release-seal/stx-release-seal-v1-vectors.json`); an
  independent verifier as oracle (for example the Cisco reference
  implementation or OpenJDK's HSS/LMS verifier, test-only).
- **Pitfalls:** the checksum and its left shift; the index prefixes in every
  chain hash (`I || u32(q) || u16(i) || u8(j)`); the D_PBLC, D_LEAF,
  D_INTR, D_MESG constants (`8080`, `8282`, `8383`, `8181`); exact input
  consumption (reject trailing bytes); never signing twice with one leaf
  (enforced by the caller's state; this unit must make a second signature
  with the same handle impossible).
- **Done when:** both RFC test cases and the seal fixture verify; a signature
  this unit makes verifies under the oracle.

## 7. A strict DER reader (and a minimal writer)

- **Standard:** ITU-T X.690 (DER), with X.680 for the types.
- **Needed for:** CMS and X.509.
- **Scope:** a reader over a borrowed byte span that never allocates and
  never recurses without a bound (house style: bounded recursion over
  runtime-shaped data): tag, length, value; SEQUENCE, SET, INTEGER, BIT
  STRING, OCTET STRING, NULL, OBJECT IDENTIFIER, UTCTime, GeneralizedTime,
  the string types, context-specific tags, explicit and implicit tagging. A
  minimal writer for what the seal's signer must emit (the CMS template).
- **Strictness (reject, with a named reason):** non-minimal lengths,
  indefinite lengths, high-tag-number forms used for low tags, non-minimal
  INTEGERs, unused bits nonzero in BIT STRING padding, SET OF not in DER
  order, trailing bytes after the outermost object, lengths beyond the
  buffer, depth beyond a fixed limit, OIDs with non-minimal subidentifiers.
- **Vectors:** hand-made corpora of valid and invalid encodings for each
  rule; Wycheproof's ASN.1 and X.509 cases where they apply; a fuzz entry
  point (it is a parser of hostile input).
- **Done when:** each strictness rule has a passing and a failing case, and
  the fuzzer has run without findings for a recorded time.

## 8. CMS SignedData (the seal's profile)

- **Standard:** RFC 5652, with RFC 8419 (EdDSA in CMS) and RFC 9708 (HSS/LMS
  in CMS).
- **Depends on:** the DER reader, SHA-256 and SHA-512 (for the digest
  algorithm fields), Ed25519 and LMS (for the signature).
- **Scope:** read and write exactly one shape: ContentInfo signedData;
  SignedData version 1; one digest algorithm; id-data with absent eContent
  (detached content); certificates present; CRLs absent; one SignerInfo,
  version 1, issuerAndSerialNumber, no signed or unsigned attributes, a raw
  signature in an OCTET STRING. Locate the signature bytes (the seal zeroes
  them in its template). Select the signer's certificate by issuer and
  serial, uniquely.
- **Not in scope:** the general CMS grammar, signed attributes, enveloped
  data, countersignatures.
- **Vectors:** the two seal fixtures; RFC 8419 and RFC 9708 examples;
  OpenSSL (`cms -verify`) and OpenJDK as oracles on emitted structures.
- **Pitfalls:** with signed attributes the signature covers their encoding,
  not the content; the seal forbids them, and the reader must reject them,
  not ignore them.
- **Done when:** both fixtures parse, the template's signature location is
  exact, and a structure this unit writes verifies under both oracles.

## 9. X.509 certificates and path validation

- **Standard:** RFC 5280 (certificates and the path validation algorithm,
  section 6), RFC 8410 (Ed25519 keys and signatures in certificates), RFC
  9802 (HSS/LMS in X.509).
- **Depends on:** the DER reader; Ed25519 and LMS for signature checks;
  SHA-256 and SHA-512.
- **Scope:**
  - parse certificates (version 3), the extensions the seal's policy reads:
    BasicConstraints, KeyUsage, ExtendedKeyUsage (id-kp-codeSigning),
    NameConstraints, SubjectKeyIdentifier and AuthorityKeyIdentifier;
    reject unknown critical extensions;
  - path validation from a leaf through supplied intermediates to an
    independently configured trust anchor at a given evaluation time:
    signatures, validity, CA flags and path length, key usage, EKU
    restrictions, name constraints, algorithm policy (including a PQ-only
    policy that rejects a classical issuer able to replace an LMS leaf);
  - revocation as an input the caller supplies (a CRL the caller fetched),
    with "unknown" or "stale" a distinct result that strict policy rejects;
    no network access in this unit;
  - at most eight certificates, duplicates rejected.
- **Not in scope:** fetching (AIA, OCSP over HTTP), policy-mapping
  extensions beyond rejecting them when critical, RSA and ECDSA (unless the
  owner adds them for interoperability; not needed by the seal).
- **Vectors:** the seal fixtures' chains (an Ed25519 chain; an LMS root
  issuing an LMS release certificate); the NIST PKITS path validation suite
  for the rules it covers with our algorithms (PKITS uses RSA, so it serves
  the logic only if RSA is added, otherwise as a model for hand-made cases);
  Wycheproof's X.509 cases; OpenSSL and OpenJDK as oracles.
- **Pitfalls:** time comparison across UTCTime and GeneralizedTime; trusting
  a root shipped inside the file (never: the anchor comes from
  configuration); name constraints applied to the wrong names.
- **Done when:** both fixtures' paths validate with their test roots at the
  vectors' `trust_time`, and each rejection case has its own outcome.

## 10. SLH-DSA (required since 2026-11-19)

- **Standard:** FIPS 205 (SLH-DSA, formerly SPHINCS+).
- **Needed for:** the chosen construction (`FS-R-unbounded-signing.md`
  section 4.2): the persistent fundamental key that certifies codebooks,
  **and** each epoch's key, derived deterministically from a ratchet step,
  that signs every file. Required: key generation from given seeds (FIPS
  205's internal key generation), randomised signing, verification.
- **Depends on:** SHA-256 and SHA-512 (the SHA2 parameter sets) or SHAKE (not
  in this list; SHA2 sets avoid it).
- **Scope:** key generation, signing and verification for one or two SHA2
  parameter sets (128s at 7,856-byte signatures is the likely choice: the
  fundamental key signs rarely); the X.509 and CMS encodings in the IETF
  documents for SLH-DSA, checked at implementation time.
- **Vectors:** NIST ACVP SLH-DSA vectors; an independent implementation as
  oracle.
- **Done when:** ACVP vectors pass and a certificate it issues validates
  under an independent verifier.

## 11. P-256 ECDH and HPKE (required since 2026-11-19)

- **Standards:** FIPS 186-5 and SEC 2 (P-256), RFC 9180 (HPKE: DHKEM(P-256,
  HKDF-SHA256), base mode), RFC 5869 (HKDF).
- **Needed for:** wrapping the signer's store to the device key
  (`FS-R-unbounded-signing.md` section 4.4): the store is encrypted to the
  device's public key, and opening it needs one ECDH inside the device.
  Also the move to a new machine (re-wrapping to the new device's key).
- **Depends on:** SHA-256 and HMAC (HKDF), ChaCha20-Poly1305 (section 13).
- **Scope:** P-256 point validation and constant-time scalar
  multiplication for the sender's side (the ephemeral key), the DHKEM
  encapsulation, HKDF, the HPKE key schedule and seal/open in base mode; the
  recipient's ECDH is delegated to the device provider (section 12) so the
  device key never leaves the hardware.
- **Vectors:** RFC 9180 Appendix A test vectors for DHKEM(P-256,
  HKDF-SHA256) with ChaCha20-Poly1305; Wycheproof ECDH P-256 cases (invalid
  points, which must be rejected).
- **Done when:** the RFC vectors pass, invalid points are refused, and a
  store wrapped on one host opens through a device on another host's
  provider when re-wrapped to it.
- *Withdrawn:* hash-to-curve (RFC 9380), which an earlier revision needed;
  the device no longer enters any derivation.

## 12. Device key providers (platform code)

- **Needed for:** opening the store (section 11): create a non-exportable
  P-256 key, return its public point, compute the ECDH shared value with an
  ordinary peer point (the HPKE ephemeral key), delete the key; report "no
  device" as its own result. Platform calls, in STXlib's platform layer,
  one per host behind one interface.
- **macOS:** Security framework, a Secure Enclave key
  (`kSecAttrTokenIDSecureEnclave`), `SecKeyCopyKeyExchangeResult` with
  standard ECDH: the documented use.
- **Windows:** CNG's Microsoft Platform Crypto Provider (TPM 2.0), an ECDH
  P-256 key, `NCryptSecretAgreement`; confirm on hardware how the raw shared
  value, or an HPKE-compatible derivation of it, is obtained.
- **Linux:** TPM 2.0 commands over `/dev/tpmrm0`: a minimal marshaller for
  CreatePrimary, Create, Load and ECDH_ZGen, written in STXlib.
- **Note:** devices may compute different values for the same inputs only
  in the sense that each has its own key; nothing a device computes is ever
  published, so verification of signed files never depends on it.
- **Done when:** on each host a store wrapped to the device opens, and opening
  without the device refuses cleanly.

## 13. ChaCha20-Poly1305 (required since 2026-11-19)

- **Standard:** RFC 8439.
- **Needed for:** the AEAD of HPKE (section 11) that encrypts the store.
- **Scope:** the AEAD only, constant time (ChaCha20 is naturally so;
  Poly1305's arithmetic must be written without secret-dependent branches),
  tag comparison in constant time.
- **Vectors:** RFC 8439 section 2.8 and Appendix A; Wycheproof
  ChaCha20-Poly1305 cases.
- **Done when:** all vectors pass and a modified tag or ciphertext is refused.
