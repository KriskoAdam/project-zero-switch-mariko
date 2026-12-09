# PROJECT ZERO — Unified Research Summary

**Last consolidated:** 2026-12-07  
**Target:** stock original Nintendo Switch V2 / Mariko, user-reported HOS 23.0.1  
**Goal:** identify and independently validate a software-only route from stock firmware to unsigned native code/homebrew, without a modchip.

> **Current verdict: NO JAILBREAK DEMONSTRATED.** No vulnerability, exploit primitive, privilege escalation, kernel exploit, or complete stock-to-homebrew chain has been confirmed on Mariko / HOS 23.0.1 by this project. This is a statement about the evidence collected, not proof that no undisclosed vulnerability exists.

This file replaces the repository's many overlapping narrative phase reports. It is the single maintained narrative record of project findings. Source code, tests, machine-readable results, and sanitized raw captures remain in their existing locations as supporting evidence.

## 1. Target and confidence boundaries

- The target is described by the owner as a Nintendo Switch V2 running HOS 23.0.1.
- Mariko / T210B01 / Tegra214 is the research target, but the exact silicon identity of the physical console has **not** been independently verified.
- The HOS 23.0.1 version is owner-reported and also appeared as a device-version string in MTP DeviceInfo. That string is device-provided metadata, not cryptographic firmware attestation.
- USB VID/PID and product strings identify a Nintendo Switch USB function, not a particular Switch revision or SoC.
- Erista V1, Mariko V2, Switch Lite, OLED, and Switch 2 findings are not interchangeable. Compatibility must be demonstrated for the exact target.

## 2. Executive findings

| Area | What is established | What is not established | Current decision |
|---|---|---|---|
| Boot chain / Mariko | Public technical documentation describes Mariko BootROM differences and mitigation of the original Fusée Gelée route. | No new stock software entry point or boot-chain bypass on this console. | No software-only boot path demonstrated. |
| Wi-Fi Web Auth / browser | A benign local page ran in a physical stock applet session; ordinary DOM/network APIs were observed. Comparative static analysis covers local HOS 23.0.0/23.5.0-labeled applet and BrowserDll artifacts. | No browser RCE, sandbox escape, native bridge, matching HOS 23.0.1 binary analysis, or Mariko-specific vulnerability. | Continue only with authenticated provenance and runtime reachability evidence. |
| USB / MTP | Physical USB enumeration and standard read-only MTP metadata operations were observed. | No system-file access, writable storage, arbitrary command interface, exploit primitive, or homebrew path. | Closed/deprioritized absent new evidence. |
| libnx / homebrew ABI | A host-side callback-capacity hypothesis was checked against a public library contract and closed within the tested scope. | No stock HOS bug; it requires homebrew already running. | Not a first-entry candidate. |
| Differential/model lab | The framework detected intentionally injected defects in synthetic models and minimized their traces. | These are not Horizon OS defects and provide no Mariko evidence. | Tooling validation only. |
| Binary inspection tooling | Host-side ELF disassembly and bounded NSO/NRO/KIP/NPDM metadata parsers have tests and differential checks on synthetic fixtures and local homebrew. | No complete Horizon loader, full decompression/signature validation, or HOS executable disassembly. | Useful pre-analysis tooling, not a firmware finding. |
| Public exploit research | Reviewed public claims including ns2jb/SmileBASIC and historical Switch vulnerabilities with platform-scope cautions. | No reproducible public chain matching Mariko / T210B01 + HOS 23.0.1. | Recheck only when new primary evidence appears. |

## 3. Physical console observations

### 3.1 Wi-Fi Web Auth applet

A benign local test page was opened in the stock Wi-Fi authentication applet during a user-confirmed physical session. Correlated logs recorded ordinary DOM, Fetch/XHR and WebSocket behavior. The passive bridge inventory checked selected property names and prototype descriptors to a bounded depth; it did not call bridge methods or read accessor values.

A later probe recorded that selected names such as WebAssembly, Atomics, and SharedArrayBuffer were unavailable in that session, while Worker and MessageChannel were present. These are narrow observations for that page and applet configuration only. They do not prove the complete absence of a native bridge, do not establish a vulnerability, and do not authenticate the console's SoC. The test server's earlier HTTP HEAD 501 was a bug in the project's own server; the host-side fix was verified separately.

**Result:** ordinary web runtime behavior observed; no exploit or native execution.

### 3.2 USB enumeration and MTP

Passive macOS inspection initially found no device node. After the user reconnected the cable, macOS enumerated a Nintendo Switch (VID 057e, PID 201d) with one MTP interface (class/subclass/protocol 06/01/01) and three endpoints. A separate descriptor reader recorded:
- 0x81: bulk IN, 512-byte max packet;
- 0x01: bulk OUT, 512-byte max packet;
- 0x82: interrupt IN, 24-byte max packet.

The standard UI transition out of “Copy to a Computer via USB” changed the visible USB function to HID (PID 2000, class 03/00/00); returning to the official copy screen restored MTP. No HID report data was read or sent.

With libmtp 1.1.23, standard read-only MTP discovery reported device version 23.0.1, storage description Album, access mode read-only, and a root object count of 3. The storage capacity/free-space values were maximum-value sentinels, not actual capacities. The tool sent only DeviceInfo, GetStorageIDs, GetStorageInfo, and root GetNumObjects requests after checking advertised operations. It did not enumerate object names, retrieve file contents, or perform write/delete operations.

Across nine successful sessions, the root count remained 3 and standard queried responses were successful. Storage IDs changed after user-controlled MTP mode restarts but remained stable within repeated sessions in each mode. The cause is unknown; no security impact was established. A later live capture also recorded endpoint enumeration but did not send protocol data.

**Result:** ordinary, limited MTP/HID function changes and read-only metadata behavior observed; no system storage access or exploit primitive. Do not treat MTP as a demonstrated PC-to-console file-write path.

### 3.3 Hardware identity

None of the USB captures independently identifies V2/Mariko/T210B01. The target revision remains owner-described, not silicon-attested. Do not upgrade that status without new evidence.

## 4. Firmware and browser artifact research

### 4.1 Correct component mapping

Public title/update metadata reviewed in Phase 25/26 supports this mapping for HOS 22.0+:
- Wi-Fi Web Auth applet ID 0x19 maps to **openWeb**, title ID 0100000000001043.
- **BrowserDll** is separate shared SystemData, title ID 0100000000000803.

Do not confuse openWeb with the older WebApplet title 010000000000100A, or treat BrowserDll as the applet executable itself.

### 4.2 Public metadata candidates

Third-party NinUpdates parsed text outputs for title revision v1543505072 / 23.0.0.1200 report:
- openWeb: openweb.nss, 64-bit, FS SDK 23.2.2, 279 symbols, PAC/CFI build indicators marked yes; parsed NPDM identifies an applet and lists declared service/SVC access.
- BrowserDll Data NCA: RomFS paths include webkit_wkc.nro.lz4, oss_wkc.nro.lz4, peer_wkc.nro.lz4, libfont.nro.lz4, and cairo_wkc.nro.lz4 in CFI-related directories, plus buildinfo/buildinfo.dat.

The HOS 23.0.1 public title delta reviewed does not list openWeb or BrowserDll as changed, supporting (but not cryptographically proving) carry-forward of the 23.0.0.1200 candidate components. The component title revision is not the full HOS version. The generated parse reports are third-party text metadata, not executable binaries, signed Nintendo manifests, or independently verified file hashes.

The parsed openWeb NPDM text lists svcMapPhysicalMemoryUnsafe and svcUnmapPhysicalMemoryUnsafe among allowed SVCs. This is only an access-control metadata observation. It does not show that the applet invokes those SVCs, can map arbitrary physical memory, or has an exploitable kernel primitive.

### 4.3 User-provided candidate NCA containers

The Phase 26 local inventory recorded 238 files (about 326 MB) in the user-provided folder <local HOS 23.0.1 firmware inventory directory>. Four candidate files matched public content-ID filenames and expected sizes:

| Candidate | Size | Local SHA-256 |
|---|---:|---|
| openWeb program NCA c1cad975a7fe0a2eb363410723d967e4.nca | 7,104,000 B | c1cad975a7fe0a2eb363410723d967e4c08be3467791248bd26e315e4b2c130b |
| openWeb Meta/CNMT 05b2410a157592b00710eba92a083f6f.cnmt.nca | 3,584 B | 05b2410a157592b00710eba92a083f6ff65a60dce43ac87e5a5b1a6238607fd1 |
| BrowserDll Data NCA 6c9e6a19c7d6a8410c477e303fbc97ba.nca | 42,174,464 B | 6c9e6a19c7d6a8410c477e303fbc97bad67e7576776e7f38c82919ec88db09a0 |
| BrowserDll Meta/CNMT 7f186be8a6315af1b6259a891a84c3f9.cnmt.nca | 3,584 B | 7f186be8a6315af1b6259a891a84c3f94031b9d8b4d383041d79c35e939d76d1 |

These hashes identify the supplied encrypted containers only. Their filenames and sizes do not independently prove provenance, authenticity, exact HOS version, or Mariko applicability. The containers were not committed to this repository.

NSTool v1.9.2 was run in a read-only identification attempt with an empty keyset. It failed to load an NCA Header Key and reported the input type undetermined. This does **not** mean the files are invalid. No NCA internals were parsed, no decryption or extraction was performed, and no NSO/NRO/NPDM executable bytes were recovered. Thus the artifact gate for actual binary analysis remains closed.

## 5. Parser, reverse-engineering and lab tooling

### 5.1 ARM64 disassembler (Phase 18)

The project repaired scripts/inspect_arm64_binary.py and tested it against a local PROJECT ZERO homebrew ELF (SHA-256 9798cc4c8c2089c859f372f2bc3edfbc23a0d3d32512ed086f2aea12f6aea3bd), not Nintendo firmware. It now uses ELF function symbols and bounded control-flow traversal, avoids decoding embedded data as instructions, marks inferred/heuristic ranges, and reports undecoded regions. Its output was compared with Apple objdump and Ghidra's direct disassembly on the same host ELF. Ghidra's full auto-analysis timed out during DWARF processing; the direct import/disassembly comparison succeeded.

Seven focused tests and the then-current project suites passed. This validates host ELF behavior only, not NSO/HOS/Mariko compatibility.

### 5.2 Switch artifact metadata inspector (Phases 19 and 23)

scripts/inspect_switch_artifact.py implements a bounded, read-only subset for NSO, NRO, KIP1, NPDM and ELF:
- NSO: header, segments, module ID/name, rodata metadata, hash flags and LZ4/ZBIC flag interpretation;
- NRO: header, segment geometry, compression metadata, NRA0/ASET bounds;
- KIP1: segment and supported kernel-capability descriptor metadata;
- NPDM: META, ACI/ACID bounds, SAC service entries and supported kernel-capability descriptors;
- ELF: program-header metadata, with AArch64 disassembly delegated to the separate ELF tool.

Phase 23 corrected the ACID body offset to +0x200, added descriptor parsing and corrected ZBIC selector interpretation. The project compared output against NSTool v1.9.2 on the local homebrew NRO and constructed synthetic fixtures. Agreement applies only to those tested inputs.

**Important limitations:** no LZ4/ZBIC NSO decompression, NRO compression decompression, KIP BLZ decompression, ACID signature verification, full segment hash verification, FAC rights validation, Horizon loader emulation, or proof of console acceptance. A valid-subset result is not proof of authenticity or loadability.

### 5.3 Test results

Recorded results across the phases include:
- Phase 18 focused disassembler tests: 7 passed.
- Phase 19: 25 workspace + 11 lab + 6 Phase 14 validator tests = 42 passed.
- Phase 23: 20 focused format-inspector tests; 33 full workspace + 11 lab + 6 Phase 14 validator tests = 50 passed across those suites.

These are phase-specific historical counts and test sets overlap. Do not add them together as unique tests or imply they test Nintendo firmware. They validate code, synthetic fixtures, and local homebrew inputs.

### 5.4 Synthetic differential lab

The lab intentionally inserted faults into toy reference/candidate models and demonstrated that the engine could find and minimize:
- handle reuse after open → close(0) → open;
- pending state after prepare → cancel;
- missing idempotency after send → lose_ack → retry.

Independent model/oracle checks were used within the documented synthetic scope. These defects were deliberately planted. **No Horizon OS anomaly was verified.** The model catalog contains many unexecuted hypotheses; an unexecuted or unrefuted model hypothesis is not a platform result.

## 6. Public vulnerability and exploit-claim review

- The original Fusée Gelée route is associated with older unpatched Erista hardware; public Mariko BootROM differences mean it cannot be assumed to work on patched V2.
- Historical Switch WebKit, Wi-Fi, kernel and service vulnerabilities must be checked against exact component version, hardware, firmware and exploit-chain prerequisites. A CVE affecting a different Switch revision or a browser-only crash is not proof of Mariko native execution.
- The reviewed public WebKit tables did not establish a successful Switch code-execution result applicable to this target.
- Public ns2jb / SmileBASIC material reviewed was released as a Switch 2-scoped research/demo path. An author statement about some Switch 1 testing did not specify a reproducible Switch 1 model, SoC, firmware range or complete chain. It therefore does not establish Mariko/T210B01 + HOS 23.0.1 compatibility.
- Claims such as nvhax or nspwn describe capabilities under their own prerequisites; they do not by themselves establish a stock Mariko entry point or a complete chain for this target.
- Nintendo's HOS 23.0.1 user-facing update notes are not a full security changelog and do not publish browser binaries or hashes. Do not infer that no security changes occurred merely because the public note is brief.

**Review conclusion:** no reviewed public source supplies a reproducible software-only jailbreak chain for the exact Mariko / HOS 23.0.1 target.

## 7. Closed or deprioritized leads

1. **Phase 7 libnx callback capacity:** closed within the public callback contract and host test; library-side, not a stock HOS entry point.
2. **Phase 12 benign Web Auth probe:** ordinary runtime behavior only; no exploit or native bridge established.
3. **Phases 13–14 USB/MTP:** read-only metadata behavior consistent across sessions; Storage ID changes correlate with user-controlled mode restarts and have no demonstrated security impact.
4. **Synthetic lab anomalies:** intentionally injected into models; not platform vulnerabilities.
5. **Generic/local ELF analysis:** validates host tooling only.
6. **ns2jb Switch 1 extrapolation:** insufficient platform/version/chain evidence for Mariko.

Reopen a closed lead only when new evidence changes its technical basis.

## 8. Current blockers

1. No independently verified exact silicon identity for the target console.
2. No decrypted/inspectable openWeb executable and matching NPDM with verified build identity.
3. No same-build BrowserDll/SystemData NRO payloads available for actual code analysis.
4. No trusted manifest/read-back tying candidate files to the target console's installed content.
5. Parser pipeline still lacks several decompression, signature and loader-semantic capabilities.
6. No confirmed vulnerability or exploit primitive from any stock Mariko-reachable component.
7. No demonstrated route from a userland foothold through required privilege boundaries to unsigned native code.

## 9. Research priorities

Prioritize evidence, not report volume:

1. Establish exact target hardware identity and firmware using reliable, non-invasive evidence.
2. Resolve the lawful artifact/provenance gate for openWeb and BrowserDll; preserve hashes and source chain.
3. Once inspectable binaries exist, validate decompression and parsing against an independent implementation before disassembly.
4. Map real openWeb ↔ BrowserDll ↔ IPC/service interactions from actual matching-build code and metadata.
5. Test narrowly scoped parser/service hypotheses with host-side fuzzing or authorized safe experiments; distinguish crashes from controlled code execution.
6. For any candidate issue, establish reachability from stock state, exact affected versions, exploit primitive, privilege boundary crossed, and independent reproduction.
7. Update this single summary only when new evidence changes a finding, status, or priority.

## 10. Evidence labels and contribution rules

Every new claim must use one of these labels:
- **CONFIRMED:** directly reproduced with a documented method and suitable evidence.
- **OBSERVED:** directly seen in a bounded physical or host measurement; no broader inference.
- **INFERRED:** follows from cited evidence but was not directly measured.
- **HYPOTHESIS:** technically plausible but unverified.
- **NOT TESTED:** no experiment or evidence.
- **REFUTED (SCOPE-LIMITED):** contradicted only under the stated test conditions.

Every contribution should record target scope, source URLs and revisions, tool versions, hashes, method, sanitized output, limitations, exploit relevance, and a reproduction path. AI-generated output is a lead until independently checked. Do not present model output, synthetic fixtures, third-party metadata, or a local homebrew binary as Nintendo HOS evidence.

## 11. Supporting material retained in the repository

The narrative record is this file. Supporting non-narrative materials remain:
- scripts/, tools/, lab/, tests/: source code, diagnostics, parsers, experiments and test suites.
- reports/raw/ and reports/project-zero-local/raw/: sanitized raw USB/MTP captures and machine-readable measurements.
- reports/vulnerabilities.json: machine-readable public vulnerability research database.
- manifests/: machine-readable test/input manifests.
- research/agents/: scoped agent task briefs and work products where retained outside the consolidated reports.
- references/: third-party source excerpts and notices.

Raw evidence and executable research tooling are not redundant narrative reports and should not be deleted merely to reduce documentation clutter.

## 12. Primary public references

- Nintendo Switch System Update Information: https://www.nintendo.com/en-gb/Support/Troubleshooting/Nintendo-Switch-System-Update-Information-1445507.html
- Switchbrew Internet Browser: https://switchbrew.org/wiki/Internet_Browser
- Switchbrew 23.0.0: https://switchbrew.org/wiki/23.0.0
- Switchbrew 23.0.1: https://switchbrew.org/wiki/23.0.1
- Switchbrew Title list: https://switchbrew.org/wiki/Title_list
- Switchbrew NSO: https://switchbrew.org/wiki/NSO
- Switchbrew NRO: https://switchbrew.org/wiki/NRO
- Switchbrew KIP1: https://switchbrew.org/wiki/KIP1
- Switchbrew NPDM: https://switchbrew.org/wiki/NPDM
- NSTool (MIT): https://github.com/jakcron/nstool
- NinUpdates reports: https://yls8.mtheall.com/ninupdates/reports.php
- Atmosphère issue 2872: https://github.com/Atmosphere-NX/Atmosphere/issues/2872

Community-maintained metadata and format documentation are secondary technical references, not Nintendo-authenticated binary manifests. Recheck current pages before making time-sensitive compatibility claims.

## 13. New reverse-engineering hypotheses (2026-10-31)

The following leads were proposed by an external AI-generated research plan. They have **not** been independently verified against the target's matching HOS 23.0.1 binaries. They are recorded to guide falsifiable investigation, not as findings or evidence of an available exploit chain.

| Lead | Status | What must be established before upgrading its status |
|---|---|---|
| `svcMapProcessMemory` could expose memory belonging to the `openWeb` process | **HYPOTHESIS — NOT TESTED** | Identify the exact caller, target process handle acquisition, required handle rights, kernel checks, mapping direction and permissions. Do not infer cross-process read access from the SVC name alone. |
| `fsp-ldr` could provide access to decrypted executable content | **HYPOTHESIS — NOT TESTED** | Identify the relevant service interface and caller authorization in matching-build code; establish what content is returned and under which process/loader conditions. No stock-console access path is currently demonstrated. |
| BrowserDll `Path::Normalize` call sites could expose a path-handling flaw | **HYPOTHESIS — NOT TESTED** | Locate the actual implementation and call sites in the correct BrowserDll/WebKit build; trace attacker-controlled input, normalization semantics, bounds checks and downstream filesystem use. No overflow or filesystem-service bridge is currently demonstrated. |
| `svcMapPhysicalMemoryUnsafe` / `svcUnmapPhysicalMemoryUnsafe` in openWeb NPDM may be security-relevant | **OBSERVED METADATA; SECURITY IMPACT NOT TESTED** | Confirm the SVC descriptors in the exact matching NPDM, then determine whether the executable invokes them and what kernel-enforced constraints apply. An NPDM allowlist entry is not proof of arbitrary physical-memory access. |
| Transfer-memory handling or TLV `0x44` (`TransferMemoryEnabled`) may affect the Web Auth applet path | **HYPOTHESIS — NOT TESTED** | Find the relevant structure/handler in the matching executable, establish the TLV definition and data flow from a reachable input, and test the actual privilege and memory boundaries. Do not infer behavior from names or unrelated source references. |
| A privileged `fs` path could make keyless executable inspection possible | **HYPOTHESIS — NOT TESTED** | First identify a reproducible, authorized stock-state entry point and prove the exact permissions and data path. No `fs` privilege escalation, `FullPermission` path, or decrypted-code dump capability is currently established. |

### 13.1 Required investigation order

1. **Artifact identity and provenance:** identify each candidate NCA by hash, content ID, NCA type, title ID, title version and parsed key-generation field where available. Record the source and confidence. Do not infer every NCA's key generation solely from the HOS release label.
2. **Parser and extraction validation:** document exact tool versions and supported command-line syntax. Validate extraction against a known-good, lawfully available test artifact and an independent implementation. A magic-byte check (`NSO0` or `NPDM`) is only a format sanity check, not proof of correct decryption, provenance, signature validity or target compatibility.
3. **NPDM access-control inventory:** parse SVC, service and filesystem access-control metadata from the matching openWeb NPDM. Label these as declared permissions; separately track actual call sites and kernel-enforced conditions.
4. **openWeb call/data-flow map:** identify actual SVC calls, IPC/service sessions, transferred-memory use and relevant input handlers. Record cross-references and reachable call paths rather than relying on symbol names or AI-generated guesses.
5. **BrowserDll/WebKit map:** identify the exact NRO build and map filesystem-related call sites, path normalization, IPC and service boundaries. Do not assume a `Path::Normalize` vulnerability exists.
6. **Falsifiable tests:** create narrowly scoped host-side tests or authorized non-destructive experiments for a specific parser or input-validation hypothesis. Distinguish a parse error, crash, controlled memory corruption, code execution and privilege escalation; they are different outcomes.
7. **Exploit-chain accounting:** for any candidate issue, document stock-state reachability, affected build, primitive, process context, privilege boundary crossed, mitigations, reproducibility and independent confirmation. Browser code execution alone is not a jailbreak.
8. **Update this report only when evidence changes:** preserve the single-report policy. Add no duplicate narrative report. Keep all unverified leads explicitly marked HYPOTHESIS or NOT TESTED.

### 13.2 Explicit non-claims

This section does **not** establish that:
- keygen 16 is present in every NCA associated with HOS 23.0.x;
- a particular key set is available, valid or sufficient for every candidate NCA;
- an NPDM SVC permission bypasses kernel policy;
- `svcMapProcessMemory` permits arbitrary cross-process reads;
- `fsp-ldr` exposes decrypted code to an unprivileged stock process;
- a `Path::Normalize` overflow exists or is reachable;
- an `fs` exploit or keyless dump route exists on Mariko / HOS 23.0.1.

No console secrets, key files, decrypted Nintendo binaries or proprietary executable artifacts should be committed to this repository.


---

## 14. Additional BrowserDll / NetFront Comparative Research (updated 2026-12-09)

**Separate firmware scope:** this research stream examined supplied BrowserDll/NetFront artifacts associated with HOS 23.0.0 and 23.5.0. It is not a direct analysis of the owner-reported HOS 23.0.1 console build described in Sections 1–4. Findings must not be transferred to HOS 23.0.1 or a physical Mariko device without matching-build evidence.

### 14.1 Executive update

The new comparative work expanded analysis into selected core_3 WebCore, peer_wkc, and oss_wkc code paths. The most significant result is a **confirmed conditional null-pointer-use defect in 14 WebCore functions in the examined HOS 23.5.0 artifacts**. Practical exploitability remains unestablished.

Other findings include:
- a static ABI inconsistency in the certificate blocklist registration path;
- confirmation of CRL registration APIs and peer-side registry functions, without proof of retail CRL enforcement;
- encoder state save/restore wrappers added in peer_wkc in HOS 23.5.0;
- documented read-only segment and dependency-marker changes between the supplied builds;
- desktop-only proxy TLS and CRL experiments that reproduced the stated synthetic test outcomes.

No working exploit, privilege escalation, sandbox escape, certificate bypass, or software-only jailbreak was demonstrated.

### 14.2 Task 1 — Proxy TLS verification

Static analysis identified the proxy-specific preference setters verifyProxyCert() and setProxyRootCAFile(), CURL proxy verification options, and reuse of an easy handle through request state. In the examined 23.5.0 path, verification defaults to enabled. When verification is disabled, proxy peer/host verification options are set to zero; when enabled with a non-empty CA path, a proxy CAINFO option is set.

A possible state-retention issue remains a hypothesis: the enabled + empty-CA-path case does not demonstrate that a previously configured CAINFO value or option state is cleared on a reused handle. No retail caller of the new setters was found in the inspected applet images.

A desktop fixture using libcurl 8.21.0 / OpenSSL 3.6.3 reproduced 11 controlled loopback cases with the expected proxy/origin distinctions. An earlier libcurl 8.10.1 / OpenSSL 3.5.5 run differed on one recorded origin-CA case; the cause was not established. These are desktop compatibility experiments, not Switch firmware results. A full curl_easy_reset() sequence was documented but not experimentally tested.

**Status:** desktop fixture completed; firmware caller mapping and runtime validation pending.

### 14.3 Task 2 — WebKit DOM / XPath / SVG / CSS

The 23.5.0 core_3/webkit_wkc.nro analysis recovered 56 candidate function identities and FDE-backed code ranges: 4 CSS, 38 XPath, 5 SVG, 5 DOM, 2 serialization, and 2 additional rendering routines. The corresponding 23.0.0 private function mappings could not be reliably assigned, so a complete private-function regression comparison is not available.

The deep audit identified a conditional allocation-failure defect in 14 functions:
- XPath::evaluatePredicate
- XPath::FunConcat::evaluate
- XPath::FunId::evaluate
- XPath::FunLocalName::evaluate
- XPath::FunName::evaluate
- XPath::FunNormalizeSpace::evaluate
- XPath::FunString::evaluate
- XPath::FunSubstring::evaluate
- XPath::FunSubstringAfter::evaluate
- XPath::FunSubstringBefore::evaluate
- XPath::FunSum::evaluate
- XPath::FunTranslate::evaluate
- XPath::LocationPath::evaluate
- MarkupAccumulator::serializeNodesWithNamespaces

In each reviewed null-allocation branch, the function calls wkcMemoryNotifyNoMemoryPeer and then continues using the original allocation result without a second null check if the notifier returns.

The examined core_3 peer_wkc notifier has a return path when the force-termination flag is clear and the callback slot is NULL. The callback setter stores a function pointer in a BSS slot; no direct setter caller was found in the inspected WebKit core images. The actual callback state after retail process initialization remains unknown. The examined oss_wkc allocator also has a conditional path returning NULL.

The internal XPath path from LocationPath::evaluate through Step::evaluate to evaluatePredicate was reconstructed. The 9 December follow-up statically traces XPathEvaluator.evaluate and XPathExpression.evaluate metadata/callbacks through parsing and virtual dispatch to the location-path evaluator. The neighboring Document.evaluate descriptor association remains inferred, and none of these registrations or page calls was observed at runtime. The same follow-up statically traces XMLSerializer.serializeToString metadata/callbacks to the recursive serializer helper; retail registration and page invocation remain untested. The exact compressed-NRO-to-signed-NCA provenance was not verified in that review.

**Final classification: CONFIRMED CONDITIONAL DEFECT, PRACTICAL EXPLOITABILITY NOT ESTABLISHED.**

Supported potential impact is a fault/crash of the executing browser thread or process if the required allocation failure occurs and the notifier returns. No page-controlled reliable OOM, retail crash, code execution, privilege escalation, or sandbox escape was demonstrated. No Nintendo-compatible runtime test was performed.

Recursive candidates were also identified in selector, SVG, DOM, and serialization routines. No controllable stack exhaustion or crash was reproduced. No concrete out-of-bounds access, use-after-free, double-free, type confusion, or integer overflow was found in the reviewed ranges.

**Status:** static investigation completed for the documented WC-01 scope; JavaScript reachability and runtime validation pending.

### 14.4 Task 3 — Certificate blocklist

Static call-site evidence in both examined systemWeb builds traces a loader referencing /browser/certBlocklistCommon.json through command-7-associated helpers, JSON property access, and calls to a WebKit black-certificate registration thunk. The exact command-7 IPC meaning, concrete filesystem open/read API, complete ownership/cleanup, and live import resolution remain unresolved. The caller passes two data pointers in x0/x1; the corresponding WebKit thunk is reported to move the low 32 bits of x1 into an integer-length register and forward the issuer pointer plus this derived length to d2i_X509. This is a static argument/ABI inconsistency; the runtime parse result and registration effect were not observed.

This is a strong static indication of a possible registration-path defect, but retail registration failure was not observed. Successful DER parsing leads to a pair being written to a context table at +0x50.

The matcher compares issuer Common Name (NID 13), falls back to Organizational Unit (NID 18), and compares serial length and bytes. It does not compare the full issuer DN or a certificate fingerprint. The candidate certificate is obtained from a verification-object field at +0xb8; whether this is the leaf or an intermediate remains unknown.

A callback address passed to SSL_CTX_set_verify points into the apparent scanner body rather than its entry. The 23.0.0 setter stores the callback address unchanged. A 9 December local check found the 23.5.0 core_3 oss_wkc NRO and verified that its exported SSL_CTX_set_verify body has the same 12 bytes as the 23.0.0 setter; this closes the artifact-availability gap in one supplied report, but does not show that the callback is invoked. The earlier DER serial sign-padding mismatch hypothesis was not supported: both examined decoders normalize canonical positive DER sign padding.

The 23.0.0 local JSON has 29 records (26 string serials, 3 null serials). The 23.5.0 local JSON has 37 records (26 strings, 11 nulls); structural comparison found the 29 earlier records preserved and eight added null-serial records. This is a local byte comparison, not authenticated package provenance or proof of retail loading. The reported systemWeb null branch supplies a pointer to an empty string, not a null pointer, to the thunk. The meaning of serial:null as a wildcard is therefore not established. A separate table at context +0x58 has a writer/record layout and cleanup, but its consumer and policy remain unresolved.

**Status:** static investigation complete; import binding, runtime registration result, callback invocation, candidate chain element, and final TLS outcome remain unverified. No certificate bypass or other security impact was demonstrated.

### 14.5 Task 4 — I18N encoding / decoding

HOS 23.5.0 adds encoder state save/restore wrappers to peer_wkc; matching imports are present in webkit_wkc. The wrappers copy 64 bytes of context state. The ICU data package was reported byte-identical across the two examined builds, with 94 entries, one converter alias table, and no standalone .cnv files.

Desktop tests using CPython 3.14.6 and ICU 78.3 covered UTF-8, Shift_JIS, and ISO-2022-JP. The checkpoint tests demonstrated why state restoration matters for stateful Japanese encoding. These tests do not establish firmware behavior or identify retail callers of the new wrappers.

**Status:** static analysis complete; runtime callers and on-device behavior pending.

### 14.6 Task 5 — SSL / CRL registration

Both examined builds contain WKCWebKitSSLRegisterCRL and related peer registration/unregister/delete functions. The peer registry checks initialization state, a non-null pointer, and a minimum input length before storing pointer + length in a linked list.

This establishes registration infrastructure, not successful CRL parsing into X509_CRL, insertion into the OpenSSL X509_STORE, or activation of CRL checks in retail TLS verification. Although X509_VERIFY_PARAM_set_flags is imported, the exact arguments and use of CRL_CHECK / CRL_CHECK_ALL were not established. No retail registration caller was traced.

Binary markers attribute OpenSSL 3.5.7 to the examined HOS 23.0.0 oss_wkc and 3.5.9 to 23.5.0. Upstream 3.5.9 release notes list a fix for excessive allocation in relative CRL Distribution Point processing (CVE-2026-35189). Exact vendor source equivalence and reachability in the supplied firmware were not established; version attribution alone is not evidence of a Nintendo vulnerability.

Earlier project evidence describes desktop OpenSSL 3.6.3 fixtures for direct-issuer and three-certificate-chain behavior; those results are not firmware evidence. The D4 status note supplied on 9 December additionally reports 25 desktop tests and fixed-time current/expired/wrong-issuer checks, but the note does not include their source, fixtures, logs, or result matrix. Those specific counts/outcomes were not independently reproduced in this consolidation.

**Status:** static investigation complete; retail CRL loading, parsing, trust-store insertion, and enforcement remain unverified.

### 14.7 Task 6 — Core_3 read-only data

The supplied comparison reports these read-only segment size changes:

| Module | HOS 23.0.0 | HOS 23.5.0 | Difference |
|---|---:|---:|---:|
| peer_wkc | 897,024 B | 679,936 B | −217,088 B |
| webkit_wkc | 4,812,800 B | 4,820,992 B | +8,192 B |
| oss_wkc | 1,888,256 B | 1,884,160 B | −4,096 B |
| cairo_wkc | 102,400 B | 102,400 B | 0 B |
| libfont | 36,864 B | 36,864 B | 0 B |

All five read-only segment hashes differ. Specific observations include new encoder save/restore definitions in peer_wkc, corresponding imports in WebKit, added CONNECT-UDP / Capsule-Protocol diagnostics in oss_wkc, and dependency markers changing for libcurl (8.20.0 → 8.23.0), nghttp2 (1.68.1 → 1.70.0), OpenSSL (3.5.7 → 3.5.9), and libpng (1.6.57 → 1.6.59). SQLite 3.50.4 remained unchanged; ngtcp2 1.18.0 and nghttp3 1.13.1 markers persisted. zlib attribution remains tentative.

The supplied inventory reports 80 evidence-linked entries and 24 matching SHA-256 values; two section-size script runs produced identical output. Some table-level explanations of the segment differences remain incomplete. Segment changes alone do not establish a security impact.

**Status:** static analysis and inventory verification complete. Runtime behavior remains untested. The 9 December consolidation and host-runtime results are summarized in Sections 15–16.

### 14.8 Updated status and next validation priorities

| Area | Current status |
|---|---|
| Proxy TLS | Desktop fixture complete; firmware runtime validation pending |
| WebCore / WC-01 | Conditional static defect confirmed; practical exploitability not established |
| Certificate blocklist | Static investigation complete; runtime validation pending |
| I18N | Static analysis complete; runtime validation pending |
| SSL / CRL | Static investigation complete; runtime validation pending |
| Core_3 read-only data | Static analysis and verification complete |

Next priorities:
1. complete the JavaScript binding paths for XPath and XMLSerializer;
2. establish the retail no-memory callback and force-termination state;
3. validate WC-01 using controlled allocation-failure testing in a Nintendo-compatible environment;
4. verify the certificate blocklist import ABI, registration result, callback entry, and TLS outcome;
5. trace CRL registration callers through parsing, trust-store insertion, and verification flags;
6. identify retail callers and ordering for the I18N encoder state APIs;
7. keep HOS 23.0.0/23.5.0 comparative findings separate from the owner-reported HOS 23.0.1 target unless matching-build evidence is obtained.

### 14.9 Evidence boundary

The results in this section are limited to the supplied HOS 23.0.0 and 23.5.0 artifacts and the explicitly described desktop fixtures. They do not update the independently documented physical-console observations in Sections 1–4, and they do not prove compatibility with the owner-reported HOS 23.0.1 target. No Nintendo-compatible runtime exploit test or software-only jailbreak demonstration is recorded.

## 15. Nintendo Horizon Compatibility Runtime (NHCR)

NHCR-01 first established the architecture baseline and dependency-free contract scaffold under `runtime/horizon-compat/`. Its initial backend decision was deferred. That initial state has since been superseded by NHCR-02 below: after the user authorized proceeding independently, Unicorn 2.1.4 was installed only in the project-local `.venv`, and the first bounded execution slice was implemented. The runtime remains a host compatibility harness, not a Horizon OS implementation or authentic retail Switch runtime.

All synthetic execution must be labelled `synthetic` or `host_experiment` and `COMPATIBILITY-MODEL` as applicable. Such results do not prove retail behavior, page reachability, exploitability, or applicability to the owner-reported HOS 23.0.1 console.

### 15.1 NHCR-02 initial executable runtime slice

The backend decision was resolved for the first runtime slice: project-local Unicorn 2.1.4 on macOS arm64. `runtime/horizon-compat/` now executes bounded synthetic AArch64 allocation/notifier/callback code, yields at the notifier import, runs a guest callback and resumes the interrupted guest, and provides an NRO module loader with RELA/RELR relocation plus fail-closed import stubs. The local 23.0.0 and 23.5.0 `core_3/webkit_wkc.nro` images were mapped and relocated; their extracted `.text` ELF dumps were byte-identical at NRO offset `0x80`. A conservative five-module link experiment now resolves 1,104/1,107 WebKit function imports from local NetFront NROs; 123 functions and 14 untyped/ambiguous imports remain unresolved per build. All target module code remains unexecuted. Bounds rejection, fail-closed unknown imports, deterministic traces, and instruction-limit behavior were also observed.

This is `synthetic` / `host_experiment` evidence with the `COMPATIBILITY-MODEL` label. The fixture and modeled notifier path are not Nintendo code. No firmware NCA was decrypted and `prod.keys` was not read; already-extracted NRO files were read only for mapping/link validation and were not executed. Retail callback setup, callback ABI, JavaScript reachability, force termination, physical-console behavior, exploitability, and HOS 23.0.1 applicability remain **NOT TESTED**. See `runtime/horizon-compat/NHCR-02_RUNTIME_REPORT.md` and `runtime/horizon-compat/results/` for the reproduction and traces.

## 16. 9 December 2026 team-report consolidation

The detailed source-by-source synthesis is [reports/2026-12-09-team/FINAL_RESEARCH_REPORT.md](reports/2026-12-09-team/FINAL_RESEARCH_REPORT.md). The source reports and a hash manifest are retained under `reports/2026-12-09-team/inputs/`. They cover the WC-01 reachability follow-up, systemWeb blocklist resource path, certificate ABI/TLS callback, D5 NFC/NFP bounds, and a D4 status note. D4 test source/results were not included with the supplied archive, so its reported 25 desktop test cases are attributed to that note and were not independently reproduced here.

The consolidation independently hashed the local 23.0.0/23.5.0 certBlocklistCommon.json files and found 29 records preserved plus eight added records, all with serial:null. It also found the local HOS 23.5.0 core_3 oss_wkc NRO and compared its exported SSL_CTX_set_verify body with the 23.0.0 body: their 12-byte instruction sequences match. This corrects the bounded artifact-availability statement in the supplied D3 report; it does not establish runtime certificate registration, callback invocation, TLS acceptance/rejection, or wildcard serial semantics.

The current NHCR harness passes nine local tests and links 1,104/1,107 WebKit function imports from the five local core_3 NRO modules. The corrected link leaves 123 function imports and 14 untyped/ambiguous imports unresolved in each build. Target firmware instructions remain unexecuted. The local result corrects an earlier loader count that had treated defined JUMP_SLOT entries as undefined imports.

The D2/WC01 reports provide stronger static paths from XPath evaluator metadata to the conditional evaluatePredicate allocation sink and from XMLSerializer metadata to the recursive serializer helper. Document.evaluate descriptor attribution remains inferred; page invocation, retail notifier state, a target-compatible allocation failure, and exploitability remain untested. D5 reports bounded copy paths in its selected NFC/NFP NSO functions, but does not close physical-tag ingress or prove that the supplied NSO came from the same NCA bytes present in version-labeled folders.

**Consolidated verdict:** no vulnerability, certificate bypass, CRL enforcement result, exploit chain, or software-only Mariko jailbreak is confirmed. HOS 23.0.0/23.5.0 static artifacts, desktop/OpenSSL tests, and synthetic host models do not establish behavior on the owner-reported HOS 23.0.1 console.
