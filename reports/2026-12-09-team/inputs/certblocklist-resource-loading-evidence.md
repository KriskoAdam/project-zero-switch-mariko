> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# certBlocklist resource-loading path — static evidence

**Assessment date:** 9 December 2026
**Scope:** supplied Nintendo HOS 23.0.0 and 23.5.0 systemWeb/WebKit artifacts. Static inspection only; no physical device, runtime IPC, or malformed-input experiment.
**Conclusion:** both builds contain a versioned path from a loader referencing /browser/certBlocklistCommon.json through command-7-associated helper calls, a stream reader/parser helper, JSON property access, and calls to a WebKit black-certificate registration thunk. The exact meaning of IPC command 7, its transport structures, and the identity of the concrete filesystem open/read operation remain unverified. This is not a vulnerability finding.

## Artifact identity and address conventions

The ZIP README attributes systemWeb to NX64 Release revision 55481 / netfront 3.31.11 / netfront_0 0.31.2 / nup 23.0.0, and revision 56238 / netfront 3.31.18 / netfront_0 0.31.5 / nup 23.5.0. The supplied WebKit builds are attributed by the corresponding BrowserDll collection. Their symbol TSVs map WKCWebKitSSLRegisterBlackCert(char const*, char const*) to ELF/NRO offsets 0x1a972d8 (23.0.0) and 0x1a99404 (23.5.0), each 0x28 bytes. These are static image offsets, not runtime addresses.

The README's SHA-256 values for the four analyzed systemWeb files were independently checked against the extracted files:

| Build | File | SHA-256 |
|---|---|---|
| 23.0.0 | main_text.elf | eaf589a19a485f99e92ee204f4d21e0c3ce90ea91380259f4805a2d02bbf6f9f |
| 23.0.0 | main.nso | ae5b4f0ffb9f76fa0d46658b6cdd95eb3ce11e15593ccd093f725b42051b2f2b |
| 23.5.0 | main_text.elf | ee6fd9b8ec05d7ad257c3c085328abf759e10143087c4d331655890811a76208 |
| 23.5.0 | main.nso | 0a6422bdc6a53ff018b970201dd2baa94e537b9c90313ca3bbbc716cc420a957 |

main_text.elf is the stripped ARM64 text image with VMA starting at zero; its ELF file offset is VMA + 0x40. For the examined uncompressed NSO, .rodata string VMA maps to NSO file offset VMA + 0x100. Addresses below are static VMA/segment offsets unless explicitly labeled file offset. The initial user-supplied 0x1d0adc–0x1d0b14 range agrees with the 23.0.0 service setup sequence in the extracted image. Equivalent 23.5.0 code is shifted to 0x1d0b8c–0x1d0bc4.

## Versioned call-site and configuration map

| Stage | HOS 23.0.0 | HOS 23.5.0 | Evidence status |
|---|---|---|---|
| Service acquisition | 0x1d0adc: ADRP/ADD forms x1=0x984c21, fsp-srv; x0 points to a cleared stack output at [fp+0x18]; BL 0x62a120 at 0x1d0aec; CBNZ w0 at 0x1d0af0. On success, w20 receives [fp+0x18]. | 0x1d0b8c: x1=0x98a421, fsp-srv; x0=fp+0x18; BL 0x62a320 at 0x1d0b9c; CBNZ w0 at 0x1d0ba0; success output loaded into w20. | Service name, output location, and checked status are direct code evidence. Helper internals and ownership/type of the output are not recovered here. |
| Generic wrapper | x19=0xc14440 global; x1=fp+0x1c cleared output; x2=w20 service result; x0=x19; BL 0x628960 at 0x1d0b10; CBNZ w0 at 0x1d0b14. | x19=0xc1a540; x1=fp+0x1c; x2=w20; x0=x19; BL 0x628b60 at 0x1d0bc0; CBNZ w0 at 0x1d0bc4. | Wrapper return check is direct evidence. The loader's use of this global/context is not yet linked through recovered wrapper internals. |
| Resource-loader entry/path | Loader starts 0x8d0f58; frame ends around 0x8d11e4. x1=0x927fc3, string /browser/certBlocklistCommon.json, formed at 0x8d0f74–0x8d0f78; same path is also formed in x2 at 0x8d0f88–0x8d0f8c. | Loader starts 0x7f6a24; frame ends around 0x7f6cb0. x1=0x92d638 path formed at 0x7f6a40–0x7f6a44; x2 is formed at 0x7f6a54–0x7f6a58. | Direct references. Adjacent RegisterCertBlocklistAndUntrustedCerts diagnostic string supports the loader's role; no function symbol name is present. |
| Command-associated precheck | w0=7, x1=path; BL 0x86a8d0 at 0x8d0f80; TBZ w0,#0 at 0x8d0f84. | w0=7, x1=path; BL 0x89582c at 0x7f6a4c; TBZ w0,#0 at 0x7f6a50. | Command number and status branch are direct. Meaning of command 7 is not defined by the bundle. |
| Command-associated output/helper call | Before BL 0x86b758 at 0x8d0fa0: x0=7; x1=fp-0x10 (cleared output object); x2=0x927fc3 path; x3=4. | Before BL 0x8966b4 at 0x7f6a6c: x0=7; x1=fp-0x10 (cleared output object); x2=0x92d638 path; x3=4. | x0–x3 are reconstructed from the callsite instructions. x4–x7 are not established by this sequence and are recorded as unknown. Do not label this command FileOpen without matching-build IPC semantics. |
| Stream setup and read/parse helper | Setup call BL 0x763fdc at 0x8d0fb4 with x0=sp+0x18; reader/parser helper BL 0x7dc02c at 0x8d0fcc with x0=sp+8, x1=sp+0x18, x2=fp+0x1c. | Reader/parser helper BL 0x8c1f28 at 0x7f6a98 with x0=sp+8, x1=sp+0x18, x2=fp+0x1c. | Object setup and helper call evidence. The object at sp+0x18 is used as a stream-like receiver by the 23.0.0 helper. Exact mapping from command output to that object is not yet fully recovered. |
| Read loop | In 0x7dc02c, x19=x0 result/object, x21=x1 stream, x25=x2 status. Calls readiness method 0x764134; zeroes 0x80-byte temporary; calls 0x764364 at 0x7dc0e8 with x0=x21, x1=sp+0x48, x2=0x80; recurses at 0x7dc108 with result scratch, same stream and status; appends chunk via 0x750118. | Helper starts at 0x8c1f28; corresponding 23.5.0 internal stream-read xrefs and exact byte loop have not been independently fully annotated in this pass. | Concrete stream/read evidence for 23.0.0; do not transfer the implementation details to 23.5.0 solely from the analogous caller. Return count/short-read semantics need inspection of method 0x764364 and its result checks. |
| JSON traversal | Array helper 0x7dcbac called with x0=sp+8, x1=0 at 0x8d1018; property helper 0x7dcaa4 retrieves issuer (0x92c17f) and serial (0x945552) from first record. The selected empty/null fallback string is 0x91a61e. | Array helper 0x8c2aa8, property helper 0x8c29a0; key strings issuer=0x931921, serial=0x94a6af, fallback string=0x920775; calls occur from the loader beginning around 0x7f6aec. | Helper behavior and keys are direct static evidence. Parsing function's exact input length and malformed-JSON behavior are not established. |
| Registration caller | Calls target 0x8f9ab0 at 0x8d10a0 and 0x8d1108, after selecting values from parsed properties. | Calls target 0x8fe0d0 at 0x7f6b6c and 0x7f6bd4. | Call targets and their two-argument setup are direct. Import relocation linkage is not yet resolved, so attribution of these local targets to the imported WKC API is likely but not fully proven by the evidence recorded here. |
| WebKit thunk | Exported thunk at ELF/NRO offset 0x1a972d8, size 0x28; forwards caller arguments through context at offset +0x170 to implementation target 0x193e4c4 when context exists. | Exported thunk at 0x1a99404, size 0x28; observed matching thunk pattern, target needs independent body tracing. | Symbol mapping and thunk shape are direct. The summary's d2i_X509 interpretation needs revalidation at the implementation callsite before treating it as established for these exact builds. |

### Register snapshots, call boundaries

At the 23.0.0 service helper call (BL 0x62a120): x0=fp+0x18 (output slot), x1=0x984c21 (fsp-srv); x2–x7 not set/known from this call sequence. At generic wrapper (BL 0x628960): x0=0xc14440, x1=fp+0x1c, x2=w20 (service result), x3–x7 unknown/not set in shown sequence. 23.5.0 equivalents are helper x0=fp+0x18, x1=0x98a421; wrapper x0=0xc1a540, x1=fp+0x1c, x2=w20.

At the command helper callsites, x0–x3 are as in the table; x4–x7 are unknown. At the 23.0.0 stream read call (0x7dc0e8), x0=stream receiver x21, x1=temporary buffer sp+0x48, x2=0x80; x3–x7 unknown. At the JSON array/property helpers, values are described in the table. At registration calls, x0 and x1 are derived from parser property objects and fallback selection; exact dynamic pointer values depend on runtime JSON content and cannot be statically reduced to one address. No evidence captured here justifies values for x2–x7 at the registration boundary.

## Error paths and cleanup

The service helper and generic wrapper return values are checked in both builds. The command-associated precheck uses its low result bit in a TBZ branch, and the command helper result feeds subsequent stream setup. The loader contains cleanup/error branches, but a full resource-lifetime audit is not closed: the destructor/close/free effects at every branch, partial-read handling, parse-failure ownership, and registration rollback need to be traced from the relevant helper implementations. Do not infer successful close/free solely from RAII-like setup calls. The exact filesystem open/read command and the relationship between startup fsp-srv context and this loader's stream remain unresolved joins.

## Explicitly unresolved edges

1. 0x86a8d0/0x89582c, command-7 helper calls, and their matching-build IPC command semantics/descriptor layout.
2. The exact concrete filesystem open operation, path encoding, returned handle/object fields, and open-error cleanup.
3. Whether and how the generic fsp-srv wrapper initialized at 0x1d0b10/0x1d0bc0 supplies the loader's stream object.
4. 23.5.0 internal read loop, return-count semantics, short-read/EOF handling, and buffer ownership.
5. Exact parser API/entry, source pointer/length, malformed-input handling, and parse-error cleanup for both builds.
6. Import relocation proving local registration targets 0x8f9ab0/0x8fe0d0 resolve to the named WKC export.
7. WebKit implementation path from each exported thunk to the exact d2i_X509 call, including signed length conversion and runtime reachability.
8. Complete handle, stream, buffer, parser-object, and partial-registration cleanup on every failure branch.
9. Runtime behavior and security impact. Neither is established by these static artifacts.

## Safe target-specific validation plan

1. Preserve and verify hashes of locally authorized artifacts; keep analysis offline and do not transmit proprietary firmware.
2. In a static disassembler, independently load both exact main_text.elf/main.nso pairs and the corresponding WebKit ELF. Record address mapping, function boundaries, cross-references, and import relocations.
3. Resolve command 7 only from matching-build IPC wrappers/interface definitions and the actual descriptor construction. Capture x0–x7 immediately before each BL/BLR, the command buffer, output-object layout, return checks, and branch destinations.
4. Statically follow the output object's constructors/accessors into open/read methods; annotate allocation size, read count, EOF/short-read handling, data length, ownership, and every close/free/error edge.
5. Trace parser entry and input length, property access, conversion, WKC import binding, thunk argument conversion, and the exact implementation call. Repeat all steps independently for 23.5.0.
6. If dynamic validation is needed, use a reviewed controlled harness with synthetic non-proprietary JSON and mock service/file interfaces. Exercise normal, empty, malformed, truncated, and allocation-failure cases without physical-device OOM or unreviewed IPC; log arguments/results and verify cleanup. Harness results validate only the harnessed code and do not prove HOS runtime behavior.

No externally transmitted data, physical OOM, exploit claim, or vulnerability conclusion is part of this assessment.
