from pathlib import Path
import json,struct,random
P=Path(__file__).parent
src=(P/'test_cpu.py').read_text();src=src[:src.index('cpu=CPU();')]
src=src.replace("M=bytearray(65536);M[0x4000:]=(P/'TARRACO_V061.sna').read_bytes()[27:]",'''snap=(P/'TARRACO_128_V140.sna').read_bytes(); banks={}
for i,n in enumerate((5,2,0)):banks[n]=bytearray(snap[27+i*16384:27+(i+1)*16384])
for i,n in enumerate((1,3,4,6,7)):banks[n]=bytearray(snap[49183+i*16384:49183+(i+1)*16384])
class Mem:
 def __init__(self):self.page=0;self.visible=5;self.rom=bytearray(16384);self.switches=0
 def __getitem__(self,k):
  if isinstance(k,slice):return bytes(self[i] for i in range(*k.indices(65536)))
  k&=65535;return (self.rom if k<0x4000 else banks[5] if k<0x8000 else banks[2] if k<0xc000 else banks[self.page])[k&16383]
 def __setitem__(self,k,v):
  k&=65535;(self.rom if k<0x4000 else banks[5] if k<0x8000 else banks[2] if k<0xc000 else banks[self.page])[k&16383]=v
 def out(self,v):self.page=v&7;self.visible=7 if v&8 else 5;self.switches+=1
M=Mem()''')
src=src.replace('elif q==0x78:', """elif q==0x79:
    if self.get16(0)==0x7ffd:M.out(r[7])
    else:assert self.get16(0)==0xfffd
   elif q==0x59:assert self.get16(0)==0xbffd
   elif q==0x4b:self.set16(0,self.readw(self.word()))
   elif q==0x78:""")
src=src.replace('self.halts+=1;return',"self.halts+=1;M[S['irq_tick']]=(M[S['irq_tick']]+1)&255;return")
src=src.replace("elif o==0x12:","elif o==0x02:self.put(self.get16(0),r[7])\n  elif o==0x12:")
exec(src)
cpu=CPU();cpu.until(halt=True);assert M[0xbe00:0xbf01]==bytes([0xbd])*257
cpu.until(halt=True);cpu.keys={(0x7ffe,0)};cpu.until(halt=True);assert M[0x4000:0x5b00]==(P/'assets/TITULO/TARRACO_TITULO.scr').read_bytes()
cpu.keys=set();cpu.until(halt=True)
cpu.keys={(0xf7fe,1)};cpu.until(halt=True);assert cpu.v('difficulty')==1
for keys in [{(0xfdfe,0)},set(),{(0xfdfe,0)},set(),{(0x7ffe,0)}]:cpu.keys=keys;cpu.until(halt=True)
cpu.keys=set();cpu.until(S['loop']);assert cpu.v('invuln')==1 and cpu.v('lives')==3
from PIL import Image
import numpy as np
mp=np.packbits(np.array(Image.open(P/'map.png').convert('1'),dtype=np.uint8),axis=1).tobytes()
def pristine():
 off=cpu.readw(S['offset']);ptr=cpu.readw(S['map_ptr']);phase=cpu.v('phase');rows=[]
 for y in range(192):
  n=(ptr*8+phase+y)%4664;row=mp[n*24:n*24+24];a=0x6000+(off-0x6000+24*y)%4608
  assert M[a:a+24]==row,('ring',y,hex(a),phase,ptr,n)
 return ptr,phase
pristine();print('PASS: 128K boot, title, cheat, first screen and ring')
attrs=bytes([0x47]*24+[6]*8)*24
# Verify the composed screen actually displayed, not only the clean map.
# At present() the ring contains sprites. At show_target() the target screen must match it.
base_step=cpu.step; pending=None; frames_checked=0; prefills_seen=0
screen_offsets=[((y&192)<<5)+((y&7)<<8)+((y&56)<<2) for y in range(192)]
def checked_step():
 global pending,frames_checked,prefills_seen
 if cpu.pc==S['present']:
  off=cpu.readw(S['offset'])-0x6000;ring=bytes(banks[5][0x2000:0x3200]);pending=ring[off:]+ring[:off]
  if cpu.v('dirty') and cpu.v('scroll_ready'):prefills_seen+=1
 if cpu.pc==S['show_target'] and pending is not None:
  v=banks[7 if cpu.v('target') else 5]
  for y,k in enumerate(screen_offsets):
   assert v[k:k+24]==pending[y*24:y*24+24],('visible composition',frames_checked,y,cpu.v('dirty'),cpu.v('scroll_ready'))
  frames_checked+=1;pending=None
 return base_step()
cpu.step=checked_step
seen=set(); bullet_frames=0; bullet_launches=0; bullet_prev=0; bullet_visible_frames=0
for i in range(1700):
 cpu.keys={(0x7ffe,0)} if i%7<4 else set()
 if i%50<15:cpu.keys.add((0xdffe,0))
 if i%50>=25 and i%50<40:cpu.keys.add((0xdffe,1))
 cpu.step();cpu.until(S['loop']);pristine()
 assert banks[M.visible][6144:6912]==attrs
 # shown background: outside sprite bounding boxes can compare exact; test full during no active entities omitted.
 assert M.page==0
 active=cpu.v('enemy_shot_active')
 if active:
  bullet_frames+=1
  if not bullet_prev:bullet_launches+=1
  if not cpu.v('explosion_active'):
   x,y=cpu.v('enemy_shot_x'),cpu.v('enemy_shot_y');v=banks[M.visible]
   masks=(0xc3,0x81,0,0,0,0,0x81,0xc3);pixels=(0,0x3c,0x7e,0x66,0x66,0x7e,0x3c,0)
   for j,(mask,pix) in enumerate(zip(masks,pixels)):
    for k in range(8):
     bit=128>>k
     if not mask&bit:
      xx=x+k;actual=bool(v[screen_offsets[y+j]+xx//8]&(128>>(xx%8)))
      assert actual==bool(pix&bit),('hostile orb visible',i,x,y,j,k)
   bullet_visible_frames+=1
 bullet_prev=active
 for slot in range(4):
  if cpu.v('live_mask')&(1<<slot):seen.add(cpu.v('etype'+str(slot)))
 assert M.visible==(7 if cpu.v('visible') else 5)
assert bullet_launches>0 and bullet_visible_frames>0
print("PASS: hostile orb launches",bullet_launches,"active frames",bullet_frames,"pixel-verified visible frames",bullet_visible_frames)
assert M.switches>100
print('PASS: 1700 iterations, ring, HUD attributes, page switching; visible',M.visible,'switches',M.switches,'enemy types',seen)
assert seen=={0,1,2,3},seen
assert frames_checked==1700 and prefills_seen>200,(frames_checked,prefills_seen)
print('PASS: exact composed screen on',frames_checked,'frames; prefetched scroll flips',prefills_seen)
cpu.step=base_step
# test every map row including bank and dictionary edges via runtime decode
for row in range(583):
 cpu.writew(S['map_ptr'],row);cpu.set16(4,row);cpu.call('select_map_row');cpu.w('phase',1);cpu.call('advance');off=cpu.readw(S['offset']);assert M[off:off+24]==mp[row*192:row*192+24],('map row',row)
print('PASS: all 583 tile rows / 30 dictionaries / 5 banks')
# Verify actual enemy frame data and mask at each valid alignment in bank 7,
# including ground anchor and heavy unit, using executed draw and restore opcodes.
from PIL import Image
cpu.w('boss_mode',0);cpu.w('wave_delay',0);cpu.w('ground_seen',0);cpu.w('live_mask',0);cpu.writew(S['map_ptr'],532);cpu.w('phase',3);cpu.call('ground_spawn')
assert cpu.v('ex3')==40 and cpu.v('ey3')==5 and cpu.v('etype3')==3 and cpu.v('hp3')==4 and cpu.v('live_mask')==8
print('PASS: Bastion world anchor x40 y4264, four hit points')
for t,name in enumerate(('orbis','falx','titan','bastion')):
 for f in range(4 if t==3 else 2):
  art=np.array(Image.open(P/'assets/ENEMIGOS'/f'{name}_{f}.png').convert('RGBA'));h,w=art.shape[:2]
  for shift in range(8 if t<2 else 1):
   cpu.w('etype0',t);cpu.w('ex0',64+shift);cpu.w('ey0',80);cpu.w('anim_frame',f);M.page=7
   if t==3:
    cpu.w('ex3',64);cpu.w('ey3',80);cpu.w('player_x',[60,120,60,0][f]);cpu.w('player_y',[0,76,150,76][f])
   cpu.call('setup_enemy0'); before=M[0x6000:0x7200];cpu.call('ring_save_draw');after=M[0x6000:0x7200]
   expected=bytearray(before);off=cpu.readw(S['offset'])-0x6000
   for y in range(h):
    start=(off+(80+y)*24+8)%4608
    for x in range(w):
     if art[y,x,3]:
      k=start+(x+shift)//8;bit=128>>((x+shift)%8)
      expected[k]=(expected[k]&~bit)|(bit if art[y,x,0] else 0)
   assert after==expected,(name,f,shift)
   cpu.call('setup_enemy0');cpu.call('ring_restore');assert M[0x6000:0x7200]==before
print('PASS: all 38 native enemy frames/alignment combinations; exact mask draw/restore')
# Each anchor reserves a slot shortly before arrival; verify exact world position and four-direction firing.
anchors=[(40,4264),(56,3720),(88,3264),(136,2744),(32,2520),(80,2224),(40,1592),(64,808)]
for i,(x,y) in enumerate(anchors):
 cpu.w('ground_seen',i);cpu.w('live_mask',0);cpu.writew(S['map_ptr'],y//8+2);cpu.call('ground_spawn');assert cpu.v('ground_reserve')==1 and cpu.v('live_mask')==0
 cpu.writew(S['map_ptr'],y//8-1);cpu.w('phase',3);cpu.call('ground_spawn');assert (cpu.v('ex3'),cpu.v('ey3'),cpu.v('hp3'),cpu.v('ground_seen'))==(x,5,4,i+1)
print('PASS: all eight manually selected ground anchors, reservation and HP')
cpu.w('ex3',80);cpu.w('ey3',80)
for i,(x,y,dx,dy) in enumerate([(76,0,0,253),(150,76,3,0),(76,150,0,3),(0,76,253,0)]):
 cpu.w('player_x',x);cpu.w('player_y',y);cpu.call('turret_direction');assert cpu.r[7]==i
 cpu.call('turret_fire');assert (cpu.v('enemy_dx'),cpu.v('enemy_dy'))==(dx,dy)
print('PASS: Bastion cardinal sprite direction and projectile velocity')
for x,sx,dx in [(160,10,1),(0,160,255),(80,88,0)]:
 cpu.w('x',x);cpu.w('enemy_shot_x',sx);cpu.w('enemy_dx',0);cpu.call('enemy_air_aim');assert cpu.v('enemy_dx')==dx
print('PASS: air aim across full screen')
# Static boss composition and four independent turret states.
cpu.w('phase',0);cpu.writew(S['map_ptr'],0);cpu.w('x',88);cpu.w('y',152);clean=bytes(M[0x6000:0x7200]);cpu.call('check_boss_start');assert cpu.v('boss_mode')==1 and cpu.v('live_mask')==15 and all(cpu.v('hp'+str(i))==6 for i in range(4));assert M[0x6000:0x7200]!=clean
print('PASS: static boss with four destructible turret slots')
