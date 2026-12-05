# PROJECT ZERO — BrowserDll Research Progress Report
**Research snapshot:** 4 December 2026  
**Published:** 5 December 2026  
**Scope:** Comparative static research of Nintendo Switch BrowserDll components in HOS 23.0.0 and HOS 23.5.0

> **Status: substantial comparative analysis completed; no confirmed vulnerability or working exploit has been established.** This report records verified observations, current interpretations, and open questions. A modified function, missing visible check, or suspicious code path is not by itself proof of a vulnerability.

## Executive summary

On 4 December, the PROJECT ZERO community made significant progress investigating the differences between the BrowserDll components shipped with HOS 23.0.0 and HOS 23.5.0. The work moved beyond identifying changed files: contributors examined JavaScript behavior, layout resources, native AArch64 code, certificate handling, proxy TLS configuration, and SSL/CRL registration routines.

The comparison established a clear baseline: the two extracted BrowserDll filesystem snapshots each contain 1,574 files. Eighteen files differ, none were added or removed, and 1,556 remain unchanged. The findings now provide several concrete areas for deeper review, while keeping confirmed facts separate from hypotheses.

This BrowserDll investigation is a focused research track. Its version comparison and findings should not be confused with the repository's separate Mariko/HOS 23.0.1 target assessment.

## 1. Firmware comparison baseline

The candidate BrowserDll Data NCAs were identified for both firmware versions and their SHA-256 hashes were recorded.

| Metric | HOS 23.0.0 | HOS 23.5.0 |
|---|---:|---:|
| Extracted files | 1,574 | 1,574 |
| Modified files between versions | 18 | 18 |
| Added files | 0 | 0 |
| Removed files | 0 | 0 |
| Unchanged files | 1,556 | 1,556 |

The comparison includes changes in the certificate blocklist, media-controls JavaScript, NetFront NRO components, layout/graphics resources, and native WebKit/WKC code.

## 2. JavaScript and resource changes

### MediaControlsInline.js

The newer revision changes Enter-key handling. The observed change appears intended to prevent duplicate key-event invocation and improve event-propagation isolation. This is a behavioral difference, not a demonstrated security fix or vulnerability.

### certBlocklistCommon.json

The certificate blocklist grows from 29 entries in HOS 23.0.0 to 37 entries in HOS 23.5.0. The eight additional records correspond to eMudhra G3B/G3C intermediate certificate authorities, including TLS and code-signing certificate categories.

The additions are consistent with a response to the publicly documented eMudhra certificate-key compromise and revocation events in October 2026. This is a strong contextual correlation, but the project has not found a Nintendo release note proving the exact motivation or the runtime matching semantics.

The JSON records include `serial: null`. The meaning of null in the BrowserDll consumer remains unresolved: it could represent issuer-wide matching, a wildcard, an ignored field, or another implementation-specific behavior. The parser and matching logic have not yet been identified.

The presence of code-signing CA entries in this browser blocklist does not establish that Nintendo's NCA/NRO/program signature verification uses this list. No such connection has been demonstrated.

### Layout and graphics resources

The five examined layout/graphics resources contain changes to wait animations and related UI behavior. Some duplicate WaitType animations were consolidated, and other resources now animate existing wait-picture elements differently. These are currently classified as UI/resource changes; no security impact has been established.

## 3. Native BrowserDll analysis

The native comparison covered WebKit/WKC-related components and NetFront NROs.

### NetFront and build metadata

The observed build metadata changes include:

- Browser build revision: 55481 → 56238
- NetFront 3: 3.31.11 → 3.31.18
- NetFront 0: 0.31.2 → 0.31.5

All ten files under the examined `nro/netfront` component set were modified. A changed binary is a research lead, not evidence that the change fixes or introduces a vulnerability.

### core_3/peer_wkc

The HOS 23.5.0 `core_3/peer_wkc` executable text differs from the earlier version and is approximately 229,376 bytes smaller. The newer build includes the symbols `wkcI18NSaveEncodeStatePeer` and `wkcI18NRestoreEncodeStatePeer`. Encoding/decoding paths were examined, and visible bounds/capacity checks were observed in the inspected routines. Their complete caller contracts and all reachable input paths still require review.

The SSL/CRL registration routines identified for further analysis include:

- `wkcSSLRegisterRootCAPeer` — offset `0xD1EC`
- `wkcSSLRegisterCRLPeer` — offset `0xD594`
- `wkcSSLUnregisterRootCAPeer` — offset `0xD41C`
- `wkcSSLUnregisterCRLPeer` — offset `0xD5EC`

The inspected shared helper rejects lengths below `0x34`, allocates `length + 1`, copies the supplied bytes, appends a NUL byte, and maintains a linked list. No visible maximum-length check was found in the inspected helper. However, the caller-controlled input path, integer-overflow conditions, allocation-failure behavior, and full registration/removal lifecycle have not been established. No memory corruption or exploitable condition has been demonstrated.

### Proxy TLS verification

The newer build exposes proxy-related preference APIs, including:

- `verifyProxyCert(bool)`
- `setProxyRootCAFile(char const*)`
- `setCurlGlobalTrace(char const*)`

Static analysis identified a proxy-verification flag and a proxy CA path in the preferences object. Request setup reads these values and configures cURL proxy TLS options. When verification is disabled, the relevant proxy verification options are set to zero. When verification is enabled and a CA path is present, a proxy CA file option is supplied.

An important lifecycle question remains: the request setup can reuse an existing easy handle, while the inspected true branch does not visibly restore every verification option or clear a previously configured CA path when the path is empty. This is a state-carryover lead only. The project has not demonstrated the required false-to-true sequence in a normal browser execution path, found a retail caller of the new setters, or shown that an attacker can control these preferences.

The proxy-specific options concern HTTPS proxy verification; they should not be confused with verification of the origin server certificate. Proxy-related option IDs were also present in the earlier version, so proxy verification functionality itself predates HOS 23.5.0.

### core_0/peer_wkc

The examined executable text and data are identical between the two versions. Only 21 bytes of read-only data differ, including metadata/build identification. No security conclusion follows from this small metadata-only difference.

## 4. Current research leads

The following areas remain active because they may clarify BrowserDll's security boundaries or reveal a reachable defect:

1. **SSL/CRL registration lifecycle:** trace callers, input provenance, length types, allocation behavior, list insertion/removal, and cleanup paths across both firmware versions.
2. **Proxy TLS handle lifecycle:** establish whether reused handles can retain stale proxy verification or CA configuration, and whether a reachable caller can influence the relevant preferences.
3. **Certificate blocklist consumer:** locate the JSON parser and matching logic, then determine the exact semantics of null serial values and the scope of the affected validation path.
4. **I18N encoding/decoding:** complete caller-contract and input-reachability analysis around the changed state-save/restore routines.
5. **DOM/XPath/SVG/CSS changes:** identify the exact modified functions and establish whether any input-controlled memory-safety issue exists.
6. **NetFront binaries:** continue function-level comparison of the ten modified NRO components.

Each lead requires a demonstrated input path and security impact before it can be called a vulnerability.

## 5. What has not been demonstrated

As of this report:

- No confirmed BrowserDll vulnerability has been established.
- No buffer overflow, out-of-bounds access, use-after-free, double-free, or integer overflow has been demonstrated.
- No certificate-validation bypass or exploitable TLS weakness has been demonstrated.
- No attacker-controlled path to the SSL/CRL registration routines has been established.
- No complete exploit chain or software-only jailbreak has been demonstrated by this BrowserDll work.

The results are based primarily on static analysis of extracted binaries, symbols, relocations, function comparisons, and targeted AArch64 disassembly. Findings that depend on runtime behavior still need controlled validation.

## 6. Next steps

The next phase is to complete the SSL/CRL caller and lifecycle trace, compare the relevant routines against HOS 23.0.0, identify the certificate blocklist consumer, and continue the proxy TLS handle-state investigation. Contributors should publish individual findings and supporting evidence in the project's `#reports` Discord channel so the team can review and consolidate them.

Reports should include exact firmware version, file and function, offsets where applicable, method, evidence, reachability analysis, limitations, and a clear conclusion. Confirmed facts, inferences, and hypotheses must remain explicitly distinguished.

## 7. Community acknowledgement

This progress would not have been possible without the time and effort contributed by the community. Special thanks to the Discord contributors **Valtranx**, **el_speedrunista_66081**, and **ps1c0_t1c0** for their research, analysis, and collaboration.

PROJECT ZERO is a volunteer-driven effort. Every carefully documented comparison, tested hypothesis, and independently reviewed result helps move the research forward. Thank you to everyone contributing at their own pace and helping keep the work reproducible and evidence-based.

---

*This report is a dated progress snapshot for 4 December 2026. It does not replace the repository's main Mariko/HOS 23.0.1 research summary and does not claim that a vulnerability or jailbreak has been found.*
