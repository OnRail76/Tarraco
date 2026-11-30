from pathlib import Path
P=Path(__file__).parent
src=(P/'test128.py').read_text();exec(src[:src.index('\ncpu=CPU();')]);from PIL import Image
import numpy as np
# Full actual title boot; initial easy; select hard, easy, hard using keys, then play.
cpu=CPU();cpu.until(halt=True);cpu.until(halt=True);cpu.keys={(0x7ffe,0)};cpu.until(halt=True);cpu.keys=set();cpu.until(halt=True)
assert cpu.v('difficulty')==0
assert bytes(M[0x5a85:0x5a8c])==bytes([0x46])*7 and bytes(M[0x5a91:0x5a9b])==bytes([7])*10
for key,mode in [((0xf7fe,1),1),((0xf7fe,0),0),((0xdffe,0),1),((0xdffe,1),0),((0xf7fe,1),1)]:
 cpu.keys={key};cpu.until(halt=True);assert cpu.v('difficulty')==mode
 assert M[0x5a85]==(7 if mode else 0x46) and M[0x5a91]==(0x46 if mode else 7)
# Actual screen image from memory (selected hard).
scr=bytes(banks[5][:6912]);im=Image.new('RGB',(256,192))
for y in range(192):
 for x in range(256):
  a=scr[6144+y//8*32+x//8];v=(scr[((y&192)<<5)+((y&7)<<8)+((y&56)<<2)+x//8]>>(7-x%8))&1;c=(a&7) if v else ((a>>3)&7);z=255 if a&64 else 192;im.putpixel((x,y),(z if c&2 else 0,z if c&4 else 0,z if c&1 else 0))
im.resize((768,576),Image.Resampling.NEAREST).save(P/'titulo_v140.png')
cpu.keys={(0x7ffe,0)};cpu.until(halt=True);cpu.keys=set();cpu.until(S['loop']);assert cpu.v('difficulty')==1 and cpu.v('lives')==3
# Full framebuffer and pristine ring at every frame, changing speed repeatedly.
mp=np.packbits(np.array(Image.open(P/'map.png').convert('1'),dtype=np.uint8),axis=1).tobytes();offsets=[((y&192)<<5)+((y&7)<<8)+((y&56)<<2) for y in range(192)]
base=cpu.step; pending=None; frames=0; scrolls=0; missed=0

def check():
 global pending,frames,scrolls,missed
 if cpu.pc==S['present']:
  off=cpu.readw(S['offset'])-0x6000;ring=bytes(banks[5][0x2000:0x3200]);pending=ring[off:]+ring[:off]
  if cpu.v('dirty'):
   scrolls+=1;missed+=not cpu.v('scroll_ready')
 if cpu.pc==S['show_target'] and pending is not None:
  v=banks[7 if cpu.v('target') else 5]
  assert all(v[k:k+24]==pending[y*24:y*24+24] for y,k in enumerate(offsets)),('frame',frames)
  frames+=1;pending=None
 return base()
cpu.step=check;cpu.w('invuln',1);launches=0;prev=0;seen=set();wavechanges=0;prevwave=cpu.v('wave_type');maxlive=0
for i in range(1000):
 cpu.keys={(0x7ffe,0)} if i%7<4 else set()
 if i%125 in (0,1):cpu.keys.add((0xf7fe,(i//125)%3))
 if i%50<15:cpu.keys.add((0xdffe,0))
 if 25<=i%50<40:cpu.keys.add((0xdffe,1))
 cpu.step();cpu.until(S['loop'])
 active=cpu.v('enemy_shot_active');launches+=active and not prev;prev=active
 live=cpu.v('live_mask');maxlive=max(maxlive,live.bit_count())
 for j in range(4):
  if live&(1<<j):seen.add(cpu.v('etype'+str(j)))
 wave=cpu.v('wave_type');wavechanges+=wave!=prevwave;prevwave=wave
 off=cpu.readw(S['offset']);ptr=cpu.readw(S['map_ptr']);phase=cpu.v('phase');ring=bytes(banks[5][0x2000:0x3200]);k=off-0x6000;assert ring[k:]+ring[:k]==(mp+mp)[(ptr*8+phase)*24:(ptr*8+phase+192)*24]
 assert M.page==0
assert frames==1000 and missed==0 and {0,1,2}<=seen and maxlive<=4 and launches>0
print('PASS: title default easy, 1/2 and O/P select, hard persistent; 1000 hard frames,',scrolls,'scrolls, 0 unprepared,',launches,'enemy launches,',wavechanges,'wave changes, max',maxlive,'enemies')
cpu.step=base
# Exact cadence values and flight age in each mode.
for mode,delay,period in [(0,64,160),(1,38,120)]:
 cpu.w('difficulty',mode);cpu.w('boss_mode',0);cpu.w('enemy_shot_active',0);cpu.w('enemy_fire_timer',0);cpu.w('live_mask',1);cpu.w('etype0',0);cpu.w('ex0',80);cpu.w('ey0',20)
 for i in range(delay-1):cpu.call('enemy_bullet_tick');assert not cpu.v('enemy_shot_active')
 cpu.call('enemy_bullet_tick');assert cpu.v('enemy_shot_active') and cpu.v('enemy_dy')==2+mode
 cpu.w('wave_delay',0);cpu.w('wave_y',period-1);cpu.w('live_mask',0);cpu.call('waves_step');assert cpu.v('wave_y')==0
 print('PASS: mode',mode,'fire gap',delay,'wave cycle',period,'air bullet dy',2+mode)
# Boss clock and patterns with six slots, no deaths, all phases.
for mode,cycle in [(0,192),(1,128)]:
 for phase in range(3):
  cpu.w('difficulty',mode);cpu.w('boss_mode',1);cpu.w('boss_timer',0);cpu.w('live_mask',15 if phase==0 else 0);cpu.w('boss_hp',24 if phase<2 else 12);cpu.w('invuln',1);cpu.call('slots_clear');peak=0;types=set()
  for i in range(cycle*2):
   cpu.call('boss_bullets');live=[a for a in range(0x5c00,0x5cc0,32) if M[a]];peak=max(peak,len(live));types.update(M[a+24] for a in live)
  assert cpu.v('boss_timer')==0 and peak>= (2 if phase==0 else 5) and peak<=6 and types=={int(phase==2)},(mode,phase,peak,types)
  print('PASS: boss mode',mode,'phase',phase,'period',cycle,'peak',peak)
