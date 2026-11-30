from pathlib import Path
import struct,functools,operator
p=Path(__file__).parent; snap=(p/'TARRACO_128_V140.sna').read_bytes()
w=lambda x:struct.pack('<H',x)
banks={n:snap[27+i*16384:27+(i+1)*16384] for i,n in enumerate((5,2,0))}
banks.update({n:snap[49183+i*16384:49183+(i+1)*16384] for i,n in enumerate((1,3,4,6,7))})
assert snap[49179:49183]==b'\x00\x80\x10\x00'
assert all(len(b)==16384 for b in banks.values())
# Standard ROM LD-BYTES (48K ROM on 128K), flag FF, carry set for LOAD.
# Loader and stack live in bank 5 at 5E00..5FFF, outside display and destinations.
base=0x5e00
code=bytearray(b'\xf3\x31\x00\x60\xed\x56') # DI; LD SP,6000; IM 1
fix=[]; blocks=[]
def page(n):
 code.extend(b'\x3e'+bytes([0x10+n])+b'\x01\xfd\x7f\xed\x79\x32\x5c\x5b') # BANKM mirror

def load(addr,data):
 code.extend(b'\xdd\x21'+w(addr)+b'\x11'+w(len(data))+b'\x3e\xff\x37\xcd\x56\x05\xf3\xd2')
 fix.append(len(code));code.extend(b'\x00\x00');blocks.append((addr,data))
page(0)
load(0x4000,banks[5][:6912])
load(0x7200,banks[5][0x3200:])
load(0x8000,banks[2])
for n in (0,1,3,4,6,7):
 page(n);load(0xc000,banks[n])
page(0);code.extend(b'\xc3\x00\x80')
fail=base+len(code);code.extend(b'\x3e\x02\xd3\xfe\x18\xfe')
for i in fix: code[i:i+2]=w(fail)
assert len(code)<0x180
# BASIC line 10: CLEAR 24063: LOAD "" CODE: RANDOMIZE USR 24064
num=lambda n: str(n).encode()+b'\x0e\x00\x00'+w(n)+b'\x00'
line=bytes([0xfd])+num(base-1)+b':'+bytes([0xef])+b'""'+bytes([0xaf])+b':'+bytes([0xf9,0xc0])+num(base)+b'\r'
basic=b'\x00\x0a'+w(len(line))+line

def block(flag,data):
 payload=bytes([flag])+data;payload+=bytes([functools.reduce(operator.xor,payload,0)])
 return w(len(payload))+payload

def header(kind,name,n,p1,p2):return block(0,bytes([kind])+name.encode().ljust(10,b' ')+w(n)+w(p1)+w(p2))
tap=header(0,'TARRACO128',len(basic),10,len(basic))+block(255,basic)+header(3,'LOADER128',len(code),base,32768)+block(255,code)
for addr,data in blocks:tap+=block(255,data)
# Parse the TAP again and simulate the loader's actual instructions and ROM block calls.
parsed=[];i=0
while i<len(tap):
 n=int.from_bytes(tap[i:i+2],'little');d=tap[i+2:i+2+n];assert len(d)==n and functools.reduce(operator.xor,d,0)==0;parsed.append(d);i+=n+2
assert i==len(tap) and len(parsed)==13
ram={n:bytearray(16384) for n in range(8)};ram[5][base-0x4000:base-0x4000+len(code)]=code
pc=base;current=0;ti=4;carry=False;sp=0;A=0;BC=0;DE=0;IX=0
while True:
 j=pc-base;op=code[j];pc+=1
 if op==0xf3:pass
 elif op==0x31:sp=int.from_bytes(code[j+1:j+3],'little');pc+=2
 elif op==0xed:
  sub=code[j+1];pc+=1
  if sub==0x79:assert BC==0x7ffd and A&0xf8==0x10;current=A&7
  else:assert sub==0x56
 elif op==0x3e:A=code[j+1];pc+=1
 elif op==0x01:BC=int.from_bytes(code[j+1:j+3],'little');pc+=2
 elif op==0x32:assert code[j+1:j+3]==b'\x5c\x5b';ram[5][0x1b5c]=A;pc+=2
 elif op==0xdd:assert code[j+1]==0x21;IX=int.from_bytes(code[j+2:j+4],'little');pc+=3
 elif op==0x11:DE=int.from_bytes(code[j+1:j+3],'little');pc+=2
 elif op==0x37:carry=True
 elif op==0xcd:
  assert code[j+1:j+3]==b'\x56\x05' and carry and A==255;pc+=2
  d=parsed[ti];ti+=1;assert d[0]==255 and len(d)==DE+2
  bank=5 if IX<0x8000 else 2 if IX<0xc000 else current
  off=IX&0x3fff;assert off+DE<=16384;ram[bank][off:off+DE]=d[1:-1]
  carry=True
 elif op==0xd2:assert carry;pc+=2
 elif op==0xc3:assert code[j+1:j+3]==b'\x00\x80';break
 else:raise AssertionError(hex(op))
assert ti==len(parsed) and current==0 and sp==0x6000
for n in (0,1,2,3,4,6,7):assert ram[n]==banks[n],n
assert ram[5][:6912]==banks[5][:6912] and ram[5][0x3200:]==banks[5][0x3200:]
out=p/'TARRACO_128_V140.tap';out.write_bytes(tap)
print(out,len(tap),'bytes;',len(parsed),'blocks; loader',len(code),'bytes; all 7 full banks and bank 5 resources verified')
