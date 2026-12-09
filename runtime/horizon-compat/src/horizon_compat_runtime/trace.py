"""Deterministic, JSON-serializable run trace."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .contracts import TraceEvent, TraceSink


class InMemoryTrace(TraceSink):
    def __init__(self, run_id: str, evidence_label: str = "synthetic/COMPATIBILITY-MODEL") -> None:
        self.run_id = run_id
        self.evidence_label = evidence_label
        self.events: list[TraceEvent] = []

    def emit(self, kind: str, **payload: object) -> TraceEvent:
        event = TraceEvent(self.run_id, len(self.events) + 1, self.evidence_label, kind, payload)
        self.events.append(event)
        return event

    def to_dict(self) -> dict[str, Any]:
        return {"run_id": self.run_id, "evidence_label": self.evidence_label,
                "events": [asdict(event) for event in self.events]}


class JsonlTraceWriter:
    """Optional append-only JSONL output; records no host timestamps or memory dumps."""

    def __init__(self, path: str) -> None:
        self.path = path

    def write(self, trace: InMemoryTrace) -> None:
        import json
        from pathlib import Path
        Path(self.path).write_text("".join(json.dumps(e, sort_keys=True) + "\n"
                                              for e in trace.to_dict()["events"]))
