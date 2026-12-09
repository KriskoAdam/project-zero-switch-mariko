# ADR-0001: Select Unicorn for the first execution backend

- **Status:** Accepted for NHCR-02 initial slice
- **Date:** 2026-12-09
- **Scope:** Local host-side compatibility harness only; not a Horizon or retail-runtime decision

## Context

The first executable slice needs bounded AArch64 instruction execution, register snapshots, guest-memory mapping, import interception, and deterministic stop reasons. It does not need to boot Horizon or emulate an entire Switch.

## Decision

Use the Python binding for Unicorn Engine **2.1.4** as the first backend, installed in the project-local `.venv`. Keep `ExecutionBackend` backend-neutral. Use Unicorn only to execute benign synthetic AArch64 snippets and control flow into explicit model imports. QEMU remains a future comparison if work requires ELF process semantics, Linux user-mode behavior, or a full machine model.

## Rationale and trade-offs

| Criterion | Unicorn | QEMU user/system |
|---|---|---|
| Component-sized CPU execution | Direct fit; only CPU and guest maps needed | User mode introduces Linux process/syscall assumptions; system mode requires machine model |
| Import interception | Address hooks can stop guest execution and dispatch explicit host models | QEMU instrumentation is less direct for replacing target imports; system mode needs more platform setup |
| Bounded runs and deterministic fault injection | Implemented by this harness around a small CPU API | Feasible, but higher integration cost for this slice |
| Host integration | Python `unicorn==2.1.4` universal-ABI macOS ARM64 wheel installed locally | No QEMU binary was available in PATH at selection time |
| Limitation | CPU engine only; no Horizon, IPC, loader, or TLS implementation | QEMU does not supply Horizon services either; full-system path would need substantial emulation |

## Consequences

- The project now has a real, bounded AArch64 execution path, NRO relocation and conservative local NRO-set symbol linking, with reproducible local dependencies.
- Import handlers, guest-memory policy, callbacks, and WKC/Horizon behavior remain explicit compatibility models.
- Unicorn execution does not authenticate firmware, reproduce Nintendo loader/runtime semantics, or establish that a path is reachable on retail hardware.
- Revisit this decision if later work requires ELF relocation/loading, OS process semantics, multicore scheduling, or device/peripheral emulation.

## Installation and benchmark record

- Host: macOS 27.2.1, arm64, Python 3.14.7.
- Dependency: `unicorn==2.1.4`, installed only in `runtime/horizon-compat/.venv` from its macOS arm64 wheel.
- Included fixture: hand-authored AArch64 main and callback instructions that issue mock allocation/notifier/marker imports, dispatch a guest callback, resume, and attempt a null read; explicit configurations also model an empty callback slot and force-termination stop. It contains no firmware bytes, key material, external endpoints, or exploit payload.
- Validation and outputs: `NHCR-02_RUNTIME_REPORT.md` and `results/*.json`.

## Revisit criteria

Compare QEMU if an experiment requires target ELF loader behavior, OS-level process semantics, a more complete machine model, or if Unicorn instruction/API limitations block required evidence. Never treat a backend result as retail behavior without target-specific observation.
