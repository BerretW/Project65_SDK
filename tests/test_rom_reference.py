"""Keep documented ROM addresses aligned with the bundled public ABI."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = (ROOT / "include/kernel_api.inc").read_text()
REFERENCE = (ROOT / "docs/ROM-REFERENCE.md").read_text()
MEMORY = (ROOT / "docs/MEMORY-MAP.md").read_text()

class ROMReferenceTests(unittest.TestCase):
    def test_public_rom_addresses(self):
        symbols = re.findall(r"^(\w+)\s*=\s*\$(FF[0-9A-F]{2})\b", HEADER, re.M)
        self.assertGreater(len(symbols), 60)
        rows = [line.split("|")[1:3] for line in REFERENCE.splitlines()
                if re.match(r"^\| \$FF[0-9A-F]{2} \|", line)]
        for symbol, address in symbols:
            with self.subTest(symbol=symbol):
                self.assertTrue(any(addr.strip() == "$" + address
                                    and symbol in names.split()
                                    for addr, names in rows))

    def test_zero_page_arguments(self):
        for symbol, address in re.findall(
                r"^(OS_ZP_\w+)\s*=\s*\$([0-9A-F]{2})\b", HEADER, re.M):
            with self.subTest(symbol=symbol):
                self.assertTrue(any(row.startswith("| $" + address)
                                    and symbol in row
                                    for row in MEMORY.splitlines()))

    def test_request_offsets(self):
        for symbol, offset in re.findall(
                r"^(VFS_REQ_(?!SIZE)\w+)\s*=\s*(\d+)\b", HEADER, re.M):
            with self.subTest(symbol=symbol):
                self.assertTrue(any(row.startswith("| " + offset + " |")
                                    and symbol in row
                                    for row in REFERENCE.splitlines()))

if __name__ == "__main__":
    unittest.main()
