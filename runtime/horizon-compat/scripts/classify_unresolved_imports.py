#!/usr/bin/env python3
"""Classify unresolved imports already recorded by the NHCR link reports.

This labels symbol-name families only. It does not resolve imports, claim which
retail provider supplies them, or prove Horizon IPC/runtime behavior.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


C_RUNTIME = {
    "__errno_location", "abort", "acos", "acosf", "acosh", "asin", "asinf",
    "asinh", "atan", "atan2", "atan2f", "atanf", "atanh", "atexit", "bsearch",
    "cbrt", "cbrtf", "cos", "cosf", "cosh", "exit", "exp", "exp2", "exp2f",
    "expf", "expm1", "fclose", "fflush", "fgets", "fmod", "fmodf", "fopen",
    "fprintf", "fread", "free", "fseek", "ftell", "getenv", "hypot", "hypotf",
    "ldexp", "ldexpf", "llroundf", "log", "log10", "log10f", "log1p", "log2",
    "log2f", "logf", "longjmp", "lrint", "lround", "lroundf", "memchr",
    "memcmp", "memcpy", "memmem", "memmove", "memset", "nextafter", "nextafterf",
    "pow", "powf", "printf", "qsort", "rand", "remainder", "remainderf", "setjmp",
    "setvbuf", "sin", "sinf", "sinh", "snprintf", "sprintf", "sqrt", "sqrtf",
    "srand", "sscanf", "stderr", "stdout", "strchr", "strcmp", "strcspn", "strlen",
    "strncasecmp", "strncat", "strncmp", "strncpy", "strstr", "strtol", "strtoll",
    "tan", "tanf", "tanh", "vfprintf", "vsnprintf",
}


def classify(symbol: str) -> tuple[str, str, str]:
    if symbol.startswith("_ZN2nn2ro"):
        return ("horizon_service", "inferred", "Nintendo nn::ro namespace; loader-service role inferred from symbol name only")
    if (symbol.startswith(("_ZNSt3__", "_ZNKSt3__", "_ZSt", "_Zdl", "_Zn", "__cxa", "__nnmusl", "_Unwind"))
            or symbol in C_RUNTIME):
        return ("system_import", "inferred", "C/C++ ABI, standard library, or libc-style symbol name")
    return ("other", "inferred", "third-party, project-specific, or otherwise nonstandard symbol name")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--output", type=Path, default=Path("results/unresolved_import_classification.json"))
    args = parser.parse_args()

    builds = {}
    for version in ("23.0.0", "23.5.0"):
        source = args.results_dir / f"netfront_core3_{version}_link.json"
        report = json.loads(source.read_text())
        module = next(item for item in report["module_set"]["modules"] if item["module"] == "webkit_wkc")
        funcs = [
            {"symbol": name, "classification": classify(name)[0],
             "confidence": classify(name)[1], "basis": classify(name)[2]}
            for name in module["unresolved_functions"]
        ]
        ambiguous = [
            {"symbol": name, "classification": classify(name)[0],
             "confidence": classify(name)[1], "basis": classify(name)[2]}
            for name in module["ambiguous_imports"]
        ]
        data_names = module["unresolved_data"]
        builds[version] = {
            "source_link_report_sha256": sha256(source),
            "webkit_wkc_nro_sha256": next(x["source_sha256"] for x in report["module_set"]["modules"] if x["module"] == "webkit_wkc"),
            "unresolved_function_imports": funcs,
            "unresolved_function_count": len(funcs),
            "unresolved_ambiguous_imports": ambiguous,
            "unresolved_ambiguous_import_count": len(ambiguous),
            "ambiguous_names_also_recorded_as_unresolved_data": data_names,
            "unresolved_data_count": len(data_names),
            "distinct_unresolved_name_count": len(set(x["symbol"] for x in funcs) | set(x["symbol"] for x in ambiguous)),
        }
    if builds["23.0.0"]["unresolved_function_imports"] != builds["23.5.0"]["unresolved_function_imports"]:
        raise SystemExit("unresolved function lists differ; review before classifying as stable")
    if builds["23.0.0"]["unresolved_ambiguous_imports"] != builds["23.5.0"]["unresolved_ambiguous_imports"]:
        raise SystemExit("ambiguous import lists differ; review before classifying as stable")
    result = {
        "schema_version": 1,
        "evidence_class": "host_experiment/target_artifact_static",
        "classification_scope": "symbol-name family only; not provider resolution or retail behavior",
        "classification_categories": ["horizon_service", "system_import", "other"],
        "builds": builds,
        "comparison": {
            "unresolved_function_sets_equal": True,
            "ambiguous_import_sets_equal": True,
            "classification_is_not_runtime_provider_evidence": True,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
