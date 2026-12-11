import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "hypotheses"))
import generate_amiibo_variants as amiibo
import generate_ble_advertising_cases as ble
import generate_hid_descriptors as hid

class GeneratorTests(unittest.TestCase):
    def test_amiibo_mutations_preserve_tag_length_and_are_independent(self):
        base = bytes(i % 256 for i in range(amiibo.NTAG215_BYTES))
        with tempfile.TemporaryDirectory() as td:
            manifest = amiibo.generate(base, [(0x20, 0xAA), (0x21, 0xBB)], Path(td))
            self.assertEqual(len(manifest["variants"]), 2)
            outputs = [ (Path(td) / row["file"]).read_bytes() for row in manifest["variants"] ]
            self.assertTrue(all(len(item) == 540 for item in outputs))
            self.assertEqual(outputs[0][0x20], 0xAA)
            self.assertEqual(outputs[0][0x21], base[0x21])
            self.assertEqual(outputs[1][0x20], base[0x20])
            self.assertEqual(outputs[1][0x21], 0xBB)

    def test_amiibo_rejects_non_ntag215_length(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                amiibo.generate(b"short", [(0, 1)], Path(td))

    def test_hid_cases_change_only_expected_single_site(self):
        cases = hid.corpus()
        base = cases[0][2]
        self.assertEqual(len(cases), 7)
        for name, _, data in cases[1:5]:
            diffs = [i for i, (a, b) in enumerate(zip(base, data)) if a != b]
            self.assertEqual(len(diffs), 1, name)
            self.assertEqual(len(base), len(data), name)
        self.assertEqual(cases[5][2], base[:-1])
        self.assertEqual(cases[6][2], base[:-1] + b"\x0c" + base[-1:])

    def test_ble_cases_are_offline_ad_structures_with_expected_mutations(self):
        cases = ble.corpus()
        self.assertEqual(len(cases), 6)
        base = cases[0][2]
        self.assertEqual(base, bytes.fromhex("02 01 06 04 09 54 45 53"))
        self.assertEqual(cases[1][2][0], 0x1f)
        self.assertEqual(cases[2][2][0], 1)
        self.assertEqual(cases[3][2][4], 0)
        self.assertEqual(cases[4][2], base[:-1])
        self.assertEqual(len(cases[5][2]), 32)

if __name__ == "__main__":
    unittest.main()
