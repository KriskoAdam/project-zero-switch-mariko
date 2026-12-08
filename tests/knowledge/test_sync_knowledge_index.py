import json
import tempfile
import unittest
from pathlib import Path

from scripts.sync_knowledge_index import sync


class KnowledgeIndexSyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "research" / "knowledge").mkdir(parents=True)
        (self.root / "reports").mkdir()
        (self.root / "reports" / "existing.md").write_text("# Existing\n", encoding="utf-8")
        self.index_path = self.root / "research" / "knowledge" / "index.json"
        self.original = {
            "schema_version": 1,
            "updated": "2026-12-08",
            "documents": [{
                "id": "DOC-EXISTING",
                "title": "Existing",
                "path": "reports/existing.md",
                "kind": "report",
                "scope": "test",
                "status": "active",
                "evidence_classes": []
            }]
        }
        self.index_path.write_text(json.dumps(self.original), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_dry_run_does_not_modify_index(self):
        (self.root / "reports" / "new-report.md").write_text("# New\n", encoding="utf-8")
        before = self.index_path.read_text(encoding="utf-8")
        additions = sync(self.root)
        self.assertEqual(len(additions), 1)
        self.assertEqual(self.index_path.read_text(encoding="utf-8"), before)

    def test_apply_adds_unclassified_entry_and_preserves_existing(self):
        (self.root / "reports" / "new-report.md").write_text("# New\n", encoding="utf-8")
        additions = sync(self.root, apply=True)
        updated = json.loads(self.index_path.read_text(encoding="utf-8"))
        self.assertEqual(len(additions), 1)
        self.assertEqual(updated["documents"][0], self.original["documents"][0])
        added = updated["documents"][1]
        self.assertEqual(added["path"], "reports/new-report.md")
        self.assertEqual(added["status"], "not_tested")
        self.assertEqual(added["evidence_classes"], [])

    def test_sync_is_idempotent(self):
        (self.root / "reports" / "new-report.md").write_text("# New\n", encoding="utf-8")
        sync(self.root, apply=True)
        self.assertEqual(sync(self.root), [])

    def test_raw_local_reports_are_excluded(self):
        raw = self.root / "reports" / "project-zero-local" / "raw"
        raw.mkdir(parents=True)
        (raw / "capture.md").write_text("# Local capture\n", encoding="utf-8")
        self.assertEqual(sync(self.root), [])


if __name__ == "__main__":
    unittest.main()
