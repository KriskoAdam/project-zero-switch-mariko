# Hypothesis 1 — NFC / malformed amiibo reachability research

**Date:** 2026-12-11  
**Scope:** Public-source research and repository evidence review for the owner-reported HOS 23.0.1 Switch target. No console, firmware execution, NFC transmission, or physical tag test was performed.  
**Verdict:** **NOT TESTED — BLOCKER: no target console and no provenance-complete binary/input trace. No vulnerability demonstrated.**

## Evidence labels

- **CONFIRMED — public_source:** supported by cited public technical documentation.
- **CONFIRMED — target_artifact_static (repository-reported):** stated in current project reports/summary, but the underlying artifact/evidence is not present here for independent revalidation.
- **INFERRED:** plausible architecture; the end-to-end implementation link is not shown.
- **UNKNOWN / NOT TESTED:** not established by this review.

## Public format and integrity facts

**CONFIRMED — public_source:** Amiibo tags use NTAG215. The documented physical layout is 135 four-byte pages / 540 bytes total, with 126 data pages / 504 bytes. The first 12 bytes hold the NTAG215 UID/manufacturer and lock bytes; the Capability Container follows. See [3dbrew's Amiibo format notes](https://www.3dbrew.org/wiki/Amiibo) (community reverse engineering) and the [NXP NTAG213/215/216 datasheet](https://www.nxp.com/docs/en/data-sheet/NTAG213_215_216.pdf) (primary silicon datasheet).

**CONFIRMED — public_source:** Community format documentation describes encrypted/authenticated amiibo data, UID-derived crypto inputs, and HMAC-based integrity; [amiitool](https://github.com/amiitool/amiitool) and [PyAmiibo documentation](https://pyamiibo.readthedocs.io/en/latest/amiibo.html) are reverse-engineered implementations/docs, not Nintendo protocol specifications. This means a raw byte mutation is expected to fail at least one integrity/authentication step in ordinary processing. It does **not** prove which exact Switch layer rejects it or whether any earlier parser sees it.

**UNKNOWN:** A public, authorized signing key and a way to create cryptographically valid but structurally malformed retail amiibo data were not supplied or used. No authentic base dump was provided or verified. The committed generator therefore accepts a caller-supplied 540-byte raw dump and emits independent mutations; it does not claim that its base is valid or that mutated outputs pass authentication.

## Public Switch path and its limits

**CONFIRMED — public_source:** Switchbrew documents NFP/NFC services and commands such as detection, mount/unmount, tag information, application-area access, and conversion to NFP structures. It documents application-area size `0xD8`, among other data shapes. See [Switchbrew NFC services](https://switchbrew.org/wiki/NFC_services). This is valuable reverse-engineering documentation, not Nintendo source or a guarantee for every HOS build.

**INFERRED:** The high-level flow is tag radio exchange → NFC/NFP system service parsing/validation → NFP service outputs/operations → game or system client. Public command tables show this API surface, but do not recover the precise dataflow from raw RF/page bytes to the supplied NSO function(s).

**UNKNOWN:** The precise retail caller, IPC command sequence, raw tag buffer producer, validation order, and whether malformed user data can reach the D5 routines are not established. The report’s D5 source itself says service dispatch, physical-tag origin, and constructor/lifetime are unresolved.

## D5 offset reconciliation — do not conflate

1. **`0x22d8` and `0x2f1c`: UNKNOWN.** Searches of tracked text artifacts and the checked D5 report found no matching address entries, function labels, binary identity, address-space declaration, or disassembly at these offsets. They cannot currently be attributed to an input field, an NSO/NRO offset, or a parser check. They are **not established as raw amiibo byte offsets**.
2. **D5 copy-path evidence — CONFIRMED, repository-reported static:** `reports/2026-12-09-team/inputs/D5_Research_Report.md` describes text RVAs `0x5c040`, `0x5d5d0`, `0x5d6a0`, `0x5d900`, `0x639f0`, and `0xb3800`. The report says the copy routines reject null/zero inputs and lengths above `0xd8`; the suffix helper fills remaining bytes from stateful LCG output, not zeroes. It also says the supplied NSO is not cryptographically linked to the matched local NCA and complete physical-tag ingress is unresolved. The source binary/disassembly/evidence CSV is not included in the repository inputs available for this review; these are source-reported claims.
3. **Separate record-builder claim — CONFIRMED, repository-reported static:** `RESEARCH_SUMMARY.md` reports an NFC/NFP record builder at NSO offset `0x5d980`, allocating `0x7e` bytes and writing through `0x76`, ending at the allocation boundary; it explicitly says no overflow was observed and producer/provenance remain unresolved. The address and allocation are **not** shown to be the `0x22d8`/`0x2f1c` findings or the D5 copy routines. No corresponding D5 CSV/binary is present to independently establish the mapping.

The offset representations may refer to different modules or coordinate systems. Without the originating disassembly, exact build ID/hash, and address mapping, any equation between them is **UNKNOWN**.

## Offline fixture generator

`scripts/hypotheses/generate_amiibo_variants.py` reads a local 540-byte base, applies one selected raw byte mutation per output, and writes hashes and a manifest. It has **no default offsets**: code offsets must not be copied as tag offsets. Outputs are local test artifacts and should not be committed if derived from proprietary/user-owned dumps. The script does not authenticate the base, sign mutations, emulate NFC, or transmit data.

Example (only with a legitimately held 540-byte dump and a separately established raw-data field offset):

```sh
python3 scripts/hypotheses/generate_amiibo_variants.py \
  --base /local/private/amiibo_dump.bin --out /tmp/t1-corpus \
  --mutate 0x20=0x41 --mutate 0x21=0x00
```

This produces **raw mutated dumps**, likely rejected by integrity checks; it is not a reachability proof.

## What would test the hypothesis

Required evidence/tools: (a) exact D5 binary/hash/build and disassembly for the claimed offsets; (b) a proven mapping from serialized tag bytes to each branch/read; (c) a controlled owner-authorized Switch running an identified HOS build; (d) a legally sourced genuine tag image or controlled NFC test equipment; (e) logs/video and before/after state capture. To test malformed-but-authenticated input requires an authorized way to construct integrity-valid fixtures; none is available in this task. A USB NFC emulator or reader must be validated independently and should not be connected to the console until the fixture format is reviewed.

**Confirmation criterion:** A reproducible, single-input fixture with recorded SHA-256 reaches the exact identified D5 check (instrumentation, trace, or an equivalent observable branch marker), and produces repeatable abnormal behavior tied to that input, with baseline control normal. A hang/reboot alone is insufficient to attribute the event to those offsets without a trace and controls.

**Refutation criterion (bounded):** With complete call/data tracing, demonstrate that raw amiibo bytes are rejected or transformed before the target field/check, or that the exact tested malformed field cannot reach the alleged check. “No crash on a few inputs” only refutes the tested corpus/build; it does not refute the general hypothesis.

## Status matrix

| Question | Status | Evidence / gap |
|---|---|---|
| NTAG215 layout and public format | CONFIRMED — public_source | NXP + 3dbrew links above |
| How D5 `0x22d8`/`0x2f1c` map to tag data | UNKNOWN | No source artifact/address-space mapping in checked repo |
| Relationship to D5 `0x5d980` record builder | UNKNOWN / distinct reports | Summary records separate claim; no evidence joins the offsets |
| Physical tag to D5 function reachability | NOT TESTED | Ingress/caller not traced; no console |
| Generated cases tested against target | NOT TESTED | Explicitly offline only |
| Vulnerability / jailbreak | NOT DEMONSTRATED | No reproducible target evidence |

## Source quality and contradictions

NXP is primary for chip memory properties. USB/Nintendo platform behavior here relies on Switchbrew/community reverse engineering and the repo’s own source-reported static analysis. The repo’s D5 report and canonical summary differ in address focus (`0x5d900` copy/check path vs. `0x5d980` record builder); the safest interpretation is that they describe distinct routines until proven otherwise. No external source currently resolves `0x22d8`/`0x2f1c`.
