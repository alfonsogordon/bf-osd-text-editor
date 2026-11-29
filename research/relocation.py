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
    def test_serialization(self):
        lines=[]
        for a,v in sorted(self.m.items()):
            lines.extend([record(4,0,(a>>16).to_bytes(2,"big")),record(0,a&65535,bytes([v]))])
        lines.append(record(1,0,b""))
        raw=("\n".join(lines)+"\n").encode()
        for text in ["FPV","DISARMED1","SQUADDING QUADS","SQUADDING QUADS1"]:
            out=plan(self.m,text)
            encoded=serialize(raw,self.m,out)
            verify(self.m,reparse_output(encoded),text)
            with self.assertRaises(ValueError):
                reparse_output(encoded.replace(":00000001FF",":00000001FE"))
    def test_collision(self):
        self.m[NEW]=0
        with self.assertRaises(ValueError): plan(self.m,"FPV")
def record(t,a,d):
    r=bytes([len(d)])+a.to_bytes(2,"big")+bytes([t])+d
    return ":"+(r+bytes([-sum(r)%256])).hex().upper()
def serialize(raw,m,out):
    lines=[]; base=0
    for line in raw.decode().splitlines():
        r=bytes.fromhex(line[1:]); t=r[3]; a=int.from_bytes(r[1:3],"big")
        if t==4: base=int.from_bytes(r[4:-1],"big")<<16
        if t==0:
            d=bytes(out[base+a+i] for i in range(r[0]))
            lines.append(record(t,a,d))
        elif t==1:
            extra=sorted(set(out)-set(m))
            for k in extra:
                lines.append(record(4,0,(k>>16).to_bytes(2,"big")))
                lines.append(record(0,k&65535,bytes([out[k]])))
            lines.append(line)
        else: lines.append(line)
    return "\n".join(lines)+"\n"
def reparse_output(s):
    m={};base=0; eof=False
    for line in s.splitlines():
        if eof: raise ValueError("after EOF")
        r=bytes.fromhex(line[1:])
        if len(r)!=r[0]+5 or sum(r)%256: raise ValueError("output checksum")
        t=r[3];a=int.from_bytes(r[1:3],"big");d=r[4:-1]
        if t==4: base=int.from_bytes(d,"big")<<16
        elif t==0:
            for i,v in enumerate(d):
                k=base+a+i
                if k in m: raise ValueError("output overlap")
                m[k]=v
        elif t==1: eof=True
        elif t!=5: raise ValueError("output type")
    if not eof: raise ValueError("missing EOF")
    return m
def inspect_hex(path):
    raw=open(path,"rb").read()
    if hashlib.sha256(raw).hexdigest()!=SHA: raise ValueError("unknown original")
    m={}; base=0; eof=False
    for line in raw.splitlines():
        if eof or not line.startswith(b":"): raise ValueError("record order")
        r=bytes.fromhex(line[1:].decode())
        if len(r)<5 or len(r)!=r[0]+5 or sum(r)%256: raise ValueError("checksum or length")
        a=int.from_bytes(r[1:3],"big"); t=r[3]; d=r[4:-1]
        if t==4 and len(d)==2 and a==0: base=int.from_bytes(d,"big")<<16
        elif t==0 and a+len(d)<=65536:
            for i,v in enumerate(d):
                k=base+a+i
                if k in m: raise ValueError("overlap")
                m[k]=v
        elif t==1 and not d and a==0: eof=True
        elif t==5 and len(d)==4 and a==0: pass
        else: raise ValueError("unsupported record")
    if not eof or len(m)!=394316: raise ValueError("image size")
    for text in ["FPV","DISARMED1","SQUADDING QUADS","SQUADDING QUADS1"]:
        out=plan(m,text)
        encoded=serialize(raw,m,out)
        verify(m,reparse_output(encoded),text)
        print(text, "PASS", "changed",sum(out[a]!=v for a,v in m.items()),"added",len(out)-len(m))
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--inspect": inspect_hex(sys.argv[2])
    else: unittest.main()

