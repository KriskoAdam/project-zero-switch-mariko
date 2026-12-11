# Phase 12 — Web Applet Findings Reconciliation

**Prepared:** 2026-12-11  
**Purpose:** Reconcile the `FINDINGS.md` supplied in `bt reports.zip` with the project's retained Phase 12 captures and canonical `RESEARCH_SUMMARY.md`. Although bundled with Bluetooth reports, this file describes the Wi-Fi Web Auth applet / WC-01 probe and is not Bluetooth evidence.  
**Verdict:** no exploit, native bridge invocation, or vulnerability is established by these observations. Several detailed results below are **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** because the cited raw lab log and probe sources were not present in the archive or checked repository.

## Provenance and privacy treatment

- Source archive: `bt reports.zip`, SHA-256 `b98aa7ed16082615111ae9a478d550525c4241356c0f65e42bdc036a830f5244`.
- Source member: `bt reports/FINDINGS.md`, 17,091 bytes, SHA-256 `f234cc3455d8f082e04605d0f4e4cfd13c68f79a1f1bd30153f566c5be2c7fa5`.
- The document describes itself as a 2026-12-11 local web-applet lab report and cites `wc01_lab.log` plus several probe scripts. Those raw log/script members were not present in the supplied archive; no checksum or test output for them was supplied. Consequently, its claims remain source-reported here.
- The source contains private lab/console IP addresses. They have been omitted from this repository copy. No network identifiers were needed to interpret the applet observations.
- The project already retains `tools/phase12-web-runtime/results/phase12_web_results.jsonl`, which is a separate, earlier capture set. It reports `NF/6.0.3.31.11` and `NintendoBrowser/5.1.0.55481`, while the supplied `FINDINGS.md` reports `NF/6.0.3.31.19` and `NintendoBrowser/5.1.0.56242`. Treat these as distinct source records/runs unless their provenance is reconciled; do not silently substitute one for the other. The UA strings identify reported applet builds, not an authenticated HOS version or console model.

## New observations from the supplied report

The table summarizes potentially useful points not fully represented in the prior canonical summary. “Source-reported” means that the supplied Markdown asserts a measured outcome, but this pass did not have the corresponding raw trace to reproduce it.

| Observation | Evidence status | Safe interpretation |
|---|---|---|
| `navigator.maxTouchPoints` reportedly returned `0` while touch events were observed; pointer events reportedly used `pointerType: "mouse"`. | **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** | Possible API/event-model mismatch worth checking with a retained event log. Not a vulnerability or evidence of unsafe input handling. |
| `indexedDB` reportedly existed as an object, but `indexedDB.open()` threw a TypeError involving a null `open` member. | **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** | A partially exposed API is a compatibility observation. It does not show attacker-controlled state corruption or native reachability. |
| The report says `performance.now()` advanced in 1 ms increments. | **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** | If reproduced, this indicates coarse timer granularity for that page/run. The report's further suggestion that JIT was disabled was explicitly inconclusive and remains **HYPOTHESIS**. |
| `crypto.subtle` was absent while the page was served over HTTP and `isSecureContext` was false. | **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** | The reported test did not test HTTPS certificate validation or a secure context; it cannot establish TLS behavior. |
| A bounded five-expression XPath probe reportedly completed normally, including `document.evaluate` and `XPathEvaluator` examples. | **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** | Normal completion of those expressions does not show that the WC-01 `evaluatePredicate` allocation-failure path was reached. It does not refute WC-01. |
| `data:` / `blob:` / `about:blank` frame or resource loads reportedly succeeded in selected cases; `file:`/`ftp:` did not. | **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** | Narrow scheme-handling behavior only. No local file access, origin bypass, or sandbox escape is established. |
| The report describes ordinary `localStorage` / `sessionStorage`, Fetch/XHR, WebSocket, and gamepad/touch activity in its applet session. | **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** | This is bounded functionality evidence, not proof of unrestricted network destinations, native bridges, or privileged APIs. |
| A CSS feature battery reportedly included positive and negative results (including `:has`, `@scope`, and several absent features). | **SUPPLIED_REPORT / NOT INDEPENDENTLY VERIFIED** | Feature fingerprint only; exact test source/log absent, and it has no direct security conclusion. |

## Comparison with retained project captures

The checked-in raw JSONL captures document a different, narrower Phase 12 run. They report the Switch-labeled applet UA `NF/6.0.3.31.11` / `NintendoBrowser/5.1.0.55481`, successful DOM events, Fetch/XHR HTTP 200, successful local WebSocket echo, `WebAssembly` as `undefined`, and passive bridge-name results for named globals. They explicitly state that HTTPS/TLS certificate validation was not tested. See `tools/phase12-web-runtime/results/phase12_web_results.jsonl` and the Phase 12 entries in `RESEARCH_SUMMARY.md`.

The newer-looking UA and additional API/CSS/storage/XPath findings in the supplied document are **not present in those JSONL captures**. Without its cited `wc01_lab.log` and probe scripts, this review cannot confirm the exact values, reproduce the tests, link the run to the same console, or establish which HOS release it used.

## Security assessment

- The reported API discrepancies (touch metadata, IndexedDB, CSS, timer resolution) are not defects by themselves. A concrete unsafe operation, attacker-controlled input path, and reproducible security impact are missing.
- The supplied XPath tests do not test controlled allocator failure, notifier/callback state, or force-termination state. The WC-01 status remains **CLOSED — NOT TESTED / BLOCKER** under the current project record.
- `crypto.subtle` absence under an HTTP, non-secure context is not evidence that HTTPS certificate verification is disabled or broken.
- The supplied document's network-probe interpretation is not used to claim an unrestricted network path; the raw requests/capture and server logs needed to assess it were absent.
- No result in this file establishes Mariko/T210B01, a firmware version, native code execution, sandbox escape, or a software-only jailbreak.

## What would strengthen the record

1. Provide the cited `wc01_lab.log` and probe sources (with local IPs and secrets removed), including their hashes and timestamps.
2. Re-run a benign subset on an identified applet/build and retain structured output for `maxTouchPoints`/event types, IndexedDB exception details, timer deltas, and bounded XPath expressions.
3. Keep any WC-01 allocation-failure test separate, controlled, and non-OOM on a physical console. Record the actual target-compatible notifier/callback/termination state; do not infer it from normal XPath completion.

**Final disposition:** retain the supplied report as a sanitized source-reported addendum. Promote no unverified detail to a confirmed project finding until its raw evidence is available and reviewed.
