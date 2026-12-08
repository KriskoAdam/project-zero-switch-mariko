import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_knowledge import validate


class KnowledgeValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "research" / "knowledge").mkdir(parents=True)
        (self.root / "docs").mkdir()
        (self.root / "docs" / "source.md").write_text("# Source\n", encoding="utf-8")
        self.index = {
            "schema_version": 1,
            "documents": [{
                "id": "DOC-1",
                "title": "Source",
                "path": "docs/source.md",
                "kind": "report",
                "scope": "test",
                "status": "active",
                "evidence_classes": ["public_source"]
            }],
            "research_tracks": [{
                "id": "TRACK-1",
                "source_documents": ["DOC-1"]
            }],
            "global_open_questions": []
        }
        self.registry = {
            "schema_version": 1,
            "artifacts": []
        }
        self.write_json("research/knowledge/index.json", self.index)
        self.write_json("research/knowledge/artifact_registry.json", self.registry)

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_json(self, relative_path, value):
        (self.root / relative_path).write_text(
            json.dumps(value), encoding="utf-8"
        )

    def test_valid_minimal_index_passes(self):
        self.assertEqual(validate(self.root), [])

    def test_missing_indexed_file_is_reported(self):
        self.index["documents"][0]["path"] = "docs/missing.md"
        self.write_json("research/knowledge/index.json", self.index)
        self.assertTrue(any("does not exist" in error for error in validate(self.root)))

    def test_duplicate_document_ids_are_reported(self):
        self.index["documents"].append(dict(self.index["documents"][0]))
        self.write_json("research/knowledge/index.json", self.index)
        self.assertTrue(any("duplicate document id" in error for error in validate(self.root)))

    def test_unknown_track_reference_is_reported(self):
        self.index["research_tracks"][0]["source_documents"] = ["DOC-MISSING"]
        self.write_json("research/knowledge/index.json", self.index)
        self.assertTrue(any("unknown document" in error for error in validate(self.root)))

    def test_invalid_artifact_hash_is_reported(self):
        self.registry["artifacts"] = [{
            "id": "ART-1",
            "title": "Test artifact",
            "artifact_type": "binary",
            "target_scope": "test",
            "availability": "not_in_public_repository",
            "provenance": "test fixture",
            "sha256": "not-a-hash"
        }]
        self.write_json("research/knowledge/artifact_registry.json", self.registry)
        self.assertTrue(any("sha256 must be" in error for error in validate(self.root)))


if __name__ == "__main__":
    unittest.main()
