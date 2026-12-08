import json
import tempfile
import unittest
from pathlib import Path

from scripts.search_knowledge import search


class KnowledgeSearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "research" / "knowledge").mkdir(parents=True)
        (self.root / "reports").mkdir()
        (self.root / "reports" / "browser.md").write_text(
            "# Browser TLS\nProxy certificate verification is handled here.\n",
            encoding="utf-8",
        )
        (self.root / "reports" / "kernel.md").write_text(
            "# Kernel notes\nUnrelated scheduler observations.\n",
            encoding="utf-8",
        )
        index = {
            "schema_version": 1,
            "documents": [
                {"id": "DOC-BROWSER", "title": "Browser TLS report", "path": "reports/browser.md",
                 "kind": "report", "scope": "HOS 23.5.0 BrowserDll", "status": "active",
                 "evidence_classes": ["target_artifact_static"]},
                {"id": "DOC-KERNEL", "title": "Kernel notes", "path": "reports/kernel.md",
                 "kind": "agent_brief", "scope": "HOS 23.0.1", "status": "not_tested",
                 "evidence_classes": ["public_source"]},
            ],
            "research_tracks": [
                {"id": "TRACK-BROWSERDLL", "source_documents": ["DOC-BROWSER"]}
            ],
        }
        (self.root / "research" / "knowledge" / "index.json").write_text(
            json.dumps(index), encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_query_searches_source_content_and_returns_line_pointer(self):
        result = search(self.root, "proxy certificate")
        self.assertEqual([item["id"] for item in result], ["DOC-BROWSER"])
        self.assertEqual(result[0]["matched_lines"][0]["line"], 2)

    def test_filters_by_evidence_class_and_scope(self):
        result = search(self.root, "", evidence_class="target_artifact_static", scope="23.5.0")
        self.assertEqual([item["id"] for item in result], ["DOC-BROWSER"])

    def test_track_filter_limits_results_to_track_sources(self):
        result = search(self.root, "", track="TRACK-BROWSERDLL")
        self.assertEqual([item["id"] for item in result], ["DOC-BROWSER"])

    def test_all_query_terms_must_match(self):
        self.assertEqual(search(self.root, "proxy nonexistent"), [])

    def test_unknown_track_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "Unknown research track"):
            search(self.root, "", track="TRACK-MISSING")

    def test_query_or_filter_is_required(self):
        with self.assertRaisesRegex(ValueError, "Provide a search query"):
            search(self.root)

    def test_missing_source_still_returns_metadata_match(self):
        index_path = self.root / "research" / "knowledge" / "index.json"
        index = json.loads(index_path.read_text(encoding="utf-8"))
        index["documents"][0]["path"] = "reports/not-present.md"
        index_path.write_text(json.dumps(index), encoding="utf-8")
        result = search(self.root, "Browser TLS")
        self.assertEqual(result[0]["id"], "DOC-BROWSER")
        self.assertEqual(result[0]["matched_lines"], [])


if __name__ == "__main__":
    unittest.main()
