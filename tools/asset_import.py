"""Extract a single 4bpp sprite and its RGB333 palette from P65 Asset Editor export."""
import argparse
from pathlib import Path
import re

def extract(source, name):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError("invalid asset identifier")
    label = "p65_asset_" + name
    m = re.search(r"^" + label + r"_palette\s*=\s*(\d+)\s*$", source, re.M)
    if not m or not 0 <= int(m[1]) <= 15:
        raise ValueError("asset palette missing or invalid")
    def block(symbol, length):
        match = re.search(r"^" + symbol + r":\s*\n((?:[ \t]*\.byte[^\n]*\n?)+)", source, re.M)
        if not match:
            raise ValueError(f"{symbol} missing")
        values = []
        for line in match[1].splitlines():
            tokens = line.strip().removeprefix(".byte").strip().split(",")
            if not all(re.fullmatch(r"\$[0-9A-Fa-f]{2}", t.strip()) for t in tokens):
                raise ValueError(f"{symbol}: invalid exported byte")
            values.extend(int(t.strip()[1:], 16) for t in tokens)
        if len(values) != length:
            raise ValueError(f"{symbol}: expected {length} bytes, got {len(values)}")
        return values
    colors = block("p65_palette_" + m[1], 32)
    pixels = block(label, 128)
    if any((lo & 0x88) or hi > 7 for lo, hi in zip(colors[::2], colors[1::2])):
        raise ValueError("invalid RGB333 palette")
    def emit(symbol, data):
        return symbol + ":\n" + "".join("    .byte " + ", ".join(f"${b:02X}" for b in data[i:i+16]) + "\n"
                                       for i in range(0, len(data), 16))
    return "; Extracted from P65 Asset Editor: " + name + "\n" + emit("sdk_asset_palette", colors) + emit("sdk_asset_pixels", pixels)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("export", type=Path)
    p.add_argument("sprite")
    p.add_argument("output", type=Path)
    a = p.parse_args()
    try:
        a.output.write_text(extract(a.export.read_text(encoding="utf-8"), a.sprite), encoding="utf-8")
    except (OSError, ValueError) as error:
        p.exit(1, f"{error}\n")

if __name__ == "__main__":
    main()
