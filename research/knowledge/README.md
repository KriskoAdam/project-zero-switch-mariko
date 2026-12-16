# Project Zero Knowledge System

This directory provides a navigation layer for the repository's research, reports, and supporting artifacts.

## Components

- `index.json` — catalog of project documents, research topics, evidence, and open questions.
- `artifact_registry.json` — metadata about research artifacts.
- `../agents/` — specialist research notes.
- `../../RESEARCH_SUMMARY.md` — consolidated research summary.

The index is a navigation aid, not a substitute for the underlying source material. Open and inspect the referenced documents when their details matter.

## Updating the knowledge system

When useful, add or update entries to help others find relevant research. Keep paths and metadata accurate, preserve existing records, and do not invent hashes or artifact details.

Validation tools are available:

```sh
python3 scripts/validate_knowledge.py
python3 -m unittest discover -s tests/knowledge -v
```

These tools check repository structure and metadata; they do not establish technical correctness or prove behavior on a physical console.

Keep secrets, private identifiers, and restricted material out of public records. Follow the repository's `SECURITY.md` for responsible research and disclosure.
