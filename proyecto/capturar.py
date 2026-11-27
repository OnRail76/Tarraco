from pathlib import Path
P=Path(__file__).parent
src=(P/'test128.py').read_text();exec(src[:src.index('from PIL import Image')])
from PIL import Image
import numpy as np
out=P/'capturas'
def save(name):
 v=banks[M.visible]; save_scr(bytes(v[:6912]),name)
def save_scr(v,name):
 im=Image.new('RGB',(256,192)); pix=im.load()
 for y in range(192):
  k=((y&192)<<5)+((y&7)<<8)+((y&56)<<2)
  for x in range(256):
   a=v[6144+(y//8)*32+x//8]; n=(a&7) if v[k+x//8]&(128>>(x%8)) else ((a>>3)&7); z=255 if a&64 else 205; pix[x,y]=(z if n&2 else 0,z if n&4 else 0,z if n&1 else 0)
 im.save(out/(name+'.png')); (out/(name+'.scr')).write_bytes(v)
for i in range(540):
 cpu.keys={(0x7ffe,0)} if i%7<4 else set()
 if i%90<20:cpu.keys.add((0xdffe,0))
 if i%90>=45 and i%90<65:cpu.keys.add((0xdffe,1))
 cpu.step();cpu.until(S['loop'])
 if i in (85,170,310,539):save('partida_%04d'%i)
# actual boss harness with phase injection, using native render path
cpu.keys=set();cpu.w('phase',0);cpu.writew(S['map_ptr'],0);cpu.w('x',88);cpu.w('y',152);cpu.w('invuln',1)
# initialize ring to correct final map position via existing rows (direct fixture).
mp=np.packbits(np.array(Image.open(P/'map.png').convert('1'),dtype=np.uint8),axis=1).tobytes();off=cpu.readw(S['offset'])-0x6000
for y in range(192):
 for x in range(24):banks[5][0x2000+(off+24*y+x)%4608]=mp[y*24+x]
cpu.call('check_boss_start');cpu.w('dirty',1);cpu.w('scroll_ready',0);cpu.w('old_x',88);cpu.w('old_y',152);cpu.call('frame_draw')
for phase in (0,1,2):
 cpu.call('slots_clear');cpu.w('boss_timer',0);cpu.w('live_mask',15 if phase==0 else 0);cpu.w('boss_hp',24 if phase<2 else 12);cpu.w('dirty',1);cpu.call('frame_draw')
 best=0
 for t in range(100):
  cpu.call('snapshot_entities');cpu.w('dirty',0);cpu.w('old_x',88);cpu.w('old_y',152);cpu.w('x',88);cpu.w('y',152);cpu.call('boss_bullets');cpu.call('frame_draw');count=sum(bool(M[0x5c00+32*i]) for i in range(6))
  if count>=best and t>10:best=count;save('nodriza_fase_%d'%(phase+1))
for name, path in [('carga','assets/CARGA/TARRACO_CARGA.scr'),('titulo','assets/TITULO/TARRACO_TITULO.scr'),('victoria','assets/VICTRIX/TARRACO_VICTRIX.scr'),('game_over','gameover.scr')]:save_scr((P/path).read_bytes(),name)
print('Capturas SCR y PNG exportadas.')
