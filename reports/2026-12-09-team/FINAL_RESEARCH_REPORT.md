> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# PROJECT ZERO — Consolidated Research Report

**Review date:** 9 December 2026
**Scope:** Team reports supplied in reports xyz.zip, current repository evidence, and local NHCR runtime/test artifacts.
**Overall result:** **NO VULNERABILITY CONFIRMED. NO JAILBREAK DEMONSTRATED.**
**Target boundary:** Results labeled HOS 23.0.0 or 23.5.0 do not establish behavior on the owner-reported HOS 23.0.1 console.

## Executive summary

This consolidation combines the supplied WC-01, certificate-blocklist, CRL, NFC/NFP, and runtime reports. It preserves the distinction between static target-artifact evidence, host experiments, synthetic compatibility-model results, and runtime behavior that remains unknown.

The strongest WebCore lead is a conditional null-pointer use in HOS 23.5.0-labeled core_3 WebKit code after a 0x38-byte allocation failure. Static code connects an XPath evaluation candidate to the sink; the allocation result is reused after the no-memory notification without a second check. Whether the notifier returns in the initialized retail state, whether page content reaches this exact sink, and whether a relevant failure can occur safely are **NOT TESTED**. The report does not establish practical exploitability.

The certificate-blocklist reports recover substantial static call flow but no live registration or TLS result. The JSON resource contains eight additional entries in the 23.5.0 local copy, all with serial set to null. The actual retail meaning of those records is not proved by the entry count. In the packaged JSON route, the null branch passes a pointer to an empty string; the WKC thunk is statically reported to reinterpret the second pointer’s low 32 bits as a DER length. The resulting parser value, table insertion, callback invocation, chain element, and final TLS decision have not been observed. No certificate bypass is demonstrated.

The D5 NFC review reports bounded copies (maximum 0xd8 bytes) in the selected NSO functions, but does not trace complete physical-tag ingress, constructor/lifetime, or version provenance. It finds no demonstrated memory-safety defect. The D4 attachment is only a status note: it reports desktop OpenSSL tests, but provides no test code, fixture, or result files in the supplied archive. Nintendo CRL enforcement remains **NOT TESTED**.

The local NHCR runtime now executes benign synthetic AArch64 code and can load/relocate the actual extracted core_3 NetFront NRO set. Nine local tests pass. A conservative symbol linker resolves 1,104 / 1,107 WebKit function imports across the five NROs, but leaves 123 function imports and 14 untyped/ambiguous imports unresolved per build. All target module code remains unexecuted; this is not a full Horizon runtime.

## Evidence labels and source handling

- **CONFIRMED STATIC / OBSERVED** denotes a property present in the named binary or local file, not live retail behavior.
- **INFERRED** denotes an interpretation of static evidence; the basis and alternative explanations are stated.
- **HOST EXPERIMENT / SYNTHETIC** denotes a local host tool or authored fixture.
- **NOT TESTED / UNKNOWN** denotes a runtime link, provenance link, or result not observed.

The archive’s documents were treated as research inputs, not as instructions to execute. The original source Markdown reports are retained under inputs/. The Apple TextClipping note was transcribed as D4_STATUS_NOTE.md; it is not the underlying D4 report or fixture. The archive contained macOS resource forks, which are excluded. The archive contained no firmware binary or key file. The archive hash and source-member hashes are recorded in inputs/INPUT_MANIFEST.md.

Artifact labels and folder names do not authenticate firmware. The reviewed source reports state that the analyzed systemWeb and BrowserDll artifacts were statically inspected; signed-NCA provenance and installed-device association are not independently established for every source artifact. No findings below are transferred to HOS 23.0.1.

## Consolidated status

| Track | Strongest supported result | Current status |
|---|---|---|
| WC-01 XPath / serializer | Conditional allocation-failure null use and selected static call paths in the 23.5.0-labeled core_3 WebKit artifact | Static candidate; page reachability, notifier state, runtime outcome, and exploitability NOT TESTED |
| certBlocklist resource consumer | systemWeb path/JSON helper/registration call-site evidence in both labeled builds; command 7 and concrete filesystem-open semantics unresolved | Static only; no live registration or TLS result |
| serial:null semantics | Supplied record enters an empty-string-pointer branch in the reported systemWeb caller; wildcard interpretation is not established | Runtime parser and matcher effect UNKNOWN |
| TLS callback | Static callback pointer lands inside an apparent certificate-scanning routine; local 23.0.0 and 23.5.0 OSS setter bytes match | Callback invocation and handshake effect NOT TESTED |
| CRL | Registration infrastructure and desktop test claims are described in prior/team notes | Firmware caller, X509_CRL/store insertion, verification flags, and enforcement NOT TESTED |
| D5 NFC/NFP | Selected copy paths validate non-null/nonzero input and cap length at 0xd8; suffix helper is reported as stateful LCG output | No defect demonstrated; input ingress/provenance/lifetime incomplete |
| NHCR runtime | Synthetic AArch64 fixture and local five-NRO mapping/linking run under Unicorn 2.1.4 | Nine tests pass; target code not executed; not a Switch emulator |
| Mariko stock-to-homebrew path | No reproducible stock entry point, exploit chain, or unsigned native execution demonstrated | NOT TESTED / NOT DEMONSTRATED |

## WC-01 — XPath and serializer allocation paths

### Static target-artifact evidence

The D2 and WC01 priority reports identify the 23.5.0-labeled core_3 WebKit artifact by SHA-256:

- webkit_wkc.nro: fb7d856a36a3958ed11b6d64995922895490df34c9da7254a4ddd1e586b13892

The report’s static path includes XPathEvaluator.evaluate and XPathExpression.evaluate metadata/callbacks, expression parsing and virtual dispatch to XPath::LocationPath::evaluate, then Step::evaluate and XPath::evaluatePredicate. The evaluatePredicate routine requests 0x38 bytes; on a null result it calls the no-memory helper and then passes the preserved pointer to an initializer without a second null check. The initializer is reported to store through x0.

The descriptor associating the evaluate row at 0x1f9b788 with Document.evaluate remains an inference from neighboring method records. The XPathEvaluator and XPathExpression metadata associations have stronger adjacent interface-name evidence. No page or exact XPath string was executed.

For serialization, the reported chain connects XMLSerializer.serializeToString metadata/callbacks to a wrapper, a helper at 0x593e6c, and recursive MarkupAccumulator::serializeNodesWithNamespaces code beginning around 0x593f0c. The allocation size is reported as count × 16 + 0x10; a null result reaches a no-memory helper and is subsequently used without a second null check. No attacker-controlled recursion depth, stack exhaustion, or runtime crash was demonstrated.

The broader repository summary lists 14 conditional allocation-failure sites. The supplied D2 report details two selected sinks and explicitly says it does not certify all 14 candidate sites. The source reports also say the compressed source NRO and signed-NCA chain were not verified in their checked location. The decoded NRO hash is evidence about the examined bytes; it alone does not establish their signed-container provenance.

### Runtime and security interpretation

The local NHCR fixture is authored synthetic code. It models configured callback/termination states; it does not execute Nintendo code or reproduce the retail notifier state. The supplied teammate harness result likewise describes its own model. The nine NHCR tests confirm our fixture, memory boundary checks, loader behavior, and linking rules only.

No compatible initialized retail runtime exposed the force-termination flag, callback slot, notifier return state, or actual allocation-failure outcome. No physical-console OOM was attempted. The conditional static defect is **not proof of exploitability**, code execution, privilege escalation, or a Mariko 23.0.1 finding.

## certBlocklistCommon.json — loading, arguments, serials, TLS

### Resource-loading call path

The supplied resource-loading report gives matching-build static call-site evidence for both labels:

- HOS 23.0.0 systemWeb: startup fsp-srv service acquisition near 0x1d0adc; a path-bearing loader near 0x8d0f58 references /browser/certBlocklistCommon.json; command-associated helpers receive command number 7 and the path; parser/property helpers access issuer and serial; later calls target a WebKit black-certificate registration thunk.
- HOS 23.5.0 systemWeb: analogous startup sequence near 0x1d0b8c; path-bearing loader near 0x7f6a24; command-associated helper calls and JSON property helpers follow.

The source report provides exact call-site registers and offsets. It does **not** establish that command 7 means FileOpen, recover the complete IPC descriptor layout, or identify the exact concrete filesystem open/read method. The 23.0.0 stream-like read loop is partially annotated; equivalent 23.5.0 read-count, short-read, and cleanup handling is not fully mapped. Import relocation from the systemWeb call target to the named WKC export remains unproven in that report. Therefore this is a static path, not proof the resource is opened and processed at runtime.

### Local JSON and OSS consistency checks performed for this consolidation

The D3 report said its checked paths did not contain the 23.5.0 JSON or matching oss_wkc file. Those statements describe the bounded input set that contributor reviewed. The current local workspace separately contains version-labeled copies. We hashed those files locally:

| Local artifact | Size | SHA-256 |
|---|---:|---|
| HOS 23.0.0 BrowserDll certBlocklistCommon.json | 2,512 bytes | 1421c5425272ef959a8b935429ffc7cc5bac43d0f6d1b4d5d703e2a21e4649bc |
| HOS 23.5.0 BrowserDll certBlocklistCommon.json | 3,023 bytes | d152b0f8c6d592ba426df078c2b710dc646381bd443a612783422e2c20f3b2af |
| HOS 23.0.0 core_3 oss_wkc.nro | — | ade3a61de0e54a8aab85e3b0f63968e2d56133b03bfd958d0fd4ad63c1567adf |
| HOS 23.5.0 core_3 oss_wkc.nro | — | 59ce51187099804d3cfd53809fba4b8595e2f1d701de7eadbd9389f05ca7a9a9 |

The 23.0.0 JSON contains 29 records (26 string serials, 3 null serials). The 23.5.0 JSON contains 37 records (26 string serials, 11 null serials). Canonical record comparison found the 29 earlier records preserved, no removed records, and eight added records, all with serial:null. Matching hashes in the BrowserDll and analysis/verification folders were also checked. This confirms the local file comparison, not package authenticity, runtime loading, or matcher behavior.

The dynamically exported SSL_CTX_set_verify symbol in the local 23.5.0 oss_wkc has value 0x3c3154 and size 12. The corresponding 12 bytes are identical to the 23.0.0 function bytes at NRO offset 0x3b2e18: 01 80 01 b9 02 d8 00 f9 c0 03 5f d6. The D3 report decodes the 23.0.0 sequence as storing the mode and callback pointer unchanged, then returning. This independently closes the specific “23.5 oss file absent” artifact gap for the local extracted NRO and provides strong byte-level evidence that the setter body is unchanged. It does not show that the registered callback is invoked.

### Registration argument path and serial:null

The D3 report’s static path states that systemWeb calls the WKC API with two data pointers in x0/x1. The thunk moves the low 32 bits of x1 into x2, moves x0 into x1, installs context in x0, and calls the internal registration routine. That routine reaches d2i_X509; a null parse result branches to failure, and table insertion is downstream of successful decoding. systemWeb checks a low result bit after the call.

For JSON serial:null, the reported tag-1 branch passes a pointer to an empty string as argument two, not a null pointer. The thunk then treats the low 32 bits of that pointer as a length and the issuer pointer as DER input, under the statically identified call binding. The parser’s actual return value and registration state were not observed; an adapter or different live symbol binding was not excluded.

An earlier isolated helper model’s issuer-only behavior does not prove that the packaged JSON route creates an issuer-wide wildcard. Conversely, this static argument mismatch alone does not prove parse failure or a bypass. **The meaning of serial:null in retail TLS remains unestablished.**

### TLS callback

> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

The reports identify setup calls to SSL_CTX_set_verify in the two WebKit images and callback pointers at 23.0.0 ELF VA 0x1940010 and 23.5.0 ELF VA 0x1940ffc. Each target is reported as an interior BL X509_get_issuer_name instruction, immediately after a register setup instruction in the apparent scanning routine. Under a standard OpenSSL callback ABI, this would be suspicious if that exact pointer is called directly. The local OSS setter stores the callback argument unchanged in both builds, based on the 23.0.0 decode and byte-identical 23.5.0 setter body.

Still unknown: live callback registration/dispatch, entry registers, chain object (leaf vs intermediate), return value, handshake result, and whether the apparent scanner body is actually entered through another adapter. There is **no observed TLS acceptance, rejection, bypass, or denial-of-service outcome**.

## CRL and D4 desktop work

The D4 source in the archive is a short status note, not the underlying final report. It reports consolidation of X1/B5/S1/previous CRL research, review of upstream OpenSSL 3.5.7–3.5.9 release differences, 25 desktop OpenSSL 3.6.3 tests passing, and fixed-time checks for current, expired, and wrong-issuer CRLs. The archive does not include those test programs, fixtures, logs, evidence matrix, or coverage matrix. These counts and outcomes are therefore **reported by the note, not independently validated in this consolidation**.

The note itself marks Nintendo runtime CRL enforcement NOT TESTED, direct OpenSSL 3.5.7–3.5.9 compatibility NOT TESTED, and exact vendor patch equivalence UNVERIFIED. Earlier repository research similarly distinguishes registration infrastructure and desktop OpenSSL behavior from actual retail caller reachability, X509_CRL parsing, X509_STORE insertion, CRL_CHECK/CRL_CHECK_ALL activation, and TLS enforcement. No firmware CRL policy or enforcement conclusion is upgraded here.

## D5 NFC/NFP

The supplied D5 report describes the analyzed NSO/NPDM metadata and selected static copy paths. It reports an initialized context buffer at context+0x16c with logical capacity 0xd8, and two reviewed copy paths that reject null sources, zero lengths, and lengths above 0xd8. Helper 0x639f0 is reported to fill the suffix using a stateful LCG at 0xb3800 (state × 0x5851f42d4c957f2d + 1), not a zero-fill. A separate path at 0x5d900 is described as requesting 0x21c bytes and processing checksum spans.

The complete physical-tag → service → record builder → constructor path, parent allocation/lifetime, and signed-NCA linkage were not established. The report notes that a named 852,992-byte NCA has the same local hash in folders labeled 23.0.0 and 23.5.0; the bytes were not decrypted or cryptographically linked to the supplied NSO/NPDM during that review. It reports no demonstrated out-of-bounds write, crash, vulnerability, or exploitability. HOS version attribution and physical tag ingress remain unresolved.

## NHCR runtime and validation results

The host-only runtime is under runtime/horizon-compat/. It uses project-local Unicorn 2.1.4 and implements bounded AArch64 execution, guest memory checks, deterministic fault injection, modeled callback dispatch, NRO mapping/relocation, conservative cross-module linking, and deterministic JSON traces.

The selected HOS 23.0.0 and 23.5.0 core_3 NRO sets map and relocate locally. Their extracted WebKit ELF .text dumps are byte-identical to NRO code bytes beginning at file offset 0x80. The local linker matches only unique, type-compatible local exports:

- HOS 23.0.0: 1,104 WebKit function imports linked from local NetFront modules; 123 functions and 14 untyped/ambiguous imports remain.
- HOS 23.5.0: 1,107 linked; 123 functions and 14 untyped/ambiguous imports remain.
- Three function imports appear only in the 23.5.0 set: wkcI18NRestoreEncodeStatePeer, wkcI18NSaveEncodeStatePeer, and wkc_curl_global_trace.
- Every module remains execution_ready=false. The harness deliberately refuses normal target invocation.

The loader’s earlier count treated all JUMP_SLOT relocations, including defined module-local entries, as unresolved imports. The corrected single-image counts are 1,227 undefined function imports for 23.0.0 and 1,230 for 23.5.0. The report and machine-readable outputs now use the corrected counts.

Validation run locally: make check, make test (nine tests), make info, make demo, both target module-set loads, and NRO/ELF text checks. Synthetic outcomes describe only the authored fixture; no Nintendo firmware instruction, Horizon service, page, TLS connection, console, or compatible emulator runtime was executed. prod.keys was not read or copied for this work.

## Cross-report corrections and evidence limits

1. The WC01 priority report improves the static XPath binding trail relative to earlier “binding edge missing” wording. Document.evaluate association remains inferred; other evaluator descriptors/callbacks are statically mapped. Runtime registration/page invocation is still unknown.
2. D3’s “23.5 artifacts not present” describes its checked files. The present local workspace now contains and hashes the 23.5.0 JSON and core_3 oss_wkc NRO; the setter bytes match across versions. This does not resolve any TLS runtime question.
3. D4 supplies summary statements about desktop tests without the underlying fixture or outputs. Those statements must not be presented as firmware tests.
4. D5’s matching NCA hash in version-labeled folders does not prove that the NSO came from either NCA or that the bytes are an authenticated, version-unique implementation.
5. The static WebCore allocation behavior and the certificate callback/argument anomalies are candidate defects or inconsistencies, not confirmed vulnerabilities. They have no reproduced security impact.

## Remaining evidence gaps and next priorities

1. Obtain a reviewed Switch-compatible execution environment and exact build-matched artifacts if available; independently verify the signed container/provenance chain.
2. For WC-01, establish the binding registration and page-controlled input path, initialized notifier callback/termination state, and a controlled allocation-failure result. Do not induce uncontrolled OOM on a physical Switch.
3. For certBlocklist, recover command-7 semantics and exact FSP open/read calls, resource ownership/error cleanup, parser input contracts, live import binding, and table insertion result.
4. For TLS, observe callback entry registers, chain element, return value, and final handshake result using benign certificates in a controlled compatible runtime. Do not claim wildcard serial semantics or a bypass from static ABI evidence alone.
5. For CRLs, trace actual retail callers through parsing, store insertion, verification flags, and a controlled chain fixture. Desktop OpenSSL tests are not Nintendo runtime evidence.
6. For D5, verify artifact provenance and trace physical-tag input through the complete service and object-lifetime path; no destructive or uncontrolled console test.
7. For D4, obtain the source report, test fixture, expected/observed output, and exact commands before citing the reported desktop test count as reproducible.
8. Keep all conclusions scoped to the analyzed HOS 23.0.0/23.5.0-labeled artifacts. HOS 23.0.1 remains a separate unverified target.

## Source reports

- [WC01 priority follow-up](inputs/WC01_PRIORITY_RESULT_2026-12-09_v2.md)
- [D2 WC-01 reachability](inputs/D2_Research_Report.md)
- [CertBlocklist resource-loading evidence](inputs/certblocklist-resource-loading-evidence.md)
- [D3 CertBlocklist/TLS assessment](inputs/D3_CertBlocklist_TLS_Assessment.md)
- [D4 supplied status note](inputs/D4_STATUS_NOTE.md)
- [D5 NFC/NFP review](inputs/D5_Research_Report.md)
- [Input/archive manifest](inputs/INPUT_MANIFEST.md)

Supporting runtime evidence: NHCR-02_RUNTIME_REPORT.md, results/TARGET_MODULE_LOAD_VALIDATION.md, results/TARGET_MODULE_SET_LINK_VALIDATION.md, and results/netfront_core3_*_link.json under runtime/horizon-compat/.
