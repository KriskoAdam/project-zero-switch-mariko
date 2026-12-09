#!/usr/bin/env python3
"""Safely probe the strict invocation gate for the static WC-01 candidate.

This never opts into unresolved imports and never executes the target function
when the module is unresolved. A refusal is the expected safe outcome today.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from horizon_compat_runtime import (
    GuestAddress,
    InMemoryTrace,
    NroLinkError,
    NroModuleLoader,
    UnsupportedImportRegistry,
    UnicornAArch64Backend,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--nro-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--firmware", choices=("23.0.0", "23.5.0"), default="23.5.0")
    parser.add_argument("--entry-offset", type=lambda value: int(value, 0), default=0x19DBE9C)
    parser.add_argument("--run-id", default="r3-wc01-strict-refusal")
    args = parser.parse_args()

    names = ("libfont.nro", "peer_wkc.nro", "cairo_wkc.nro", "oss_wkc.nro", "webkit_wkc.nro")
    paths = [args.nro_dir / name for name in names]
    missing = [path.name for path in paths if not path.is_file()]
    if missing:
        parser.error("module set is incomplete: " + ", ".join(missing))

    trace = InMemoryTrace(args.run_id, "host_experiment/WC01-STRICT-INVOCATION-GATE")
    registry = UnsupportedImportRegistry()
    backend = UnicornAArch64Backend(registry, trace)
    loaded = NroModuleLoader(backend, registry, trace).load_set(paths, GuestAddress(0x100000000))
    webkit = next(module for module in loaded.modules if module.name == "webkit_wkc")
    entry = GuestAddress(int(webkit.base) + args.entry_offset)
    status, error = "unknown", None
    target_instructions_executed = False
    try:
        # Intentionally do not set allow_unresolved_imports or a guessed ABI/argument tuple.
        webkit.invoke(entry, instruction_limit=64)
        status = "returned_unexpectedly"
    except NroLinkError as exc:
        status, error = "refused_before_guest_entry", str(exc)
    finally:
        loaded.unload()

    result = {
        "evidence_class": "host_experiment/target_artifact_static",
        "interpretation": "COMPATIBILITY-MODEL invocation gate only; not a Nintendo execution result",
        "firmware_label": f"HOS {args.firmware} artifact label; signed-NCA provenance not independently verified",
        "module": "webkit_wkc.nro",
        "module_sha256": webkit.sha256,
        "candidate": {
            "name": "XPath::evaluatePredicate (static candidate; not an exported/public function contract)",
            "nro_image_offset": hex(args.entry_offset),
            "guest_address": hex(int(entry)),
            "allocation_size_static": "0x38",
        },
        "module_state": {
            "unresolved_functions": len(webkit.unresolved_functions),
            "unresolved_data": len(webkit.unresolved_data),
            "ambiguous_imports": len(webkit.ambiguous_imports),
            "execution_ready": webkit.execution_ready,
        },
        "attempt": {
            "status": status,
            "error": error,
            "allow_unresolved_imports": False,
            "argument_registers_written": False,
            "fault_injection_configured": False,
            "target_instructions_executed": target_instructions_executed,
        },
        "runtime_state": {
            "retail_notifier_return": "UNKNOWN",
            "retail_callback_slot": "UNKNOWN",
            "retail_force_termination_flag": "UNKNOWN",
            "allocator_failure_path": "NOT TESTED; invocation gate refused before entry",
            "retail_or_target_compatible_runtime": "NOT TESTED",
        },
        "trace": trace.to_dict(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    if status != "refused_before_guest_entry":
        raise SystemExit("unexpected gate result; inspect trace before proceeding")


if __name__ == "__main__":
    main()
