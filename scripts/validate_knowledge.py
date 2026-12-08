#!/usr/bin/env python3
"""Validate the Project Zero knowledge index and metadata-only artifact registry."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_DIR = ROOT / "research" / "knowledge"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _load_json(path: Path, errors: list[str]) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"Missing required file: {path.relative_to(ROOT)}")
        return None
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"Cannot read {path.relative_to(ROOT)}: {exc}")
        return None
    if not isinstance(value, dict):
        errors.append(f"{path.relative_to(ROOT)} must contain a JSON object")
        return None
    return value


def validate(root: Path = ROOT) -> list[str]:
    """Return validation errors; an empty list means structural checks passed."""
    errors: list[str] = []
    knowledge_dir = root / "research" / "knowledge"
    index_path = knowledge_dir / "index.json"
    registry_path = knowledge_dir / "artifact_registry.json"

    index = _load_json(index_path, errors)
    registry = _load_json(registry_path, errors)
    if index is None or registry is None:
        return errors

    if index.get("schema_version") != 1:
        errors.append("index.json: schema_version must be 1")
    if registry.get("schema_version") != 1:
        errors.append("artifact_registry.json: schema_version must be 1")

    documents = index.get("documents")
    if not isinstance(documents, list):
        errors.append("index.json: documents must be an array")
        documents = []

    document_ids: set[str] = set()
    for number, document in enumerate(documents):
        label = f"index.json: documents[{number}]"
        if not isinstance(document, dict):
            errors.append(f"{label} must be an object")
            continue
        for field in ("id", "title", "path", "kind", "scope", "status", "evidence_classes"):
            if field not in document:
                errors.append(f"{label} is missing {field}")
        identifier = document.get("id")
        if isinstance(identifier, str):
            if identifier in document_ids:
                errors.append(f"index.json: duplicate document id {identifier}")
            document_ids.add(identifier)
        else:
            errors.append(f"{label}.id must be a string")
        relative_path = document.get("path")
        if isinstance(relative_path, str):
            candidate = (root / relative_path).resolve()
            try:
                candidate.relative_to(root.resolve())
            except ValueError:
                errors.append(f"{label}.path escapes the repository")
            else:
                if not candidate.is_file():
                    errors.append(f"{label}.path does not exist: {relative_path}")
        else:
            errors.append(f"{label}.path must be a string")
        if not isinstance(document.get("evidence_classes"), list):
            errors.append(f"{label}.evidence_classes must be an array")

    tracks = index.get("research_tracks", [])
    if not isinstance(tracks, list):
        errors.append("index.json: research_tracks must be an array")
        tracks = []
    for number, track in enumerate(tracks):
        if not isinstance(track, dict):
            errors.append(f"index.json: research_tracks[{number}] must be an object")
            continue
        for source_id in track.get("source_documents", []):
            if source_id not in document_ids:
                errors.append(
                    f"index.json: research_tracks[{number}] references unknown document {source_id}"
                )

    open_questions = index.get("global_open_questions", [])
    if not isinstance(open_questions, list):
        errors.append("index.json: global_open_questions must be an array")
        open_questions = []
    for number, question in enumerate(open_questions):
        if not isinstance(question, dict):
            errors.append(f"index.json: global_open_questions[{number}] must be an object")
            continue
        for source_id in question.get("source_documents", []):
            if source_id not in document_ids:
                errors.append(
                    f"index.json: global_open_questions[{number}] references unknown document {source_id}"
                )

    artifacts = registry.get("artifacts")
    if not isinstance(artifacts, list):
        errors.append("artifact_registry.json: artifacts must be an array")
        artifacts = []
    artifact_ids: set[str] = set()
    for number, artifact in enumerate(artifacts):
        label = f"artifact_registry.json: artifacts[{number}]"
        if not isinstance(artifact, dict):
            errors.append(f"{label} must be an object")
            continue
        for field in ("id", "title", "artifact_type", "target_scope", "availability", "provenance"):
            if field not in artifact:
                errors.append(f"{label} is missing {field}")
        identifier = artifact.get("id")
        if isinstance(identifier, str):
            if identifier in artifact_ids:
                errors.append(f"artifact_registry.json: duplicate artifact id {identifier}")
            artifact_ids.add(identifier)
        else:
            errors.append(f"{label}.id must be a string")
        digest = artifact.get("sha256")
        if digest is not None and not SHA256_RE.fullmatch(str(digest)):
            errors.append(f"{label}.sha256 must be 64 lowercase hexadecimal characters")
        if artifact.get("availability") == "public_repository":
            relative_path = artifact.get("path")
            if not isinstance(relative_path, str) or not (root / relative_path).is_file():
                errors.append(f"{label}: public_repository availability requires an existing path")
        if artifact.get("availability") == "not_in_public_repository" and artifact.get("path"):
            errors.append(f"{label}: do not publish private/local absolute paths")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("Knowledge validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Knowledge validation passed: index and artifact registry are structurally valid.")
    print("This check does not validate evidence accuracy, artifact authenticity, or exploitability.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
