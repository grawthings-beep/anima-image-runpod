import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from retire_apps import HASHES, retire


class RetireAppsTests(unittest.TestCase):
    def test_only_unedited_releases_inside_the_managed_folder_are_removed(self):
        known = hashlib.sha256(b"release").hexdigest()
        hashes = {"one.app.json": [known], "two.app.json": [known]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            retire(root, hashes)
            folder = root / "Anima Apps"
            self.assertFalse(folder.exists())
            folder.mkdir()
            (folder / "one.app.json").write_bytes(b"release")
            (folder / "two.app.json").write_bytes(b"edited")
            (folder / "personal.app.json").write_bytes(b"release")
            (root / "one.app.json").write_bytes(b"release")
            (root / "batch.json").write_bytes(b"graph")
            retire(root, hashes)
            retire(root, hashes)
            self.assertFalse((folder / "one.app.json").exists())
            self.assertEqual((folder / "two.app.json").read_bytes(), b"edited")
            self.assertEqual((folder / "personal.app.json").read_bytes(), b"release")
            self.assertEqual((root / "one.app.json").read_bytes(), b"release")
            self.assertEqual((root / "batch.json").read_bytes(), b"graph")

    def test_empty_managed_folder_with_old_receipt_is_removed(self):
        hashes = json.loads(HASHES.read_text(encoding="utf-8"))
        self.assertEqual(len(hashes), 7)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "Anima Apps"
            folder.mkdir()
            (folder / ".installed-apps.json").write_text(json.dumps({k: v[0] for k, v in hashes.items()}))
            retire(Path(tmp), hashes)
            self.assertFalse(folder.exists())
