
> **Corrections 2026-12-28 (alfredo36101, Phase 5 report review):** NFC debug read-all closed debug-only (nfp:dbg>IDebug cmd200>0xfbaf0>0x570c0>0x53850>0x54c18>0x594e0>0x557b0>0x58330>0x5fb00; user stops cmd25, sys cmd106). fsp-srv/csrng = FS.kip1/spl.kip1 in INI1/package2 title 0100000000000819, no own NCAs, also 23.0.0. Probes survived (1-11 on 23.5.0, 1-12 on console listed as 23.6.0 (firmware not in log) babyninja logs now text in website repo); do not say WC-01 survived without reachability evidence. I18N ALL_CODECS_COHERENT not proven ([x29,#0x68] stack arg, save/restore swapped, per-function table). Pasteboard guarded, all 9 null-check incl IsFormatAvailable 0xe174 core_3; core_0 files not identical (hashes differ).

> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial stored issuer-only, both versions text route. OOM callback IS set in WKCWebKitInitialize (0x1a986a8->0x1a98a4c), BrowserEngine thread ends in terminate in normal running; shutdown/other threads open. DHCP only lp2p, NO_IMPACT. Cert callback runs in every mode. parseHTTPRequestFromBuffer ELF 0x1a45d84/NRO 0x1a45e04. I18N peer_wkc byte-identical 23.5.0/23.6.0.

# PROJECT ZERO — Unified Research Summary

**Last consolidated:** 2026-12-28
**Target:** stock original Nintendo Switch V2 / Mariko, user-reported HOS 23.0.1  
**Goal:** identify and independently validate a software-only route from stock firmware to unsigned native code/homebrew, without a modchip.

> **Current verdict: NO REPRODUCIBLE VULNERABILITY OR JAILBREAK DEMONSTRATED.** No vulnerability, exploit primitive, privilege escalation, kernel exploit, or complete stock-to-homebrew chain has been confirmed on Mariko / HOS 23.0.1 by this project. This is a statement about the evidence collected, not proof that no undisclosed vulnerability exists.

This file remains the concise project source-of-truth summary. The detailed cross-report synthesis is in [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md); source code, tests, machine-readable results, and sanitized raw captures remain supporting evidence.

> **Consolidated baseline (2026-12-25; corrected through 2026-12-28):** Phase 1–4 team task phases from the project website (2026-12-20 – 2026-12-25) and the WC-01 console crash-probe tests (2026-12-12 – 2026-12-24) are consolidated in §25–§28 below and in [reports/2026-12-25-phase-consolidation/](reports/2026-12-25-phase-consolidation/README.md). DHCP is reachable but NO_IMPACT, proxy TLS has NO_RETAIL_CALLER, Peer_WKC tables are host literals, NFC consumers are BOUNDED and I18N is STATE_COHERENT; IPC is a PARTIAL_MAP. Corrected 2026-12-27: the certificate callback +0x80 line is FALSE_ALARM (pointer equals entry; ELF/NRO base mix-up) and the callback runs in every mode. No crash was ever observed in console probes. No reproducible vulnerability, exploit chain, or jailbreak is confirmed.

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
| BrowserDll / openWeb | Supplied 23.0.0 and 23.5.0 artifacts have static WebCore, TLS/CRL, IPC and Peer_WKC analysis; 23.0.1 openWeb/system surfaces received a bounded review. | No runtime-validated browser vulnerability, TLS bypass, sandbox escape, or target-specific exploit. | Highest-value remaining work: validate WC-01 reachability/state and certificate/CRL behavior in a compatible runtime. |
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

### 4.3 Historical 23.0.1 NCA inventory and inspection attempt

**Historical status:** This subsection records the earlier Phase 26 inspection attempt. Later work recovered and analyzed separate supplied BrowserDll/openWeb artifact collections labeled 23.0.0 and 23.5.0; see [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md). The older Phase 26 failure below is not the current artifact status for those later collections.


The Phase 26 local inventory recorded 238 files (about 326 MB) in the user-provided folder <local HOS 23.0.1 firmware inventory directory>. Four candidate files matched public content-ID filenames and expected sizes:

| Candidate | Size | Local SHA-256 |
|---|---:|---|
| openWeb program NCA c1cad975a7fe0a2eb363410723d967e4.nca | 7,104,000 B | c1cad975a7fe0a2eb363410723d967e4c08be3467791248bd26e315e4b2c130b |
| openWeb Meta/CNMT 05b2410a157592b00710eba92a083f6f.cnmt.nca | 3,584 B | 05b2410a157592b00710eba92a083f6ff65a60dce43ac87e5a5b1a6238607fd1 |
| BrowserDll Data NCA 6c9e6a19c7d6a8410c477e303fbc97ba.nca | 42,174,464 B | 6c9e6a19c7d6a8410c477e303fbc97bad67e7576776e7f38c82919ec88db09a0 |
| BrowserDll Meta/CNMT 7f186be8a6315af1b6259a891a84c3f9.cnmt.nca | 3,584 B | 7f186be8a6315af1b6259a891a84c3f94031b9d8b4d383041d79c35e939d76d1 |

These hashes identify the supplied encrypted containers only. Their filenames and sizes do not independently prove provenance, authenticity, exact HOS version, or Mariko applicability. The containers were not committed to this repository.

NSTool v1.9.2 was run in a read-only identification attempt with an empty keyset. It failed to load an NCA Header Key and reported the input type undetermined. This does **not** mean those files are invalid. At that phase, no NCA internals were parsed or extracted. Later supplied artifact archives were statically analyzed as described in the current consolidated report; this older attempt remains a historical result, not a description of all available evidence.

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

1. No independently verified exact silicon identity or installed-firmware attestation for the target console.
2. The supplied BrowserDll/OpenWeb artifact sets have internal build consistency, but Nintendo signature authenticity and exact target applicability are not established.
3. No compatible runtime observation of CertBlocklist registration, callback entry/ABI, chain matching, or final TLS outcomes.
4. WC-01's page-facing binding-to-sink path and final allocator-notifier/termination state remain unresolved; controlled allocation-failure runtime testing is unavailable.
5. Runtime resolution of the exact WebKit/Peer_WKC/cURL module set and full request/TLS path is unknown.
6. CRL byte parsing, X509_STORE insertion, and effective retail verification flags are unproven.
7. Some applet IPC request frames and input provenance remain unresolved; comparable filesystem/kernel artifacts were not available for a parser audit.
8. No confirmed vulnerability or exploit primitive from any stock Mariko-reachable component; no complete userland-to-native-code chain.

## 9. Research priorities

Prioritize evidence, not report volume:

1. Establish exact target hardware identity and firmware using reliable, non-invasive evidence.
2. Validate BrowserDll artifact authenticity and target/build applicability; keep internal consistency distinct from Nintendo signature verification.
3. In a compatible controlled runtime, observe benign CertBlocklist registration and TLS chain outcomes, including the callback entry registers and `serial:null` behavior.
4. Map WC-01 from JavaScript binding to the affected allocation and observe notifier state with a controlled allocator-failure harness only.
5. Resolve runtime module loading and WebKit-to-peer/cURL/TLS relationships; complete selected `fsp-srv`/`ldr:ro` IPC frames.
6. Prove or disprove CRL parsing, store insertion, and enforcement on the target implementation.
7. Obtain comparable verified filesystem/kernel artifacts and trace NFC/BTM/NIM input producers before drawing system-level conclusions.
8. For any candidate issue, demonstrate attacker control, reachability, reproducible defect, impact, and exact platform scope. A static anomaly or capability grant alone is not a vulnerability.

See [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md) for detailed current evidence. Earlier phase records below preserve their historical scope and outcomes.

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

The concise project status is this file; the detailed current synthesis is [FINAL_RESEARCH_REPORT.md](FINAL_RESEARCH_REPORT.md). Supporting materials remain:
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
| `svcMapPhysicalMemoryUnsafe` / `svcUnmapPhysicalMemoryUnsafe` in openWeb | **STATIC CALLS CONFIRMED; SECURITY IMPACT NOT TESTED** | The bounded 23.0.0/23.5.0 review recovered native call paths and matching capability metadata; attacker-controlled reachability, kernel behavior, and runtime effects remain unresolved. An NPDM allowlist entry or SVC call alone is not proof of arbitrary physical-memory access. |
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
8. **Update the consolidated reports only when evidence changes:** preserve one concise summary and one detailed cross-report synthesis. Keep all unverified leads explicitly marked HYPOTHESIS or NOT TESTED.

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

## 14. Additional BrowserDll / NetFront Comparative Research (2026-12-07)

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

Corrected 2026-12-27: the OOM callback IS set in WKCWebKitInitialize (`0x1a986a8`→`0x1a98a4c`); the BrowserEngine thread ends in terminate in normal running. Other threads and the shutdown phase remain open. The examined oss_wkc allocator also has a conditional path returning NULL.

The internal XPath path from LocationPath::evaluate through Step::evaluate to evaluatePredicate was reconstructed. However, the complete JavaScript binding path from document.evaluate() to the affected evaluator was not established. The public XMLSerializer.serializeToString() path into the affected serializer helper also remains incomplete.

**Final classification: CONFIRMED CONDITIONAL DEFECT, PRACTICAL EXPLOITABILITY NOT ESTABLISHED.**

Supported potential impact is a fault/crash of the executing browser thread or process if the required allocation failure occurs and the notifier returns. No page-controlled reliable OOM, retail crash, code execution, privilege escalation, or sandbox escape was demonstrated. No Nintendo-compatible runtime test was performed.

Recursive candidates were also identified in selector, SVG, DOM, and serialization routines. No controllable stack exhaustion or crash was reproduced. No concrete out-of-bounds access, use-after-free, double-free, type confusion, or integer overflow was found in the reviewed ranges.

**Status:** static investigation completed for the documented WC-01 scope; JavaScript reachability and runtime validation pending.

### 14.4 Task 3 — Certificate blocklist

The examined systemWeb path reads /browser/certBlocklistCommon.json, parses records, and calls WKCWebKitSSLRegisterBlackCert. A static ABI inconsistency was identified: the caller passes two pointers in x0/x1, while the corresponding WebKit thunk interprets the low 32 bits of x1 as a signed length and forwards pointer + length to d2i_X509.

This is a strong static indication of a possible registration-path defect, but retail registration failure was not observed. Successful DER parsing leads to a pair being written to a context table at +0x50.

The matcher compares issuer Common Name (NID 13), falls back to Organizational Unit (NID 18), and compares serial length and bytes. It does not compare the full issuer DN or a certificate fingerprint. The candidate certificate is obtained from a verification-object field at +0xb8; whether this is the leaf or an intermediate remains unknown.

A callback address passed to SSL_CTX_set_verify points into the matcher body rather than its entry. The setter stores that address unchanged. This is a static callback-entry anomaly, not a confirmed runtime failure. The earlier DER serial sign-padding mismatch hypothesis was not supported: both examined decoders normalize canonical positive DER sign padding.

The meaning of serial:null as a wildcard was not established. A separate table at context +0x58 has a writer/record layout and cleanup, but its consumer and policy remain unresolved.

**Status:** static investigation complete; import binding, runtime registration result, callback invocation, candidate chain element, and final TLS outcome remain unverified. No certificate bypass or other security impact was demonstrated.

### 14.5 Task 4 — I18N encoding / decoding

HOS 23.5.0 adds encoder state save/restore wrappers to peer_wkc; matching imports are present in webkit_wkc. The wrappers copy 64 bytes of context state. The ICU data package was reported byte-identical across the two examined builds, with 94 entries, one converter alias table, and no standalone .cnv files.

Desktop tests using CPython 3.14.6 and ICU 78.3 covered UTF-8, Shift_JIS, and ISO-2022-JP. The checkpoint tests demonstrated why state restoration matters for stateful Japanese encoding. These tests do not establish firmware behavior or identify retail callers of the new wrappers.

**Status:** static analysis complete; runtime callers and on-device behavior pending.

### 14.6 Task 5 — SSL / CRL registration

Both examined builds contain WKCWebKitSSLRegisterCRL and related peer registration/unregister/delete functions. The peer registry checks initialization state, a non-null pointer, and a minimum input length before storing pointer + length in a linked list.

This establishes registration infrastructure, not successful CRL parsing into X509_CRL, insertion into the OpenSSL X509_STORE, or activation of CRL checks in retail TLS verification. Although X509_VERIFY_PARAM_set_flags is imported, the exact arguments and use of CRL_CHECK / CRL_CHECK_ALL were not established. No retail registration caller was traced.

Binary markers attribute OpenSSL 3.5.7 to the examined HOS 23.0.0 oss_wkc and 3.5.9 to 23.5.0. Upstream 3.5.9 release notes list a fix for excessive allocation in relative CRL Distribution Point processing (CVE-2026-35189). Exact vendor source equivalence and reachability in the supplied firmware were not established; version attribution alone is not evidence of a Nintendo vulnerability.

Desktop OpenSSL 3.6.3 fixtures reproduced expected revocation behavior in direct-issuer and three-certificate-chain tests, including the distinction between leaf-only and full-chain checking. These synthetic desktop results are not firmware evidence.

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

**Status:** static analysis and inventory verification complete.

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

## 15. Discord research packages (2026-12-08)

The source bundle for these updates is archived at reports/raw/discord-reports-2026-12-08.zip; its contents and publication sanitization are described in the adjacent README. It preserves the downloaded report packages and their supporting tables, scripts, and notes. Local absolute paths were normalized in the publication copy. It is an attachment and report bundle, not a Discord conversation export.

### 15.1 Scope and overall verdict

The new comparative tasks below concern supplied artifacts labelled Horizon OS 23.0.0 and 23.5.0, especially BrowserDll, WebKit/NetFront, Peer_WKC, and the systemWeb/openWeb applets. These labels and artifacts are separate from the owner-reported physical-console target HOS 23.0.1. Do not merge the scopes or assume compatibility. The source packages record their own integrity checks; they do not establish authenticity against Nintendo-signed NCAs unless explicitly stated.

**Project verdict remains NO JAILBREAK DEMONSTRATED.** No new task below confirms a Mariko vulnerability, exploitable primitive, privilege escalation, or stock-to-homebrew chain. Static paths, exported APIs, changed bytes, and desktop experiments are not runtime exploit evidence.

### 15.2 B-series reports

#### B1 — Proxy TLS handle reuse

**CONFIRMED, host-only:** A controlled local HTTPS proxy/origin experiment using desktop libcurl 8.21.0 and OpenSSL 3.6.3 passed 15 tests (11 compatibility tests and four handle-reuse tests). In the tested fixture, curl_easy_reset() cleared the tested private option marker while existing connections could be retained; reapplying a valid TLS configuration allowed tunnel reuse. New-connection counts were 1, 0, 0, 1; independent counters recorded two CONNECT requests and four origin GET requests. Certificate and hostname verification remained enabled on both hops.

**NOT TESTED:** Nintendo's libcurl build, Switch runtime, other caches, and the reachability of the tested setters in Nintendo code. This is upstream desktop behavior, not a Switch vulnerability.

#### B2 — WebCore function recovery across versions

**INFERRED, static:** Fourteen counterpart mappings were proposed between HOS 23.0.0 and 23.5.0: thirteen high-confidence mappings (twelve XPath functions plus the serializer) and one medium-confidence mapping for XPath::evaluatePredicate. For the high-confidence group, four-instruction overlap was 0.828–0.971 and sequence similarity 0.898–0.961. Scores support the mapping but are not proof on their own.

The 23.0.0 evaluatePredicate candidate at NRO offset 0x195C024 (canonical ELF VMA 0x195BFA4) remains medium confidence: its body similarity was 0.297 overlap / 0.354 sequence similarity, supported instead by a direct caller at NRO 0x0B632C4, a matching 0x38 allocation, returned-result role, and null-test/notifier path. The 23.5.0 candidate begins at NRO 0x19DBE9C and has a 0x38 allocation at 0x19DBF60. The reported coordinate convention is canonical ELF VMA = NRO file offset − 0x80. The analysis wrapper's synthetic Ghidra base was converted back before recording.

These are static counterpart mappings. They do not prove that a notifier returns, that input reaches a path, or that a mapping is exploitable.

#### B3 — JavaScript API exposure audit

**OBSERVED, static:** In both examined versions, the core_0/cfi_nocfi images contain 82 defined JS-prefixed JavaScriptCore C API functions and core_3/cfi_nncfi contains 102; each version has matching name sets per variant. In core_3, 21 of the 102 corresponding function bodies are byte-identical and 81 differ byte-for-byte. The differing bytes do not establish semantic changes or security fixes.

The scan classified 17 core_3 binding records per version: eleven method records, four interface/constructor records, and two innerHTML attribute records. They point to 19 callback entries when getter and setter callbacks are counted separately. The bounded callback walk decoded 2,330 instructions and 227 direct BL calls per version; no BLR calls were observed in that bounded walk. Two normalized paired instruction streams matched and seventeen differed. These records support static binding descriptors, but a native JSCore export is not itself a JavaScript global, and runtime page exposure was not verified.

#### B4 — WebKit resource exhaustion and recursion audit

**CONFIRMED, static:** A serializeToString binding-to-recursion path was traced in both examined core_3 builds. For 23.0.0 the chain is descriptor 0x201e228 → callback 0xb7bbd0 → wrapper 0x19ce3c0 → helpers 0x593b24/0x593bc4 → recursive body 0x594000 calling 0x593bc4. For 23.5.0 it is descriptor 0x2022228 → callback 0xb7d290 → wrapper 0x19cf3d0 → helpers 0x593e6c/0x593f0c → recursive body 0x594394 calling 0x593f0c. Each active recursive serializer body allocates a 0x90-byte (144-byte) local frame. The path iterates sibling links and recurses on child nodes. The same pattern in both versions is not a new 23.5.0-only change.

**HYPOTHESIS / NOT TESTED:** A sufficiently deep tree could increase stack use linearly if this path is invoked. Maximum accepted depth, retail stack budget, page reachability, any limiting layer, and a crash threshold were not measured. No crash, denial of service, or exploitable vulnerability was demonstrated. Bounded XPath review also found no direct self-call in the examined FunId, LocationPath::evaluate, and evaluatePredicate bodies; that does not exclude recursion through other callees.

#### B5 — BrowserDll network request lifecycle

**OBSERVED, static:** The supplied WebKit variants expose request-policy/request/response callback interfaces and import cURL-style plus wkcNet*/wkcSSL* APIs. Exact-name WebKit network/SSL imports map to Peer_WKC definitions across the four version/core pairs; Peer_WKC declares Nintendo nn::socket imports. Policy callbacks return a value in w0, and selected SSL status getters return stored fields. Core_3 Peer_WKC registration wrappers check initialization and compare input lengths to 0x34 (root CA) and 0x2e (CRL).

**NOT ESTABLISHED:** A complete request-to-DNS-to-TLS verification-to-response call graph, cURL import provider, actual certificate/CRL decision path, callback sequencing, or runtime network behavior. API presence and local guards establish interfaces, not successful TLS verification, a bypass, or a vulnerability.

### 15.3 S-series reports

#### S1 — OpenSSL advisory and compatibility review

**OBSERVED:** The supplied NetFront artifacts contain OpenSSL version identifiers 3.5.7 (HOS 23.0.0) and 3.5.9 (HOS 23.5.0); reported hashes matched the existing inventories. The upstream CVE-2026-35189 advisory describes a low-severity availability issue; 3.5.7 is in the affected range and 3.5.9 is the first fixed 3.5 release. Nintendo's public release notes do not explicitly identify this CVE or an OpenSSL update.

**INFERRED / UNRESOLVED:** The version transition is consistent with the upstream remediation timeline. Nintendo's patch rationale, firmware applicability, vulnerable-code presence, and reachability are not established. A version marker alone is not evidence of a Nintendo vulnerability.

#### S2 — Horizon OS IPC service mapping

**CONFIRMED, static artifact checks:** Four supplied applet/version sets were examined. systemWeb has 44 ACL entries and openWeb 37; each applet's ACL name list is unchanged between 23.0.0 and 23.5.0. All four declare bsd:a, bsdcfg, ldn:m, lp2p:m, nifm:s, nsd:u, sfdnsres, and ssl. systemWeb additionally lists caps:a, caps:ss, friend:m, mnpp:web, news:c, nim:shp, pctl, and ns:sweb; openWeb lists ns:web instead. Program IDs and buildinfo labels matched the package records; each supplied main_text.elf text matched its main.nso text segment. The supplied archive passed CRC and the 20 examined NPDM/ELF/NSO/buildinfo/NRR files matched their archive members byte-for-byte.

Static AArch64 references and wrapper calls show lookup paths for ldn:m, lp2p:m, nifm:s, nsd:u, sfdnsres, ssl, and bsd:a. Both bsd:a references per binary trace through helpers to the generic service-access wrapper. Each supplied modules.nrr contains the corresponding core_3 peer_wkc digest.

**NOT TESTED:** Source authenticity against original signed NCAs, runtime service acquisition, IPC command IDs/arguments/results, socket execution, peer_wkc loading, or exploitability. NRR digest membership is authorization metadata, not runtime load evidence.

#### S3 — System applet trust boundaries

**OBSERVED, documentary:** The report distinguishes SystemApplet and LibraryApplet roles and records the public libnx web-session lifecycle: after a successful start, the caller must wait for session exit before closing it. The report provides a conceptual lifecycle and defensive trust-boundary matrix.

**NOT TESTED:** Horizon OS enforcement of process isolation, authorization, teardown, resource cleanup, or any implementation behavior behind the documented interface. No vulnerability was demonstrated.

#### S4 — Peer_WKC network callback and ownership audit

**CONFIRMED, static metadata:** All four Peer_WKC variants import the same 31 nn::socket names and expose a WKC networking interface. Core_0 decoded size remains 1,064,960 bytes while packed size changes from 586,938 to 586,941; its NetFront build label changes 0.31.2 to 0.31.5. Core_3 decoded size changes from 1,028,096 to 798,720 bytes (−229,376), with packed size 556,320 to 401,810; its build label changes 3.31.11 to 3.31.18. All eight packed/decoded hashes matched the report's manifest, and GNU readelf agreed with the existing parser on symbol names.

Core_3 adds two I18N encoder-state exports. OpenSSL-related identifiers occur in all variants; curl-related diagnostics appear in core_3. The runtime provider and library versions were not identified; no positive libuv or Boost.Asio identification was established.

**NOT TESTED:** Actual callback dispatch/order, buffer ownership and lifetime, cancellation, cleanup, runtime provider, or functional significance of binary differences.

#### S5 — shared memory and cross-process data flow

**CONFIRMED, host-only:** Independent Linux producer/consumer tests reproduced four cases in three consecutive runs: synchronized publication delivered records in order; a writable mapping request through a read-only descriptor failed with EACCES; a 4,085-byte record exceeded the 4,084-byte capacity and was rejected before payload access; reopening an unlinked shared-memory object failed with ENOENT while existing mappings continued to work. Both processes completed successfully.

**NOT TESTED:** Horizon OS permissions, synchronization, cross-process data handling, or cleanup. These Linux results are not Switch runtime evidence.

### 15.4 Cross-task decisions and remaining validation

The static mapping and package-integrity tasks are complete only within each report's declared scope. The following remain open: validate any proposed static path in a matching retail/runtime environment; establish the actual browser binding exposure and depth limits for B3/B4; complete the B5 request and TLS call graph; determine S1 applicability and reachable code; map S2 IPC semantics and verify runtime acquisition; test S3 trust-boundary assumptions; identify S4 callback/resource contracts; and repeat S5 behavior on Horizon OS if authorized hardware and tooling become available.

No host-side, documentary, static-symbol, string, or ACL observation should be promoted to a confirmed Mariko vulnerability without a reproducible target-specific test.

## 16. Additions from FINAL_RESEARCH_REPORT.md (2026-12-09) — items missing from this summary

**Source:** user-provided team report package `reports 9:12.zip` (SHA-256 `18b0beaab1e3f3cb2195ee7e2b57aa333d6265251bb271f8415c654131a5fe15`), consolidated in `FINAL_RESEARCH_REPORT.md` (2026-12-09). This section adds only facts that were absent from this summary, or not stated with the same specificity. Items already covered in Sections 8, 9, 14 and 15 are not repeated here.

> **Verdict unchanged: NO REPRODUCIBLE VULNERABILITY OR JAILBREAK DEMONSTRATED.** No reproducible vulnerability, exploit chain, or software-only jailbreak is confirmed. Nothing in this section upgrades a static finding to a vulnerability, and no HOS 23.0.0/23.5.0 finding is transferred to the owner-reported HOS 23.0.1 target.

**Scope note:** unless stated otherwise, the findings below concern supplied artifacts labelled HOS 23.0.0 and 23.5.0. The one 23.0.1-specific identity statement is the byte-identical openWeb Program NCA in the bounded 23.0.1 audit below; it does not make every 23.0.0 BrowserDll result a verified 23.0.1 result.

### 16.1 Source package and C1 — artifact provenance and build match

- **CONFIRMED, static:** the source package is `reports 9:12.zip`, SHA-256 `18b0beaab1e3f3cb2195ee7e2b57aa333d6265251bb271f8415`. It contains the narrative reports C1, C2, C3, C4, X2, X3, X4, the final CRL analysis, the bounded 23.0.1 Mariko system audit, the overlooked attack-surface audit, and the targeted SVC audit, plus CSV/JSON datasets and Python analysis scripts. The scripts were treated as research artifacts and were **not executed** for the consolidation. No key material is included.
- **CONFIRMED, static:** each BrowserDll archive labelled 23.0.0 and 23.5.0 contains **1,574 entries** and passes ZIP CRC checks. Selected compressed WebKit/peer artifacts match earlier records; independent LZ4 decoding reproduces the recorded NRO hashes.
- **CONFIRMED, static:** internal build labels are **23.0.0 revision 55481, NX64 Release, NetFront 0.31.2 / 3.31.11** and **23.5.0 revision 56238, NX64 Release, NetFront 0.31.5 / 3.31.18**. BrowserDll and OpenWeb `buildinfo.dat` fields match within each release label. This supports internal release-label consistency only; it does not prove Nintendo signature authenticity, cryptographic mapping to a signed NCA/CNMT, or installation on the physical console.
- Supporting repository artifacts for the underlying detail are `x3.md`, `X4.md`, `MARIKO_SECURITY_AUDIT_23_0_1.md`, `OVERLOOKED_ATTACK_SURFACE_AUDIT.md`, and `codex-audit-report.md`. Raw research outputs and input artifacts remain separate from the consolidated narrative.

### 16.2 C2 — XMLSerializer reachability and bounded stack arithmetic

- **CONFIRMED, static:** the per-level local frame of the recursive serializer body is **144 bytes**. Supplied NPDMs declare a **64 KiB initial main-thread stack**. Calculated frame-only contributions are **9,216 bytes at 64 nested levels** and **18,432 bytes at 128 levels**. This arithmetic does not establish available stack at entry, whether the method runs on that thread, a maximum accepted depth, or an observed crash. Do not treat the estimate as a safe/unsafe measured threshold.
- **NOT TESTED:** the core_0 equivalent `serializeToString` binding was **not found by the scoped descriptor scan**; that is not proof no alternate binding exists.

### 16.3 C3 — WC-01 XPath and serializer allocation failure

- **CONFIRMED (corrected 2026-12-27):** OOM callback is set in WKCWebKitInitialize; BrowserEngine thread ends in terminate in normal running; shutdown/other threads open.
- **Classification unchanged:** confirmed conditional static defect in 23.5.0 core_3 (14 functions, Section 14.3); page-facing reachability to each affected allocation, actual notifier/callback/termination state, and runtime outcome remain **NOT TESTED**. No crash, persistent denial of service, code execution, or Mariko 23.0.1 finding is claimed.

### 16.4 C4 — Certificate blocklist registration and callback

- **CONFIRMED, static:** in 23.5.0, the systemWeb registration worker is at `main_text.elf:0x7f6a08`. It supplies issuer and serial values to `WKCWebKitSSLRegisterBlackCert`, whose thunk is WebKit NRO **`0x1a99404`** / ELF VMA **`0x1a99384`**; the thunk rearranges arguments (`x2=x1`, `x1=x0`) and tail-calls the internal string registration routine at NRO **`0x193ee84`** / ELF VMA **`0x193ee04`** with a context in `x0`.
- **CONFIRMED, static (23.5.0 `serial:null`):** the worker's tag-1 branch at `main_text.elf:0x7f6b6c` supplies an empty NUL-terminated string pointer (**`0x920775`**). The internal routine checks `strlen(serial)` and rejects length below one **before** serial allocation/insertion. Thus, if the branch represents JSON null as inferred and is reached, it does **not** register an issuer-wide wildcard through this string API. Parser tag semantics and retail execution remain unverified.
- **CONFIRMED, static (23.0.0):** the observed JSON worker passes issuer/serial-like pointers, but the import thunk at NRO **`0x1a972d8`** moves the second argument into `w2` and routes to a DER-oriented target at ELF VMA **`0x193e4c4`**, which uses `d2i_X509` pointer-plus-length handling. This is an apparent static ABI mismatch. The callsite checks a result and has an error path. Its actual runtime result and table state are **NOT TESTED**; do not infer the effective blocklist behavior from 23.5.0.
- **CONFIRMED, static:** the separate ByDER registration API calls `d2i_X509`; in 23.5.0 the JSON string registration path does not.
- **CONFIRMED, static:** in both versions, `SSL_CTX_set_verify` receives a callback address inside the apparent certificate checker body — 23.0.0 **`0x1940010`**, 23.5.0 **`0x1940ffc`** — at the instruction calling `X509_get_issuer_name`, rather than the visible routine entry. This is a confirmed address relationship in disassembly; the callback ABI and runtime consequence are unknown.

### 16.5 CRL registration, trust store, and enforcement

- **CONFIRMED, static:** `WKCWebKitSSLRegisterCRL(const char*, int)` wrappers resolve through `DT_JMPREL` to `wkcSSLRegisterCRLPeer` in both builds. Peer NRO export **`0xd594`** rejects null/uninitialized registry states and lengths under **`0x2e` (46)**, then uses the shared registration helper. Unregister (**`0xd5ec`**) removes a matching list node and frees its owned allocation; delete-all (**`0xd6b0`**) frees the list. These establish API/storage behavior, not parsing or TLS use.
- **CONFIRMED, static:** the observed `X509_VERIFY_PARAM_set_flags` callsites form a mask from preference bytes shifted into bits 24 and 25 (23.0.0 ELF VMA **`0x193c0c4–0x193c0e0`**; 23.5.0 **`0x193d054–0x193d070`**). That explicit mask does not include `0x4` (`CRL_CHECK`) or `0x8` (`CRL_CHECK_ALL`). No other setter of these flags was found in the examined WebKit images. Final runtime flags, defaults, and other mutation are unknown.
- **CONFIRMED, static:** trust-store setup adds root certificates with `X509_STORE_add_cert`. The visible `cacerts.pem` loop processes certificate fields and does **not** visibly add CRL fields or call a CRL-store insertion routine.
- **CONFIRMED, static (negative result):** conventional CRL decode/store APIs were **not present** in the examined WebKit dynamic imports. Internal, indirect, or `oss_wkc`-local behavior is not excluded by that absence.
- **NOT TESTED:** no retail `systemWeb`/`openWeb` caller of public CRL registration was identified. A `wkcOsslCRLIsRegistPeer` callsite has suspicious static register state after a cURL option call (23.0.0 ELF **`0x193bd3c`**; 23.5.0 **`0x193cccc`**); the exact executed arguments and branch are untested.

### 16.6 X2 — Network and TLS call graph

- **CONFIRMED, static:** direct WebKit calls to selected network/TLS imports were counted: **270 for each core_0 build; 368 for 23.0.0 core_3 and 373 for 23.5.0 core_3**. These are callsites, not executed requests.
- **CONFIRMED, static:** `wkcNetPrefetchDNSPeer` is a single `ret` in the supplied peer artifacts. `peer_wkc::wkcNetGetAddrInfo` and `wkcNetGetHostByNamePeer` directly call `nn::socket` imports, but a full BrowserDll resolver path is not established.

### 16.7 X3 — systemWeb/openWeb IPC semantics

- **CONFIRMED, static:** targeted AArch64 string references locate `fsp-srv`, `ldr:ro`, `nifm:s`, and **`set:sys`** in all four applet text wrappers. These references alone do not prove service acquisition.
- **CONFIRMED, static:** the strongest local call path is systemWeb 23.0.0 at **`0x1d0adc–0x1d0b14`**: it loads `fsp-srv`, passes an output slot/service name to helper **`0x62a120`**, checks the acquisition result, then reaches a generic IPC marshalling wrapper at **`0x628960`** and checks its result. The report partially identifies **command 7** and an output object, but does not recover the complete request frame/semantics. Similar full frames were not decoded for openWeb or 23.5.0.
- **NOT TESTED:** no physical-console IPC was sent; runtime acquisition is not tested.

### 16.8 X4 — Peer_WKC callback and buffer lifecycle

- **CONFIRMED, static:** the core_0 file callback setter/getter at NRO **`0xfcf0` / `0xfd10`** copies **`0x100` bytes** into static storage. The core_3 setter/getter at **`0xad10` / `0xad28`** copies **`0x138` bytes**. The table source is copied; pointer fields inside it are **not deep-copied**.
- **CONFIRMED, static:** network setters store callback pointers in global slots (core_0 **`0x13910` / `0x13920`**; core_3 **`0xf208` / `0xf218`**). Invocation callers, registration timing, locking, clearing, and provider lifetime were not recovered. No evidence shows web content controls these callback pointers.
- **CONFIRMED, static:** core_3 file wrappers visibly return **`-1`** for missing callback slots; checked core_0 stubs branch through slots without an equivalent visible guard. Core_0 file finalization traverses a **1,024-entry** file-record region; core_3 file finalization stubs return. Core_3 network finalization closes/resets **32 descriptor entries**. These are limited cleanup observations, not proof all provider resources are released.
- **CONFIRMED, static:** core_0 text/writable data are identical except metadata; core_3 raw differences do not establish semantics.

### 16.9 Bounded HOS 23.0.1 system audit

- **CONFIRMED, static:** the 23.0.1 openWeb Program NCA is reported **byte-identical to the analyzed 23.0.0 Program NCA**; 23.5.0 is a distinct build. Static calls to SVC **`0x48` / `0x49`** (Map/UnmapPhysicalMemoryUnsafe) and transfer-memory SVCs are present. Reviewed routines use internal helper-provided addresses, size classes, result checks, and cleanup. The direct cross-process SVC hypothesis is **not supported by the reviewed allowlist**. Page/input reachability, kernel behavior, arguments/results, and physical-device policy are **NOT TESTED**. Capability presence is not a defect.
- **CONFIRMED, static (NFC/NFP):** a record builder at NSO offset **`0x5d980`** allocates **`0x7e` bytes** and writes fixed fields through offset **`0x76`**, ending at the allocation boundary. The arithmetic observed is **not an overflow**. The source object producer, its bounds, attacker-controlled provenance, and malformed tag flow are unresolved; runtime is **NOT TESTED**.
- **CONFIRMED, static (Bluetooth Manager):** the reviewed BTM Program NCA is **byte-identical across the supplied 23.0.0, 23.0.1, and 23.5.0 collections**. BLE and IPC handlers are identified, but no concrete attacker-controlled parser-to-unsafe-sink path or memory defect was confirmed; runtime is **NOT TESTED**.
- **CONFIRMED, static (NIM/update metadata):** a `.cnmt`-related parser path and a loop bounded by **`0x3f`** were found. A bounded index check alone is not a flaw. Retail caller/payload provenance and unsafe sink are unresolved; runtime is **NOT TESTED**.
- **NOT TESTED:** the available extracted collection did not include comparable `fs` Program NCA, KIP, kernel image, or Package2 artifacts. This area was **not audited; it is not a negative security finding**.

### 16.10 Reproduction and test boundaries

- **CONFIRMED, static:** the C2 package describes a script that verifies hashes/CRC and recomputes the stack arithmetic; its report distinguishes those static checks from runtime depth measurement.
- **CONFIRMED, static:** C3 reports **five local static-evidence tests passed**; they test report/disassembly evidence, not Nintendo execution.
- **CONFIRMED, static:** X4 reports **22 static assertions passed**; they validate recorded symbol/disassembly evidence (symbol/offset/table-size statements) only — no firmware emulator, callback-lifetime harness, or retail behavior was tested.
- Other test results are report-specific and were **not rerun** in the consolidation. Host OpenSSL, synthetic fixtures, and static scripts do not substitute for Nintendo runtime behavior.
- **NOT TESTED:** no physical-console OOM, unreviewed IPC command, external endpoint attack, or firmware execution was performed as part of this consolidation.

### 16.11 Hypothesis 1 / Hypothesis 2 / Hypothesis 3 public-source hypothesis review (2026-12-11)

- **CONFIRMED, public_source:** NTAG215 is documented as 540 bytes total / 504 data bytes; Switchbrew documents NFP/NFC service commands, but not the complete raw-tag-to-D5 call path. The source-reported D5 offsets `0x22d8` / `0x2f1c` have no verified address mapping in checked-in evidence. They are not shown to be raw tag byte offsets or aliases for the separately reported NSO `0x5d980` record builder. **UNKNOWN:** how those offsets relate; exact binary/hash/disassembly is missing.
- **CONFIRMED, repository-reported static only:** D5 report records bounded `0xd8` copy paths at RVAs `0x5d5d0` and `0x5d6a0`; the canonical summary separately reports `0x5d980` allocating `0x7e` and writing through `0x76`. No source artifact in this review independently revalidates either report’s disassembly, and no end-to-end tag reachability is proven.
- **CONFIRMED, public_source:** USB-IF HID 1.11 defines report descriptor format; Switchbrew documents USB/HID services but does not establish the exact Switch process/function parsing an external device’s report descriptor. Raspberry Pi Zero 2 W OTG host-lab instructions and an offline descriptor corpus are supporting preparation only. **NOT TESTED:** host gadget setup and Switch USB input.
- **CONFIRMED, public_source:** BLE advertisements are connectionless at protocol level; Switchbrew documents BTM/driver and BLE interfaces. This does not show stock-state Switch reachability or parser behavior. **UNKNOWN / NOT independently verified:** repository reports BTM NCA byte identity across supplied 23.0.0/23.0.1/23.5.0 collections, but comparison artifacts and SHA-256 values are absent from this checkout.
- **NOT TESTED — BLOCKER:** no NFC fixture was sent, no USB HID gadget was enumerated in a lab, no BLE packet was transmitted, and no physical Switch was available. All three hypotheses remain unconfirmed; no vulnerability or jailbreak is demonstrated. REA MCP tools were unavailable in this active session, so no REA evidence is claimed.
- Supporting reports and offline generators: [`HYPOTHESIS_1_NFC_AMIIBO_RESEARCH.md`](reports/hypotheses/HYPOTHESIS_1_NFC_AMIIBO_RESEARCH.md), [`HYPOTHESIS_2_USB_HID_RESEARCH.md`](reports/hypotheses/HYPOTHESIS_2_USB_HID_RESEARCH.md), [`HYPOTHESIS_3_BLUETOOTH_RESEARCH.md`](reports/hypotheses/HYPOTHESIS_3_BLUETOOTH_RESEARCH.md), [`HYPOTHESES_1_2_3_SUMMARY.md`](reports/hypotheses/HYPOTHESES_1_2_3_SUMMARY.md), and `scripts/hypotheses/`.

### 16.12 Next-evidence refinements (additions to Section 9)

The following refine, but do not replace, the priorities in Section 9:

1. For the certificate callback, run a benign, controlled certificate hierarchy and record **which chain elements reach the checker** and the final TLS result, after resolving the actual callback entry address/register contract.
2. For WC-01, use **only a controlled allocator-failure harness. Do not test by inducing uncontrolled OOM on a physical console.**
3. Complete applet-specific IPC request frames for `fsp-srv`/`ldr:ro` and identify the **origin/bounds of values reaching memory-mapping and filesystem paths**.

### 17. NHCR-02 host compatibility runtime (2026-12-09)

The local runtime at `runtime/horizon-compat/` uses Unicorn 2.1.4 to execute bounded **synthetic AArch64 fixtures** and map/relocate the supplied HOS 23.0.0- and 23.5.0-labeled core_3 NRO sets. Nine project tests pass. A conservative five-module linker resolves 1,104 / 1,107 WebKit function imports respectively; 123 functions and 14 untyped/ambiguous imports remain unresolved per build. All target modules remain `execution_ready=false`; no target instruction, Horizon service, callback path, TLS path, or physical console was executed.

The local extracted `webkit_wkc.nro` text bytes matched their paired ELF `.text` dumps. These checks support mapping and loader behavior only. They do not authenticate signed-container provenance or establish retail module loading. The authored WC-01 fixture models allocator failure, notifier, callback and continuation states; it is not Nintendo code. No firmware NCA was decrypted and `prod.keys` was not read. See [`NHCR-02_RUNTIME_REPORT.md`](runtime/horizon-compat/NHCR-02_RUNTIME_REPORT.md) and its result files.

### 18. 9 December team-report consolidation and local consistency checks

The detailed synthesis of the supplied team archive and this host runtime work is in [reports/2026-12-09-team/FINAL_RESEARCH_REPORT.md](reports/2026-12-09-team/FINAL_RESEARCH_REPORT.md); retained text inputs and archive/member hashes are in its `inputs/` directory. Missing companion fixtures and evidence files are listed in `INPUT_MANIFEST.md`. D4 desktop test outcomes are source-reported only because the archive did not include their test program, fixtures, logs, or matrices.

The local 23.0.0 and 23.5.0 `certBlocklistCommon.json` copies hash to `1421c5425272ef959a8b935429ffc7cc5bac43d0f6d1b4d5d703e2a21e4649bc` and `d152b0f8c6d592ba426df078c2b710dc646381bd443a612783422e2c20f3b2af`. Record comparison found 29 earlier records preserved and eight added, all with `serial:null`. The local 23.5.0 `oss_wkc` export `SSL_CTX_set_verify` has a 12-byte body matching the 23.0.0 body. These local file and byte comparisons do not prove package authenticity, runtime registration, wildcard serial behavior, callback invocation, TLS acceptance/rejection, or certificate bypass.

**Consolidated verdict:** no vulnerability, certificate bypass, CRL enforcement result, exploit chain, or software-only Mariko jailbreak is confirmed. HOS 23.0.0/23.5.0 static artifacts, desktop tests, and synthetic host models do not establish behavior on the owner-reported HOS 23.0.1 console.

### 19. Q1–Q12 task outcomes (2026-12-09)

This section records the supplied task list in place. The user clarified: **Q1 intentionally omitted**; this deliverable covers Q2–Q12 only. Unless otherwise marked, static address and artifact statements below are **CONFIRMED / target_artifact_static**; local commands, inventory, and harness refusal are **OBSERVED / host_experiment**. None establishes retail behavior.

#### Q2 — systemWeb address convention

**CONFIRMED / target_artifact_static + OBSERVED / host_experiment:** Rechecked `main_text.elf` for both supplied build-labeled systemWeb artifacts and independently parsed the ELF section table. SHA-256: 23.0.0 `eaf589a19a485f99e92ee204f4d21e0c3ce90ea91380259f4805a2d02bbf6f9f`; 23.5.0 `ee6fd9b8ec05d7ad257c3c085328abf759e10143087c4d331655890811a76208`. In both, `.text` has VMA `0` and file offset `0x40`; therefore a `.text` VMA maps to `main_text.elf` file offset `VA + 0x40`. These are ELF/static addresses, not runtime load addresses. This differs from NRO code mapping (`ELF VA + 0x80`).

The 23.0.0 C4 sequence at VMA `0x1d0adc–0x1d0b14` corresponds to file offsets `0x1d0b1c–0x1d0b54`; bytes and instructions revalidate the service acquisition, result check, wrapper call and second result check described by X3. The 23.5.0 corresponding reviewed sequences are at VMA `0x1d0b8c–0x1d0bc4`, file offsets `0x1d0bcc–0x1d0c04`. The `main_text.elf:0x7f6a08` 23.5.0 function entry includes a 28-byte instrumentation preamble; the stack-frame body starts at VMA `0x7f6a24`. Earlier VMA labels are not file offsets; no additional semantic conclusion is drawn from the offset correction.

#### Q3 — classify unresolved NHCR-02 imports

**OBSERVED / host_experiment:** Both core_3 WebKit link reports list identical per-build sets: 123 unresolved function names plus 14 ambiguous/untyped import names (also recorded as 14 unresolved data entries), 137 distinct names total. The generated `runtime/horizon-compat/results/unresolved_import_classification.json` contains every name and its class. Name-family classification per build: 1 `horizon_service`, 127 `system_import`, 9 `other` among the 137 unique names. These are **INFERRED from symbol names only**; they do not prove provider identity or Horizon service semantics. `runtime/horizon-compat/scripts/classify_unresolved_imports.py` regenerates the JSON from the existing link reports.

#### Q4 — fail-closed stubs and guarded WebKit invocation

**OBSERVED / host_experiment:** `runtime/horizon-compat/docs/NHCR_IMPORT_STUB_POLICY.md` documents trap-only unresolved function imports and unresolved data cells blocking invocation. A guarded attempt to invoke 23.5.0 `_ZN3WKC34WKCWebKitSSLRegisterBlackCertByDEREPKci` (NRO image offset `0x1a99430`, NRO SHA-256 `fb7d856a36a3958ed11b6d64995922895490df34c9da7254a4ddd1e586b13892`) was refused before guest entry because 123 functions and 14 ambiguous/data imports remained. No target instruction executed. The exact trace is `runtime/horizon-compat/results/webkit_function_invocation_refusal_23.5.0.json`. No permissive fake service stubs were used. Retail notifier, callback-slot contents and force-termination state remain **UNKNOWN**; retail constructors/services and TLS/callback execution remain **NOT TESTED**.

#### Q5 — D3 version comparison artifacts

**OBSERVED / host_experiment:** The checked repository and local extracted firmware collections contain both `oss_wkc` artifacts and both `certBlocklistCommon.json` files; the “missing” status in earlier D3 input material does not apply to these separately supplied local files. JSON SHA-256: 23.0.0 `1421c5425272ef959a8b935429ffc7cc5bac43d0f6d1b4d5d703e2a21e4649bc`; 23.5.0 `d152b0f8c6d592ba426df078c2b710dc646381bd443a612783422e2c20f3b2af`. Local record comparison: 29 old records preserved and 8 added, all eight with `serial:null`. `oss_wkc` SHA-256: 23.0.0 `ade3a61de0e54a8aab85e3b0f63968e2d56133b03bfd958d0fd4ad63c1567adf`; 23.5.0 `59ce51187099804d3cfd53809fba4b8595e2f1d701de7eadbd9389f05ca7a9a9`. Revalidated the exported `SSL_CTX_set_verify` `STT_FUNC` mapping: 23.0.0 NRO offset `0x3b2e18` / ELF VMA `0x3b2d98`; 23.5.0 NRO offset `0x3c3154` / ELF VMA `0x3c30d4`. Both contain `01 80 01 b9 02 d8 00 f9 c0 03 5f d6` (12 bytes), corresponding to the same three-instruction store/return body. This confirms the local symbol/body mapping only; it does not prove callback execution. Artifact authenticity against Nintendo-signed NCA/CNMT provenance, caller execution, and runtime matching remain **NOT TESTED**; no wildcard semantics or TLS outcome follows from these static comparisons.

#### Q6 — controlled TLS/CRL observation requirement

**CONFIRMED / planning artifact; runtime NOT TESTED:** `runtime/horizon-compat/docs/TLS_CRL_RUNTIME_OBSERVATION_PLAN.md` specifies a benign target-compatible trace from actual resource open/read and parser output, through registration, X.509 parsing/table insertion, callback entry/registers and chain element, to final handshake result; it also specifies CRL parsing, store insertion, verification flags and fixture cases. The current model lacks Horizon boot/process initialization, applet/module lifecycle, required imports/services and an actual TLS runtime; it cannot produce that observation. No TLS or CRL enforcement result is claimed.

#### Q7 — Issue #1 target identity

**UNKNOWN / physical_device evidence not supplied:** Existing records contain an owner-reported HOS 23.0.1 version and device-reported metadata, but do not independently establish Mariko/T210B01 identity or cryptographically corroborate the installed firmware. USB identity strings are insufficient. Issue #1 remains open pending reliable, non-invasive model/SoC evidence and trustworthy corroboration of firmware version. No console was accessed or changed.

#### Q8 — Issue #4 Phase 12 review

**OBSERVED / physical_device as represented by retained logs (device identity/build not independently attested) and host_experiment:** Independent field-by-field review of the canonical five-row `tools/phase12-web-runtime/results/phase12_web_results.jsonl`:

| Observation | Review status | Result and limit |
|---|---|---|
| Switch WifiWebAuthApplet User-Agent | **CONFIRMED** | Present in both Switch-labeled rows; identifies the reported applet UA string, not SoC or exact installed HOS. |
| Explicit DOM event callback | **CONFIRMED** | `DOM event: success` in all five runs. The first legacy host row also has `eventDispatched:false` in a differently shaped field; that field's relation to the explicit listener check is **UNKNOWN** and is not generalized. |
| Fetch HTTP / XHR | **CONFIRMED** | Both Switch rows report HTTP 200 from the local test server for each. |
| WebSocket echo | **CONFIRMED** | Both Switch rows report `echo successful` against the local endpoint. |
| WebAssembly | **CONFIRMED** | Reported `undefined` in both Switch rows; host rows report `object`. |
| Worker / MessageChannel / SharedArrayBuffer | **CONFIRMED** | Both Switch rows report Worker and MessageChannel as `function`, SharedArrayBuffer as `undefined`. |
| Atomics | **CONFIRMED, run-specific** | Reported `undefined` in the later Switch row; do not generalize across a different applet/build. Host row reports `object`. |
| Passive global bridge-name inventory | **CONFIRMED, narrow observation** | Switch row reports `nx`, `webkit`, `external`, `chrome`, `require`, `process`, `Deno`, and `Components` absent. This only records those named global descriptors in that page context. |
| Native bridge invocation / values behind uninspected accessors | **NOT TESTED** | Logs report no native bridge invocation; `nxSendMessage` and `webkitMessageHandlers` were not inspectable. No bridge capability conclusion follows. |
| HTTPS certificate validation / TLS | **NOT TESTED** | Page was HTTP; logs explicitly say external HTTPS was not tested. `isSecureContext:false` is expected for that test setup, not an HTTPS failure result. |
| Exploit, native-code reachability, sandbox escape | **NOT TESTED** | The benign page does not test these claims. |
| Console SoC / exact firmware identity | **NOT TESTED** | Logs do not attest Mariko/T210B01 or independently verify HOS 23.0.1. |

Host-only `external` accessor / `chrome` observations in row 4 do not transfer to the applet. Issue #4 review is complete for these bounded observations.

#### Q9 — Issue #3 clean-checkout host tests

**OBSERVED / host_experiment:** From this clean worktree, dependencies were installed only into a project-local `.venv` using the pinned files: `python3 -m venv .venv`; `.venv/bin/python -m pip install -r requirements.txt`; `.venv/bin/python -m pip install -r runtime/horizon-compat/requirements.txt`. Exact successful checks: `.venv/bin/python -m unittest discover -s tests/workspace-tests -v` (33 passed); `.venv/bin/python -m unittest discover -s lab/tests -v` (11 passed); `.venv/bin/python scripts/validate_knowledge.py` (passed); `.venv/bin/python -m unittest discover -s tests/knowledge -v` (9 passed); from `tools/phase14-mtp`, `../../.venv/bin/python -m unittest -v test_validate_phase14.py` (6 passed); from `runtime/horizon-compat`, `make check PYTHON=../../.venv/bin/python` (passed), `make info PYTHON=../../.venv/bin/python` (Unicorn 2.1.4), `make demo PYTHON=../../.venv/bin/python` (synthetic fixture completed with `invalid_memory`) and `make test PYTHON=../../.venv/bin/python` (9 passed). An initial workspace-suite attempt before setup failed on missing `capstone`/`lief`; a separate exploratory raw runtime `unittest discover` from repository root failed because `runtime/horizon-compat/src` was not on `PYTHONPATH`; the documented Makefile command then passed. These are host tests only.

#### Q10 — Issue #2 ns2jb Switch 1 scope

**OBSERVED / public_source; transfer remains HYPOTHESIS:** The reviewed author materials include a statement that the exploit was tested on Switch 1, but do not provide enough matching Switch 1 model/SoC, firmware, SmileBASIC build and full-chain reproduction evidence to independently reproduce that claim. The current public repository's README and implementation scope describe Switch 2. At most, the interpreter bug may be conceptually relevant if the exact vulnerable application/build and chain match; no Switch 1 Mariko or HOS 23.0.1 chain is established. Switch 2 results do not transfer by version-number similarity. Public references: [author's technical write-up](https://pepsipu.com/blog/2026-10-switch2-jailbreak-ns2jb/), [current ns2jb repository](https://github.com/mhzsajan/ns2jb), [analysis notes](https://github.com/mhzsajan/ns2jb/blob/main/docs/ANALYSIS.md), [provenance](https://github.com/mhzsajan/ns2jb/blob/main/docs/PROVENANCE.md). Issue #2 source audit is complete; no Mariko applicability claim is made.

#### Q11 — missing-evidence gaps

**OBSERVED / host_experiment:** `reports/2026-12-09-team/inputs/INPUT_MANIFEST.md` records exact missing companion names and search scope. The requested D2/D3 evidence CSVs, WC-01 harness, D5 evidence outputs, and exact D4 desktop package remain missing in checked scopes. Related older CRL scripts/results are not substituted for D4's separately reported test suite. Claims depending on those absent source artifacts remain source-reported.

#### Q12 — canonical status and lead triage

**CONFIRMED / repository audit:** This `RESEARCH_SUMMARY.md` remains the single source of truth; supporting implementation notes/results are linked from it. Issues #2, #3, and #4 were updated and closed as completed bounded review/reproduction tasks; Issue #1 remains open for missing identity evidence. WC-01 stays **CLOSED — NOT TESTED / BLOCKER**. Certificate-blocklist/TLS and CRL runtime enforcement remain **NOT TESTED** and are deprioritized as vulnerability/execution leads: current evidence shows no path from stock state to native code execution; retain only the bounded behavior questions in Q6. The benign Phase 12 surface observations and S2/IPC metadata likewise provide no demonstrated code-execution route. Switch 2-only ns2jb evidence is deprioritized for Mariko absent matching Switch 1 evidence. No reproducible vulnerability, exploit chain, or software-only jailbreak is confirmed. No HOS 23.0.0/23.5.0 result is transferred to HOS 23.0.1 or a Mariko device.

## 17. R1–R9 follow-up (2026-12-10)

### R1 — unresolved import ranking

**OBSERVED / host_experiment over target-artifact metadata:** `runtime/horizon-compat/results/unresolved_import_priority.json` ranks the 137 unique unresolved function/ambiguous imports in each supplied core_3 `webkit_wkc` build. It counts dynamic `RELA`/`JMPREL` symbol relocations, not executed frequency or machine-code call sites; full relocation/source/type counts are retained with up to eight deterministic offset samples per symbol. In both builds the top row is `__cxa_pure_virtual` with 809 `R_AARCH64_ABS64` relocations. The `nn::ro::ProtectRelro` symbol ranks #5 with one relocation; its mangling encodes five `const void*` parameters, while exact provider, return value, and side effects are unknown. All rows retain contract uncertainty and a fail-closed stub decision. No target instruction was executed by ranking.

### R2 — fail-closed service stub decision

**CONFIRMED / target_artifact_static; OBSERVED / host_experiment:** no Horizon service stub was added. The only service-like classification is lexical `nn::ro::ProtectRelro`; no matching provider implementation or call-site contract establishes a Horizon IPC service or its behavior. Any return would select downstream control flow by guess. `results/r2_fail_closed_stub_assessment.json` records this stop condition. Both link reports continue to show 123 unresolved functions and 14 ambiguous/data imports; module invocation remains refused. The existing NHCR suite passed 9 tests after the assessment. This is a safe stopping point, not service emulation or retail evidence.

### R3 — WC-01 Unicorn invocation attempt

**OBSERVED / host_experiment:** `results/wc01_evaluate_predicate_refusal_23.5.0.json` records a strict invocation attempt at the static candidate image offset `0x19dbe9c` (`XPath::evaluatePredicate`, allocation size `0x38`). The unresolved-import gate refused before guest entry; no argument registers were fabricated and no allocator failure was injected. No firmware instruction ran. The notifier return, callback slot, and force-termination state remain **UNKNOWN**; the allocation-failure outcome remains **NOT TESTED**. WC-01 remains closed as **NOT TESTED — BLOCKER**, with no exploitability or HOS 23.0.1 inference.

### R4 — TLS callback

**NOT TESTED — BLOCKER / host_experiment boundary:** `results/r4_tls_callback_not_tested.json` records that no compatible Horizon/systemWeb/TLS runtime, import set, callback entry state, return value, chain element, or handshake result was available. Static callback candidates remain 23.0.0 ELF VA `0x1940010` and 23.5.0 ELF VA `0x1940ffc`; those values alone do not prove entry. The existing observation requirements remain in [`TLS_CRL_RUNTIME_OBSERVATION_PLAN.md`](runtime/horizon-compat/docs/TLS_CRL_RUNTIME_OBSERVATION_PLAN.md). No TLS or CRL enforcement claim is made.

### R5 — bounded static parser and service survey

**CONFIRMED / target_artifact_static + OBSERVED / host_experiment:** `results/r5_static_surface_survey.json` summarizes the supplied core_0 and core_3 module-set links for both firmware labels. The local loader mapped and linked these NROs but reports `execution_performed: false`; no target instruction ran. The WebKit modules have 773 resolved imports, 112 unresolved functions, and 8 ambiguous/data imports in core_0; core_3 has 1,104/1,107 resolved imports, 123 unresolved functions, and 14 ambiguous/data imports. Parser APIs such as `wkc_jpeg_read_header`, `wkc_WebPINewDecoder`, and `wkc_xmlParseChunk` in core_0 and `jpeg_read_header`/`xmlParseChunk` in core_3 bind to `oss_wkc`; font APIs bind to `libfont`. Peer network/file/audio/media/font symbol-prefix counts and exact example offsets/provider hashes are in the JSON. These are interface/link facts only: the survey did not recover an attacker-controlled input to an unsafe sink or a new Horizon IPC command call chain.

The two checked pre-extracted applet directories contain systemWeb/openWeb `main.nso`/NPDM pairs for 23.0.0 and 23.5.0. That is a bounded directory inventory, not evidence that other applet binaries are absent from source firmware collections. Other applets and retail service/parser behavior remain **NOT TESTED**. No candidate warranted runtime testing under the task's static-path gate.

### R6 — target identity / issue #1

**UNKNOWN / physical_device:** the repository still contains only the owner-reported HOS 23.0.1 claim, without reliable non-invasive evidence proving the physical unit's Mariko/T210B01 identity or independently attesting its installed version. Issue #1 therefore remains open; it must not be closed using HOS labels from separate firmware artifacts.

### R7 — public watch (checked 2026-12-10)

**OBSERVED / public_source:** Nintendo's update history lists HOS 23.5.0, released 10 November 2026, as the latest Switch version, and says 23.0.1 addressed a software start/pause/close delay in 23.0.0. Nintendo's advisory page lists a 10 September 2026 proximity-based Switch information-leak notice. CVE-2026-82079 describes local-wireless stack overflow and marks versions before 23.0.0 affected. That vendor/CVE scope does not indicate a surviving 23.0.1 issue. Sources: [Nintendo update history](https://www.nintendo.com/au/support/articles/system-update-information-for-nintendo-switch/), [Nintendo security notice](https://www.nintendo.com/security-advisories/en/index.html), [CVE record details](https://radar.cloudflare.com/zero-wire/cves/CVE-2026-82079).

**OBSERVED / public_source; transfer HYPOTHESIS:** Nintendo Switch Brew's 23.5.0/system-flaws pages report several changes potentially relevant to earlier Switch versions. They are third-party reverse-engineering records, not Nintendo source or this project's target-artifact verification.

| Public lead | Reported scope/fix | Pre-homebrew reachability | Reproduction / Mariko transfer |
|---|---|---|---|
| `nn::fs::PathNormalizer::Normalize` heap overflow | Switch System Flaws describes a path requiring `SaveDataFileSystem` backslash handling and reports a 23.5.0 size-dependent allocation fix. It associates prior successful exploitation with ns2jb. | The needed filesystem/IPC path and an applet/game caller from stock state are not established in this task. | Reported as publicly exploited by Switchbrew; not independently reproduced here. Exact Switch 1 Mariko/HOS 23.0.1 build transfer remains UNKNOWN and is not inferred from Switch 2/ns2jb labels. |
| `bsdsocket` `SendMMsgNoMem` / `RecvMMsgNoMem` OOB | Switch System Flaws reports weak count/buffer validation and later validation/removal changes in 23.5.0. | No retail caller, service permission path, or stock-state trigger was established from the checked artifacts. | Public static description only for this project; runtime and Mariko transfer NOT TESTED. |
| LDN `SendActionFrame` size/copy handling | Switch System Flaws reports a size check and payload-copy clamp in 23.5.0; its 23.5.0 notes identify the command implementation path. | The public command path is identified, but retail applet/game acquisition and stock caller reachability were not verified here. | Public static description only for this project; runtime and Mariko transfer NOT TESTED. |
| CVE-2026-82079 nearby wireless flaw | CVE says Switch versions before 23.0.0; Nintendo published a 23.0.0-era security notice. | Public record describes adjacent/local wireless input; exact route detail is intentionally limited by vendor notice. | Already patched before owner-reported 23.0.1; no project reproduction or target-specific transfer. |

These are public-source leads to retain for future artifact matching; this table does not assert that any is reachable on the owner-reported console. The service binaries and their stock callers were not available in the pre-extracted scope checked for R5. No new runtime or firmware-decryption work was performed. Sources: [Switch System Flaws](https://switchbrew.org/wiki/Switch_System_Flaws), [Switchbrew 23.5.0 notes](https://switchbrew.org/w/index.php?title=23.5.0).

**OBSERVED / public_source:** the public [CivSwitch repository](https://github.com/Gezine/CivSwitch) describes a Switch 1 Civilization VII cartridge v1.0.0 XSS toolchain, claims broad firmware coverage through 23.0.1, and lists specific tests on Switch 1 22.5.0 and Switch 2 20.4.0/23.0.1. The [release history](https://github.com/Gezine/CivSwitch/releases) shows the v1.0 release and later maintenance notes; the [commit history](https://github.com/Gezine/CivSwitch/commits/main) shows the latest visible updates in November 2026. These are author-reported scope and do not establish Mariko HOS 23.0.1 behavior. No release or commit was independently run.

This was a bounded public-source watch, not proof no other issue exists. No hardware- or firmware-specific result transfers across Switch 1 Mariko, Erista, and Switch 2 without matching evidence.

### R8 — CivSwitch observation limits

**OBSERVED / public_source; transfer HYPOTHESIS:** the task premise “JavaScript userland only, not native code” needs qualification. CivSwitch's public core source includes object-address/read/write primitives and an explicit ROP chain/function-call path. That is source evidence of intended userland memory manipulation and native gadget/function execution inside the game process; it is not evidence of kernel execution, custom firmware, privilege escalation, or an independently reproduced exploit. It cannot, on current evidence, inspect systemWeb/BrowserDll process memory, Horizon service internals, TLS callback registers, notifier state, force-termination state, or actual certificate verification results. It may show only observations exposed within its own game-process/page context and its own network loader. No CivSwitch execution or device interaction was performed. Source: [`core.js`](https://github.com/Gezine/CivSwitch/blob/main/core.js) (public repository implementation; task branch/version may differ).

### R9 — canonical status and triage

`RESEARCH_SUMMARY.md` remains the single source of truth. Supporting machine-readable outputs are linked above; no phase report was created. Unresolved Horizon behavior, the WC-01 notifier state, TLS callback execution, certificate/CRL enforcement, parser-to-sink reachability, and physical target identity remain **NOT TESTED / UNKNOWN** as labeled. Leads without an evidenced route from stock state to native code execution remain deprioritized. No vulnerability, exploit chain, or software-only jailbreak is confirmed. No result from HOS 23.0.0/23.5.0 is transferred to HOS 23.0.1 or to Mariko without matching-build evidence.

## 18. Team reports U1–U3 (2026-12-09)

Three team reports delivered 2026-12-09, preserved verbatim under `reports/2026-12-09-team/`: [`U1_public_research_triage.md`](reports/2026-12-09-team/U1_public_research_triage.md), [`U2_DECEMBER_9_REPORTS_REVIEW.md`](reports/2026-12-09-team/U2_DECEMBER_9_REPORTS_REVIEW.md), [`U3_civswitch_analysis.md`](reports/2026-12-09-team/U3_civswitch_analysis.md). All three are documentary reviews only — no console tests, no exploit reproduction, no firmware execution. They add documentary coverage; they do not change the verdict: **NO VULNERABILITY CONFIRMED. NO JAILBREAK DEMONSTRATED.**

### U1 — public research triage

**OBSERVED / public_source:** the CNA record for CVE-2026-82079 (CVE List V5, published by Nintendo 2026-09-10) confirms CWE-121 (stack buffer overflow) in local wireless functionality, affected versions `<23.0.0`, fix in 23.0.0. Nintendo's public advisory uses the broader title "Potential Nintendo Switch Console Information Leak Due to Proximity-Based Remote Attack"; U1 attributes the detail difference to the sources, not to two different flaws. The record does not break out hardware revisions, so Mariko/T210B01 applicability is **NOT CONFIRMED**. The declared target 23.0.1 postdates the fix; U1 does not infer 23.0.1 is vulnerable.

**OBSERVED / public_source; author claims only:** CivSwitch author tests are Switch 1 22.5.0 and Switch 2 20.4.0/23.0.1; the broad 20.x–23.0.1 compatibility claim is author-reported, and Mariko is **NOT CONFIRMED**. CivSwitch requires an RP2040/RP2350 USB-HID accessory, so it is not a pure software-only route. ns2jb is a Switch 2 tethered jailbreak on 23.0.1; the author's additional Switch 1 test names no model, SoC or firmware, so Switch 1/Mariko is **NOT CONFIRMED**.

**Discrepancy flagged, not fixed:** local `reports/vulnerabilities.json` describes CVE-2026-82079 generically as a "potential information leak", attributes the `ldn`/`lp2p` mapping to Switchbrew, and calls the `<23.0.0` range inferred; the CNA record specifies CWE-121 and `<23.0.0`. The file was left unmodified; the discrepancy is recorded for a separate data update. The 12-entry historical inventory in the 2026-11-29 audit is not new evidence — U1 did not re-analyze binaries or elevate those records to current Mariko findings.

### U2 — December 9 reports review

**OBSERVED / documentary inventory:** U2 reviewed `reports 9-12.zip` (33 content files plus 32 `__MACOSX` metadata entries; 11 Markdown reports) and the D3, NHCR-03, FINAL, U4/D5, U1 and D4 status material in `#reports`. Per-report status as reviewed: C1 **CONFIRMED** as report content, external authenticity **NOT TESTED**; C2, C3, C4, the openWeb memory-management SVC audit, the CRL analysis, the Mariko audit, the overlooked-attack-surface audit and X2/X3/X4 **PARTIALLY CONFIRMED** statically, runtime **NOT TESTED**; D3 **CONFIRMED** as an existing report, TLS runtime **NOT TESTED**; NHCR-03 **CONFIRMED** as a local model, retail equivalence **NOT TESTED**; FINAL **PARTIALLY CONFIRMED** via Discord preview; U4/D5 **CONFIRMED** as documentary content, exploitability **NOT TESTED**; D4 is a status message, not a full technical report (25 desktop OpenSSL 3.6.3 cases, Nintendo CRL runtime **NOT TESTED**).

**Cross-cutting notes recorded by U2:** version separation — 23.0.0/23.5.0 findings do not transfer to reported 23.0.1; X3's addendum partially recovers one `fsp-srv` path for systemWeb 23.0.0, so its scope is "one path partially recovered", not full IPC semantics; D3 and C4 differ on 23.5.0 `oss_wkc` availability (an artifact-set/methodology difference to reconcile via manifests, not an automatic invalidation of either); NHCR-03 appears twice with identical SHA-256, so it is one report with two copies; X2 is internally dated 8 December, not 9 December. Nothing in the reviewed material demonstrates jailbreak, code execution, sandbox escape or privilege escalation on Mariko/HOS 23.0.1.

### U3 — CivSwitch public documentation analysis

**OBSERVED / public_source:** U3 reviewed Gezine/CivSwitch `main` at commit `f6b0f2bd285e7b32c0a1968181046f18edd79708` (2026-11-14), release 1.0 (tag `bfb0ffa`). CivSwitch is **DOCUMENTED** as a public XSS/userland toolchain for Switch 1 Civilization VII 1.0.0 on a physical cartridge: PicoSwitch RP2040/RP2350 USB keyboard/controller macro, installer-creator persistent save-game trigger, remote JavaScript loader (`core.js`), and a `send_js.py` client. No cloning, building, execution or console test was performed in this review.

**Author-reported scope; Mariko UNKNOWN:** the README's broad "should work" claim (Switch 1/2, firmware 20.x–23.0.1) is **DOCUMENTED BUT UNTESTED**; the author-attributed tests are Switch 1 22.5.0 and Switch 2 20.4.0/23.0.1. Specific Switch V2/Mariko compatibility is **UNKNOWN** — no Mariko/T210B01 identification or hardware-revision test record appears in the reviewed upstream docs. Save-game persistence is game-level, not Horizon system persistence. No sandbox escape, kernel execution, privilege escalation or system jailbreak is demonstrated in the examined sources. This is consistent with R7/R8, which already recorded CivSwitch's author-reported scope and the userland-memory-manipulation qualification; U3 adds the exact reviewed commit/release and the component breakdown.

### Canonical status

U1–U3 add documentary coverage only. No new reproducible vulnerability, exploit chain or software-only jailbreak is confirmed. No result from HOS 23.0.0/23.5.0 is transferred to HOS 23.0.1 or to Mariko without matching-build evidence. Verdict unchanged: **NO VULNERABILITY CONFIRMED. NO JAILBREAK DEMONSTRATED.**

### 16.13 Bluetooth BT1–BT4 consolidation (2026-12-11)

- **CONFIRMED, public_source:** Nintendo documents A2DP/SBC Bluetooth audio, user-mediated first pairing, and possible saved-device auto-reconnect. Switchbrew documents BTM/`btdrv`, BSA and protocol-service capabilities; these tables do not establish retail call paths or unauthenticated peer-data reachability. Bluetooth SIG connectionless BLE advertising is a protocol fact, not proof the Switch is scanning or that an advertisement reaches an HOS parser.
- **CONFIRMED, scoped public_source / INFERRED:** FCC evidence is model HAC-001(-01) radio testing only; iFixit identifies BCM4356 on an original HAC-001 teardown and says the refresh retained Wi-Fi/Bluetooth chips. BCM4356-family carryover to a Mariko revision is an inference; target-unit silicon and HOS 23.0.1 controller firmware remain **UNKNOWN**. Switchbrew's BSA version table ends at 23.0.0 and cannot fill that gap.
- **OBSERVED, report-reported only:** repository/prior reports claim a BTM Program NCA byte-match across 23.0.0/23.0.1/23.5.0. The supplied BT1–BT3 reports did not revalidate it; the ZIP/check-out lacks BTM artifacts, hashes and comparison output. Keep the claim unauthenticated and do not transfer code behavior across builds.
- **CONFIRMED, host_experiment:** BT4's synthetic GAP local-name/GATT educational CLI and its seven tests were reconstructed in a temporary directory and passed on macOS 27.2 arm64 / Python 3.14.7. This validates the sample parser/report tool only. The archive's separate 10 knowledge-test result remains supplied-report-only and was not reproduced.
- **NOT TESTED — BLOCKER:** no Bluetooth radio traffic, pairing, scan, target firmware execution or physical Switch test occurred. No Bluetooth vulnerability or jailbreak is confirmed. The next evidence priority is a versioned BTM/controller-firmware artifact comparison plus a traced BLE receive-to-parser path under a known stock HOS state.
- Supporting synthesis: [`bt.md`](reports/bluetooth/bt.md). The unrelated WC-01 `FINDINGS.md` included in the archive was excluded.

### 16.14 Phase 12 FINDINGS.md reconciliation (2026-12-11)

- **OBSERVED / documentary:** the supplied `bt reports.zip` contains a separate web-applet/WC-01 `FINDINGS.md`, not Bluetooth findings. Its raw `wc01_lab.log` and probe scripts are absent from the archive and checked repository, so the detailed results remain **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED**. A sanitized reconciliation is in [`reports/phase12/FINDINGS.md`](reports/phase12/FINDINGS.md); private lab/console IP addresses were excluded.
- **OBSERVED / source discrepancy:** the supplied report says the applet UA included `NF/6.0.3.31.19` / `NintendoBrowser/5.1.0.56242`; retained Phase 12 JSONL records `NF/6.0.3.31.11` / `NintendoBrowser/5.1.0.55481`. Keep them as distinct runs; neither UA authenticates the HOS release or hardware revision.
- **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED:** potentially useful new observations include `maxTouchPoints=0` alongside touch events, an `indexedDB.open()` TypeError, reportedly 1 ms timer increments, selected scheme loads, CSS feature results, and five XPath examples that completed normally. These are compatibility observations only. The JIT-disabled suggestion remains a **HYPOTHESIS**; HTTP `crypto.subtle` absence does not test HTTPS certificate validation; normal XPath completion does not exercise the WC-01 allocation-failure path.
- **NOT TESTED:** no new physical-device session was run. WC-01 remains **CLOSED — NOT TESTED / BLOCKER**; no vulnerability, native bridge invocation, TLS result, sandbox escape, or jailbreak is established by the archive-only details.

## 19. WC-01 console tests with the DNS lab (2026-12-11)

- **OBSERVED, physical_device:** v2.6 of the WC-01 DNS lab ("Phase 12 mode": no `X-Organization: Nintendo` header on any response, DNS forwarding ON by default) opened the WifiWebAuthApplet and loaded the test page on three tester setups (macOS, Windows, Linux). Baseline + full 5-step XPath probe completed normally on two consoles (all steps ok: nodes 4, 1, 3, 4, 4; no crash, no freeze). The third console loaded the page but ran no test steps. Logs preserved in `reports/wc01-console-tests-2026-12-11/`.
- **INFERRED:** a normal probe finish shows XPathEvaluator works; it does not show the static WC-01 `evaluatePredicate` path was reached. No reachability evidence for WC-01 on any tested console.
- **OBSERVED, physical_device:** `conntest.nintendowifi.net` was never queried in any of the three logs; every HTTP request was `host=ctest.cdn.nintendo.net`. The applet opened through ctest alone, so portal detection keyed on ctest's response carrying no `X-Organization` header. The v2.1–v2.5 assumption that conntest is the trigger host is **REFUTED** for these setups; the header on ctest was the actual blocker.
- **OBSERVED, physical_device (blocked testers, filled CSVs):** Valtranx, Switch V2, 22.5.0 — page opens but the Switch requests a system update to proceed. Winelciaoo, Switch V2, **23.0.1** — test page NOT reached ("not target, empty"); the symptom matches v2–v2.5 behaviour, not v2.6, so he likely used an old lab version. Arumarine, Switch OLED, 23.6.0 — "This feature is not available", an unavoidable error.
- **NOT TESTED / UNKNOWN:** firmware attribution for the three successful runs — the logs state no console model or firmware version. Winelciaoo is the only 23.0.1 tester so far and he is blocked, so **there is still no 23.0.1 probe result**. No vulnerability confirmed, no jailbreak demonstrated.
- Supporting evidence: [`README.md`](reports/wc01-console-tests-2026-12-11/README.md) with the three server logs and three filled result CSVs.

## 20. Additional exploratory hypotheses from the local H1–H3 synthesis (2026-12-12)

The local synthesis uses H1–H3 for microSD, Album, and DHCP. This repository already uses H1–H3 for NFC/amiibo, USB HID, and Bluetooth, so the descriptive IDs below avoid renumbering or conflating those existing tracks. These are hypotheses only; no supporting ZIP, binaries, or other local artifacts are added here.

### H-MICROSD — volume metadata parsing at mount

- **Hypothesis:** Metadata on an inserted microSD card could reach a filesystem parser that mishandles a field-derived offset, length, cluster index, or allocation chain. This is a generic parser-safety possibility; the exact target parser and unsafe operation are unknown.
- **Ingress:** inserted card → card/partition detection → filesystem mount or open path → unknown parser.
- **Why examine it:** volume geometry and allocation metadata require related arithmetic and range checks. Public format requirements do not show Nintendo violates them. **Source basis:** [Nintendo microSD FAQ](https://www.nintendo.com/en-gb/Support/Nintendo-Switch/microSD-Card-FAQ-1500171.html), [Switchbrew filesystem services](https://switchbrew.org/wiki/Filesystem_services), and the [exFAT specification](https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification) describe supported storage / format context; they do not prove a vulnerable implementation.
- **Test and decision:** identify the exact, provenance-checked target parser and trace metadata to its checks. Use only synthetic images in an isolated host model after establishing parser equivalence; do not use deliberately malformed media on a retail console. Support requires a reachable field to pass a missing/incorrect check and produce a reproducible unsafe operation in a validated equivalent. Refute the tested instance if the identified path bounds and safely rejects the relevant malformed corpus.

### H-ALBUM — screenshot integrity and image-decoding boundary

- **Hypothesis:** Stored screenshot or thumbnail bytes might reach JPEG parsing with incomplete integrity, length, or dimension validation. The input-control path is unknown; arbitrary external JPEG import into Album has not been demonstrated.
- **Ingress:** Album screenshot/thumbnail request → capture service and storage → integrity/metadata checks → possible decoder. The sequence and check order are not confirmed for the reported target build.
- **Why examine it:** image parsing consumes structured lengths and dimensions, but public reverse-engineered service documentation describes screenshot MAC validation and errors for invalid MACs. That is a significant limiting observation, not proof of decoder reachability. **Source basis:** [Switchbrew capture services](https://switchbrew.org/wiki/Capture_services) documents Album accessor calls and the reported MAC-verification flow; [Nintendo Album support](https://www.nintendo.com/au/support/articles/how-to-view-capture-screenshots-and-videos/) describes normal user-facing Album behavior. Neither establishes a defect.
- **Test and decision:** identify exact target-build components, trace Album load/thumbnail calls, and establish a legitimate input path before considering parser behavior. Support requires attacker-influenced bytes to reach decode despite or before the required checks and a specific unsafe operation; refute the tested instance if integrity is verified before parsing and complete bounds prevent malformed content from reaching decode.

### H-DHCP-CLIENT — Wi-Fi client response parsing

- **Hypothesis:** A malformed DHCP server response might expose an unchecked length, arithmetic, or reassembly boundary in the Switch's ordinary Wi-Fi DHCP-client path. This is distinct from CVE-2026-82079, which public records describe as an LDN/LP2P DHCP-server issue affecting versions before 23.0.0; it must not be retested or relabeled as this hypothesis.
- **Ingress:** nearby or controlled Wi-Fi access point/server → normal association with automatic IP configuration → DHCP offer/acknowledgment/negative acknowledgment → unknown network component. No remote-Internet path is demonstrated.
- **Why examine it:** DHCP options have variable lengths and defined overload behavior, creating ordinary validation obligations; protocol complexity is not evidence of a Nintendo defect. **Source basis:** [RFC 2131](https://www.rfc-editor.org/rfc/rfc2131) specifies DHCP message/options behavior; public records for [CVE-2026-82079](https://github.com/advisories/GHSA-ccj4-6gq7-582f) concern the separate LDN/LP2P DHCP-server issue and versions before 23.0.0, not this client hypothesis.
- **Test and decision:** identify the actual target response parser and trace packet/option bounds. Begin with synthetic, offline fixtures against a source-equivalent host model; do not send crafted DHCP traffic to a retail console or shared network. Support requires a target-reachable response to reach a specific missing check and unsafe operation; refute the tested instance if the identified client path validates enclosing and option lengths and safely rejects malformed cases.

**Status and scope:** H-MICROSD, H-ALBUM, and H-DHCP-CLIENT are **HYPOTHESES — NOT TESTED**. The target remains owner-reported Switch V2/Mariko on HOS 23.0.1; exact hardware/build provenance is not independently verified. A 23.5.0 comparison label is not interchangeable with 23.0.1. None of these hypotheses demonstrates a vulnerability, exploitability, or jailbreak. **NO JAILBREAK DEMONSTRATED.**

## 21. NU1–NU6 consolidated task summary (2026-12-13)

Full document: [`reports/2026-12-13-nu-tasks/NU1-6TaskSummary.md`](reports/2026-12-13-nu-tasks/NU1-6TaskSummary.md), added verbatim as supplied. It consolidates the NU1–NU6 assignments from the supplied `NU1_report.txt`, `NU6_report.txt` and `RESUMEN_REPOSITORIO_Y_ESTADO.md` together with repository evidence; the original validation packages were not independently rerun for the consolidation, so contributor counts stay **OBSERVED / supplied_report**.

- **NU1 (firmware differential):** inventory-validation milestone reported complete (11/11 fingerprints, 9/9 inventory tables, 238 NCAs in each of the 23.5.0/23.6.0-labeled collections, +35,328 bytes total); broader differential **OPEN / PARTIALLY COMPLETE**. Inventory consistency is not firmware authenticity.
- **NU2 (BrowserDll/WebKit/openWeb):** WC-01 remains a conditional static allocation-failure null use in 23.5.0-labeled core_3 (14 candidate functions); reachability, notifier state and runtime outcome **NOT TESTED**. The `serial:null` blocklist accounts conflict between builds and prove neither a wildcard nor universal rejection. A 23.6.0 USB host descriptor follow-up found the reviewed parser bounds-checked; no defect confirmed.
- **NU3 (services/IPC):** partial static interface/call-site map (fsp-srv, ldr:ro, nifm:s, set:sys); ACLs and imports do not prove runtime acquisition or a defect. Runtime **NOT TESTED**.
- **NU4 (TLS/cert/CRL):** static parsing/callback paths documented; OpenSSL version markers 3.5.7 (23.0.0-labeled) and 3.5.9 (23.5.0-labeled) do not establish upstream equivalence. Matcher behavior, callback dispatch, handshake outcome and CRL enforcement **NOT TESTED**. No certificate bypass confirmed.
- **NU5 (microSD/Album/DHCP):** H-MICROSD, H-ALBUM and H-DHCP-CLIENT remain **HYPOTHESES — NOT TESTED**; target parsers and ingress partly unidentified; nothing malformed was sent to a console.
- **NU6 (documentary audit):** audit reported complete (247 evidence files, 80-entry crosswalk, 4 documentation gaps open); NU6's author contributed to NU1, so independent NU1 approval is **PENDING** and the broader technical audit is explicitly incomplete.

**Verdict unchanged: NO CONFIRMED VULNERABILITY. NO EXPLOIT CHAIN. NO SOFTWARE-ONLY JAILBREAK DEMONSTRATED.** Firmware scopes (23.0.0/23.5.0/23.6.0-labeled artifacts vs the owner-reported 23.0.1 Mariko target) are not interchangeable.

## 22. Independent 23.6.0 static surface triage (2026-12-13)

**NU1–NU6 overview:** [`NU1-6TaskSummary.md`](reports/2026-12-13-nu-tasks/NU1-6TaskSummary.md) consolidates the supplied NU1/NU6 reports with repository evidence for NU2–NU5. It is an indexable cross-assignment summary; this file remains the maintained narrative source of truth.

**CONFIRMED / target_artifact_static:** A bounded review of two WebKit HTTP request parsers, selected NFC/NFP copy paths, the 23.6.0 NIFM/WLAN DHCP-related surface, and the USB host configuration-descriptor path found no new reproducible vulnerability. Main evidence: [`23.6_static_surface_triage.md`](reports/2026-12-13-independent-review/23.6_static_surface_triage.md) and [`23.6_usb_host_descriptor_audit.md`](reports/2026-12-13-independent-review/23.6_usb_host_descriptor_audit.md). No target code was executed, no malformed traffic, descriptors, or tags were sent, and no physical-device result was obtained.

**CONFIRMED / target_artifact_static — WebKit offset correction:** NU2's two CSVs record both `WKC::HTTPRequest::parseHTTPRequestFromBuffer` and `parseRequestLine` offsets 0x80 too high. The NRO symbol-table address is the NRO file offset; the corresponding text-ELF VMA is 0x80 lower. Correct 23.5.0 ELF VMAs / NRO offsets are `0x1a45e04 / 0x1a45e84` and `0x1a45f0c / 0x1a45f8c`; correct 23.6.0 values are `0x1a47254 / 0x1a472d4` and `0x1a473dc / 0x1a4745c`. The 23.6.0 `parseRequestLine` loop checks the zero-length case and compares its index against input length before each subsequent iteration. The reviewed string-reference/control-flow differences did not establish an unsafe access. Indirect caller and page/network reachability remain **UNKNOWN / NOT TESTED**.

**CONFIRMED / target_artifact_static — NFC/NFP selected paths:** the reviewed 23.6.0 copy paths include source/nonzero checks and a `0xd8` size ceiling before the copy. This does not resolve other call paths, previous allocation sizes, or raw-tag reachability. Existing separate D5 leads remain distinct pending a verified address mapping.

**NOT TESTED / UNKNOWN — DHCP client:** 23.6.0 NIFM/WLAN artifacts were statically inventoried, but the DHCP reply parser and packet-to-parser call path remain unidentified. The matching 23.5.0 pair was not present in the reviewed collection. Synthetic generic DHCP fixtures are not Nintendo parser tests. No network traffic was sent.

**CONFIRMED / target_artifact_static — USB host descriptors:** 23.6.0 USB sysmodule `main` SHA-256 `806daefe3a3f2d730f9cebf525e241382b7ba3ac6af97b7d6e3b9fc05a7bc0b2`, build ID `1dbd36057473928b76875e8b209a17fdb3e4c231000000000000000000000000`: event handler `0x410e0` passes a completed configuration descriptor and returned length to parser `0x40690`. In the reviewed route, total length must equal supplied length; nested descriptors must be at least two bytes and fit remaining data; interface descriptors must be nine bytes; endpoint descriptors must be at least seven. After validation, wrapper `0x3140` receives the completion length as allocation size and copy helper `0x61050` receives that same length, so no allocation/copy-size divergence was found. **INFERRED:** attached USB peripherals are the likely source of these bytes. **UNKNOWN / NOT TESTED:** exact controller returned-length invariant, malformed-device runtime behavior, cancellation/disconnect lifetimes, full downstream parser coverage, and 23.5.0/23.0.1 comparison. No matching USB executable was found in the checked local collections for those versions; no target behavior is claimed.

**Conclusion:** No new vulnerability, exploit chain, or software-only jailbreak is confirmed. These 23.5.0/23.6.0 static observations do not transfer to the owner-reported HOS 23.0.1 Mariko target without matching-build evidence. The conditional XPath/XMLSerializer allocation-failure lead remains as previously recorded; this review did not validate its reachability or runtime impact.


## 23. Task 4 — Web applet to Horizon IPC trust boundaries (2026-12-16)

- **CONFIRMED, target artifact static:** Four supplied NPDMs (systemWeb/openWeb, labels HOS 23.0.0/23.5.0) declare `fsp-srv`, `ldr:ro`, `nifm:s`, and `set:sys`. systemWeb and openWeb remain distinct applets and have different NS service ACL names. ACL declarations do not prove calls or operation authorization.
- **CONFIRMED, target artifact static:** the systemWeb 23.0.0/23.5.0 fsp-srv startup acquisition sequences pass constant service names and cleared local output slots to helpers, then check helper results. The fixed `/browser/certBlocklistCommon.json` loader path and command-like value `7` are present, but receiver/interface, IPC encoding, request descriptors and linkage to the startup fsp-srv wrapper are unresolved. Do not equate this local value with public fsp-srv command 7 absent that join.
- **OBSERVED, target artifact static:** ldr:ro service setup and indirect wrapper calls, nifm:s lazy initialization, and set:sys initialization references/call patterns exist in the examined applet binaries. Most command IDs and all associated request/response layouts are unresolved.
- **INFERRED, bounded:** the recovered service names/path are static literals and the certificate records originate from packaged firmware JSON. No reviewed evidence traces page-controlled data into a sensitive operation for these four services. This is not proof that no such path exists.
- **UNKNOWN:** matching-build service implementation checks (range validation, caller authorization, state, handles and output lengths) were unavailable; the analysis stops at IPC for those checks. No physical device or live IPC testing was performed.
- **Verdict:** no confirmed or plausible boundary failure in the reviewed paths; overall status **UNKNOWN** because most command frames and service-side checks remain unavailable. Detailed evidence, per-field provenance, command map, graph and fail-closed offline model: [Task 4 report](reports/2026-12-13-vulnerability-hunt/task-4-horizon-ipc/TASK4_REPORT.md). Offline model tests refuse to build unmapped IPC requests and do not transport commands.

## 24. NFC/NFP tag-to-parser review (2026-12-16)

- **CONFIRMED / target_artifact_static, HOS 23.6.0 only:** the local NFC `main` (Program ID `0100000000000020`, SHA-256 `50cb974c4be63a09d3459b34dd1fa1e306c3bd550f38c77695bc8f03a41e95a6`) contains distinct routines at `0x5d5d0`, `0x5d6a0`, and `0x5d900`. The first two check pointer/nonzero length and cap accepted copies at `0xd8`; a separate output copy caps to `0xd8`. At `0x5d900`, fixed copies/record construction use sizes `0x21c` and `0x7e`; the last 8-byte store at record offset `0x76` ends at `0x7d`. The source object's allocation/extent and caller origin remain unknown. Verdict for these reviewed copy/destination-write paths: **SAFE_IN_REVIEWED_PATH**, not a whole-module safety claim.
- **CONFIRMED / target_artifact_static, 23.6.0 only:** numeric offsets `0x22d8` and `0x2f1c` independently map to a bounded 4-byte result store and an epilogue in separate functions; neither is a raw tag-byte offset or part of the `0x5d900` record builder in this build. This does not resolve the historical D5 offsets: original D5 binary/hash/build and address convention remain **UNKNOWN**; the D5 evidence CSV/analysis outputs are listed missing in the input manifest. Do not merge these offsets across builds.
- **CONFIRMED / public_source:** public NXP documentation identifies NTAG215 as 540-byte EEPROM / 504 user bytes. Switchbrew documents NFP mount and app-area semantics, including Raw-to-Plain processing and a 0xd8 area; these are public/community format and interface descriptions, not an observed retail call chain.
- **UNKNOWN / target_artifact_static:** no direct RF/controller-result → mount parser → reviewed copy/builder call chain, NFP service-dispatch mapping for those wrappers, or input field provenance was recovered. The adjacent controller blob was only hashed. 23.0.0/23.5.0 matching NFC executables were not supplied in the checked repository/collections; no transfer to those builds or the owner-reported 23.0.1 console is justified.
- **OBSERVED / synthetic; runtime NOT TESTED:** four Python tests passed for a bounded host model and unauthenticated NTAG215-shaped fixtures. The model is not Nintendo code and does not model Amiibo cryptography, IPC, or RF. No malformed tag was transmitted and no physical Switch was tested. No vulnerability is confirmed.
- Detailed evidence and reproducible artifacts: [`TASK5_REPORT.md`](reports/2026-12-13-vulnerability-hunt/task-5-nfc-nfp/TASK5_REPORT.md), [`offset_resolution.csv`](reports/2026-12-13-vulnerability-hunt/task-5-nfc-nfp/offset_resolution.csv), [`bounds_checks.csv`](reports/2026-12-13-vulnerability-hunt/task-5-nfc-nfp/bounds_checks.csv), [`evidence.json`](reports/2026-12-13-vulnerability-hunt/task-5-nfc-nfp/evidence.json), and `synthetic_corpus/`.

## 25. Phase 1–2 website team tasks (2026-12-20/21)

Consolidated 2026-12-25. Full reports are in the website repository
`KriskoAdam/project-zero-website` under `reports/`; consolidation with exact
paths: [reports/2026-12-25-phase-consolidation/README.md](reports/2026-12-25-phase-consolidation/README.md).
All findings are static analysis; no runtime behavior is claimed.

- **CONFIRMED, target_artifact_static — DHCP (Phase 1):** the LDN 23.6.0 parser
  reads one byte past the declared packet end (minimal case 241 bytes, option
  0x35 at the end); verdict CONFIRMED STATIC DEFECT, reachability and runtime
  impact then unconfirmed, packet rejected. This supersedes the §20/§22
  "parser unidentified, NOT TESTED" state.
- **UNKNOWN, target_artifact_static — Phase 1 remainder:** proxy TLS asymmetric
  options / possible stale state, certificate blocklist `serial: null`
  issuer-only matching (empty serial stored issuer-only), Peer_WKC global
  callback table without a lifecycle defect, IPC ACL mapped (systemWeb 44,
  openWeb 37) without server binaries, NFC copy guards `length <= 0xd8`
  without an input link, I18N encoder snapshot API without state validation.
  No task REFUTED.
- **Phase 2 verdicts:** DHCP reachability UNKNOWN at that point, allocation
  WITHIN_ALLOCATION; certificate callback FALSE_ALARM (+0x80 was ELF/NRO base mix-up, pointer equals entry); Peer_WKC / IPC / NFC UNKNOWN (NFC Task 13 report is in this repo at
  `reports/2026-12-20-task13-nfc-reachability/`); I18N INVARIANTS_VALIDATED.

## 26. Phase 3 website team tasks (2026-12-22)

- **CONFIRMED, target_artifact_static — DHCP HANDLE_ORIGIN_RESOLVED:** the
  descriptor is a BSD BPF fd from `/dev/bpf<N>`; corrected 2026-12-27: only
  lp2p starts the DHCP server (not ldn), NO_IMPACT stands. The one-byte read
  stays inside the 4096-byte buffer.
- **CONFIRMED, target_artifact_static — certificate FALSE_ALARM:**
  pointer equals matcher entry (23.0.0 `0x1940010`, 23.5.0 `0x1940ffc`,
  23.6.0 `0x19424d0`); crash/blocklist-skip conclusions withdrawn; callback
  runs in every mode.
- **CONFIRMED, target_artifact_static — NFC EXTERNAL_INPUT_CONFIRMED:** NTAG215
  data reaches the copy wrappers, bounded by caps 0xd8/0x21c and state gates.
- **CONFIRMED, target_artifact_static — I18N INVARIANTS_VALIDATED** for decode;
  23.6.0 peer_wkc byte-identical to 23.5.0 for the decode peer.
- **UNKNOWN — Peer_WKC** (provider `webkit_wkc.nro`, table construction
  unresolved), **IPC** (value 7 is the HIPC transport message type, refuting
  the earlier command-ID interpretation; full map and server binaries missing),
  **Proxy TLS** (asymmetry confirmed, no retail caller chain).

## 27. Phase 4 website team tasks (completed by 2026-12-25, reports dated 2026-12-22)

- **CONFIRMED, target_artifact_static — DHCP NO_IMPACT:** the byte past the
  declared end reads zero from the zeroed buffer, the sender cannot control it,
  and for every value 0x00–0xFF the packet is rejected and the byte cleared; a
  283-byte lp2p trigger frame passes the BPF filter (corrected: lp2p, not ldn) with silent rejection as the
  only consequence. Adjacent Ethernet/IPv4/UDP handlers have no similar
  mismatch. Residual: auxiliary routine `0xa5520` reachability UNKNOWN. The
  DHCP line is closed benign.
- **Corrected 2026-12-27 — BrowserDll callback sweep:** cert callback +0x80
  is FALSE_ALARM (ELF/NRO base mix-up, pointer equals entry) and the callback
  is installed and the chain checked regardless of mode, including
  `SSL_VERIFY_NONE`; mode only decides connection termination.
- **CONFIRMED, target_artifact_static — Peer_WKC TABLE_LITERAL_RECOVERED:**
  host applets (systemWeb/openWeb) construct and register the tables, core_3
  is the shipping variant, Phase 3 "relocation slots" refuted as dynsym/rela
  metadata, no heap context pointers. Pasteboard registered by neither applet;
  other hosts / null-dispatch remain open.
- **CONFIRMED, target_artifact_static — IPC PARTIAL_MAP:** client acquisition
  complete for all 81 ACL entries, build-stable; 39 of 45 services have a
  build-matched 23.6.0 server; per-command dispatch/authorization decode
  outstanding; `fsp-srv`/`csrng` servers absent at every build. No
  authorization defect demonstrated.
- **CONFIRMED, target_artifact_static — NFC BOUNDED_CONSUMERS:** fixed offsets
  or 0xd8 caps everywhere, no tag-controlled length/offset, access-ID gate.
  Residuals: `nfp:dbg`/`nfp:sys` trees, numeric command IDs, idx 14–28.
- **CONFIRMED, target_artifact_static — I18N STATE_COHERENT** (23.0.0/23.5.0):
  ISO-2022-JP state ~15 bytes inline, 64-byte checkpoint is a superset,
  ESC/SO/SI map to U+FFFD. Other codecs not exhaustively traced; 23.6.0
  BrowserDll absent.
- **CONFIRMED, target_artifact_static — Proxy NO_RETAIL_CALLER:**
  `verifyProxyCert(false)` / `setProxyRootCAFile()` have no retail caller and
  retail `setProxy` leaves verification enabled; sticky wkc_curl options are
  real but retail-unreachable.
- **Verdict:** DHCP, Proxy, Peer_WKC ownership, NFC and I18N lines are closed
  or negative; IPC is partially closed; the certificate callback and WC-01
  runtime reachability remain open. No runtime vulnerability or jailbreak is
  demonstrated. Phase 5 website tasks target exactly the open questions.

## 28. Console tests — WC-01 DNS lab crash probes (2026-12-12 – 2026-12-24)

Full record, probe package hashes and missing-evidence list:
[reports/2026-12-25-phase-consolidation/CONSOLE_TESTS.md](reports/2026-12-25-phase-consolidation/CONSOLE_TESTS.md).
Raw log files and lab zips are no longer in the project workspace; results
below are the summaries recorded at the time, not reconstructed log lines.

- **OBSERVED, physical_device:** probes 01–10 (generic WebKit detach/UAF crash
  probes from a team package) survived on 23.6.0 (simpled, two full rounds)
  and 23.5.0 (ciberd3lincu3nt3); probe 11 detach-stress survived 60/60 rounds
  six times on 23.5.0; XPath probe 6/6 and 5/5. No crash or freeze was ever
  observed.
- **OBSERVED, physical_device:** localStorage checkpoints persist inside the
  applet across pages; persistence across applet close/reboot NOT TESTED. The
  applet opens via ctest; conntest was never queried.
- **OBSERVED, physical_device:** on Mariko 23.0.1 (ian_bs, 2026-12-24) the
  console looped on `ctest.cdn.nintendo.net` with 200 responses, eShop errored
  and joining the network prompted an update instead of opening the test page;
  no probes ran and no log was captured.
- **NOT TESTED:** probe 12 detach-churn anywhere; probes 11/12 on 23.6.0; any
  probe result on 23.0.1. The console tests provide no WC-01 reachability
  evidence and no vulnerability.

## 29. Local 23.0.1-labeled artifact byte-match observations and reconciliation status (merged 2026-12-30)

Merged from the local Mac copy (`archive/Collected/07_ProjectZero_Git_Repository/RESEARCH_SUMMARY.md`, last consolidated 2026-12-16, edited 2026-12-30) into this canonical GitHub summary (last consolidated 2026-12-28). Only the unique, checkable observations below were carried over. Superseded callback claims from the local copy are not repeated: the 2026-12-27 correction above stands (OOM callback is set in `WKCWebKitInitialize`; BrowserEngine thread ends in terminate in normal running; shutdown/other threads open).

- **OBSERVED, host-side artifact comparison (2026-12-16, local report):** the local BrowserDll NCA labeled 23.0.1 has SHA-256 `6c9e6a19c7d6a8410c477e303fbc97bad67e7576776e7f38c82919ec88db09a0`. Extraction produced BrowserDll buildinfo revision 55481, NetFront 3.31.11 / 0.31.2, `nup_version:23.0.0`, consistent with the earlier 23.0.0 collection.
- **OBSERVED, host-side artifact comparison:** extracted `core_3/Default/cfi_nncfi/webkit_wkc.nro.lz4` is 16,398,733 bytes, SHA-256 `7b5472c04f5cd7997978bc1f3db7e72223038480a7a2e8881b313f17f606ec28`; LZ4 decoding produced a 34,672,640-byte NRO with SHA-256 `dc479958895617558fc27893af5498d01719f68f9eda4c0693b3feb25792db9a`. Both match the analyzed 23.0.0 local controls exactly, so the earlier 23.0.0 static code evidence applies to these supplied 23.0.1-labeled bytes only.
- **OBSERVED, host-side artifact comparison:** the local `peer_wkc` NRO labeled 23.0.1 has decoded SHA-256 `00d7a18a69e1a42fe79cfff5372c4c000ab30c4b6756113121ba652858e1dece`, matching the specified 23.0.0 control; the openWeb `main` executable hash is `1ce4eb93cce399e9bc4aef29eda21d5c3f74a32711c85dad448e10c2e2f7818c`, also byte-identical to the local 23.0.0 executable.
- **UNKNOWN:** whether the XPathExpression.evaluate virtual dispatch slot `+0xa0` resolves to the candidate direct caller (ELF `0x0b63208`, call at `0x0b63244`); page reachability remains UNKNOWN.
- **NOT TESTED:** Nintendo-signed CNMT/NCA provenance, association with installed console content, physical Mariko identity, page-to-sink reachability, retail notifier state, triggerability, and runtime impact. No key material or firmware binary is committed.
- **Reconciliation status (2026-12-30):** the local copy's added Section 21, "Firmware 23.6.0 batch reconciliation against 8 reviewer defects", was reviewed and **not accepted** as evidence and is not merged. Its claims that all eight defects are resolved are unsupported: the cited JSON does not contain `wc01_candidates: []`, the serializer audit does not retract the WC-01 candidate as claimed, cited provenance/qlaunch/IPC reports were not included, the `oss_wkc.nro` extraction chain and the `SSL_CTX_set_verify` disassembly at `0x3c3154` are wrong (actual stub: `str w1,[x0,#0x180]`; `str x2,[x0,#0x1b0]`; `ret`). The overall verdict is unchanged: **no reproducible vulnerability, exploit chain, or software-only jailbreak is demonstrated.**
