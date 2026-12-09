# Nintendo Horizon Compatibility Runtime — Architecture

**Status:** NHCR-02 initial executable slice. Unicorn is selected as the first backend; see ADR-0001.

## Mission and evidence boundary

This is a local, modular compatibility harness for controlled execution of selected ARM64 components and reconstruction of narrowly scoped Horizon/WKC interfaces. It is not a Horizon OS implementation, a Nintendo firmware emulator, or a retail Switch runtime. The first slice targets the questions raised by the existing static WC-01 XPath/serializer analysis. It must not infer the reported HOS 23.0.0/23.5.0 behavior applies to the owner-reported HOS 23.0.1 console.

The current release runs benign synthetic AArch64 fixtures and a compatibility model. Running a fixture validates host tooling only. Running a compatibility model validates the model only. Target-artifact evidence and retail-hardware evidence remain separate evidence classes.

## Proposed module boundaries

```mermaid
flowchart LR
  CLI[Run configuration] --> COORD[Runtime coordinator]
  COORD --> CPU[ExecutionBackend adapter]
  CPU --> GUEST[Guest AArch64 code]
  CPU --> IMPORTS[Import registry]
  IMPORTS --> HOS[Minimal Horizon boundary]
  HOS --> MEM[Guest memory model]
  HOS --> WKC[WKC behavior model]
  MEM --> FAULT[Fault plan / injector]
  WKC --> CALLBACK[Callback dispatcher]
  CPU --> TRACE[Trace sink]
  IMPORTS --> TRACE
  MEM --> TRACE
  WKC --> TRACE
  CALLBACK --> TRACE
```

### Contract ownership

| Contract | Responsibility | Required behavior |
|---|---|---|
| `ExecutionBackend` | ARM64 execution adapter | `UnicornAArch64Backend` maps bounded guest regions; reads/writes AArch64 registers; executes with an instruction limit; stops with an explicit reason; intercepts imported addresses. |
| `NroModuleLoader` | Retail module image boundary | Parses the NRO header/MOD0 dynamic metadata, maps text/rodata/data/BSS (including an unaligned BSS start), applies AArch64 RELA/RELR relocations, and creates fail-closed import stubs. Its module-set path binds only unique, type-compatible local exports; ambiguous/unresolved imports remain fail-closed. Constructors and unresolved imports are never silently executed. |
| `GuestMemory` | Horizon compatibility layer | `UnicornGuestMemory` allocates/frees guest ranges; reads/writes only registered allocation bounds; validates pointer plus size without host pointer dereferences. |
| `ImportRegistry` | Horizon/WKC boundary | Dispatches only registered `(module, symbol)` entries. Unknown imports stop with `UNSUPPORTED_IMPORT`; no guessed success. |
| `CallbackDispatcher` | WKC model | `CallbackDispatcherModel` records registration, scheduling, invocation, cancellation, and return as explicit state transitions. Guest AArch64 callbacks run at a coordinator safe point, then the interrupted guest resumes. Unknown retail behavior stays unknown. |
| `FaultInjector` | Run control | `DeterministicFaultInjector` fails a specified 1-based allocation ordinal or rejects configured guest ranges. Disabled unless configured. |
| `TraceSink` | Instrumentation | `InMemoryTrace` emits ordered structured events without host wall-clock timestamps or memory dumps. Includes run/config identifier and evidence label. |
| `EvidenceRecord` | Reporting | Record exact scope, source, hash if available, address basis, observation, status, reproduction steps, and limitations. |

## ABI and address conventions

- Guest is AArch64 little-endian. Imported calls capture the register snapshot; AArch64 argument registers are represented as `x0`–`x7` only when the observed call contract supports that interpretation.
- Guest addresses are integer virtual addresses within an explicit guest map. They are never cast to host pointers.
- File offset, ELF virtual address, NRO offset, and runtime guest address are distinct fields. A runtime address requires a documented load base and relocation policy.
- The backend does not silently emulate Horizon syscalls or IPC. It pauses at an import hook and transfers control to a registered compatibility handler. Callback guest code is executed with x0–x7 argument setup and a bounded instruction budget; the model currently preserves the interrupted register context except x0 on return. This is a deterministic harness policy, not a recovered retail callback ABI.

## State and error behavior

- Every execution ends with a typed stop reason: `RETURNED`, `LIMIT_REACHED`, `UNSUPPORTED_IMPORT`, `INVALID_MEMORY`, `FAULT_INJECTED`, `CALLBACK_PENDING`, `FORCE_TERMINATED`, `EXCEPTION`, or `REQUESTED_STOP`.
- Unknown imports and unsupported instructions are errors, not successful no-ops.
- Allocation ordinals are 1-based and reset for each run. A fault plan is immutable for a run and is included in its trace metadata.
- Callback ordering is deterministic in the initial single-threaded model. No claim is made about retail scheduling or concurrency.

## Minimum WC-01 questions for the first slice

1. Can the backend execute a benign AArch64 fixture and stop at an intercepted import with an exact register snapshot?
2. Can the guest-memory model map ranges and reject out-of-range pointer/length pairs without touching host memory?
3. Can the harness fail allocation ordinal N deterministically and record the affected call/model state?
4. Given the existing WC-01 static contract, what notifier/callback state does the compatibility model enter, and what return/termination state follows under each explicitly configured case?
5. Can two identical runs produce the same ordered trace and machine-readable result?

## Questions the first slice cannot answer

- Whether a web page reaches the affected native XPath or serializer path in the examined retail systemWeb build.
- Whether retail allocator failure triggers a notifier, which callback slot is populated, or whether the browser thread/process terminates.
- Whether a compatibility-model callback/termination sequence matches a Nintendo retail implementation.
- Whether the static WC-01 condition is practically triggerable or exploitable.
- Whether any behavior transfers to the owner-reported HOS 23.0.1 console.

## Evidence and reporting

Use [`docs/EVIDENCE_TEMPLATE.md`](docs/EVIDENCE_TEMPLATE.md) for every experiment. Every result must use the repository evidence vocabulary: `CONFIRMED`, `OBSERVED`, `INFERRED`, `HYPOTHESIS`, `NOT TESTED / UNKNOWN`, or `REFUTED`; and name its evidence class, such as `synthetic`, `host_experiment`, `target_artifact_static`, or `physical_device`. A compatibility result is always labeled `COMPATIBILITY-MODEL` and must state what it does not establish.

## Build and run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make check PYTHON=.venv/bin/python
make info PYTHON=.venv/bin/python
make demo PYTHON=.venv/bin/python
```

`make demo` executes only the included synthetic AArch64 fixture. Its trace is evidence about this host runtime and explicit model, not about Nintendo firmware or physical-console behavior.
