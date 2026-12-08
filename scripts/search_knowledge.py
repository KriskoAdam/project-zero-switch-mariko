#!/usr/bin/env python3
"""Deterministic lexical search over indexed Project Zero knowledge sources.

Search results are navigation pointers, not evidence. Open and inspect the source
document before relying on any result.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INDEX_RELATIVE = Path("research/knowledge/index.json")


def _load_index(root: Path) -> dict[str, Any]:
    value = json.loads((root / INDEX_RELATIVE).read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("documents"), list):
        raise ValueError("Knowledge index must contain a documents array")
    return value


def _tokens(value: str) -> list[str]:
    return re.findall(r"[a-z0-9._+-]+", value.casefold())


def _safe_source(root: Path, relative: str) -> Path | None:
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        return None
    return candidate if candidate.is_file() else None


def search(
    root: Path = ROOT,
    query: str = "",
    *,
    kind: str | None = None,
    status: str | None = None,
    scope: str | None = None,
    evidence_class: str | None = None,
    track: str | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Return ranked indexed-source matches with source paths and line pointers."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    index = _load_index(root)
    terms = _tokens(query)
    if not terms and not any((kind, status, scope, evidence_class, track)):
        raise ValueError("Provide a search query or at least one filter")

    track_docs: set[str] | None = None
    if track:
        matches = [
            item for item in index.get("research_tracks", [])
            if isinstance(item, dict) and item.get("id", "").casefold() == track.casefold()
        ]
        if not matches:
            raise ValueError(f"Unknown research track: {track}")
        track_docs = set(matches[0].get("source_documents", []))

    results: list[dict[str, Any]] = []
    for doc in index["documents"]:
        if not isinstance(doc, dict):
            continue
        if track_docs is not None and doc.get("id") not in track_docs:
            continue
        if kind and str(doc.get("kind", "")).casefold() != kind.casefold():
            continue
        if status and str(doc.get("status", "")).casefold() != status.casefold():
            continue
        if scope and scope.casefold() not in str(doc.get("scope", "")).casefold():
            continue
        classes = doc.get("evidence_classes", [])
        if evidence_class and evidence_class.casefold() not in [
            str(item).casefold() for item in classes if isinstance(item, str)
        ]:
            continue

        metadata = " ".join(str(doc.get(field, "")) for field in ("id", "title", "path", "kind", "scope", "status", "notes"))
        metadata += " " + " ".join(str(item) for item in classes)
        source = _safe_source(root, str(doc.get("path", "")))
        lines = source.read_text(encoding="utf-8", errors="replace").splitlines() if source else []
        haystack = (metadata + "\n" + "\n".join(lines)).casefold()
        if terms and not all(term in haystack for term in terms):
            continue

        score = sum(haystack.count(term) for term in terms) if terms else 0
        matched_lines = [
            {"line": number, "text": line.strip()[:240]}
            for number, line in enumerate(lines, 1)
            if terms and all(term in line.casefold() or term in metadata.casefold() for term in terms)
        ][:3]
        results.append({
            "id": doc.get("id"),
            "title": doc.get("title"),
            "path": doc.get("path"),
            "kind": doc.get("kind"),
            "scope": doc.get("scope"),
            "status": doc.get("status"),
            "evidence_classes": classes,
            "score": score,
            "matched_lines": matched_lines,
        })

    results.sort(key=lambda item: (-item["score"], str(item.get("title", "")).casefold(), str(item.get("id", ""))))
    return results[:limit]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="", help="terms that must all occur in indexed metadata or source text")
    parser.add_argument("--kind")
    parser.add_argument("--status")
    parser.add_argument("--scope", help="case-insensitive substring of the indexed scope")
    parser.add_argument("--evidence-class")
    parser.add_argument("--track", help="exact research track ID")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        results = search(args.root.resolve(), args.query, kind=args.kind, status=args.status,
                         scope=args.scope, evidence_class=args.evidence_class,
                         track=args.track, limit=args.limit)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Knowledge search failed: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    elif not results:
        print("No indexed sources matched.")
    else:
        for item in results:
            print(f"[{item['id']}] {item['title']} — {item['path']}")
            print(f"  kind={item['kind']} | status={item['status']} | scope={item['scope']}")
            print(f"  evidence_classes={', '.join(item['evidence_classes']) or '(none recorded)'} | score={item['score']}")
            for match in item["matched_lines"]:
                print(f"  L{match['line']}: {match['text']}")
    print("Search results are navigation pointers, not evidence. Read the source before relying on it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
