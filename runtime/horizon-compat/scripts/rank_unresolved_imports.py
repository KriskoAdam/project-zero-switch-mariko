#!/usr/bin/env python3
"""Rank unresolved WebKit NRO imports by static dynamic-relocation references.

Relocation counts are binary reference counts, not executed-call or call-site
counts. Only eight deterministic site offsets per symbol are retained as samples.
The script does not infer a provider implementation or safe return value.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct


DT_NULL, DT_RELA, DT_RELASZ = 0, 7, 8
DT_STRTAB, DT_SYMTAB, DT_STRSZ = 5, 6, 10
DT_JMPREL, DT_PLTRELSZ = 23, 2
SHN_UNDEF = 0
TYPE_NAMES = {
    257: "R_AARCH64_ABS64",
    1025: "R_AARCH64_GLOB_DAT",
    1026: "R_AARCH64_JUMP_SLOT",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def symbol_relocation_counts(path: Path) -> tuple[str, dict[str, dict[str, object]]]:
    data = path.read_bytes()
    if len(data) < 0x80 or data[0x10:0x14] != b"NRO0":
        raise ValueError(f"NRO0 header missing: {path.name}")
    mod_offset = struct.unpack_from("<I", data, 4)[0]
    if mod_offset + 0x24 > len(data) or data[mod_offset:mod_offset + 4] != b"MOD0":
        raise ValueError(f"MOD0 header invalid: {path.name}")
    mod = struct.unpack_from("<8i", data, mod_offset + 4)
    cursor = mod_offset + mod[0]
    tags: dict[int, int] = {}
    for _ in range(65536):
        if cursor + 16 > len(data):
            raise ValueError("dynamic table exceeds file bounds")
        tag, value = struct.unpack_from("<qQ", data, cursor)
        cursor += 16
        if tag == DT_NULL:
            break
        tags[tag] = value
    else:
        raise ValueError("dynamic table has no DT_NULL")
    required = (DT_SYMTAB, DT_STRTAB, DT_STRSZ)
    if any(tag not in tags for tag in required):
        raise ValueError("required dynamic symbol/string table tag missing")
    if tags[DT_STRTAB] + tags[DT_STRSZ] > len(data):
        raise ValueError("dynamic string table outside file")
    strings = data[tags[DT_STRTAB]:tags[DT_STRTAB] + tags[DT_STRSZ]]

    counts: dict[str, dict[str, object]] = {}
    for pointer_tag, size_tag, source in (
        (DT_RELA, DT_RELASZ, "RELA"),
        (DT_JMPREL, DT_PLTRELSZ, "JMPREL"),
    ):
        start, size = tags.get(pointer_tag, 0), tags.get(size_tag, 0)
        if size % 24 or start + size > len(data):
            raise ValueError(f"invalid {source} table bounds")
        for pos in range(start, start + size, 24):
            offset, info, _addend = struct.unpack_from("<QQq", data, pos)
            symbol_index, reloc_type = info >> 32, info & 0xFFFFFFFF
            if symbol_index == 0:
                continue
            symbol_pos = tags[DT_SYMTAB] + symbol_index * 24
            if symbol_pos + 24 > tags[DT_STRTAB]:
                raise ValueError("relocation symbol index exceeds dynamic symbol table")
            name_offset, _info, _other, section, _value, _size = struct.unpack_from(
                "<IBBHQQ", data, symbol_pos
            )
            if section != SHN_UNDEF or name_offset >= len(strings):
                continue
            end = strings.find(b"\0", name_offset)
            if end < 0:
                raise ValueError("undefined symbol name is not NUL terminated")
            name = strings[name_offset:end].decode("utf-8", "replace")
            if not name:
                continue
            row = counts.setdefault(name, {
                "relocation_reference_count": 0,
                "relocation_source_counts": Counter(),
                "relocation_type_counts": Counter(),
                "relocation_sites": [],
            })
            row["relocation_reference_count"] += 1
            row["relocation_source_counts"][source] += 1
            row["relocation_type_counts"][TYPE_NAMES.get(reloc_type, f"R_AARCH64_{reloc_type}")] += 1
            row["relocation_sites"].append({"offset": f"0x{offset:x}", "source": source})
    for row in counts.values():
        row["relocation_source_counts"] = dict(row["relocation_source_counts"])
        row["relocation_type_counts"] = dict(row["relocation_type_counts"])
        row["relocation_sites"].sort(key=lambda item: (item["source"], int(item["offset"], 16)))
    return sha256(path), counts


def static_contract(name: str, classification: str) -> dict[str, str]:
    if name == "_ZN2nn2ro12ProtectRelroEPKvS2_S2_S2_S2_":
        return {
            "expected_contract": "Mangling encodes a function named nn::ro::ProtectRelro with five const-void-pointer parameters; return type and effects are not encoded/recovered here.",
            "complexity": "unknown; provider behavior and call-site contract are not recovered",
            "contract_simplicity_rank": 4,
            "evidence_basis": "target-artifact symbol mangling only",
        }
    if classification == "ambiguous":
        return {
            "expected_contract": "UNRESOLVED: import is untyped/ambiguous in the linker record; callable/data semantics are not established.",
            "complexity": "not assessable; must not stub as a function",
            "contract_simplicity_rank": 100,
            "evidence_basis": "target-artifact dynamic symbol/relocation classification",
        }
    return {
        "expected_contract": "UNRESOLVED: the import symbol and function classification are known, but argument/return/side-effect contract is not established by this import record.",
        "complexity": "unknown; do not infer a safe success or failure return",
        "contract_simplicity_rank": 99,
        "evidence_basis": "target-artifact dynamic symbol/relocation classification",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--nro-23.0.0", dest="nro_23_0_0", required=True, type=Path)
    parser.add_argument("--nro-23.5.0", dest="nro_23_5_0", required=True, type=Path)
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--output", type=Path, default=Path("results/unresolved_import_priority.json"))
    parser.add_argument("--top-count", type=int, default=20)
    args = parser.parse_args()
    if args.top_count < 1:
        parser.error("--top-count must be positive")

    builds: dict[str, object] = {}
    for version, nro_path in (("23.0.0", args.nro_23_0_0), ("23.5.0", args.nro_23_5_0)):
        link_path = args.results_dir / f"netfront_core3_{version}_link.json"
        classification_path = args.results_dir / "unresolved_import_classification.json"
        link = json.loads(link_path.read_text())
        classification = json.loads(classification_path.read_text())
        module = next(item for item in link["module_set"]["modules"] if item["module"] == "webkit_wkc")
        class_build = classification["builds"][version]
        if class_build["webkit_wkc_nro_sha256"] != module["source_sha256"]:
            raise ValueError(f"link report and classification NRO hashes disagree for {version}")
        nro_hash, references = symbol_relocation_counts(nro_path)
        if nro_hash != module["source_sha256"]:
            raise ValueError(f"provided NRO hash does not match link report for {version}")

        records = []
        category_by_name = {
            item["symbol"]: item["classification"]
            for item in class_build["unresolved_function_imports"] + class_build["unresolved_ambiguous_imports"]
        }
        kind_by_name = {item["symbol"]: "function" for item in class_build["unresolved_function_imports"]}
        kind_by_name.update({item["symbol"]: "ambiguous" for item in class_build["unresolved_ambiguous_imports"]})
        if len(category_by_name) != 137:
            raise ValueError(f"expected 137 distinct unresolved imports for {version}, got {len(category_by_name)}")
        if not set(category_by_name).issubset(references):
            missing = sorted(set(category_by_name) - set(references))
            raise ValueError(f"unresolved symbols have no dynamic relocation references: {missing[:5]}")
        for name, category in category_by_name.items():
            ref = references[name]
            contract = static_contract(name, kind_by_name[name])
            if name.startswith("_ZN2nn2ro"):
                provider = "nn::ro namespace; exact provider/service identity is UNKNOWN"
            elif category == "system_import":
                provider = "system/ABI-like import; exact provider is UNKNOWN"
            elif category == "other":
                provider = "other or third-party-looking import; exact provider is UNKNOWN"
            else:
                provider = "unresolved Horizon-related namespace; exact provider is UNKNOWN"
            site_sample = ref["relocation_sites"][:8]
            records.append({
                "symbol": name,
                "import_kind": kind_by_name[name],
                "classification": category,
                "provider_or_service_static": provider,
                "relocation_reference_count": ref["relocation_reference_count"],
                "relocation_source_counts": ref["relocation_source_counts"],
                "relocation_type_counts": ref["relocation_type_counts"],
                "relocation_site_count": len(ref["relocation_sites"]),
                "relocation_sites_sample": site_sample,
                **contract,
                "safe_stub_decision": "trap/refuse until ABI and service behavior are independently established",
            })
        records.sort(key=lambda row: (-row["relocation_reference_count"], row["contract_simplicity_rank"], row["symbol"]))
        for rank, record in enumerate(records, 1):
            record["rank"] = rank
        top = records[:args.top_count]
        horizon_records = [row for row in records if row["classification"] == "horizon_service"]
        top_names = {row["symbol"] for row in top}
        top.extend(row for row in horizon_records if row["symbol"] not in top_names)
        builds[version] = {
            "link_report_sha256": sha256(link_path),
            "nro_filename": nro_path.name,
            "nro_sha256": nro_hash,
            "unresolved_function_count": class_build["unresolved_function_count"],
            "unresolved_ambiguous_count": class_build["unresolved_ambiguous_import_count"],
            "unresolved_data_count": class_build["unresolved_data_count"],
            "distinct_unresolved_count": len(records),
            "frequency_measurement": "Count of dynamic RELA/JMPREL relocations referencing each undefined symbol; not a machine-code call-site count or execution count.",
            "priority_basis": "Relocation-reference count descending; contract complexity is evidence-rated and unknown where no static contract was recovered. No unresolved import receives a permissive stub recommendation.",
            "ranked_imports": records,
            "top_group": top,
        }

    if [row["symbol"] for row in builds["23.0.0"]["ranked_imports"]] != [row["symbol"] for row in builds["23.5.0"]["ranked_imports"]]:
        raise ValueError("unresolved import sets or ranking differ; inspect the per-build output")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({
        "schema_version": 1,
        "evidence_class": "target_artifact_static",
        "classification_scope": "Static dynamic-symbol relocations in each supplied webkit_wkc core_3 NRO, compared with the checked linker reports.",
        "builds": builds,
        "limitations": [
            "Relocation references do not establish executed frequency or direct call-site counts.",
            "At most eight relocation offsets per symbol are retained as a deterministic sample; relocation counts and relocation-type/source totals cover the complete tables.",
            "Import classification is name-family based and does not prove a retail provider or Horizon service.",
            "Import records do not recover implementations, complete function prototypes, return conventions, or side effects.",
            "No target firmware instruction was executed by this ranking script.",
        ],
    }, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
