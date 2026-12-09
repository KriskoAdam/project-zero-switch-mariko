# Target NRO load validation

**Date:** 2026-12-09
**Evidence class:** `host_experiment` on extracted target artifacts
**Interpretation:** loader validation only; target instructions were not executed.

## Artifacts and observed loader state

| Firmware | Input artifact | SHA-256 | Build ID | Image size | Relocations applied | Unresolved imports | Result |
|---|---|---|---|---:|---|---:|---|
| HOS 23.0.0 | `${SWITCH_ROOT}/analysis/nro_unpacked/23.0.0/nro/netfront/core_3/Default/cfi_nncfi/webkit_wkc.nro` | `dc479958895617558fc27893af5498d01719f68f9eda4c0693b3feb25792db9a` | `fed959fd18ead21b0339b52520b607262e62179a000000000000000000000000` | `0x2111000` | ABS64 1,372; GLOB_DAT 26; JUMP_SLOT relocations 1,890; RELR 188,822 | single-image unresolved: 1,227 functions; 14 untyped/ambiguous imports | mapped and relocated; `execution_ready=false` |
| HOS 23.5.0 | `${SWITCH_ROOT}/analysis/nro_unpacked/23.5.0/nro/netfront/core_3/Default/cfi_nncfi/webkit_wkc.nro` | `fb7d856a36a3958ed11b6d64995922895490df34c9da7254a4ddd1e586b13892` | `b737c8c2ee93ab3df72779d38ffc877f45bdc49d000000000000000000000000` | `0x2114000` | ABS64 1,372; GLOB_DAT 26; JUMP_SLOT relocations 1,903; RELR 188,734 | single-image unresolved: 1,230 functions; 14 untyped/ambiguous imports | mapped and relocated; `execution_ready=false` |

Both files passed the loader's header, segment, MOD0 and relocation checks. An earlier count incorrectly treated every JUMP_SLOT symbol as an external unresolved import, including 663 (23.0.0) and 673 (23.5.0) defined module-local PLT symbols. The corrected loader counts only undefined symbols; corrected records above supersede the earlier results. The strict invocation guard refuses target function invocation while unresolved imports remain. Fourteen WebKit imports per version have dynamic types that are not safely auto-classified as function or object; examples include `gNXLog`, `stderr`, `stdout`, and `xmlMalloc`. No host implementation was substituted for these Nintendo imports.

The five-module core_3 symbol linking results, exact bindings, and version comparison are documented in [TARGET_MODULE_SET_LINK_VALIDATION.md](TARGET_MODULE_SET_LINK_VALIDATION.md), with machine-readable details in `netfront_core3_23.0.0_link.json` and `netfront_core3_23.5.0_link.json`.

## Extracted ELF consistency

The paired extracted `.elf` `.text` contents are byte-identical to the NRO code bytes starting at file offset `0x80` in both builds. SHA-256 of `.text`: `a9f2fedc99740641f45ddc41e8f234d51322b216ed756e429bc53bc6307784fe` for 23.0.0 and `dc894f04713a7ec36fa7d15dc59d42139408896ed92ba4ead8b160d19bb1d122` for 23.5.0. This verifies the examined code-byte mapping, not symbol correctness or runtime behavior.

## Reproduction

From `runtime/horizon-compat/`, using the project-local `.venv`:

```sh
NRO230=${SWITCH_ROOT}/analysis/nro_unpacked/23.0.0/nro/netfront/core_3/Default/cfi_nncfi/webkit_wkc.nro
NRO235=${SWITCH_ROOT}/analysis/nro_unpacked/23.5.0/nro/netfront/core_3/Default/cfi_nncfi/webkit_wkc.nro
ELF230=${SWITCH_ROOT}/analysis/webkit_peer/deep/core_3_23.0.0_webkit_wkc.elf
ELF235=${SWITCH_ROOT}/analysis/webkit_peer/deep/core_3_23.5.0_webkit_wkc.elf
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime load-nro --nro "$NRO230" --base 0x100000000 --output results/webkit_wkc_23.0.0_load.json
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime load-nro --nro "$NRO235" --base 0x100000000 --output results/webkit_wkc_23.5.0_load.json
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime load-nro-set --nro-dir ${SWITCH_ROOT}/analysis/nro_unpacked/23.0.0/nro/netfront/core_3/Default/cfi_nncfi --base 0x100000000 --output results/netfront_core3_23.0.0_link.json
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime load-nro-set --nro-dir ${SWITCH_ROOT}/analysis/nro_unpacked/23.5.0/nro/netfront/core_3/Default/cfi_nncfi --base 0x100000000 --output results/netfront_core3_23.5.0_link.json
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime verify-nro-elf --nro "$NRO230" --elf "$ELF230" --output results/webkit_wkc_text_23.0.0.json
PYTHONPATH=src .venv/bin/python -m horizon_compat_runtime verify-nro-elf --nro "$NRO235" --elf "$ELF235" --output results/webkit_wkc_text_23.5.0.json
```

No firmware decryption or key access is involved in these steps. The local `prod.keys` file was not read, copied, or printed.

## Limits and next runtime boundary

This verifies the local NRO loader against two real extracted modules and validates supported relocation processing. The five-module link set resolves many WebKit-to-NetFront imports, but it does **not** make WebKit runnable: 123 functions and 14 untyped/ambiguous imports remain, and the harness does not load the system runtime, run constructors, reproduce initialization order, or supply Horizon/WKC services. Replacing missing imports with guessed success behavior would invalidate security conclusions, so the harness refuses invocation. No retail callback path, XPath execution, allocator failure, or browser result was observed.
