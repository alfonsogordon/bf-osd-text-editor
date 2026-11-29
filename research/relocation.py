"""Research only: no flashable HEX output."""
import hashlib, re, sys, unittest
OLD=0x08065B53
PTR=0x0803F368
SHARED=0x0804438C
NEW=0x080682C4
SHA="c8c38a6b6737e38337e5c76c5534fc55f5a87479f3addb2c92066dec15a0b424"
def read(m,a,n):
    return bytes(m[a+i] for i in range(n))
def word(n):
    return n.to_bytes(4,"little")
def plan(m,text):
    if not re.fullmatch("[A-Z0-9 ]{1,16}",text): raise ValueError("text")
    if read(m,OLD,9)!=b"DISARMED\0" or read(m,PTR,4)!=word(OLD) or read(m,SHARED,4)!=word(OLD+3): raise ValueError("reference")
    data=text.encode()+b"\0"
    if max(m)!=NEW-1 or not 0x08008000<=NEW<NEW+len(data)<=0x08100000: raise ValueError("storage")
    out=dict(m)
    out.update({PTR+i:v for i,v in enumerate(word(NEW))})
    out.update({NEW+i:v for i,v in enumerate(data)})
    verify(m,out,text)
    return out
def verify(m,out,text):
    expected=text.encode()+b"\0"
    if set(out)-set(m)!=set(range(NEW,NEW+len(expected))) or set(m)-set(out): raise ValueError("address delta")
    if any(out[a]!=v for a,v in m.items() if not PTR<=a<PTR+4): raise ValueError("unexpected change")
    if read(out,PTR,4)!=word(NEW) or read(out,NEW,len(expected))!=expected: raise ValueError("payload")
class Tests(unittest.TestCase):
    def setUp(self):
        self.m={NEW-1:0}
        for a,d in [(OLD,b"DISARMED\0"),(PTR,word(OLD)),(SHARED,word(OLD+3))]:
            self.m.update({a+i:v for i,v in enumerate(d)})
    def test_lengths(self):
        for t in ["FPV","DISARMED1","SQUADDING QUADS","SQUADDING QUADS1"]:
            out=plan(self.m,t)
            self.assertEqual(read(out,OLD,9),b"DISARMED\0")
    def test_reject(self):
        for t in ["","A"*17,"%d","abc"]:
            with self.assertRaises(ValueError): plan(self.m,t)
    def test_tamper(self):
        out=plan(self.m,"FPV")
        out[OLD]=0
        with self.assertRaises(ValueError): verify(self.m,out,"FPV")
    def test_collision(self):
        self.m[NEW]=0
        with self.assertRaises(ValueError): plan(self.m,"FPV")
if __name__=="__main__": unittest.main()
