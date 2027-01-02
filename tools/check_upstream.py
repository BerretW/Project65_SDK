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
    parser.add_argument("--joystick-local", type=Path, help="compare an already downloaded joystick.inc65")
    a=parser.parse_args()
    current=(ROOT/"include/kernel_api.inc").read_bytes()
    if a.local:
        upstream=a.local.read_bytes()
    else:
        url=f"https://raw.githubusercontent.com/BerretW/Project65/{a.ref}/Firmware/src/kernel_api.inc"
        with urlopen(url, timeout=30) as f:
            upstream=f.read()
    def compare(current, upstream, name):
        if current == upstream:
            print(f"{name} snapshot matches upstream.")
            return True
        print(f"{name} drift detected; review before updating:")
        sys.stdout.writelines(difflib.unified_diff(current.decode().splitlines(True),upstream.decode().splitlines(True),fromfile="SDK",tofile="upstream"))
        return False

    api_ok = compare(current, upstream, "Kernel API")
    if a.local and not a.joystick_local:
        return int(not api_ok)  # preserve existing offline single-header usage
    if a.joystick_local:
        upstream_joy=a.joystick_local.read_bytes()
    else:
        url=f"https://raw.githubusercontent.com/BerretW/Project65/{a.ref}/Firmware/src/joystick.inc65"
        with urlopen(url, timeout=30) as f:
            upstream_joy=f.read()
    joy_ok=compare((ROOT/"include/p65_joystick.inc").read_bytes(),upstream_joy,"Joystick")
    return int(not (api_ok and joy_ok))
if __name__=="__main__":
    sys.exit(main())
