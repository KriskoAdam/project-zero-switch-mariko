# NetFront NRO module-set link validation

**Date:** 2026-12-09
**Evidence class:** host_experiment over extracted target artifacts
**Interpretation:** conservative local symbol linking; no target instruction executed.

## Method

The harness indexes dynamic symbols in the five core_3/Default/cfi_nncfi NROs and binds an import only when exactly one external provider has the same symbol name, compatible ELF kind (FUNC or OBJECT), global/weak binding, and default/protected visibility. A unique strong global wins over weak providers. Duplicate strong providers, unknown symbol types, versioned symbol tables, OS/runtime imports, and missing providers stay unresolved. Addresses are calculated as each module's assigned base plus the provider's NRO-relative symbol value. This is a conservative host linker model; equivalence to Nintendo's NRO loader is NOT ESTABLISHED.

The loader also handles unaligned BSS starts safely: it clears the precise BSS byte range, reuses existing writable data pages, and maps only additional BSS pages. Synthetic tests cover an unaligned BSS region, an internal defined PLT symbol, unique cross-module resolution, and rejection of ambiguous providers.

## Results

| Firmware | Module | SHA-256 | Local function imports bound | Local data imports bound | Unresolved functions | Untyped/ambiguous imports | Runnable |
|---|---|---|---:|---:|---:|---:|---|
| HOS 23.0.0 | libfont.nro | 44a7880b05a4235ebc67f22b1ad67a11c57cc84a16ac766decc2e2054f564b17 | 5 | 0 | 18 | 0 | No |
| HOS 23.0.0 | peer_wkc.nro | 00d7a18a69e1a42fe79cfff5372c4c000ab30c4b6756113121ba652858e1dece | 70 | 0 | 102 | 1 | No |
| HOS 23.0.0 | cairo_wkc.nro | 51b3bce5e852fdc482fcd67602418087f3ce08dd5a8f87023650fcf46f464eb7 | 87 | 0 | 29 | 0 | No |
| HOS 23.0.0 | oss_wkc.nro | ade3a61de0e54a8aab85e3b0f63968e2d56133b03bfd958d0fd4ad63c1567adf | 127 | 0 | 110 | 16 | No |
| HOS 23.0.0 | webkit_wkc.nro | dc479958895617558fc27893af5498d01719f68f9eda4c0693b3feb25792db9a | 1,104 | 0 | 123 | 14 | No |
| HOS 23.5.0 | libfont.nro | 9485b213a121f789e36d6b1102273ad20c73f71ed921ca94f990eff280117cda | 5 | 0 | 18 | 0 | No |
| HOS 23.5.0 | peer_wkc.nro | c4426f6fd99db8a3d7db2b1dc55fa537e5a68ea30f310c3b48599a3e87168e8a | 70 | 0 | 102 | 1 | No |
| HOS 23.5.0 | cairo_wkc.nro | d453d0ed9df2a321073652b4b076c851b967e092743af8ce8e79763ca056f78f | 87 | 0 | 29 | 0 | No |
| HOS 23.5.0 | oss_wkc.nro | 59ce51187099804d3cfd53809fba4b8595e2f1d701de7eadbd9389f05ca7a9a9 | 127 | 0 | 110 | 16 | No |
| HOS 23.5.0 | webkit_wkc.nro | fb7d856a36a3958ed11b6d64995922895490df34c9da7254a4ddd1e586b13892 | 1,107 | 0 | 123 | 14 | No |

The WebKit function bindings resolve from the selected local libfont, peer_wkc, cairo_wkc, and oss_wkc modules. All fourteen WebKit imports whose dynamic types cannot be safely classified remain unresolved. The 123 unresolved WebKit functions include Nintendo runtime/C++ support imports such as nn::ro::ProtectRelro, libc++ atomic/sort helpers, chrono, and allocation operators. The unresolved 14 imports include entries such as ASN1_TYPE_free, X509_INFO_free, ICU globals/functions, gNXLog, stderr, stdout, and XML functions; despite some names looking callable, the symbol metadata is not sufficient for safe automatic binding.

Three WebKit function imports are newly resolved in 23.5.0 relative to 23.0.0: wkcI18NRestoreEncodeStatePeer, wkcI18NSaveEncodeStatePeer, and wkc_curl_global_trace. No previously bound WebKit function import disappears, and no provider module changes for shared bound names under this resolver. This is an observed difference in these two extracted module sets, not evidence of a retail dynamic loader change.

## Why execution remains disabled

Every module reports execution_ready=false. In particular, WebKit still has 123 unresolved functions and 14 ambiguous imports. The module set also does not load or model system runtime libraries, execute constructors, establish Horizon services/IPC state, or reproduce Nintendo's module loading order. No BrowserDll function, JavaScript entry, callback, or TLS path was executed. This is linker and mapping evidence only, not retail behavior, vulnerability confirmation, or exploitability evidence.

The local extracted executable inventory contains the twenty NetFront NROs and eight systemWeb/openWeb main.nso copies across the two HOS versions, but no additional standalone system runtime NRO/NSO/KIP provider modules. The applet main_text.elf is a stripped single-.text ELF and does not provide a dynamic symbol table for this resolver. Further closure therefore requires the appropriate system runtime binary/export metadata and Horizon service/initialization models; the remaining imports were not assigned guessed stubs.

## Reproduction

From runtime/horizon-compat/, run load-nro-set for the directory ${SWITCH_ROOT}/analysis/nro_unpacked/<version>/nro/netfront/core_3/Default/cfi_nncfi with base 0x100000000. The checked-in result artifacts are netfront_core3_23.0.0_link.json and netfront_core3_23.5.0_link.json. Each JSON file contains every resolved symbol name, provider module, provider hash, and computed guest address, plus each module's unresolved import lists. No prod.keys access is needed for this operation.
