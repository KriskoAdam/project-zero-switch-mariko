# Knowledge index maintenance

Run from the repository root:

```sh
python3 scripts/sync_knowledge_index.py
```

The default is a dry run. It discovers new Markdown files under `reports/` and prints the entries it would append. To apply:

```sh
python3 scripts/sync_knowledge_index.py --apply
python3 scripts/validate_knowledge.py
python3 -m unittest discover -s tests/knowledge -v
```

New entries are deliberately conservative: `kind=unclassified_report`, `status=not_tested`, an empty evidence-class list, and a human-review note. The script does not infer firmware scope, evidence quality, or research conclusions. It never rewrites or removes existing entries, and it excludes `reports/project-zero-local/raw/`.

This is a manual repository operation, not a GitHub webhook or background service. Run it when adding reports, review the generated metadata, then commit the index update with the report in the same change.
