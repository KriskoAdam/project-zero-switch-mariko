# NHCR-02 — Compatibility Runtime and NRO Loader

**Status:** Implemented and exercised locally, 2026-12-09.
**Evidence class:** `synthetic` / `host_experiment`.
**Interpretation label:** `COMPATIBILITY-MODEL`.
**Retail behavior:** NOT TESTED.

## Delivered vertical slice

The project now executes bounded AArch64 code with Unicorn 2.1.4 and loads/relocates local NRO modules. The harness includes:

- `UnicornAArch64Backend`: AArch64 register snapshots (`x0`–`x30`, `sp`, `pc`, `nzcv`), mapped pages, address-based import hooks, instruction limit, explicit stop reasons, and fail-closed unknown imports.
- `UnicornGuestMemory`: guest-address allocator, bounds/permission checks, read/write/free operations, and no conversion of guest pointers to host pointers.
- `UnsupportedImportRegistry`: exact `(module, symbol)` dispatch; unknown entries stop as `UNSUPPORTED_IMPORT`.
- `NroModuleLoader`: validates the NRO header and MOD0 dynamic table; maps text/rodata/data/BSS including unaligned BSS starts; applies AArch64 `ABS64`, `GLOB_DAT`, `JUMP_SLOT`, `RELATIVE`, and packed `RELR`; creates hooked, fail-closed thunks only for undefined function imports; and links a set of local NROs where one compatible export uniquely matches. Unsupported relocations and out-of-image targets are rejected.
- `LoadedNro`: provides image-base and ELF `.text` to NRO address conversion, a strict function-invocation gate while imports remain unresolved, and explicit unload/reload cleanup.
- `verify_extracted_elf_text`: checks the NRO code bytes against the corresponding single-`.text` ELF dump and records hashes.
- `DeterministicFaultInjector`: 1-based allocation-failure ordinal and configured rejected guest ranges.
- `CallbackDispatcherModel`: callback slot registration, queued argument dispatch, cancellation, reentrancy guard, bounded AArch64 callback invocation, guest register-context restoration, and ordered trace transitions.
- `InMemoryTrace`: stable sequence-numbered JSON events without host timestamps or bulk memory dumps.
- `RuntimeCoordinator`: yields guest execution at an import-requested callback boundary, dispatches the guest callback, then resumes the interrupted guest under one aggregate instruction budget.
- `SyntheticWC01Runtime`: a benign synthetic control-flow fixture that exercises allocation success and allocation-failure → notifier → actual AArch64 callback code → guest resumption branches.

The callback instructions and notifier/import behavior were authored for this harness and were not copied from firmware. The callback itself runs as guest AArch64 code in Unicorn and invokes a host marker import to make its execution observable.

Fixture bytes: main 52 bytes, SHA-256 `031a6e8db7dc9b5d35493694055c90760067c6f86f1c096858e8f1b663d9dc28`; callback 16 bytes, SHA-256 `5e7e973009aa2dab1bd72d29544513d9965d5bb102040ecc0a9d2cf39221b8e2`; combined 68-byte fixture, SHA-256 `7ccd2308f572dfaedc700647aed9f8b0d0ce54949d0ef250a144926feed05fb3`.

## Reproduction

From `runtime/horizon-compat/`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make check PYTHON=.venv/bin/python
make info PYTHON=.venv/bin/python
make demo PYTHON=.venv/bin/python
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime demo --fail-allocation 0 --run-id nhcr-demo-success
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime demo --fail-allocation 1 --no-callback
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime demo --fail-allocation 1 --force-terminate
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime load-nro --nro /path/to/webkit_wkc.nro --base 0x100000000
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime verify-nro-elf --nro /path/to/webkit_wkc.nro --elf /path/to/core_3_webkit_wkc.elf
```

The project dependency was installed in the ignored local `.venv`; no system package manager or global Python environment was changed.

## Observed local results

| Scenario | Outcome | Meaning |
|---|---|---|
| Allocation ordinal 1 injected to fail; force-terminate clear; callback registered | `invalid_memory`, 18 instructions; callback guest code ran | Guest resumes after notifier and its next load through the preserved null allocation pointer faults in Unicorn |
| Allocation ordinal 1 injected to fail; callback slot empty | `invalid_memory`, 13 instructions; callback not invoked | Notifier model returns, then guest null-pointer load faults |
| Allocation ordinal 1 injected to fail; force-terminate set | `force_terminated`, 11 instructions; callback not invoked | Model stops before returning to the failed allocation site |
| Fault injection disabled | `returned`, 11 instructions; allocation true; notifier/callback not invoked | The fixture dereferences the valid guest allocation and returns |
| Instruction budget 14 across guest and callback | `limit_reached` at 14 instructions | The coordinator counts guest and callback execution against one bound |
| Guest memory read/write, free, and one-byte overrun | valid operations succeeded; overrun was rejected | The host memory adapter enforces its recorded allocation bounds |
| Self-branch with instruction limit 5 | `limit_reached` | Bounded execution stops at the configured instruction count |
| Unregistered import call | `unsupported_import` | Import resolution fails closed instead of returning a guessed value |
| Same fixture and same run ID, repeated | byte-identical JSON output | Trace serialization is deterministic for the same configuration |
| HOS 23.0.0 `core_3/webkit_wkc.nro` loaded at `0x100000000` | all supported RELA/RELR relocations applied; module intentionally not invoked | Correctly classified 1,227 undefined function imports and 14 untyped/ambiguous imports; defined PLT symbols are no longer miscounted as imports |
| HOS 23.5.0 `core_3/webkit_wkc.nro` loaded at `0x100000000` | all supported RELA/RELR relocations applied; module intentionally not invoked | Correctly classified 1,230 undefined function imports and 14 untyped/ambiguous imports; defined PLT symbols are no longer miscounted as imports |
| Five-module NetFront core_3 set, HOS 23.0.0 | mapped and local unique exports linked; no target instruction executed | WebKit resolves 1,104 local function imports; 123 functions and 14 untyped/ambiguous imports remain |
| Five-module NetFront core_3 set, HOS 23.5.0 | mapped and local unique exports linked; no target instruction executed | WebKit resolves 1,107 local function imports; 123 functions and 14 untyped/ambiguous imports remain |
| Extracted ELF `.text` versus NRO code bytes, both versions | byte-identical at NRO file offset `0x80` | Confirms the address translation used by the loader for the existing extracted WebKit images |
| Invocation of the loaded 23.5.0 image with default policy | refused before guest entry because unresolved imports remain | No misleading partial retail execution is reported |
| Load, unload, and reload same module/base | succeeded | Image pages and import hooks are released for reuse |

Structured traces are retained in `results/wc01-*.json`, `results/fail-allocation.json`, `results/success.json`, the two `results/webkit_wkc_*_load.json` records, and `results/netfront_core3_*_link.json`. Exact ELF/NRO byte comparisons are in `results/webkit_wkc_text_23.0.0.json` and `results/webkit_wkc_text_23.5.0.json`. Nine standard-library tests cover the synthetic paths, import failure, memory bounds, callback instruction limits, unaligned BSS, defined PLT symbols, unique cross-module resolution, ambiguous providers, synthetic RELA/RELR relocations, and module unload/reload. Target module-set results are summarized in [`results/TARGET_MODULE_SET_LINK_VALIDATION.md`](results/TARGET_MODULE_SET_LINK_VALIDATION.md).

## Loaded target artifact identity

Exact source paths, relocation totals, corrected unresolved import counts, and reproducible target-load commands are in [`results/TARGET_MODULE_LOAD_VALIDATION.md`](results/TARGET_MODULE_LOAD_VALIDATION.md). These operations used the already extracted local NROs and did not open or use `prod.keys`.

| Firmware label | Module | NRO SHA-256 | Build ID | NRO/ELF `.text` comparison |
|---|---|---|---|---|
| HOS 23.0.0 | `core_3/webkit_wkc.nro` | `dc479958895617558fc27893af5498d01719f68f9eda4c0693b3feb25792db9a` | `fed959fd18ead21b0339b52520b607262e62179a000000000000000000000000` | byte-identical; code begins at image/file offset `0x80`; size `0x1aa1f80` |
| HOS 23.5.0 | `core_3/webkit_wkc.nro` | `fb7d856a36a3958ed11b6d64995922895490df34c9da7254a4ddd1e586b13892` | `b737c8c2ee93ab3df72779d38ffc877f45bdc49d000000000000000000000000` | byte-identical; code begins at image/file offset `0x80`; size `0x1aa3f80` |

Relocation counters in the result JSON distinguish `R_AARCH64_ABS64` (257), `GLOB_DAT` (1025), `JUMP_SLOT` (1026), and decoded `RELR` pointer entries. NRO code offset conversion is `runtime VA = image base + 0x80 + extracted ELF .text offset`; for the 23.5.0 serializer candidate at ELF offset `0x593f0c`, the mapped address at base `0x100000000` is `0x100593f8c`. This is address mapping evidence only, not a call observation.

## Host and tool record

- macOS 27.2.1, arm64.
- Python 3.14.7.
- Unicorn Engine / Python binding 2.1.4, project-local virtual environment.
- `make check`, `make info`, `make demo`, and `make test` executed successfully after implementation. The suite contains nine standard-library tests.

## What this evidence establishes

It establishes that this host can execute synthetic AArch64 main and callback code under Unicorn; produce bounded returns or a null read fault for the explicit fixture states; stop before null use when the model force-termination flag is set; parse, map, and relocate the supplied 23.0.0 and 23.5.0 `webkit_wkc` NRO images; link 1,104/1,107 uniquely matching WebKit functions from the five-module core_3 set; confirm extracted `.text` bytes against both NROs; intercept modeled import addresses; yield/resume around a synthetic guest callback; reject an out-of-bounds guest-memory access; and stop at an instruction limit.

## What this evidence does not establish

- The pre-extracted `webkit_wkc.nro` files were read, hashed, mapped, and relocated locally. No firmware NCA was decrypted and `prod.keys` was not accessed because the required NROs were already available.
- No instruction from either loaded `webkit_wkc` firmware module was executed. Linking the five local core_3 NROs resolves 1,104/1,107 WebKit function imports, but 123 functions and 14 untyped/ambiguous imports per build remain unresolved. System runtime imports and Horizon services are absent, so normal invocation is refused. No Nintendo BrowserDll or Horizon services were supplied.
- It does not establish WC-01 reachability from JavaScript or the actual retail no-memory notifier, callback-slot contents, callback ABI, or force-termination behavior.
- The guest callback is a synthetic fixture; the notifier/import and callback-registration contract are still compatibility-model choices, not Nintendo implementation evidence.
- The modeled `INVALID_MEMORY` outcome is the Unicorn result for this synthetic unmapped address-0 read. It is not a recorded Switch crash, browser termination, or proof that retail code reaches that state.
- It does not prove a vulnerability, exploitability, privilege transition, jailbreak, or any result on HOS 23.0.1, 23.0.0, or 23.5.0.
- Runtime behavior on a physical Switch or a Switch-compatible system emulator remains NOT TESTED.

This is infrastructure and model evidence only. A conditional static defect is not evidence of exploitability or of a Mariko 23.0.1 finding.

## Q3/Q4 follow-up — unresolved imports and guarded invocation (2026-12-09)

**Labels:** import-name classification is **INFERRED / target_artifact_static**; regeneration and invocation refusal are **OBSERVED / host_experiment**. Retail provider behavior is **NOT TESTED**.

`results/unresolved_import_classification.json` enumerates each unresolved name for both five-module `core_3` WebKit link results. Per build, 123 function imports and 14 ambiguous imports remain; those same 14 are represented as unresolved data, so the unique-name total is 137. The lists are equal across the two builds. Name-family counts per build are 1 Horizon-service-like, 127 system/runtime-like, and 9 other. The classification is intentionally lexical: it does not prove which retail module supplies a symbol, and `horizon_service` is an inferred category rather than an observed IPC call. Regenerate from this directory with:

```sh
python3 scripts/classify_unresolved_imports.py
```

`docs/NHCR_IMPORT_STUB_POLICY.md` defines the fail-closed behavior: unresolved functions trap and unresolved/ambiguous data imports keep the module non-executable. No guessed success stubs are installed.

A guarded invocation of the real exported 23.5.0 function `_ZN3WKC34WKCWebKitSSLRegisterBlackCertByDEREPKci` (NRO image offset `0x1a99430`) was attempted with unresolved imports disallowed. The loader refused before guest entry because unresolved imports remained; no target instruction executed. The full machine-readable event trace and exception are in `results/webkit_function_invocation_refusal_23.5.0.json`. This records a policy refusal, not a Nintendo function outcome.

The retail notifier, callback-slot contents and force-termination flag remain **UNKNOWN**. Retail constructor/service initialization, TLS callback execution and any physical-device result remain **NOT TESTED**.

## Q6 controlled target-compatible trace plan

`docs/TLS_CRL_RUNTIME_OBSERVATION_PLAN.md` specifies the evidence and benign local fixtures needed to connect resource read, JSON parsing, registration, X.509 parsing/table insertion, callback entry and final handshake result; it separately specifies CRL creation, store insertion, verification flags and revoked/unrevoked outcomes. This plan has not been executed. The current runtime lacks Horizon boot/process initialization, applet/module lifecycle, service implementations and complete import resolution; `oss_wkc` also has unresolved imports. It cannot safely supply a TLS/CRL enforcement observation, and none is claimed.

## R1–R4 follow-up (2026-12-10)

### R1 — unresolved import ranking

`results/unresolved_import_priority.json` ranks all 137 unresolved names for each WebKit core_3 build from dynamic `RELA`/`JMPREL` symbol relocations and records full relocation/source/type counts, up to eight sampled site offsets per symbol, Q3 classification, a static provider/service field, and evidence-based contract limitations. Ranking counts are **static relocation references**, not executed frequency or direct call-site counts. The top item is `__cxa_pure_virtual` with 809 `R_AARCH64_ABS64` references in each build; this is a pointer-relocation count and must not be interpreted as 809 calls. For most imports, parameter/return/side-effect contracts and providers are unknown. The `nn::ro::ProtectRelro` import's mangled name encodes five `const void*` parameters, but its provider, return value, and effects remain unknown. No firmware instruction was executed by the ranking script.

Reproduce from repository root with `python3 runtime/horizon-compat/scripts/rank_unresolved_imports.py --nro-23.0.0 <local-23.0.0-webkit_wkc.nro> --nro-23.5.0 <local-23.5.0-webkit_wkc.nro> --results-dir runtime/horizon-compat/results --output runtime/horizon-compat/results/unresolved_import_priority.json`. The NRO hashes are checked against the existing link reports; local binary paths are intentionally not embedded in the result.

### R2 — fail-closed import policy; service emulation stopped

The only unresolved symbol previously lexically classified as Horizon-service-like is `nn::ro::ProtectRelro`; static evidence establishes the namespace and encoded five-pointer signature, but not that it is an IPC service, its exact provider, or its side effects. The supplied module set has no matching provider export or system runtime implementation. Therefore no return-value/service emulation was added: that would guess retail behavior. Existing loader behavior remains fail closed: unresolved function imports receive `BRK #0` stubs and the unsupported-import registry stops unregistered calls without fabricating a return. `results/r2_fail_closed_stub_assessment.json` records this stop decision.

After the assessment, both core_3 module-set link validations still report 123 unresolved WebKit functions, 14 ambiguous imports and 14 unresolved data entries per build; the modules remain non-executable. Re-running `make test PYTHON=../../.venv/bin/python` from this directory passed all nine NHCR tests. No service code or target instruction was executed.

### R3 — WC-01 sink invocation attempt

The 23.5.0 static candidate is `XPath::evaluatePredicate` at NRO image offset `0x19dbe9c`, with the documented `0x38` allocation. `scripts/attempt_wc01_target_entry.py` attempted the strict `LoadedNro.invoke` gate with unresolved imports disallowed and no guessed argument tuple. It was refused before guest entry because 14 ambiguous/data imports remained; 123 unresolved functions also remain. No register arguments were written, no allocator fault was injected, and no target instruction executed. The trace is `results/wc01_evaluate_predicate_refusal_23.5.0.json`. Consequently notifier return, callback-slot state and force-termination flag remain **UNKNOWN**; the failed-allocation path is **NOT TESTED**. This is not a retail result or proof of exploitability.

### R4 — D3 TLS callback observation

`results/r4_tls_callback_not_tested.json` records the blocker. Callback entry candidates remain static ELF VAs `0x1940010` (23.0.0) and `0x1940ffc` (23.5.0); actual entry registers, invocation, return value, certificate-chain element and final handshake result are **UNKNOWN / NOT TESTED**. The host runtime does not initialize Horizon/systemWeb/TLS, unresolved imports remain, and the Q2 fail-closed policy supplies no guessed success stubs. No TLS handshake was run. See `docs/TLS_CRL_RUNTIME_OBSERVATION_PLAN.md` for the required observation protocol.
