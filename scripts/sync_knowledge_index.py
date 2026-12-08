#!/usr/bin/env python3
"""Safely discover new Markdown reports and optionally add them to the knowledge index.

Existing index records are never rewritten or removed. Newly discovered reports are
added as unclassified entries that require human review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INDEX_RELATIVE = Path("research/knowledge/index.json")
REPORTS_RELATIVE = Path("reports")


def _load_index(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("documents"), list):
        raise ValueError("Knowledge index must be an object with a documents array")
    return value


def _safe_report_paths(root: Path) -> list[Path]:
    reports = root / REPORTS_RELATIVE
    if not reports.is_dir():
        return []
    found: list[Path] = []
    for path in reports.rglob("*.md"):
        if not path.is_file() or path.is_symlink():
            continue
        resolved = path.resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            continue
        relative = path.relative_to(root).as_posix()
        # Raw/local captures are deliberately outside the published knowledge index.
        if relative.startswith("reports/project-zero-local/raw/"):
            continue
        found.append(path)
    return sorted(found, key=lambda item: item.relative_to(root).as_posix().casefold())


def _document_id(relative_path: str, used_ids: set[str]) -> str:
    slug = re.sub(r"[^A-Z0-9]+", "-", relative_path.upper()).strip("-")
    candidate = f"DOC-AUTO-{slug}"
    if candidate not in used_ids:
        return candidate
    suffix = hashlib.sha256(relative_path.encode("utf-8")).hexdigest()[:10].upper()
    return f"{candidate[:110]}-{suffix}"


def discover(index: dict[str, Any], root: Path) -> list[dict[str, Any]]:
    existing_paths = {
        item.get("path")
        for item in index["documents"]
        if isinstance(item, dict) and isinstance(item.get("path"), str)
    }
    used_ids = {
        item.get("id")
        for item in index["documents"]
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    additions: list[dict[str, Any]] = []
    for path in _safe_report_paths(root):
        relative = path.relative_to(root).as_posix()
        if relative in existing_paths:
            continue
        additions.append({
            "id": _document_id(relative, used_ids),
            "title": path.stem.replace("-", " ").replace("_", " "),
            "path": relative,
            "kind": "unclassified_report",
            "scope": "Unclassified; human review required",
            "status": "not_tested",
            "evidence_classes": [],
            "notes": "Automatically discovered Markdown report. Review target scope, evidence class, provenance, and conclusions before relying on or reclassifying this entry."
        })
        used_ids.add(additions[-1]["id"])
    return additions


def sync(root: Path = ROOT, apply: bool = False) -> list[dict[str, Any]]:
    index_path = root / INDEX_RELATIVE
    index = _load_index(index_path)
    additions = discover(index, root)
    if apply and additions:
        index["documents"].extend(additions)
        index["updated"] = date.today().isoformat()
        index_path.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return additions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="append discovered reports to index.json")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root (mainly for tests)")
    args = parser.parse_args()
    try:
        additions = sync(args.root.resolve(), apply=args.apply)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Knowledge index maintenance failed: {exc}", file=sys.stderr)
        return 1
    if not additions:
        print("Knowledge index is up to date; no new Markdown reports found.")
        return 0
    print(f"Discovered {len(additions)} unclassified Markdown report(s):")
    for item in additions:
        print(f"- {item['path']} ({item['id']})")
    if args.apply:
        print("Added entries to index.json as not_tested; human review is required.")
    else:
        print("Dry run only. Re-run with --apply to append these entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
