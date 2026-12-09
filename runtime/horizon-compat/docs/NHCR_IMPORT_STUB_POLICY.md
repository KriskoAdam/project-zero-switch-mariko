# NHCR-02 unresolved-import policy and invocation attempt

**Status:** host-side fail-closed design and one guarded invocation attempt recorded 2026-12-09.
**Evidence classes:** `target_artifact_static`, `host_experiment`.
**Retail behavior:** `NOT TESTED`.

## Import classification and stub policy

The classified WebKit imports are in [`../results/unresolved_import_classification.json`](../results/unresolved_import_classification.json). Classification is based on symbol-name families and is not proof of the retail provider or IPC behavior.

| Class | Minimal safe compatibility behavior | Prohibited assumption |
|---|---|---|
| `horizon_service` | Unresolved call remains a trap. Record module, symbol, PC, and x0–x7 if a future invocation reaches it; stop immediately. | Do not fabricate a successful service session, handle, IPC response, or result code. |
| `system_import` | Unresolved call remains a trap. Add an exact handler only for a separately specified, tested host model; default is stop. | Do not silently substitute host libc/libc++ or guess allocator, thread, time, or synchronization behavior. |
| `other` | Unresolved call remains a trap and is reported as unsupported. | Do not substitute OpenSSL, ICU, XML, JPEG, logging, or other host libraries by symbol name alone. |
| untyped/ambiguous data import | Leave its data cell unresolved and keep `execution_ready=false`; invocation remains blocked. | Do not guess whether a same-named symbol is data, a function pointer, or a provider export. |

The current loader uses AArch64 `BRK #0` bytes (`00 00 20 d4` little-endian) for unresolved function import stubs. The `UnsupportedImportRegistry` raises on an unregistered import. This is a fail-closed trap policy, not a set of Horizon service emulators.

## Guarded real-function invocation attempt

A real exported `webkit_wkc` function was selected from the 23.5.0 NRO dynamic symbol table: `_ZN3WKC34WKCWebKitSSLRegisterBlackCertByDEREPKci`, symbol value/NRO image offset `0x1a99430`, size 40 bytes. The local five-module link set was loaded and relocated; the function entry was passed to `LoadedNro.invoke` with `allow_unresolved_imports=False` (the default) and instruction limit 64.

**Observed result:** invocation was refused before guest entry with `NroLinkError: module has unresolved data/ambiguous imports; refusing execution`. The module had 123 unresolved functions, 14 unresolved data entries and 14 ambiguous imports. The trace contains the host module-set load event and no `module_entry` event. No target instruction executed. The exact refusal is preserved in [`../results/webkit_function_invocation_refusal_23.5.0.json`](../results/webkit_function_invocation_refusal_23.5.0.json).

The function is stateful by name and no guessed arguments or permissive stubs were used. This is an observed refusal, not an observed function result.

## State values deliberately left unknown

- Retail no-memory notifier state: **UNKNOWN**.
- Retail callback-slot value: **UNKNOWN**.
- Retail force-termination flag at the affected allocation: **UNKNOWN**.
- Target-compatible constructor, module order, and Horizon service state: **NOT TESTED**.
- Actual target callback or TLS execution: **NOT TESTED**.
