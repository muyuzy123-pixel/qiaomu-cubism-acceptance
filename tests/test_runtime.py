import json
from pathlib import Path
import tempfile
import unittest
from scripts.check_runtime import audit, Invalid


class RuntimeTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "export"
        self.root.mkdir()
        self.entry = self.root / "demo.model3.json"
        self.doc = {"Version": 3, "FileReferences": {"Textures": ["tex/a.png"], "Moc": "a.moc3",
                    "Expressions": [{"Name":"smile", "File": "smile.json"}],
                    "Motions": {"Idle":[{"File":"idle.json","Sound":"voice.wav"}]}}}
        for name in ("tex/a.png", "a.moc3", "smile.json", "idle.json", "voice.wav"):
            p = self.root / name
            p.parent.mkdir(exist_ok=True)
            p.write_bytes(b"synthetic-test-bytes")
        self.write()

    def write(self):
        self.entry.write_text(json.dumps(self.doc))

    def test_inventory_and_evidence_boundary(self):
        r = audit(self.entry)
        self.assertEqual(len(r["files"]), 6)
        self.assertEqual(r["viewer"], "unobserved")
        self.assertEqual(r["sdk_export"], "unobserved")
        (self.root/"idle.json").write_bytes(b"changed fixture")
        self.assertNotEqual(r["inventory_sha256"], audit(self.entry)["inventory_sha256"])

    def test_missing_motion_sound(self):
        (self.root/"voice.wav").unlink()
        with self.assertRaises(Invalid): audit(self.entry)

    def test_reference_boundary(self):
        for path in ("../other", "/outside", "C:/file", "https://example.org/a", "a\\b", "%2e%2e/a"):
            with self.subTest(path=path):
                self.doc["FileReferences"]["Moc"] = path
                self.write()
                with self.assertRaises(Invalid): audit(self.entry)

    def test_directory_symlink(self):
        real = self.root.parent/"other"
        (self.root/"tex").rename(real)
        (self.root/"tex").symlink_to(real, target_is_directory=True)
        with self.assertRaises(Invalid): audit(self.entry)

    def test_leaf_symlink(self):
        p = self.root/"voice.wav"
        p.unlink()
        p.symlink_to(self.root/"idle.json")
        with self.assertRaises(Invalid): audit(self.entry)

    def test_missing_moc_and_invalid_schema(self):
        for value in (None, {}, {"Version":3,"FileReferences":{"Textures":[]}}):
            self.entry.write_text(json.dumps(value))
            with self.assertRaises(Invalid): audit(self.entry)

    def test_duplicate_keys(self):
        self.entry.write_text('{"Version":3,"Version":3}')
        with self.assertRaises(Invalid): audit(self.entry)

    def test_unknown_reference_type(self):
        self.doc["FileReferences"]["FutureResource"] = "new.bin"
        self.write()
        with self.assertRaises(Invalid): audit(self.entry)

    def test_empty_resource(self):
        (self.root/"a.moc3").write_bytes(b"")
        with self.assertRaises(Invalid): audit(self.entry)

    def test_malformed_group(self):
        self.doc["FileReferences"]["Motions"] = {"Talk":"invalid"}
        self.write()
        with self.assertRaises(Invalid): audit(self.entry)
