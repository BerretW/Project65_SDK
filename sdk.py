#!/usr/bin/env python3
"""Build standalone P65 v2 applications using cc65 (ca65 and ld65)."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
from p65_format import build_image, parse_image
from build_identity import git_identity, stamp_image, image_identity

NAME_RE = re.compile(r"[A-Z0-9_]{1,8}")

def project_manifest(value):
    path = Path(value)
    if not path.exists():
        path = ROOT / "examples" / value
    return (path / "p65.json" if path.is_dir() else path).resolve()

def load_manifest(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("manifest must be an object")
    if set(data) - {"name", "banks", "minimum_abi", "required_hardware"}:
        raise ValueError("unknown manifest fields")
    name = data.get("name")
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        raise ValueError("name must be 1–8 uppercase ASCII letters, digits or underscores")
    banks = data.get("banks")
    if not isinstance(banks, list) or not 1 <= len(banks) <= 32:
        raise ValueError("banks must be a list of 1–32 source paths")
    sources = []
    for bank in banks:
        if not isinstance(bank, str):
            raise ValueError("each bank must be a source path")
        source = (path.parent / bank).resolve()
        if not source.is_file() or source.suffix.lower() not in (".asm", ".s", ".c"):
            raise ValueError(f"missing source: {source}")
        sources.append(source)
    if any(p.suffix.lower() == ".c" for p in sources) and len(sources) != 1:
        raise ValueError("the C starter supports a single C source in one bank")
    for field in ("minimum_abi", "required_hardware"):
        if type(data.get(field, 3 if field == "minimum_abi" else 1)) is not int:
            raise ValueError(f"{field} must be an integer")
    if data.get("minimum_abi", 3) not in (2, 3):
        raise ValueError("SDK targets ABI 2 or 3")
    if data.get("required_hardware", 1) & ~0x23:
        raise ValueError("only EXRAM, PicoVGA and SD are supported by this kernel")
    return data, sources

def check_tools():
    for tool in ("ca65", "ld65", "cc65"):
        if shutil.which(tool) is None:
            raise ValueError(f"{tool} missing from PATH; install cc65")
        subprocess.run([tool, "--version"], check=True)

def build(project, output, provenance=True):
    path = project_manifest(project)
    data, sources = load_manifest(path)
    name = data["name"]
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    identity = git_identity(path.parent)
    with tempfile.TemporaryDirectory(prefix="p65-build-") as work:
        work = Path(work)
        binaries = []
        for i, source in enumerate(sources):
            obj, binary = work / f"{i}.o", work / f"{i}.bin"
            if source.suffix.lower() == ".c":
                asm = work / "main.s"
                subprocess.run(["cc65", "-t", "none", "--cpu", "65c02", "-O",
                                "-I", str(ROOT / "include"), "-o", str(asm), str(source)],
                               cwd=source.parent, check=True)
                subprocess.run(["ca65", "--cpu", "65c02", "-o", str(obj), str(asm)], check=True)
                # Older cc65 uses sp; recent builds use c_sp. Match compiler output.
                startup = work / "crt0.o"
                legacy = not re.search(r"\bc_sp\b", asm.read_text(encoding="utf-8"))
                subprocess.run(["ca65", "--cpu", "65c02", "-I", str(ROOT / "include"),
                                *(["-D", "SDK_LEGACY_SP=1"] if legacy else []),
                                "-o", str(startup), str(ROOT / "linker/crt0.asm")], check=True)
                subprocess.run(["ld65", "-C", str(ROOT / "linker/p65_c.cfg"),
                                "-o", str(binary), "-m", str(work / f"{i}.map"),
                                str(startup), str(obj), "--lib", "none.lib"], check=True)
            else:
                config = ROOT / "linker" / ("p65_bank0.cfg" if i == 0 else "p65_bank.cfg")
                subprocess.run(["ca65", "--cpu", "65c02", "-I", str(ROOT / "include"),
                                "-I", str(source.parent), "-o", str(obj), str(source)],
                               cwd=source.parent, check=True)
                subprocess.run(["ld65", "-C", str(config), "-o", str(binary),
                                "-m", str(work / f"{i}.map"), str(obj)], check=True)
            raw = binary.read_bytes()
            binaries.append(raw.ljust(0x4000, b"\0") if i < len(sources) - 1 else raw)
        image = build_image(binaries, name, 0, 0x8040,
                            minimum_abi=data.get("minimum_abi", 3),
                            required_hardware=data.get("required_hardware", 1) | 1)
        if provenance:
            image = stamp_image(image, identity)
        header = parse_image(image)
        # Write only after successful assembly, link and image validation.
        destination = output / f"{name}.P65"
        destination.write_bytes(image)
        for i in range(len(sources)):
            shutil.copyfile(work / f"{i}.map", output / f"{name}-bank{i}.map")
    print(f"{destination}: {header.image_size} bytes, {header.bank_count} bank(s), "
          f"CRC32 {header.image_crc32:08X}")
    return destination

def new(name, directory):
    name = name.upper()
    if not NAME_RE.fullmatch(name):
        raise ValueError("use a 1–8 character ASCII name")
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(ROOT / "templates/app/main.asm", path / "main.asm")
    data = json.loads((ROOT / "templates/app/p65.json").read_text())
    data["name"] = name
    (path / "p65.json").write_text(json.dumps(data, indent=2) + "\n")
    print(f"Created {path}; build with python sdk.py build {path}")

def inspect(path):
    image = Path(path).read_bytes()
    h = parse_image(image)
    identity = image_identity(image)
    print(json.dumps({"name": h.name, "bytes": h.image_size, "banks": h.bank_count,
                      "entry_bank": h.entry_bank, "entry_address": f"${h.entry_address:04X}",
                      "minimum_abi": h.minimum_abi, "required_hardware": h.required_hardware,
                      "crc32": f"{h.image_crc32:08X}",
                      "git": identity.label if identity else None}, indent=2))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="check the installed assembler and linker")
    p = sub.add_parser("build", help="build an example, a project directory or a manifest")
    p.add_argument("project", help="example name, directory, p65.json or 'all'")
    p.add_argument("--out", default=str(ROOT / "build"))
    p.add_argument("--no-provenance", action="store_true", help="make reproducible binaries")
    p = sub.add_parser("new", help="create a project from the assembly template")
    p.add_argument("name")
    p.add_argument("directory")
    p = sub.add_parser("inspect", help="validate and show P65 metadata")
    p.add_argument("file")
    args = parser.parse_args()
    try:
        if args.command == "check":
            check_tools()
        elif args.command == "new":
            new(args.name, args.directory)
        elif args.command == "inspect":
            inspect(args.file)
        elif args.command == "build":
            check_tools()
            projects = sorted((ROOT / "examples").glob("*/p65.json")) if args.project == "all" else [args.project]
            for project in projects:
                build(project, args.out, not args.no_provenance)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"SDK: {error}\n")

if __name__ == "__main__":
    main()
