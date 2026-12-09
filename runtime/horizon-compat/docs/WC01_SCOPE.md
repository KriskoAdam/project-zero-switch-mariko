# WC-01 First-Slice Scope

## In scope

- A benign AArch64 fixture that enters, calls a mock import, and stops with captured guest registers.
- An explicit guest-memory map and bounds-checking contract.
- Deterministic host-side failure of allocation ordinal N.
- An executable **compatibility model** for only those notifier, callback-slot, pointer-validation, and force-termination transitions that have documented static evidence.
- Stable traces and one-command reproduction of synthetic/model cases.
- A local NRO loader for the existing extracted WebKit artifacts, including supported AArch64 dynamic relocations and fail-closed import stubs.

## Out of scope

- Booting Horizon OS or emulating the complete Switch.
- Claiming JavaScript or page-level reachability from the runtime scaffold.
- Claiming a model transition matches retail WKC without target observation.
- Treating HOS 23.0.0/23.5.0 artifacts as evidence for HOS 23.0.1.
- Physical-console OOM/fault injection, untrusted endpoints, or exploit payloads.
- Certificate/blocklist research, which remains a separate workstream.

## Questions the first slice must answer

1. Does the backend execute the benign AArch64 fixture and stop at an intercepted import with the expected register snapshot?
2. Does the guest-memory model reject invalid pointer/length pairs deterministically?
3. Does failing allocation ordinal N produce the configured model result and an ordered trace event?
4. For each explicitly modeled WC-01 state, what happens when notifier/callback is absent or present and force-termination is set or clear?
5. Are two runs with identical fixture and configuration byte-for-byte trace reproducible?

## Required result wording

“Observed in a local synthetic fixture / compatibility model” is acceptable when accurate. Do not state that WC-01 is exploitable, page-reachable, or confirmed on a retail Switch based on this slice.

## Explicit compatibility-model outcomes

The synthetic fixture preserves the failed allocation pointer across the notifier call, mirroring only the statically documented “notifier may return, caller then uses original pointer” control-flow shape. Its expected model outcomes are:

| Allocation result | Force-terminate flag | Callback slot | Model outcome |
|---|---:|---|---|
| non-null | either | either | notifier not called; guest returns |
| null | set | either | model stops with `FORCE_TERMINATED` before the pointer load |
| null | clear | empty | notifier model returns; unmapped null read stops with `INVALID_MEMORY` |
| null | clear | returning guest callback | callback code runs; guest resumes; unmapped null read stops with `INVALID_MEMORY` |

These are configured model outcomes. Only the corresponding 23.5.0 `core_3` static notifier control flow is documented as the source for the shape; the final callback and flag values on retail threads remain unknown. They do not model or establish memory pressure, page reachability, actual thread termination, or process outcome.
