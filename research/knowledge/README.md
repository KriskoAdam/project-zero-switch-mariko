# Project Zero Knowledge System

This directory provides a small, reviewable knowledge layer over the existing repository. It is intentionally additive: it does not move, rewrite, or delete existing reports or evidence.

## Components

- `index.json` — navigation catalog of important project documents, research tracks, evidence boundaries, and known open questions. It is not itself evidence.
- `artifact_registry.json` — metadata registry for source artifacts. It starts empty because the published repository explicitly excludes proprietary Nintendo binaries, keys, and console dumps.
- `../agents/` — existing specialist research briefs; these remain in place.
- `../../RESEARCH_SUMMARY.md` — the single consolidated narrative research report.
- `../../AI_AGENTS.md` and `../../AGENTS.md` — detailed project research protocol and repository-wide agent instructions.

## How agents should use it

1. Read the root `AGENTS.md` and `AI_AGENTS.md`.
2. Read the knowledge index and identify relevant documents, artifact records, and open questions.
3. Open the actual source documents before relying on a catalog entry. The index is a map, not a substitute for evidence.
4. Check the target scope and evidence class before combining results. In particular, do not transfer HOS 23.0.0/23.5.0 BrowserDll observations automatically to the owner-reported HOS 23.0.1 target.
5. When adding a document or research result, update the index in the same change. When adding an authorized artifact, add a registry record with provenance and a verified hash.
6. Run the validation commands below and submit a Pull Request.

## Artifact registry policy

Only register artifacts that the project is authorized to possess and share. The registry stores metadata, not binary contents. Never commit proprietary firmware, console dumps, encryption keys, credentials, or restricted captures. For artifacts kept in a controlled local workspace, use a stable logical ID and record that the bytes are not present in the public repository. Do not publish private absolute paths or personal account names.

A SHA-256 value must be calculated from the exact artifact bytes. Never copy a hash from an unrelated revision or infer one from a filename. Mark unknown values explicitly.

## Adding a research record

Every research record should include:
- stable ID and title;
- source document paths;
- exact target scope (or `unknown`);
- evidence classes;
- current status;
- concise confirmed observations;
- explicit limitations and open questions;
- last-reviewed date.

Do not turn a hypothesis into a confirmed finding by changing only its status field. Link the underlying evidence and preserve contradictory observations.

## Validation

From the repository root:

```sh
python3 scripts/validate_knowledge.py
python3 -m unittest discover -s tests/knowledge -v
```

The validator checks JSON structure, unique IDs, required metadata, and whether indexed repository paths exist. It does not validate scientific correctness, artifact authenticity, Nintendo runtime behavior, or exploitability.

## Current limitations

This first version is a repository-local index. It does not yet provide:
- semantic/vector search;
- automatic GitHub synchronization or Discord ingestion;
- artifact storage or binary sharing;
- per-member permissions or access-controlled retrieval;
- automatic report approval or task completion.

Those capabilities require separate implementation and security review.

## Safe index maintenance

Use `python3 scripts/sync_knowledge_index.py` to preview newly added Markdown reports under `reports/`. The command is dry-run by default. After reviewing the candidates, use `python3 scripts/sync_knowledge_index.py --apply` to append unclassified entries. New records remain `not_tested` with no inferred evidence class or firmware scope. Existing records are never rewritten or removed. See [`INDEX_MAINTENANCE.md`](INDEX_MAINTENANCE.md) for details.

## Deterministic knowledge search

Run a lexical search from the repository root:

```sh
python3 scripts/search_knowledge.py "proxy certificate"
python3 scripts/search_knowledge.py --track TRACK-BROWSERDLL
python3 scripts/search_knowledge.py "BrowserDll" --evidence-class target_artifact_static --status active
python3 scripts/search_knowledge.py "TLS" --json
```

All query terms must occur in the indexed metadata or source text. Results are ranked by simple occurrence count and include source paths plus up to three matching line pointers. Filters support exact `kind`, `status`, and `evidence-class`, a case-insensitive `scope` substring, and an exact research-track ID. This is deterministic lexical retrieval, not semantic/vector search. It searches only documents already listed in `index.json`; it does not crawl unindexed files or modify the index. Results are navigation pointers, not evidence: open and inspect the source document, verify its scope, and preserve its evidence limitations before using any conclusion.
