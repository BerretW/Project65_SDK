"""Execute linked example binaries with a mock CS3 and audio bus."""
from pathlib import Path
import tempfile
import unittest
import sys
from py65.devices.mpu65c02 import MPU
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import sdk

class Bus:
    def __init__(self, data, raw):
        self.mem=bytearray(65536)
        self.mem[0x8000:0x8000+len(data)]=data
        self.mem[0xC0FF]=0xA6
        self.mem[0xC030]=raw
        self.writes=[]
        self.reads=[]
        for addr in [0xFF18,0xFF0C,0xFF09,0xFF15,0xFF1B,0xFF12,0xFF0F]:
            self.mem[addr]=0x60
        self.mem[0x1FE]=0xFF
        self.mem[0x1FF]=0x6F
    def __getitem__(self, addr):
        if 0xC000<=addr<=0xC0FF: self.reads.append(addr)
        return self.mem[addr]
    def __setitem__(self, addr, value):
        if 0xC000<=addr<=0xC0FF: self.writes.append((addr,value))
        self.mem[addr]=value

def run(name, serial, raw=0x7f):
    with tempfile.TemporaryDirectory() as tmp:
        data=sdk.build(name,tmp,False).read_bytes()
    bus=Bus(data,raw)
    cpu=MPU(memory=bus,pc=0x8040)
    cpu.sp=0xFD
    printed=[]
    bus.labels=[]
    for _ in range(500000):
        if cpu.pc==0x7000: return bus,printed
        if cpu.pc==0xFF1B: printed.append(cpu.a)
        if cpu.pc==0xFF09: bus.labels.append(cpu.a)
        if cpu.pc in (0xFF12,0xFF0F):
            cpu.a=serial.pop(0) if serial else ord("Q")
            cpu.p &= ~1
        cpu.step()
    raise AssertionError("example hung")

class IOTests(unittest.TestCase):
    def test_cs3(self):
        for raw,mask,label in [(0xff,0,b""),(0x7f,0x80,b"R"),
                               (0xbf,0x40,b"D"),(0xdf,0x20,b"L"),
                               (0xef,0x10,b"U"),(0xf7,8,b"A"),
                               (0xfb,4,b"B"),(0x73,0x8c,b"RAB"),
                               (0xfc,0,b"")]:
            with self.subTest(raw=raw):
                bus,printed=run("joyread",[ord("Q")],raw)
                self.assertIn(0xC030,bus.reads)
                self.assertEqual(printed,[mask])
                self.assertEqual(bytes(bus.labels),b" "+label)
                self.assertFalse(bus.writes)
    def test_c_joy(self):
        for raw,mask in [(0xff,0),(0x7f,0x80),(0xbf,0x40),(0xdf,0x20),
                         (0xef,0x10),(0xf7,8),(0xfb,4),(0x73,0x8c),(0xfc,0)]:
            with self.subTest(raw=raw):
                bus,_=run("ioprobe_c",[ord("Q")],raw)
                self.assertEqual(bytes(bus.labels),f"{mask:02X}".encode("ascii"))
                self.assertFalse(bus.writes)
    def test_audio(self):
        bus,_=run("audiotest",[ord("Q")])
        expected=[27,9,0,0,27,9,5,1,1,27,9,1,5,0,184,1,51,1,27,9,0,0,27,9,5,1,0]
        self.assertEqual(bus.writes,[(0xC0F0,b) for b in expected])
    def test_c_io(self):
        bus,_=run("ioprobe_c",[ord("T"),ord("S"),ord("Q")])
        self.assertIn(0xC030,bus.reads)
        self.assertTrue(bus.writes)
        self.assertTrue(all(addr==0xC0F0 for addr,_ in bus.writes))
        self.assertEqual([v for _,v in bus.writes][-5:],[27,9,5,1,0])

if __name__=="__main__": unittest.main()
