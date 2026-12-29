"""Optional functional smoke test against Project65 Studio CLI and profile-F ROM."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

class Machine:
    def __init__(self, cli, rom):
        self.proc = subprocess.Popen([str(cli), "--board", "v11", "--exram",
                                      "--pico-slot", "15", "--pga-sd-volatile",
                                      "--interactive", str(rom)],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    def command(self, line):
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()
        result = json.loads(self.proc.stdout.readline())
        assert result["ok"], result
        return result
    def output(self, steps=1000000):
        self.command(f"run {steps}")
        return bytes.fromhex(self.command("serial-read 65536")["hex"])
    def send(self, data):
        if isinstance(data, str):
            data = data.encode("ascii")
        if data:
            self.command("serial-send " + data.hex())
        return self.output()
    def prompt(self, command=b""):
        out = self.send(command)
        for _ in range(60):
            if out.endswith(b"> "):
                return out
            out += self.output(2000000)
        raise AssertionError(out)
    def shell(self, command, expected):
        out = self.prompt(command + "\r")
        assert expected in out, (command, out)
        return out
    def close(self):
        self.command("quit")
        self.proc.communicate(timeout=10)
        assert self.proc.returncode == 0

def test(cli, rom, shell, build):
    with tempfile.TemporaryDirectory(prefix="p65-smoke-") as temp:
        temp = Path(temp)
        m = Machine(cli, rom)
        try:
            for name in ("SHELL", "HELLO", "HELLOC", "BANKDEMO", "FILEREAD", "STARHUNT", "ASSET"):
                source = shell if name == "SHELL" else build / (name + ".P65")
                target = temp / (name + ".P65")
                shutil.copyfile(source, target)
                m.command(f"sd-import-p65 /{name}.P65 {target}")
            demo = temp / "DEMO.TXT"
            shutil.copyfile(ROOT / "examples/fileread/DEMO.TXT", demo)
            m.command(f"sd-import /DEMO.TXT {demo}")
            m.prompt()
            for name, message in [("HELLO", b"HELLO FROM P65"),
                                  ("HELLOC", b"HELLO FROM C"),
                                  ("BANKDEMO", b"RETURNED TO BANK 0")]:
                m.shell(f"XRUN SD:/{name}.P65", message)
            m.shell("COPY SD:/DEMO.TXT RAM:/DEMO", b"Copied.")
            out = m.shell("XRUN SD:/FILEREAD.P65", b"FILE READ OK")
            assert b"Hello from a file on Project65!" in out
            out = m.send("XRUN SD:/STARHUNT.P65\r")
            assert b"STARHUNT" in out, out
            # 3 targets at (3,2), (10,6), (5,8), from (0,0).
            out = b""
            for key in "dddssdddddddssssaaaaass":
                out += m.send(key)
            if not out.endswith(b"> "):
                out += m.prompt()
            assert out.count(b"STAR COLLECTED") == 3 and b"ALL STARS FOUND!" in out, out
            assert b"EXRAM OK" in out, out
            out = m.send("XRUN SD:/ASSET.P65\r")
            assert b"ASSET EDITOR SPRITE" in out, out
            m.prompt(b"q")
            print("SDK emulator: assembly, C, bank call, VFS read, sprite game and asset demo PASS")
        finally:
            m.close()

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("cli", "rom", "shell"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--build", type=Path, default=ROOT / "build")
    a = p.parse_args()
    test(a.cli.resolve(), a.rom.resolve(), a.shell.resolve(), a.build.resolve())
