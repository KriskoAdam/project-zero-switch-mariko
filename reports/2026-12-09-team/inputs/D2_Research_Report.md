> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# D2 Research Report — WC-01 Reachability

**Date:** 9 December 2026
**Scope:** static reachability review of the 23.5.0-labeled `webkit_wkc` `core_3` artifact. This report does not establish behavior on a retail console or on HOS 23.0.1.

## Result

**Verdict: NOT TESTED — BLOCKER.** Static code paths connect a WebKit binding candidate to the XPath predicate allocation sink and connect `XMLSerializer.serializeToString()` to the recursive serializer sink in the analyzed artifact. This is evidence of a candidate path in that file, not proof that a page can invoke the path in the stock retail runtime, force the affected allocation to fail, or observe a fault. The required runtime notifier/termination state and controlled failure results are unavailable. **NO JAILBREAK DEMONSTRATED.**

## Artifact and method

The analyzed decoded NRO is identified by SHA-256 `fb7d856a36a3958ed11b6d64995922895490df34c9da7254a4ddd1e586b13892`; it matches the decoded-NRO hash recorded in the B3 manifest. The manifest records compressed-input SHA-256 `fd2e7e163429bb66595cbd7e124110baa30ac3f4d3e518358c2b5b226d025295`, but that compressed source file was not present in the checked source directory at this review. Neither a signed-NCA chain nor a link to installed retail content was verified. Therefore the version label is artifact scope, not independently proven firmware authenticity.

The review used static ARM64 disassembly of the decoded file and existing B2/B3/B4 crosswalk records. No target firmware was executed, no physical-console allocation failure was attempted, and no claim is made that a synthetic harness reproduces the retail process. Exact binding registration, page execution, allocator failure, notifier return state, and observable outcome remain untested.

## Binding-to-sink map

| Link | Finding | Status | Boundary |
|---|---|---|---|
| `evaluate` descriptor at `0x1f9b788` → candidate DOM callback `0x74eeb4` | Descriptor is grouped with `createExpression` / `createNSResolver`; associating this row specifically with `Document.evaluate()` is inferred from neighboring records. | INFERRED | No runtime registration observed. |
| DOM callback `0x74eeb4` → helper `0x4888fc` → common wrapper `0x19cf514` | Direct call at `0x74f128`; helper tail-branches at `0x4889e4`. | CONFIRMED STATIC | Does not prove page invocation. |
| `XPathEvaluator.evaluate` descriptor `0x2022590` → callback `0xb7ea18` → wrapper `0x19cf514` | Interface-name record identifies `XPathEvaluator`; callback call at `0xb7ec8c`. | CONFIRMED STATIC | Registration/use in retail is not observed. |
| `XPathExpression.evaluate` descriptor `0x20228b8` → callback `0xb7fe6c` → evaluation routine `0x19cf704` | Interface-name record identifies `XPathExpression`; callback call at `0xb80038`. | CONFIRMED STATIC | Expression dispatch is static; runtime object creation and invocation are untested. |
| XPath evaluation → parser and `LocationPath::evaluate` | Wrapper calls `0x19cf63c` at `0x19cf598`; it calls `0x19d88f8` at `0x19cf670`; parser call at `0x19d893c` targets `0x19d50b8`. Parser construction installs vtable `0x20e5bd8`; slot `+0x10` points to `LocationPath::evaluate` at `0x19d9c88`. | CONFIRMED STATIC | No input was executed to establish which node a page creates. The indirect dispatch passes through a CFI check. |
| `LocationPath::evaluate` → `Step::evaluate` → `XPath::evaluatePredicate` | Direct calls at `0x19da028` → `0x19dcdc4`, and `0x19dcefc` → `0x19dbe9c`. | CONFIRMED STATIC | Candidate call path in this artifact only. |
| `XMLSerializer.serializeToString` descriptor `0x2022228` → callback `0xb7d290` → wrapper `0x19cf3d0` → helper `0x593e6c` → recursive body `0x593f0c` | Calls at `0xb7d36c`, `0x19cf434`, and `0x593ea4`; body self-call at `0x594394`. | CONFIRMED STATIC | Descriptor/call edges do not establish active retail registration or page-controlled DOM invocation. |

## Conditional allocation paths

| Sink | Static path | What is established | What is not established |
|---|---|---|---|
| `XPath::evaluatePredicate` (`0x19dbe9c`) | Requests `0x38` bytes (`0x19dbf58`); allocator call at `0x19dbf60`; null test at `0x19dbf68`; null branch calls helper `0x1a9cd90` at `0x19dbf70`; saved pointer is passed to initializer `0x19da7c8` at `0x19dbf7c`, with no second null check. Initializer stores through `x0`. | A conditional null-pointer use exists in the disassembly if the notifier returns. | Whether the notifier returns, whether a page can induce this failure, and any runtime fault are unknown. |
| `MarkupAccumulator::serializeNodesWithNamespaces` (`0x593f0c`) | Request size is computed as `count × 16 + 0x10` (`0x5941a8`/`0x5941ac`); allocator call at `0x5941b0`; null branch calls `0x1a9cd90` at `0x5941c0`; subsequent store through saved `x23` at `0x5941c8`. Function has a `0x90`-byte stack frame and direct recursive call at `0x594394`. | Conditional pointer use and recursion are present statically. | Stack-exhaustion threshold, page control, notifier return, and runtime result are unknown. |

## Notifier state and controlled results

The call sites above identify the no-memory helper by prior static analysis. This D2 review did not inspect a compatible initialized retail process.

| Sink | Force-termination flag at allocation | No-memory callback slot after initialization | Notifier return in that state | Status |
|---|---|---|---|---|
| `XPath::evaluatePredicate` (`0x19dbe9c`) | UNKNOWN | UNKNOWN | UNKNOWN | NOT TESTED — no compatible initialized runtime observed |
| `MarkupAccumulator::serializeNodesWithNamespaces` (`0x593f0c`) | UNKNOWN | UNKNOWN | UNKNOWN | NOT TESTED — no compatible initialized runtime observed |

| Check | Result | Notes |
|---|---|---|
| Controlled allocator-failure injection for either sink | NOT RUN | No positive or negative runtime outcome was observed. |
| Physical-console out-of-memory attempt | NOT RUN | Not performed; the task explicitly excludes uncontrolled OOM on a physical console. |
| Synthetic harness equivalence to retail code/runtime | NOT ESTABLISHED | Any synthetic result would describe that model only unless equivalence is demonstrated. |

Thus the report has no runtime negative case to interpret as evidence that the path is unreachable or safe.

## Limitations and next evidence needed

- Re-obtain and hash the compressed `core_3` source, then verify its derivation from a signed NCA if authenticity is required.
- Establish the active binding registration and a page-to-call trace in a compatible controlled runtime.
- Observe notifier flag/callback state after initialization and whether the notifier returns.
- Run reviewed failure injection only in a small controlled harness shown to match the relevant retail code path; record exact input, allocation, notifier return, pointer use, and outcome. Do not induce OOM on a physical console.
- This pass independently rechecked the selected XPath and serializer paths only. The cited 14-function validation TSV was absent from the checked locations, so this report does not certify all 14 candidate sites.
- No result is transferred to HOS 23.0.1 or the reported console. No jailbreak or exploitability claim is made.

## Files in this D2 deliverable

- `D2_Research_Report.md` — findings and limitations.
- `D2_WC01_REACHABILITY_EVIDENCE.csv` — instruction-level evidence and artifact-status ledger.
