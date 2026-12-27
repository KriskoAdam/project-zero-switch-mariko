> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial stored issuer-only; both versions text route, DER is separate export.

# Project Zero — Consolidated Security Research Report

**Consolidated:** 9 December 2026
**Primary scope:** Nintendo Switch HOS 23.0.0 and 23.5.0 BrowserDll / NetFront and systemWeb/openWeb; bounded HOS 23.0.1 openWeb and system-service review
**Evidence source:** user-provided team report package `reports 9:12.zip` (SHA-256 `18b0beaab1e3f3cb2195ee7e2b57aa333d6265251bb271f8415c654131a5fe15`) plus existing repository work products

> **Overall result: no reproducible vulnerability, exploit chain, or software-only jailbreak is confirmed.** This report consolidates static findings and bounded artifact reviews. Conditional defects and anomalies are explicitly separated from demonstrated security impact. Retail runtime behavior remains untested wherever noted.

## 1. Executive assessment

The strongest current findings are implementation facts and research leads, not confirmed vulnerabilities:

> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

1. **BrowserDll certificate registration differs materially by release.** Static evidence indicates the 23.5.0 systemWeb JSON worker supplies issuer and serial string pointers to a string-based registration API; the empty serial fallback used by the `serial:null` branch is rejected before insertion. In 23.0.0, the observed JSON call shape appears incompatible with the thunk’s pointer-plus-length/DER path. This strongly suggests different registration outcomes, but registration execution and TLS outcomes were not observed. The verifier callback address in both builds points into the apparent checker body; its runtime meaning is unresolved.
2. **WebCore allocation-failure handling contains a confirmed conditional static defect in 23.5.0 core_3.** Fourteen reviewed functions can continue to use an allocation result after a notifier that may return. Page-controlled reachability, actual callback/termination state, practical memory pressure, and runtime outcome have not been established. This is not a demonstrated exploit or a 23.0.1 finding.
3. **CRL APIs and trust-store setup are present, but enforcement is not demonstrated.** The explicit verification-flag mask observed in both versions does not set `CRL_CHECK` or `CRL_CHECK_ALL`; no examined call chain connects registered CRL bytes to an X509_CRL object/store. A static argument-flow anomaly remains unresolved.
4. **Network/TLS and IPC surfaces are mapped only in part.** Direct imports and selected peer definitions exist; the full request-to-verification path and most applet command call frames are unresolved. `fsp-srv`, `ldr:ro`, and other NPDM ACL entries prove authorization metadata, not actual acquisition or operation.
5. **Peer_WKC callbacks use copied function tables and global callback slots.** Static wrapper behavior and teardown fragments were recovered, but provider identity, retained pointer lifetime, callback ordering, and runtime cleanup are unknown.
6. **The bounded 23.0.1 system review found no concrete bug** in the examined openWeb memory-mapping routines, NFC record construction, BTM, NIM, or available filesystem/kernel evidence. Several input-provenance boundaries remain open.

No report in the supplied package demonstrates arbitrary code execution, sandbox escape, privilege escalation, certificate bypass, or homebrew execution from a stock Mariko device.

## 2. Scope, evidence rules, and provenance

### Firmware/build scope

- BrowserDll, WebKit/Peer_WKC and systemWeb/openWeb comparisons: artifacts labeled HOS 23.0.0 and 23.5.0.
- HOS 23.0.1: separate owner-reported target and bounded system audit. The 23.0.1 openWeb Program NCA is reported byte-identical to the analyzed 23.0.0 Program NCA; this does **not** make every 23.0.0 BrowserDll result a verified 23.0.1 result.
- The physical console's exact SoC identity and installed executable hashes are not independently attested.

### Evidence labels

- **Confirmed static:** directly represented by the examined artifact bytes, disassembly, symbol/relocation records, or documented test results.
- **Inference:** interpretation consistent with static evidence but not observed in the target runtime.
- **Not tested / unresolved:** the relevant retail/emulated execution, caller, provenance, or state was unavailable.
- Public reverse-engineering references are supporting context, not primary evidence of Nintendo runtime behavior.

### Artifact provenance

The C1 provenance report records ZIP CRC and SHA-256 integrity checks for supplied BrowserDll and OpenWeb archives, matching member hashes, reproducible decompression, and matching internal `buildinfo.dat` fields. The 23.0.0 pair reports revision 55481, NX64 Release, NetFront 0.31.2 / 3.31.11; the 23.5.0 pair reports revision 56238, NX64 Release, NetFront 0.31.5 / 3.31.18. This supports internal release-label consistency. It does not prove Nintendo signature authenticity, cryptographic mapping to a signed NCA/CNMT, or installation on the physical console.

No key material is included in this report. Scripts contained in the supplied ZIP were treated as research artifacts and were not executed as part of this consolidation. The accompanying instruction-like evidence text was treated as evidence content, not as a new task.

## 3. Consolidated findings

### 3.1 C1 — Artifact provenance and build match

**Result:** Archive identity and internal build consistency are supported; publisher authenticity and console attribution are not.

- BrowserDll archives labeled 23.0.0 and 23.5.0 contain 1,574 entries each and pass ZIP CRC checks. Their archive SHA-256 values are recorded in the source C1 report.
- Selected compressed WebKit/peer artifacts match earlier records; independent LZ4 decoding reproduces recorded NRO hashes.
- BrowserDll and OpenWeb `buildinfo.dat` fields match within each release label.
- Third-party title metadata is a version-scope cross-check only. It cannot establish the exact bytes installed on the reported 23.0.1 console.

**Security conclusion:** Provenance checks make the static comparisons more reproducible; they do not upgrade the artifacts to authenticated Nintendo firmware.

### 3.2 C2 — XMLSerializer reachability and bounded stack arithmetic

**Scope:** `webkit_wkc` core_3 for 23.0.0 and 23.5.0; corresponding supplied OpenWeb/systemWeb NPDM metadata.

- A `serializeToString` method record is associated with `XMLSerializer` in both examined core_3 builds. Static direct-call edges reach `MarkupAccumulator::serializeNodesWithNamespaces` and its recursive path.
- The per-level local frame is reported as 144 bytes. Supplied NPDMs declare a 64 KiB initial main-thread stack. Calculated frame-only contributions are 9,216 bytes at 64 nested levels and 18,432 bytes at 128 levels.
- This arithmetic does not establish available stack at entry, whether the method runs on that thread, a maximum accepted depth, or an observed crash. The core_0 equivalent binding was not found by the scoped descriptor scan; that is not proof no alternate binding exists.

**Conclusion:** A page-facing serializer path is statically supported, but no runtime depth limit or denial-of-service outcome is demonstrated. Do not treat the estimate as a safe/unsafe measured threshold.

### 3.3 C3 — WC-01 XPath and serializer allocation failure

**Scope:** 23.5.0 `webkit_wkc` core_3, with partial comparison to 23.0.0.

- Fourteen 23.5.0 functions have a checked allocation followed by `wkcMemoryNotifyNoMemoryPeer`; if the notifier returns, the original allocation pointer is used without a second null check. XPath evaluation functions include `XPath::evaluatePredicate` at NRO `0x19dbe9c` (allocation size `0x38`), called in the recovered `LocationPath::evaluate` → `Step::evaluate` → predicate path. The serializer site is `MarkupAccumulator::serializeNodesWithNamespaces` at NRO `0x593f0c`, with recursive call NRO `0x594394`.
- In peer core_3 23.5.0, notifier NRO `0xc2bc` can return when the force-termination flag is clear and the callback slot is null; if a configured callback returns, the caller also resumes. The callback slot starts zero in BSS, but its final retail value is unknown. Recovered force-flag set/clear callsites do not establish its value at any affected allocation.
- The allocator control-flow graph includes a null-return route. No controlled Nintendo-compatible allocator-failure harness was available.
- JavaScript binding-to-XPath evaluator dispatch and serializer binding-to-wrapper reachability remain incomplete. The corresponding 23.0.0 function mapping and any regression are not established.

**Classification:** Confirmed conditional static defect; practical exploitability and even page-controlled reachability to each affected allocation are not established. Runtime status: **NOT TESTED**. No crash, persistent denial of service, code execution, or Mariko 23.0.1 finding is claimed.

### 3.4 C4 — Certificate blocklist registration and callback

**Registration path (static):** systemWeb startup reaches a worker; in 23.5.0 the reported worker is `main_text.elf:0x7f6a08`. It supplies issuer and serial values to `WKCWebKitSSLRegisterBlackCert`, whose thunk is WebKit NRO `0x1a99404` / ELF VMA `0x1a99384`; the thunk rearranges arguments (`x2=x1`, `x1=x0`) and tail-calls the internal string registration routine at NRO `0x193ee84` / ELF VMA `0x193ee04` with a context in `x0`.

- **23.5.0 `serial:null`:** the worker’s tag-1 branch at `main_text.elf:0x7f6b6c` supplies an empty NUL-terminated string pointer (`0x920775`). The internal routine checks `strlen(serial)` and rejects length below one before serial allocation/insertion. Thus, if the branch represents JSON null as inferred and is reached, it does not register an issuer-wide wildcard through this string API. Parser tag semantics and retail execution remain unverified.
- **23.0.0:** the observed JSON worker passes issuer/serial-like pointers, but the import thunk at NRO `0x1a972d8` moves the second argument into `w2` and routes to a DER-oriented target at ELF VMA `0x193e4c4`, which uses `d2i_X509` pointer-plus-length handling. This is an apparent static ABI mismatch. The callsite checks a result and has an error path. Its actual runtime result and table state are **NOT TESTED**; do not infer the effective blocklist behavior from 23.5.0.
- The separate ByDER registration API calls `d2i_X509`; in 23.5.0 the JSON string registration path does not.
- The registered table is described by the static report as storing issuer text and decoded serial bytes. A checker appears to compare a current X509 certificate's issuer-derived text and serial against entries. Exact canonicalization, chain iteration, cross-sign behavior, and final TLS action remain unresolved.
- In both versions, `SSL_CTX_set_verify` receives a callback address inside the apparent certificate checker body (23.0.0 `0x1940010`, 23.5.0 `0x1940ffc`), at the instruction calling `X509_get_issuer_name`, rather than the visible routine entry. This is a confirmed address relationship in disassembly, but the callback ABI/runtime consequence is unknown.

**Conclusion:** No issuer-wide null wildcard, TLS bypass, or successful blocklist enforcement is established. Static registration path and anomalies merit controlled runtime validation; no compatible target runtime or benign certificate-chain test was available.

### 3.5 CRL registration, trust store, and enforcement

- `WKCWebKitSSLRegisterCRL(const char*, int)` wrappers statically resolve through `DT_JMPREL` to `wkcSSLRegisterCRLPeer` in both builds. Peer NRO export `0xd594` rejects null/uninitialized registry states and lengths under `0x2e` (46), then uses the shared registration helper. Unregister (`0xd5ec`) removes a matching list node and frees its owned allocation; delete-all (`0xd6b0`) frees the list. These establish API/storage behavior, not parsing or TLS use.
- The observed `X509_VERIFY_PARAM_set_flags` callsites form a mask from preference bytes shifted into bits 24 and 25 (23.0 ELF VMA `0x193c0c4–0x193c0e0`; 23.5 `0x193d054–0x193d070`). That explicit mask does not include `0x4` (`CRL_CHECK`) or `0x8` (`CRL_CHECK_ALL`). No other setter of these flags was found in the examined WebKit images. Final runtime flags/defaults/other mutation are unknown.
- Trust-store setup adds root certificates with `X509_STORE_add_cert`. The visible `cacerts.pem` loop processes certificate fields and does not visibly add CRL fields or call a CRL-store insertion routine.
- Conventional CRL decode/store APIs were not present in the examined WebKit dynamic imports. Internal, indirect, or `oss_wkc`-local behavior is not excluded by that absence.
- No retail `systemWeb`/`openWeb` caller of public CRL registration was identified. A `wkcOsslCRLIsRegistPeer` callsite has suspicious static register state after a cURL option call (23.0 ELF `0x193bd3c`; 23.5 `0x193cccc`); the exact executed arguments and branch are untested.
- Release strings indicate OpenSSL 3.5.7 in the 23.0.0 `oss_wkc` and 3.5.9 in 23.5.0. Upstream notes report a relative-CRLDP excessive-allocation fix in 3.5.9 (CVE-2026-35189). Reachability, exact source equivalence, and Nintendo exposure are not demonstrated; this is a conditional review lead, not a confirmed firmware vulnerability.

**Conclusion:** The available static evidence does not establish that registered CRLs are parsed, inserted into X509_STORE, or enforced for leaf/full chains. Desktop OpenSSL behavior is not substituted for target evidence.

### 3.6 X2 — Network and TLS call graph

**Scope:** WebKit and peer NROs labelled 23.0.0/23.5.0, `core_0` and `core_3`; static AArch64 call/relocation analysis.

- Direct WebKit calls to selected network/TLS imports were counted: 270 for each core_0 build; 368 for 23.0.0 core_3 and 373 for 23.5.0 core_3. These are callsites, not executed requests.
- Same-name crosswalks connect selected WebKit imports with peer functions, but do not prove the retail process resolves to those peer builds. Examined peer exports do not identify a same-name cURL provider.
- `wkcNetPrefetchDNSPeer` is a single `ret` in the supplied peer artifacts. `peer_wkc::wkcNetGetAddrInfo` and `wkcNetGetHostByNamePeer` directly call `nn::socket` imports, but a full BrowserDll resolver path is not established.
- TLS API calls and stored-result accessors are present; no complete request → DNS/socket → TLS verify → response path, verification decision, or callback order was recovered. Indirect/vtable calls remain possible and were not assigned invented targets.

**Conclusion:** Useful boundary map, not evidence of runtime TLS enforcement or a network vulnerability.

### 3.7 X3 — systemWeb/openWeb IPC semantics

- NPDM ACLs in all four applet artifacts list `fsp-srv`, `ldr:ro`, `nifm:s`, and `ns:vm`; systemWeb uses `ns:sweb`, openWeb uses `ns:web`. The selected service entries do not show a 23.0.0→23.5.0 ACL change.
- Targeted AArch64 string references locate `fsp-srv`, `ldr:ro`, `nifm:s`, and `set:sys` in all four applet text wrappers. These references alone do not prove service acquisition.
- Strongest local call path: systemWeb 23.0.0 at `0x1d0adc–0x1d0b14` loads `fsp-srv`, passes an output slot/service name to helper `0x62a120`, checks acquisition result, then reaches a generic IPC marshalling wrapper at `0x628960` and checks its result. The report partially identifies command 7 and an output object, but does not recover the complete request frame/semantics. Similar full frames were not decoded for openWeb or 23.5.0.
- Other service-specific acquisition/command paths, request/response layouts, and result semantics remain unresolved. Public Switchbrew command contracts are references, not proof of local invocation. No physical-console IPC was sent; runtime acquisition is **NOT TESTED**.

**Conclusion:** ACL membership must not be presented as runtime use or a vulnerable interface. The systemWeb 23.0.0 filesystem path is partial executable evidence; exact mount/resource-loading behavior remains open.

### 3.8 X4 — Peer_WKC callback and buffer lifecycle

- `core_0` file callback setter/getter at NRO `0xfcf0` / `0xfd10` copies `0x100` bytes into static storage. `core_3` setter/getter at `0xad10` / `0xad28` copies `0x138` bytes. The table source is copied; pointer fields inside it are not deep-copied.
- Network setters store callback pointers in global slots (core_0 `0x13910/0x13920`; core_3 `0xf208/0xf218`). Invocation callers, registration timing, locking, clearing, and provider lifetime were not recovered. No evidence shows web content controls these callback pointers.
- Core_3 file wrappers visibly return `-1` for missing callback slots; checked core_0 stubs branch through slots without an equivalent visible guard. Core_0 file finalization traverses a 1,024-entry file-record region; core_3 file finalization stubs return. Core_3 network finalization closes/resets 32 descriptor entries. These are limited cleanup observations, not proof all provider resources are released.
- X4's focused static test reports 22 assertions passed. They validate recorded symbol/disassembly evidence only; no firmware emulator, callback-lifetime harness, or retail behavior was tested.

**Conclusion:** Static adapter/table structure is established, but no use-after-free or callback-lifecycle defect is demonstrated.

### 3.9 Bounded HOS 23.0.1 system audit and overlooked surfaces

**openWeb memory mapping:** The 23.0.1 Program NCA is reported byte-identical to analyzed 23.0.0; 23.5.0 is a distinct build. Static calls to SVC `0x48`/`0x49` (Map/UnmapPhysicalMemoryUnsafe) and transfer-memory SVCs are present. Reviewed routines use internal helper-provided addresses, size classes, result checks, and cleanup. The direct cross-process SVC hypothesis is not supported by the reviewed allowlist. Page/input reachability, kernel behavior, arguments/results, and physical-device policy are **NOT TESTED**. Capability presence is not a defect.

**NFC/NFP:** A record builder at NSO offset `0x5d980` allocates `0x7e` bytes and writes fixed fields through offset `0x76`, ending at the allocation boundary. The arithmetic observed is not an overflow. The source object producer, its bounds, attacker-controlled provenance, and malformed tag flow are unresolved; runtime is **NOT TESTED**.

**Bluetooth Manager:** The reviewed BTM Program NCA is byte-identical across supplied 23.0.0, 23.0.1, and 23.5.0 collections. BLE and IPC handlers are identified, but no concrete attacker-controlled parser-to-unsafe-sink path or memory defect was confirmed; runtime is **NOT TESTED**.

**NIM/update metadata:** A `.cnmt`-related parser path and a loop bounded by `0x3f` were found. A bounded index check alone is not a flaw. Retail caller/payload provenance and unsafe sink are unresolved; runtime is **NOT TESTED**.

**Filesystem/kernel:** The available extracted collection did not include comparable `fs` Program NCA, KIP, kernel image, or Package2 artifacts. This area was not audited; it is not a negative security finding.

## 4. Version comparison matrix

| Area | HOS 23.0.0 | HOS 23.5.0 | Established delta / caveat |
|---|---|---|---|
| Build metadata | revision 55481; NetFront 0.31.2 / 3.31.11 | revision 56238; NetFront 0.31.5 / 3.31.18 | Internal release pair matches; authenticity not established |
> **Superseded 2026-12-27 — see correction note at top; the following original paragraph is retained for history and no longer stands.**

| CertBlocklist JSON registration | Pointer/length DER route appears mismatched with worker pointer arguments | String issuer/serial route; empty serial rejected | Static implementation differs; retail registration/TLS behavior NOT TESTED |
| Verify callback address | `0x1940010` points inside apparent checker | `0x1940ffc` points inside apparent checker | Same anomaly class; runtime meaning unknown |
| CRL verification flags | Explicit observed mask excludes bits 0x4/0x8 | Same | No demonstrated CRL enforcement; other state mutation unexcluded |
| XPath allocation defect | Null-return infrastructure present; affected-function equivalence unresolved | 14 affected paths identified | No claim of regression or 23.0.1 impact |
| X2 WebKit network/TLS calls | 270 core_0; 368 core_3 | 270 core_0; 373 core_3 | Counts only; not semantic/runtime comparison |
| X3 selected NPDM services | ACL entries present | Same selected entries; ns service names differ by applet | No proven command behavior except partial systemWeb 23.0.0 fsp path |
| X4 callback table sizes | core_0 0x100; core_3 0x138 | Same sizes and selected behavior | Core_0 text/writable data identical except metadata; core_3 raw differences do not establish semantics |
| openWeb memory SVC | Mapping paths identified | Corresponding shifted paths | No demonstrated defect; 23.0.1 Program NCA equals 23.0.0 artifact |

## 5. Security disposition

| Candidate | Status | Missing evidence to establish impact |
|---|---|---|
| WC-01 allocation failure | Confirmed conditional static null-use defect (23.5.0 core_3) | Page-facing reachability to affected sink; actual notifier/callback/termination state; controlled target allocator-failure outcome; practical trigger |
| CertBlocklist behavior | Static implementation anomalies and likely 23.0/23.5 semantic divergence | Parser tag proof, retail worker execution, correct callback entry/ABI, controlled benign chain registration and final TLS results |
| CRL registration/enforcement | API and list handling static; enforcement unproven | Actual retail caller, byte format/parser, CRL object/store insertion, effective flags, controlled target chain outcome |
| XMLSerializer stack | Binding/call edge and arithmetic confirmed | Runtime-selected core, actual thread/free stack, nesting guard/limit, controlled outcome |
| IPC/service use | ACL and selected references; one partial local fsp call path | Remaining command frames, trusted caller provenance, runtime behavior |
| Peer callbacks | Table copying/slot dispatch and some cleanup static | Provider registration, argument ownership beyond calls, concurrency/cancellation/teardown observation |
| openWeb mapping SVCs | Native calls and checks identified | Attacker-controlled call chain, kernel implementation/policy, runtime memory effect |
| NFC/BTM/NIM/filesystem | Bounded leads; no confirmed defect | Input producer and attacker reachability to unsafe operation; missing filesystem/kernel binaries |

**No confirmed vulnerability.** The conditional WC-01 null-use pattern is the strongest concrete defect-like static result, but the required reachability and runtime conditions are not proven. It must not be presented as exploitable. No Mariko 23.0.1 vulnerability or jailbreak is established by these artifacts.

## 6. Reproduction and test boundaries

- The C2 package describes a script that verifies hashes/CRC and recomputes stack arithmetic; its report distinguishes those static checks from runtime depth measurement.
- C3 reports five local static-evidence tests passed; they test report/disassembly evidence, not Nintendo execution.
- X4 reports 22 static assertions passed; they test symbol/offset/table-size statements, not pointer lifetime.
- Other test results are report-specific and not rerun in this consolidation. Host OpenSSL, synthetic fixtures, and static scripts do not substitute for Nintendo runtime behavior.
- No physical-console OOM, unreviewed IPC command, external endpoint attack, or firmware execution was performed as part of this consolidation.

## 7. Source reports and supporting evidence

The supplied ZIP remains the authoritative source bundle for its original detail and machine-readable evidence. It contains these narrative reports: C1 artifact provenance/build match; C2 XMLSerializer stack/reachability; C3 WC-01 allocation-failure analysis; C4 CertBlocklist registration/callback; X2 network/TLS call graph; X3 systemWeb/openWeb IPC; X4 Peer_WKC callback lifecycle; final CRL analysis; bounded 23.0.1 Mariko system audit; overlooked attack-surface audit; and targeted SVC audit. It also contains CSV/JSON datasets and Python analysis scripts. The scripts were not executed for this consolidation.

Existing repository artifacts [`x3.md`](x3.md), [`X4.md`](X4.md), [`MARIKO_SECURITY_AUDIT_23_0_1.md`](MARIKO_SECURITY_AUDIT_23_0_1.md), [`OVERLOOKED_ATTACK_SURFACE_AUDIT.md`](OVERLOOKED_ATTACK_SURFACE_AUDIT.md), and [`codex-audit-report.md`](codex-audit-report.md) provide supporting detail. Keep raw research outputs and input artifacts separate from this consolidated narrative.

## 8. Open questions and recommended next evidence

1. In a compatible, controlled Horizon runtime, capture the systemWeb registration worker's actual arguments and return values for a valid issuer/serial record and a null serial in each build.
2. Resolve and observe the actual callback entry address/register contract; then run a benign, controlled certificate hierarchy and record which chain elements reach the checker and the final TLS result.
3. Recover the exact retail-loaded WebKit/peer module pair and runtime dynamic resolution for cURL, SSL, and peer callbacks.
4. Validate effective X509 verification flags and prove or disprove CRL parsing/store insertion from registered bytes.
5. For WC-01, map JavaScript bindings to affected XPath/serializer allocations, establish final notifier state, and use only a controlled allocator-failure harness. Do not test by inducing uncontrolled OOM on a physical console.
6. Complete applet-specific IPC request frames for `fsp-srv`/`ldr:ro` and identify the origin/bounds of values reaching memory-mapping and filesystem paths.
7. Obtain comparable signed/verified filesystem and kernel artifacts before making claims about the Horizon filesystem boundary.

## 9. Limitations

This is a consolidated review of supplied reports, not a fresh exhaustive system audit. Artifacts may be mislabeled or modified despite internal consistency checks. Stripped binaries, indirect calls, missing matching runtime, absent kernel artifacts, and unverified signatures limit conclusions. Negative results mean only that the bounded searches did not establish the behavior; they do not prove absence.
