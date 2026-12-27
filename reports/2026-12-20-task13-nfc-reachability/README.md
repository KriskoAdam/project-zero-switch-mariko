> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# Task 13.0 — NFC/NFP Input Reachability (Phase 2) — evidence package

**Verdict: UNKNOWN** (tightly bounded). The IPC -> copy dispatch edge that Phase 1
and Task 5 reported as missing is recovered and VERIFIED from the binary; the exact
numeric command-ID binding (one unresolved IPC dispatch indirection) and the
physical RF/tag -> argument provenance remain open. No memory-safety defect exists
on the reviewed copy paths.

## Five task parts — honest status
1. Trace RF/tag input path ....... PARTIAL / UNKNOWN (ST21NFC controller present+hashed; raw tag->parser not traced; controller firmware not reverse engineered)
2. Map NFC/NFP IPC commands+handlers  PARTIAL (SF/cmif dispatch edge mapped+VERIFIED; exact cmd-id->handler INFERRED from libnx, not pinned in-binary)
3. Reconstruct length/bounds ..... DONE / VERIFIED (all 4 copy routines, <=0xd8, state gates, from own disassembly)
4. Retail vs development .......... UNKNOWN as a comparison (only retail 23.6.0 available; module ships retail, nfp:user is user-level; no dev build to diff)
5. Link inputs to copy wrappers ... DONE / VERIFIED for the IPC side (caller buffer -> thunk -> gated caller -> copy, edge by edge); RF side not linked

## Contents
- NFC_NFP_INPUT_REACHABILITY.md ... the Phase 2 report (12 sections + verdict)
- tools/ .......................... my analysis scripts (Python; no keys/firmware embedded)
    extract_nfc_main.py  extract NFC ExeFS main NSO from the firmware zip (+verify hashes, decompress)
    extract_nca.py       NCA/crypto helpers reused by the above (Task 3 tool)
    analyze.py           capstone disassembly: copy guards, call graph, string xrefs
    reloc.py             MOD0/.dynamic/RELR parse
    reach.py             upward reachability from the copy wrappers + RELR pointer tables
- evidence/ ....................... text evidence (disassembly excerpts, call chain, hashes, notes)

## Reproduce (offline; requires the user's own Firmware.23.6.0.zip + prod.keys)
    python tools/extract_nfc_main.py        # -> tools/nfc/main (sha 50cb974c...), main.textimage.bin
    python tools/nfc/analyze.py summary     # copy guards + call graph
    python tools/nfc/reach.py detail        # dispatch chain + RELR tables

## SAFETY
This package contains NO firmware bytes, keys, or secrets — only hashes, addresses,
instruction excerpts, and analysis code. The extracted NFC program binaries
(main, main.npdm, main.textimage.bin) are firmware data and MUST NOT be committed,
pushed, or shared.
