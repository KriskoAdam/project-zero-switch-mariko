> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# PROJECT ZERO — NU1–NU6 Consolidated Task Summary

**Prepared:** 13 December 2026  
**Purpose:** Consolidate the NU1–NU6 task reports and the repository evidence available for those assignments.  
**Overall conclusion:** **No reproducible vulnerability, exploit chain, or software-only jailbreak has been demonstrated.**

## Reading this summary

This document combines the supplied `NU1_report.txt`, `NU6_report.txt`, and `RESUMEN_REPOSITORIO_Y_ESTADO.md` with the repository's `FINAL_RESEARCH_REPORT.md`, `RESEARCH_SUMMARY.md`, and linked task reports. The supplied NU1 and NU6 source documents were reviewed as documents; their original validation packages, raw evidence bundles, and all test outputs were not independently rerun for this consolidation.

Evidence labels follow the repository convention:

- **CONFIRMED / target_artifact_static:** property verified in the named binary or local artifact; it does not establish runtime behavior.
- **OBSERVED / supplied_report:** result reported by a contributor, not independently reproduced here.
- **CONFIRMED / public_source:** supported by a public document or protocol specification; does not prove a target implementation defect.
- **INFERRED:** interpretation of evidence with an unresolved runtime or provenance link.
- **HYPOTHESIS:** testable possibility with no confirmed defect.
- **NOT TESTED / UNKNOWN:** the required evidence or runtime result is absent.

The NU1/NU6 source reports discuss firmware labeled HOS 23.5.0 and 23.6.0. Most BrowserDll security findings concern supplied artifacts labeled HOS 23.0.0 and 23.5.0. The physical console's HOS 23.0.1 and Mariko identity remain owner-reported and not independently verified. These scopes are not interchangeable.

## Executive status

| Assignment | Area | Consolidated outcome |
|---|---|---|
| NU1 | Firmware differential analysis and inventory integrity | Inventory-validation milestone reported complete; broader differential work remains open. Inventory consistency is not firmware authenticity or a component-level security comparison. |
> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

| NU2 | BrowserDll, WebKit, openWeb | Extensive static analysis; strongest lead is a conditional allocation-failure null use in 23.5.0-labeled WebCore. Page reachability, notifier state, runtime outcome, and exploitability remain unproven. |
| NU3 | Horizon services, IPC, permissions, process boundaries | Selected static interface and call-site maps exist. ACLs and imports do not prove runtime acquisition, command semantics, or a security defect. |
| NU4 | TLS, SSL, certificate blocklist, CRL | Static parsing and callback paths are documented. Certificate matching, callback dispatch, final handshake decision, and CRL enforcement remain unobserved on Horizon. |
| NU5 | microSD, Album, DHCP client | Three exploratory hypotheses; target parser paths and ingress remain partly unidentified. No malformed media or traffic was tested on a console. |
| NU6 | Independent documentary audit of NU1–NU5 | Audit organization and evidence crosswalk reported complete; some gaps remain, independent NU1 approval is pending, and the broader technical audit is explicitly incomplete. |

**Security verdict:** No confirmed vulnerability. No demonstrated code execution, privilege transition, exploit chain, or jailbreak.

## NU1 — Firmware Differential Analysis

**Scope:** inventory and metadata comparison for firmware collections labeled HOS 23.5.0 and 23.6.0.

**OBSERVED / supplied_report:** NU1 reports that 11 of 11 input fingerprints matched, 9 of 9 inventory tables passed validation, 11 of 11 documented inventory totals matched, and 9 synthetic unit tests passed. It reports 238 NCAs in each raw collection and a total size increase of 35,328 bytes for 23.6.0. The researcher also reports reproducing deterministic report generation.

**Limitations preserved by NU1:** a complete extracted-tree inventory for 23.5.0 was unavailable; firmware binaries were not independently authenticated; per-entry hashes were not recalculated from original firmware binaries; extraction coverage differs; record-level changed/added/removed classifications remain outstanding; and native component/security comparisons were outside the completed milestone. Physical Switch testing was not performed.

**Status:** The report's inventory-validation milestone is marked complete. The broader NU1 firmware-differential assignment remains **OPEN / PARTIALLY COMPLETE**. The report's 100% milestone figure applies only to its inventory-validation subset, not the full NU1 assignment. These tests are contributor-reported; they were not rerun as part of this summary.

**Security relevance:** establishes a reproducibility and accounting baseline only. It does not show that firmware bytes are authentic, identify a vulnerable component, or establish a security change between releases.

## NU2 — BrowserDll, WebKit, and openWeb

**Scope:** supplied BrowserDll/NetFront artifacts labeled HOS 23.0.0 and 23.5.0, related peer/OSS components, systemWeb/openWeb, and selected 23.6.0 follow-up artifacts.

### WebCore / WC-01

**CONFIRMED / target_artifact_static (repository evidence):** the 23.5.0-labeled core_3 WebKit contains conditional allocation-failure paths where an allocation result is reused after a no-memory notification without a second null check. The XPath `evaluatePredicate` path requests `0x38` bytes. Related reports identify 14 candidate functions, but not every candidate was independently revalidated in the same scope.

**CONFIRMED / target_artifact_static:** the `XMLSerializer.serializeToString` binding-to-recursive-serializer paths were statically traced in both examined core_3 builds. The recursive body has a `0x90`-byte local frame. This common path does not by itself establish stack exhaustion or a version-specific defect.

**NOT TESTED / UNKNOWN:** whether the retail no-memory notifier returns under initialized state, the force-termination flag and callback-slot values at the affected call, page-facing reachability to the exact allocation sink, practical allocation-failure behavior, and equivalent behavior on the owner-reported HOS 23.0.1 Mariko target. No physical-console OOM was performed. WC-01 remains a **conditional static candidate**, not a demonstrated exploit.

### Browser resource loading and certificates

**CONFIRMED / target_artifact_static (reported call flow):** systemWeb contains version-labeled paths referencing `/browser/certBlocklistCommon.json`, extracting `issuer` and `serial`, and reaching a WebKit black-certificate registration API. The exact filesystem command semantics, full IPC frame, and runtime execution of the path are not established.

**CONFIRMED / target_artifact_static (local file comparison in FINAL_RESEARCH_REPORT):** the local 23.0.0 JSON has 29 records; the local 23.5.0 copy has 37, retaining the original 29 and adding eight entries whose `serial` is null. This proves only the compared local file contents, not package authenticity or runtime semantics.

> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

**IMPORTANT LIMIT:** the reports disagree in what can be concluded from the apparent `serial:null` branch. One static account says systemWeb passes an empty-string pointer; the thunk then appears to reinterpret the second argument's low 32 bits as a DER length. A later 23.5.0 static account states that the internal string-registration routine rejects an empty serial before insertion. These are build- and function-specific observations, not proof of a retail wildcard or proof that all builds reject the entry. Parser tag semantics, actual argument binding at runtime, table insertion, matcher behavior, and TLS outcome remain **UNKNOWN / NOT TESTED**. Do not claim that null blocks every certificate for an issuer.

### TLS callback and CRL

**CONFIRMED / target_artifact_static:** local `SSL_CTX_set_verify` setter bytes are reported identical between the examined 23.0.0 and 23.5.0 OSS artifacts. Static callback addresses point inside an apparent certificate-scanning routine rather than its visible entry. Whether the callback is actually invoked with those addresses, its runtime ABI state, which chain certificate is checked, and the final handshake decision were not observed.

**CONFIRMED / target_artifact_static:** CRL registration/list-management APIs and selected verification-flag callsites are documented. The examined WebKit flag mask does not include `CRL_CHECK` or `CRL_CHECK_ALL`; conventional CRL decode/store APIs were not found in the examined dynamic imports. These negative static observations do not exclude internal or indirect consumers.

**NOT TESTED:** a retail caller registering a CRL, parsing to `X509_CRL`, insertion into `X509_STORE`, effective verification flags, and an actual TLS acceptance/rejection result. Desktop OpenSSL tests referenced in a status note lack the underlying code/fixtures/logs in the supplied set and must not be represented as Nintendo firmware behavior.

### Other NU2 observations

- The repository documents selected CSS/XPath/SVG/DOM symbol mappings, WebKit imports and bounded static comparisons. Private-function matching is incomplete for some versions.
- systemWeb/openWeb NPDM ACLs describe declared authorization, not actual service calls or command behavior.
- The 23.6.0 follow-up statically reviewed two HTTP request parsers; the selected request-line loop is length bounded. Two NU2 CSV offsets were corrected by `0x80`; this correction does not change the security verdict.
- The separate 23.6.0 USB host descriptor follow-up traced a configuration descriptor from transfer completion through validation and copying. The reviewed parser checks total length and nested descriptor bounds, enforces 9-byte interface and at least 7-byte endpoint descriptors, and uses the same completion length for allocation and copy. No defect was confirmed in that selected path. Controller count guarantees, malformed-device runtime behavior, and 23.5.0/23.0.1 USB comparison remain untested.

**NU2 status:** static evidence is substantial but bounded. No page-reachable memory corruption, TLS bypass, sandbox escape, or runtime exploit has been established.

## NU3 — Horizon OS Services and IPC

**Scope:** service declarations and selected fsp-srv, ldr:ro, nifm:s, set:sys, and related systemWeb/openWeb paths.

**CONFIRMED / target_artifact_static:** selected call-site evidence exists for applet service acquisition and generic IPC marshalling. The strongest documented example is systemWeb 23.0.0 around text offset `0x1d0adc–0x1d0b14`: it references `fsp-srv`, calls a service-acquisition helper, checks a result, and then reaches a generic IPC wrapper. A command value 7 and an output object are partially identified, but complete request structure and command semantics are not recovered.

**CONFIRMED / target_artifact_static:** selected service names occur in all four applet text wrappers. These string references and NPDM ACL membership are not proof that each interface is acquired or that a command is reachable from web content. Mapping for openWeb and 23.5.0 remains less complete.

**NOT TESTED:** runtime service acquisition, IPC requests, command outputs, authorization policy on an actual target, or malformed/destructive command handling. No unreviewed command was sent to a console.

**NU3 status:** partial static interface map; no vulnerability inferred from an undocumented interface or permission alone.

## NU4 — TLS / SSL / Certificate Security

**Scope:** blocklist resource parsing, registration, peer/WKC interfaces, TLS callback setup, OpenSSL version markers, and CRL behavior.

**CONFIRMED / target_artifact_static:** the supplied reports identify JSON extraction and registration callsites, DER/string registration routes, selected `d2i_X509` usage, table structures, callback setup, and CRL registration/list APIs. The 23.0.0 and 23.5.0 paths are materially different in the reported argument handling and must be analyzed separately.

**OBSERVED / target_artifact_static:** local version markers identify OpenSSL 3.5.7 in the 23.0.0-labeled artifacts and 3.5.9 in the 23.5.0-labeled artifacts. Exact upstream-source equivalence and reachability of any upstream fix in Nintendo's code are not established by version strings.

> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

**INFERRED / unresolved:** apparent callback pointers enter at an interior instruction in a certificate scanning routine. This is suspicious statically, but without target callback entry registers, actual invocation, and final handshake observations it proves neither a callback failure nor a bypass.

**NOT TESTED:** meaning of JSON null in the retail matcher, chain-element matching, cross-signing behavior, code-signing consumption, final TLS result, CRL parsing/storage/enforcement, and compatibility of desktop OpenSSL results with the Nintendo build. No certificate bypass or trust-store weakness is confirmed.

## NU5 — microSD, Album, and DHCP client

**Scope:** three separate exploratory hypotheses; no evidence is merged between them.

### H-MICROSD

**HYPOTHESIS:** volume or filesystem metadata parsing at mount may contain unsafe range or arithmetic handling. The exact target parser, caller, untrusted field and unsafe operation are **UNKNOWN**. No target binary path in the current repository establishes the candidate defect.

### H-ALBUM

**HYPOTHESIS:** screenshot or thumbnail integrity checks may interact with image decoding. The repository cites public documentation for Album/capture services and MAC-validation behavior, but the precise target load/thumbnail call chain and validation-before-decode ordering are not established. Arbitrary external JPEG input to Album is not demonstrated.

### H-DHCP-CLIENT

**HYPOTHESIS:** a malformed DHCP response might expose a client-side length or reassembly issue. The receiving component and packet-to-parser path remain unidentified. This is distinct from the LDN/LP2P DHCP-server issue CVE-2026-82079.

**NOT TESTED — all three:** no malformed card image/media, Album payload, or crafted DHCP traffic was sent to a physical console. Generic synthetic fixtures are not Nintendo parser tests. The 23.6.0 static follow-up inventoried NIFM/WLAN but did not identify the DHCP response parser; the matching 23.5.0 pair was unavailable in the reviewed collection.

**NU5 status:** hypotheses only; no vulnerability or exploitability finding.

## NU6 — Independent Documentary Audit

**OBSERVED / supplied_report:** NU6 reports reviewing 247 original evidence files, 182 distinct fingerprints, 31 Markdown documents, four ZIP containers, 20 audit findings, 10 documentation gaps, and an 80-entry source crosswalk. It reports two gaps resolved, four partially resolved, and four open. These aggregate counts and audit results were not independently recalculated from the underlying NU6 package in this consolidation.

**OBSERVED / supplied_report:** NU6 assessed NU1 through NU5 as bounded inventory/static/host/synthetic research. It explicitly states that a complete extracted 23.5.0 inventory comparison is unavailable; firmware authenticity and some artifact provenance remain unverified; and physical observations lack sufficient build/hardware attribution for target-specific conclusions.

**Independence limitation:** NU6's author contributed to NU1. The NU1 section of the audit therefore is not independent approval; the supplied report marks independent NU1 approval **PENDING**.

**Outstanding records reported by NU6:** standalone C3/C4 invocation records, the exact D4 desktop test package, some historical experiment records, five unresolved legacy references, complete artifact transformation provenance, and independent NU1 review. Four documentation gaps remain open, and the broader technical audit is marked **NOT COMPLETED**.

**NU6 status:** documentary audit reported complete; it does not close technical runtime questions or demonstrate a vulnerability.

## Cross-assignment evidence gaps and decisions

| Open question | Current status | Evidence required to change status |
|---|---|---|
| Does WC-01 reach a returning no-memory notifier on target? | NOT TESTED | Compatible controlled runtime observation of the exact callback/notifier/termination state; no physical-console OOM. |
| Does `serial:null` create a matcher entry and what does it match? | UNKNOWN | Reproduce parser tag, thunk arguments, registration-table result, callback chain element and final TLS decision on a matching target build or a validated equivalent. |
| Is CRL enforcement active? | NOT TESTED | Trace a real caller through `X509_CRL` decode, `X509_STORE` insertion and effective `CRL_CHECK` flags, then observe a benign controlled chain outcome. |
| Do selected IPC services/commands affect a security boundary? | NOT TESTED | Complete static call/structure evidence and safe observation of acquisition/result handling; ACL membership alone is insufficient. |
| Are microSD, Album or DHCP inputs attacker-controlled at the suspected parser? | UNKNOWN | Identify exact target parser and prove input provenance plus checks and sink. |
| Do HOS 23.5.0/23.6.0 observations apply to HOS 23.0.1 Mariko? | NOT ESTABLISHED | Matching-build artifacts and independently verified hardware/firmware identity. |

## Consolidated verdict

- **CONFIRMED:** the project has reproducible inventory/documentation workflows and multiple static analyses of labeled firmware artifacts.
- **OBSERVED / supplied_report:** NU1 and NU6 report validation and audit counts; those packages were not rerun here.
- **INFERRED / HYPOTHESIS:** several code paths merit controlled validation, especially the conditional WebCore allocation-failure path and certificate callback argument flow.
- **NOT TESTED:** the decisive runtime links from attacker-controlled input through a defect to a security-relevant result.
- **NO CONFIRMED VULNERABILITY. NO EXPLOIT CHAIN. NO SOFTWARE-ONLY JAILBREAK DEMONSTRATED.**

## Source documents

- Supplied source reports: `NU1_report.txt`, `NU6_report.txt`, `RESUMEN_REPOSITORIO_Y_ESTADO.md` (provided separately from the repository).
- Repository's consolidated dated report: [`reports/2026-12-09-team/FINAL_RESEARCH_REPORT.md`](reports/2026-12-09-team/FINAL_RESEARCH_REPORT.md).
- Narrative source of truth: [`RESEARCH_SUMMARY.md`](RESEARCH_SUMMARY.md).
- Project limits and priorities: [`ROADMAP.md`](ROADMAP.md).
- Latest static follow-up: [`reports/2026-12-13-independent-review/23.6_static_surface_triage.md`](reports/2026-12-13-independent-review/23.6_static_surface_triage.md) and [`reports/2026-12-13-independent-review/23.6_usb_host_descriptor_audit.md`](reports/2026-12-13-independent-review/23.6_usb_host_descriptor_audit.md).
- Supplementary exploratory hypothesis reports: [`reports/hypotheses/HYPOTHESES_1_2_3_SUMMARY.md`](reports/hypotheses/HYPOTHESES_1_2_3_SUMMARY.md).
