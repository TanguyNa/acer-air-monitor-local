"""Offline patch of the one validated AM100 sector. Does not flash hardware."""
import argparse, hashlib, ipaddress
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('--dns',required=True);a=p.parse_args()
b=bytearray(Path(a.input).read_bytes()); sector=0 if len(b)==4096 else 0x90000
if len(b) not in (4096,2097152) or hashlib.sha256(b[sector:sector+4096]).hexdigest()!='df8d33ef5afc365ea3e1fb7f748afb27dd12da449e732fac33c1a021a54586b6':p.error('Unsupported original sector')
def mov(imm,top):
    h1=(0xf2c0 if top else 0xf240)|((imm>>12)&15)|(((imm>>11)&1)<<10)
    h2=(((imm>>8)&7)<<12)|0x300|(imm&255)
    return h1.to_bytes(2,'little')+h2.to_bytes(2,'little')
n=int.from_bytes(ipaddress.IPv4Address(a.dns).packed,'little'); patch=bytes.fromhex('02280ad2dff86824936833b128b921b1')+mov(n&65535,False)+mov(n>>16,True)+bytes.fromhex('13607047');b[sector+0xf6c:sector+0xf6c+28]=patch
with open(a.output,'xb') as f:f.write(b)
print(hashlib.sha256(b).hexdigest())
