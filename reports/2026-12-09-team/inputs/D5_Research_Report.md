> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# PROJECT ZERO — MARIKO SECURITY RESEARCH

## D5 — NFC Input Bounds: Static Review of Supplied NFC/NFP NSO

**Date:** 9 December 2026
**Review:** Five-pass verification and correction
**Status:** Static review corrected; physical-tag ingress and complete constructor trace remain unverified.
**Security verdict:** No vulnerability demonstrated. **NO JAILBREAK DEMONSTRATED.**

## Executive findings

The supplied static-analysis folder contains main.npdm, nfc_nfp_0100000000000020_main.nso, and a handoff README. NPDM metadata identifies process nfc, ACI program ID 0x0100000000000020, and declared nfc/nfp server ACL entries. ACL declarations do not establish runtime service use.

The handoff README claims that the NSO was extracted from a candidate in a local HOS 23.0.1 collection and that the same NCA bytes appeared in three local collections. I did not independently verify that extraction chain or all three collections. I did verify that the named 852,992-byte NCA has the claimed SHA-256 in the local folders labeled 23.0.0 and 23.5.0. That establishes local NCA byte equality across those two folders, but does not cryptographically link the supplied NSO/NPDM to either NCA container; the NCA was not decrypted or extracted during this review, and its authenticity/signature was not verified. The handoff README reports SDK metadata version 23.3.0.0; this is not a HOS firmware version, and a shared NCA hash cannot identify a version-unique implementation.

The NSO header maps text at memory offset 0; target offsets below are RVAs in that decompressed text image. Recomputed SHA-256 values for decompressed text, rodata, and data match the NSO header.

### Copy paths and storage

- Initialization at RVA 0x5c040 sets the context buffer pointer to context+0x16c and a separate capacity field to 0xd8 (216 bytes). This supports the logical capacity used by the reviewed copy paths. The full object allocation/provenance is not independently established.
- RVA 0x5d5d0 checks a non-null source, rejects zero length, and accepts only length <= 0xd8. It copies the accepted bytes to the context buffer, then fills the remainder of the 0xd8-byte logical capacity through helper RVA 0x639f0.
- RVA 0x5d6a0 reads a source pointer and length from a descriptor, checks the pointer and nonzero length, and applies the same <= 0xd8 guard before copying to the context buffer and filling the remainder.
- Important correction: helper 0x639f0 is not a zero-fill routine. Its loop writes one byte per iteration from helper 0xb3800. That helper updates a global state with state = state * 0x5851f42d4c957f2d + 1 and returns high state bits. Thus the suffix is filled by a stateful pseudorandom generator; it is not zeroed. This identifies deterministic arithmetic, not generator quality or seeding.
- RVA 0x5d900 has a direct call from RVA 0x57944. Under state guards, it requests a 0x21c-byte buffer through wrapper 0x100, copies a fixed 0x21c bytes from the context, constructs a 0x7e-byte checksum input, compares checksum values against candidate spans, updates fields, and calls RVA 0x60160. The semantic meaning of these fields and data remains unresolved.

The copy lengths are capped at the context's declared 0xd8 capacity. This is a static bounds observation, not proof of end-to-end safety: the parent object's complete allocation, service dispatch, actual caller input, and physical-tag data origin are not fully mapped. No out-of-bounds write, crash, vulnerability, or exploitability was demonstrated.

## Five review passes

1. Artifact/provenance: rehashed supplied NSO/NPDM/README and both local firmware-folder NCA files. Corrected scope: local NCA hash equality does not link the supplied NSO to either container or prove authenticity.
2. NSO layout: reparsed flags, build ID, segment file/memory offsets and sizes; decompressed hashes match header values. RVAs are in decompressed text at memory offset zero.
3. Copy bounds: rechecked AArch64 instructions and Ghidra pseudocode at 0x5c040, 0x5d5d0, 0x5d6a0 and 0x5d900. Confirmed the pointer/capacity and <=0xd8 checks.
4. Helper/call-flow: verified 0x639f0 writes values from the stateful LCG helper 0xb3800; it does not zero-fill. Confirmed direct call 0x57944 -> 0x5d900. Physical-tag source and service dispatch remain unknown.
5. Deliverable integrity: parsed CSV/JSON, rebuilt ZIP, checked CRC and members. ZIP excludes Markdown and original binaries. Original input artifacts were only read and rehashed.

## Remaining unknowns

D5 does not establish the complete physical tag -> service ingress -> record builder -> tag constructor chain. Service command IDs/dispatch registration and the origin of candidate buffers remain unknown. The full parent-object allocation and lifetime are not independently proven. The supplied NSO is not cryptographically linked to the matched NCA containers in this review. Runtime reachability and exploitability were not tested.

**Final verdict: NO VULNERABILITY DEMONSTRATED. NO JAILBREAK DEMONSTRATED.**
