import json
from pathlib import Path
import tempfile
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import sdk
from p65_format import parse_image
from asset_import import extract

class SDKTests(unittest.TestCase):
    def test_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, banks, hw in [("hello", 1, 1), ("hello_c", 1, 1),
                                    ("bankdemo", 2, 1), ("fileread", 1, 1),
                                    ("starhunt", 1, 3), ("assetdemo", 1, 3),
                                    ("joyread", 1, 1), ("audiotest", 1, 3), ("ioprobe_c", 1, 1)]:
                with self.subTest(name=name):
                    p = sdk.build(name, tmp, False)
                    data = p.read_bytes()
                    h = parse_image(data)
                    self.assertEqual((h.bank_count, h.required_hardware, h.entry_address),
                                     (banks, hw, 0x8040))
                    self.assertEqual(sdk.build(name, tmp, False).read_bytes(), data)
                    self.assertTrue((Path(tmp) / (h.name + "-bank0.map")).is_file())

    def test_asset_export(self):
        root = ROOT / "examples/assetdemo"
        text = (root / "assets.inc65").read_text()
        self.assertEqual(extract(text, "S1"), (root / "asset.inc65").read_text())
        with self.assertRaises(ValueError):
            extract(text, "UNKNOWN")
        with self.assertRaises(ValueError):
            extract(text.replace("$00, ", "", 1), "S1")

    def test_new_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "my project"
            sdk.new("demo", path)
            out = sdk.build(path, Path(tmp) / "out", False)
            self.assertEqual(parse_image(out.read_bytes()).name, "DEMO")
            with self.assertRaises(FileExistsError):
                sdk.new("demo", path)
            manifest = path / "p65.json"
            data = json.loads(manifest.read_text())
            data["required_hardware"] = 4
            manifest.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                sdk.load_manifest(manifest)

if __name__ == "__main__":
    unittest.main()
