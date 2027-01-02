"""Read-only drift check; no automatic changes to the SDK."""
import argparse
from pathlib import Path
from urllib.request import urlopen
import difflib
import sys

ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--local", type=Path, help="compare an already downloaded firmware header")
    a=parser.parse_args()
    current=(ROOT/"include/kernel_api.inc").read_bytes()
    if a.local:
        upstream=a.local.read_bytes()
    else:
        url=f"https://raw.githubusercontent.com/BerretW/Project65/{a.ref}/Firmware/src/kernel_api.inc"
        with urlopen(url, timeout=30) as f:
            upstream=f.read()
    if current==upstream:
        print("Kernel API snapshot matches upstream.")
        return 0
    print("Kernel API drift detected; review before updating:")
    sys.stdout.writelines(difflib.unified_diff(current.decode().splitlines(True),upstream.decode().splitlines(True),fromfile="SDK",tofile="upstream"))
    return 1
if __name__=="__main__":
    sys.exit(main())
