> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# WC-01 Priority Follow-up — XPath Link and Synthetic Harness

**Date:** 9 December 2026
**Scope:** Static review of the supplied HOS 23.5.0 `webkit_wkc` core_3 artifact and a small deterministic model. HOS 23.0.1 and a retail Switch were not verified.
**Verdict:** **NOT TESTED — BLOCKER (retail runtime equivalence and notifier state)**
**Security status:** **NO JAILBREAK DEMONSTRATED.**

This follow-up supersedes the earlier statement that the XPath binding edge was wholly missing. It does not resolve the runtime limitations.

## 1. XPath binding and call path

| Link | Status | Static evidence and limit |
|---|---|---|
| `Document.evaluate` method record | **INFERRED** | Record `0x1f9b788` names `evaluate` and points to callback `0x74eeb4`. It sits beside `createExpression` and `createNSResolver` in a DOM method group. The row has no explicit interface name, so assignment to the active `Document` object remains an interpretation of the table layout. |
| `XPathEvaluator.evaluate` method record | **CONFIRMED STATIC** | Record `0x2022590` has method flags `0x100` and callback `0xb7ea18`; the adjacent interface-name record at `0x20225b0` names `XPathEvaluator`, and constructor descriptor `0x1fa83f8` names the same interface. This is compiled binding metadata, not proof of retail registration. |
| `XPathExpression.evaluate` method record | **CONFIRMED STATIC** | Record `0x20228b8` has method flags `0x100` and callback `0xb7fe6c`; the adjacent interface-name record at `0x20228d8` names `XPathExpression`. |
| `Document` / `XPathEvaluator` callbacks → evaluator and parser | **CONFIRMED STATIC** | `0xb7ea18` calls `0x19cf514` at `0xb7ec8c`. `0x74eeb4` calls `0x4888fc` at `0x74f128`; `0x4888fc` is a helper whose epilogue tail-branches to `0x19cf514` at `0x4889e4`. `0x19cf514` calls `0x19cf63c`; that routine calls `0x19d88f8`, which calls parser routine `0x19d50b8`. |
| `XPathExpression.evaluate` callback → evaluator | **CONFIRMED STATIC** | Callback `0xb7fe6c` calls `0x19cf704` at `0xb80038`, the same evaluation routine reached after expression compilation in the `0x19cf514` path. |
| Parsed expression → virtual evaluation slot | **CONFIRMED STATIC / exact input not executed** | `0x19cf704` loads the expression vtable slot at `+0x10` and calls CFI branch thunk `0x10fc`. Parser code at `0x19d5b60` constructs a node with vtable address point `0x20e5bd8`; slot `0x20e5be8` (`+0x10`) contains `0x19d9c88`, mapped as `XPath::LocationPath::evaluate`. The binary therefore contains the parser node form and dispatch target. No page was run to validate a particular XPath string through it. |
| `LocationPath::evaluate` → `Step::evaluate` → `evaluatePredicate` | **CONFIRMED STATIC** | Direct calls at `0x19da028` and `0x19dcefc` lead to `0x19dcdc4` and `0x19dbe9c`, respectively. |
| `evaluatePredicate` failed allocation → notifier → original pointer use | **CONFIRMED STATIC, CONDITIONAL** | At `0x19dbf58–0x19dbf7c`, the function requests `0x38` bytes, preserves the result in `x19`, calls the previously identified no-memory helper if it is null, then passes the same `x19` to `0x19da7c8` without a second null check. That callee immediately stores through `x0`. The unsafe use depends on the notifier returning. |

The exact string `evaluate` has three method records in this image; the three entries above account for them. Addresses use the established NRO file-offset convention. The reviewed 23.5.0 core_3 NRO SHA-256 is `fb7d856a36a3958ed11b6d64995922895490df34c9da7254a4ddd1e586b13892`.

This traces a static route to the named `evaluatePredicate` allocation in the 23.5.0 image. It does not individually map every other affected XPath `Fun*::evaluate` allocation from a page expression; those per-function routes remain **NOT TESTED**. The 23.0.0 counterpart mapping and 23.0.1 equivalence remain unestablished.

## 2. Synthetic harness

The companion `wc01_synthetic_harness.py` injects a deterministic failure into a model of the `0x38` allocation. It does not allocate real memory, load Nintendo code, dereference a null pointer, or require a console. It detects a would-be null use and reports a simulated result.

| Scenario | Model result |
|---|---|
| Allocation succeeds | Clean modeled use |
| Allocation fails; flag clear; callback slot null | Notifier returns; unchanged null pointer reaches use; simulated null-use fault |
| Allocation fails; callback is configured and returns | Same simulated null-use fault |
| Allocation fails; force-termination flag set | Modeled forced termination before pointer use |
| Allocation fails; callback does not return | Modeled no-return before pointer use; no claim that the process terminates |

All five scenarios ran in the synthetic model. The results show only that the model follows its stated rules. They are **not** observed outcomes from BrowserDll, WebCore, a Nintendo-compatible runtime, or a retail console, and do not establish exploitability.

## 3. Remaining state and final decision

| Retail condition | Status |
|---|---|
| Force-termination flag at the affected allocation | **UNKNOWN / NOT OBSERVED** |
| No-memory callback slot after retail initialization | **UNKNOWN / NOT OBSERVED** |
| Whether the notifier returns on the affected retail thread | **UNKNOWN / NOT OBSERVED** |
| Actual allocation failure and post-notifier pointer use in a Nintendo-compatible runtime | **NOT TESTED** |
| HOS 23.0.1 match to the analyzed 23.5.0 BrowserDll | **NOT ESTABLISHED** |

The static route to `evaluatePredicate` is now traced, and the synthetic model behaves as documented. Retail validation remains blocked because there is no compatible runtime evidence for notifier state or artifact equivalence. No physical-console memory exhaustion was attempted. No crash, vulnerability, exploit, or jailbreak is claimed.
