"""Small instruction interpreter for the emitted Z80 subset. Not a Spectrum emulator:
HALT is modeled as a frame boundary; no raster, ROM, timing, contention, or interrupt latency.
Tests actual binary execution and memory writes, not visual performance.
"""
from pathlib import Path
import json,struct
P=Path(__file__).parent
S=json.loads((P/'symbols.json').read_text())
M=bytearray(65536);M[0x4000:]=(P/'TARRACO_V061.sna').read_bytes()[27:]
class CPU:
 def __init__(self):self.r=[0]*8;self.alt=[0]*8;self.alt_flags=(False,False);self.pc=0x8000;self.sp=0xffee;self.ix=self.iy=0;self.z=self.c=False;self.iff=False;self.keys=set();self.steps=0;self.halts=0;self.write_guard=None
 def rd(self):a=M[self.pc];self.pc=(self.pc+1)&65535;return a
 def word(self):a=self.rd();return a+256*self.rd()
 def get16(self,i):return self.r[i]*256+self.r[i+1]
 def set16(self,i,v):self.r[i]=(v>>8)&255;self.r[i+1]=v&255
 def put(self,a,v):
  a&=65535
  if self.write_guard:self.write_guard(a,v&255)
  M[a]=v&255
 def readw(self,a):return M[a]+256*M[(a+1)&65535]
 def writew(self,a,v):self.put(a,v);self.put(a+1,v>>8)
 def push(self,v):self.sp=(self.sp-2)&65535;self.writew(self.sp,v)
 def pop(self):v=self.readw(self.sp);self.sp=(self.sp+2)&65535;return v
 def get(self,i):return M[self.get16(4)] if i==6 else self.r[i]
 def set(self,i,v):
  if i==6:self.put(self.get16(4),v)
  else:self.r[i]=v&255
 def flag(self):return (0x40 if self.z else 0)|(1 if self.c else 0)
 def flags(self,v):self.z=bool(v&0x40);self.c=bool(v&1)
 def alu(self,n,v):
  a=self.r[7]
  if n==0:t=a+v;self.c=t>255
  elif n==2 or n==7:t=a-v;self.c=t<0
  elif n==4:t=a&v;self.c=False
  elif n==5:t=a^v;self.c=False
  elif n==6:t=a|v;self.c=False
  else:raise AssertionError(('alu',n))
  t&=255;self.z=t==0
  if n!=7:self.r[7]=t
 def port(self,p):
  if p&255==0x1f:return 0
  v=255
  for port,bit in self.keys:
   if p==port:v&=~(1<<bit)
  return v
 def cond(self,o):return {0: not self.z,1:self.z,2:not self.c,3:self.c}[(o>>3)&3]
 def step(self):
  self.steps+=1;here=self.pc;o=self.rd();r=self.r
  if o==0x76:
   assert self.iff,('HALT with DI',hex(here));self.halts+=1;return 'halt'
  if o in (0x00,0xf3,0xfb):
   if o!=0:self.iff=o==0xfb
  elif o==0x10:
   d=self.rd();r[0]=(r[0]-1)&255
   if r[0]:self.pc=(self.pc+(d if d<128 else d-256))&65535
  elif o in (0x18,0x20,0x28,0x30,0x38):
   d=self.rd();ok=o==0x18 or self.cond(o)
   if ok:self.pc=(self.pc+(d if d<128 else d-256))&65535
  elif o==0xc3 or o in (0xc2,0xca,0xd2,0xda):
   a=self.word()
   if o==0xc3 or self.cond(o):self.pc=a
  elif o in (0xcd,0xc4):
   a=self.word()
   if o==0xcd or self.cond(o):self.push(self.pc);self.pc=a
  elif o==0xc9 or o in (0xc0,0xc8,0xd0,0xd8):
   if o==0xc9 or self.cond(o):self.pc=self.pop()
  elif o in (0x01,0x11,0x21,0x31):
   v=self.word()
   if o==0x31:self.sp=v
   else:self.set16((o>>3)&6,v)
  elif o in (0x03,0x13,0x23,0x0b,0x1b,0x2b):i=(o>>3)&6;self.set16(i,self.get16(i)+(1 if o&8==0 else -1))
  elif o in (0x09,0x19,0x29,0x39):
   i=(o>>3)&6;t=self.get16(4)+(self.sp if i==6 else self.get16(i));self.c=t>65535;self.set16(4,t)
  elif o in (0xc5,0xd5,0xe5,0xf5):i=(o>>3)&6;self.push((r[7]<<8)|self.flag() if i==6 else self.get16(i))
  elif o in (0xc1,0xd1,0xe1,0xf1):
   i=(o>>3)&6;v=self.pop()
   if i==6:r[7]=v>>8;self.flags(v)
   else:self.set16(i,v)
  elif o==0x3a:r[7]=M[self.word()]
  elif o==0x32:self.put(self.word(),r[7])
  elif o==0x2a:self.set16(4,self.readw(self.word()))
  elif o==0x22:self.writew(self.word(),self.get16(4))
  elif o==0x1a:r[7]=M[self.get16(2)]
  elif o==0x12:self.put(self.get16(2),r[7])
  elif o==0x08:r[7],self.alt[7]=self.alt[7],r[7];(self.z,self.c),self.alt_flags=self.alt_flags,(self.z,self.c)
  elif o==0xd9:r[:6],self.alt[:6]=self.alt[:6],r[:6]
  elif o==0xeb:d=self.get16(2);self.set16(2,self.get16(4));self.set16(4,d)
  elif o==0x2f:r[7]^=255
  elif o in (0xdb,0xd3):
   p=self.rd()
   if o==0xdb:r[7]=self.port(p)
  elif o&0xc7==0x06:self.set((o>>3)&7,self.rd())
  elif o&0xc7 in (4,5):
   i=(o>>3)&7;v=(self.get(i)+(1 if o&7==4 else -1))&255;self.set(i,v);self.z=v==0
  elif 0x40<=o<0x80:self.set((o>>3)&7,self.get(o&7))
  elif 0x80<=o<0xc0:self.alu((o>>3)&7,self.get(o&7))
  elif o in (0xc6,0xd6,0xe6,0xee,0xf6,0xfe):self.alu((o>>3)&7,self.rd())
  elif o==0xcb:
   q=self.rd();i=q&7;v=self.get(i)
   if q&0xf8==0x38:self.c=bool(v&1);v>>=1;self.set(i,v);self.z=v==0
   elif 0x40<=q<0x80:self.z=not bool(v&(1<<((q>>3)&7)))
   else:raise AssertionError((hex(here),'CB',hex(q)))
  elif o in (0xdd,0xfd):
   q=self.rd();v=self.ix if o==0xdd else self.iy
   if q==0x21:v=self.word()
   elif q==0xe5:self.push(v)
   elif q==0xe1:v=self.pop()
   elif q==0x23:v=(v+1)&65535
   elif q==0x19:t=v+self.get16(2);v=t&65535;self.c=t>65535
   elif q==0x7c:r[7]=v>>8
   elif q==0x26:v=(self.rd()<<8)|(v&255)
   elif 0x40<=q<0x80:
    dst=(q>>3)&7;src=q&7;d=self.rd();a=(v+(d if d<128 else d-256))&65535
    if dst==6:self.put(a,r[src])
    elif src==6:r[dst]=M[a]
    else:raise AssertionError((hex(here),'index',hex(q)))
   else:raise AssertionError((hex(here),'index',hex(q)))
   if o==0xdd:self.ix=v
   else:self.iy=v
  elif o==0xed:
   q=self.rd()
   if q in (0x47,0x5e):pass
   elif q==0x78:r[7]=self.port(self.get16(0));self.z=r[7]==0
   elif q==0x52:t=self.get16(4)-self.get16(2)-int(self.c);self.c=t<0;self.set16(4,t);self.z=(t&65535)==0
   elif q in (0xa0,0xb0):
    n=1 if q==0xa0 else self.get16(0) or 65536;h=self.get16(4);d=self.get16(2)
    for i in range(n):self.put(d+i,M[(h+i)&65535])
    self.set16(4,h+n);self.set16(2,d+n);self.set16(0,self.get16(0)-n)
   else:raise AssertionError((hex(here),'ED',hex(q)))
  else:raise AssertionError((hex(here),hex(o)))
 def until(self,addr=None,halt=False,limit=2_000_000):
  for _ in range(limit):
   if addr is not None and self.pc==addr:return
   if self.step()=='halt' and halt:return
  raise AssertionError(('timeout',hex(self.pc),addr))
 def call(self,n):self.push(0x1234);self.pc=S[n];self.until(0x1234)
 def v(self,n):return M[S[n]]
 def w(self,n,v):M[S[n]]=v
cpu=CPU();cpu.until(halt=True);assert M[0xfd00:0xfe01]==bytes([0xfe])*257
# first HALT in release_fire, then wait_fire
cpu.until(halt=True);cpu.keys={(0x7ffe,0)};cpu.until(halt=True);assert M[0x4000:0x5b00]==(P/'assets/TITULO/TARRACO_TITULO.scr').read_bytes()
cpu.keys=set();cpu.until(halt=True);# title loop halt
for keys in [{(0xfdfe,0)},set(),{(0xfdfe,0)},set(),{(0x7ffe,0)}]:cpu.keys=keys;cpu.until(halt=True)
cpu.keys=set();cpu.until(S['loop']);assert cpu.v('invuln')==1 and cpu.v('lives')==3
# verify pristine map buffer after initial render
mp=(P/'map.bin').read_bytes();tiles=(P/'tiles.bin').read_bytes();
def pristine():
 off=cpu.readw(S['offset']);ptr=cpu.readw(S['map_ptr'])-S['map'];phase=cpu.v('phase');rows=[]
 for y in range(192):
  n=ptr+((phase+y)//8)*24;n%=len(mp);ids=mp[n:n+24];rows.append(bytes(tiles[((phase+y)&7)*256+i] for i in ids))
  a=off+24*y
  if a>=0x7200:a-=0x1200
  assert M[a:a+24]==rows[-1],('ring',y,hex(a),phase,ptr)
pristine();assert M[0x5800:0x5b00]==bytes([0x47]*24+[6]*8)*24
print('PASS: startup, title decode, hidden cheat, initial 192 scanline ring, HUD')
# Guard screen/attributes; HUD attribute never changed during gameplay, and no data outside allowed addresses.
static0=bytes(M[0x7200:0x8000]);static1=bytes(M[S['tiles']:S['map_end']]);
for i in range(75):
 cpu.keys={(0x7ffe,0)} if i>30 else set();cpu.step();cpu.until(S['loop']);pristine()
assert cpu.v('live_mask')!=0 and cpu.v('wave_type')==0
assert M[0x7200:0x8000]==static0 and M[S['tiles']:S['map_end']]==static1
assert M[0x5800:0x5b00]==bytes([0x47]*24+[6]*8)*24
print('PASS: 75 game iterations; live wave, firing, exact clean ring, untouched map/title/attributes')
# Force a successful hit and capsule collection in the emitted code.
cpu.w('live_mask',1);cpu.w('wave_y',60);cpu.w('ex0',16);cpu.w('ey0',60);cpu.w('hp0',1);cpu.w('score3',0);cpu.w('shot_active',1);cpu.w('shot_x',16);cpu.w('shot_y',60);cpu.call('collisions');assert cpu.v('live_mask')==0 and cpu.v('power_active')==1 and cpu.v('score3')==1
cpu.w('x',16);cpu.w('y',60);cpu.call('power_tick');assert cpu.v('weapon')==1 and cpu.v('power_active')==0
print('PASS: enemy hit, points, capsule spawn and collection')
# Boss compose/restore exact on circular buffer, no image data modified.
cpu.w('boss_x',32);cpu.w('x',88);cpu.w('y',152);clean=bytes(M[0x6000:0x7200]);cpu.call('boss_save_pos');cpu.call('boss_save');cpu.call('boss_draw');assert M[0x6000:0x7200]!=clean;cpu.call('boss_restore');cpu.call('boss_restore_pos');assert M[0x6000:0x7200]==clean
print('PASS: actual boss save/draw/restore, 128x80; clean ring recovered')
print('Steps',cpu.steps,'HALT boundaries',cpu.halts,'(not real time)')
