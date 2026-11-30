from pathlib import Path
P=Path(__file__).parent
src=(P/'test128.py').read_text();src=src[:src.index('from PIL import Image')]
# Capture AY address/data port writes while running actual Z80 opcodes.
src=src.replace('else:assert self.get16(0)==0xfffd','else:assert self.get16(0)==0xfffd; M.ay_reg=r[7]').replace('elif q==0x59:assert self.get16(0)==0xbffd','elif q==0x59:assert self.get16(0)==0xbffd; M.ay[M.ay_reg]=r[3]; M.ay_log.append((M.ay_reg,r[3]))')
# The embedded CPU source is created by string substitutions; initialize attributes after exec.
src=src.replace('cpu=CPU();cpu.until','M.ay=[0]*16;M.ay_log=[];M.ay_reg=0\ncpu=CPU();cpu.until',1)
exec(src)
# Independent simultaneous events; mixer has tone A/B/C and noise C only.
cpu.call('sfx_reset');cpu.call('sfx_fire');cpu.call('sfx_enemy');cpu.call('sfx_death');cpu.call('sfx_tick')
assert M.ay[7]==0x18 and M.ay[8:11]==[13,11,15], M.ay
assert M.ay[0]==38 and M.ay[2]==190 and M.ay[4]==155
first=cpu.readw(S['sfx_ptr_c']);cpu.call('sfx_hit');assert cpu.readw(S['sfx_ptr_c'])==first and cpu.readw(S['sfx_ptr_b'])==S['ayseq_hit']
for _ in range(3):cpu.call('sfx_tick')
assert M.ay[8:11]==[4,5,15]
cpu.call('sfx_tick');assert M.ay[8:10]==[0,0] and M.ay[10]>0
for _ in range(20):cpu.call('sfx_tick')
assert M.ay[8:11]==[0,0,0]
print('PASS: independent AY A/B/C, tone sweeps, noise C, hit priority and automatic silence')
# 24 IRQ ticks of explosion, followed by 100 ticks of rest; wraparound at 256.
cpu.w('invuln',0);cpu.w('grace',0);cpu.w('lives',3);cpu.w('x',89);cpu.w('y',152);cpu.w('irq_tick',250);cpu.call('lose_life')
assert cpu.v('lives')==2 and cpu.v('death')==1 and cpu.v('explosion_active')==24
cpu.call('lose_life');assert cpu.v('lives')==2
for t in range(124):
 cpu.w('irq_tick',(250+t)&255);cpu.call('game_tick');assert cpu.v('death')==1 and cpu.v('explosion_active')==max(0,24-t),(t,cpu.v('death'),cpu.v('explosion_active'))
 if t<24:
  cpu.call('setup_explosion');assert cpu.readw(S['entityptr'])==S['explosion_sprite'+str(t//4)]
  # Execute actual 24x24 mask draw and exact inverse restoration in the ring.
  before=bytes(banks[5][0x2000:0x3200]);cpu.call('ring_save_draw');cpu.call('ring_restore');assert bytes(banks[5][0x2000:0x3200])==before
cpu.w('irq_tick',(250+124)&255);cpu.call('game_tick');assert cpu.v('death')==0 and cpu.v('grace')==100 and cpu.v('x')==88 and cpu.v('y')==152
cpu.call('lose_life');assert cpu.v('lives')==2
print('PASS: six real sprite frames; 24+100 IRQ recovery ticks including counter wrap; no repeated death; exact ring restoration')
# Boss chain: first 3 transitions tested independently; fourth enters victory screen.
cpu.w('boss_mode',2);cpu.w('boss_x',32);cpu.w('boss_burst',0);cpu.call('boss_burst_start')
for i in range(7):
 assert cpu.v('boss_burst')==i and cpu.v('explosion_active')==24
 assert cpu.v('explosion_x')==32+(16,80,40,56,8,96,48)[i]
 if i<6:
  cpu.w('irq_tick',(cpu.v('irq_tick')+24)&255);cpu.call('explosion_tick');cpu.call('boss_destruction')
from PIL import Image
import numpy as np
mp=np.packbits(np.array(Image.open(P/'map.png').convert('1'),dtype=np.uint8),axis=1).tobytes();off=cpu.readw(S['offset'])-0x6000;ring=bytes(M[0x6000:0x7200]);assert cpu.readw(S['map_ptr'])==0 and cpu.v('phase')==0 and ring[off:]+ring[:off]==mp[:4608]
print('PASS: seven boss explosion locations, sequential masked bursts, original landscape restored after hull destruction')

# Exercise the actual IM2 handler instructions (RETI modeled as RET for the harness).
cpu.call('sfx_clear');cpu.call('sfx_fire');cpu.call('sfx_enemy');cpu.call('sfx_death');
irq=0xbdbd; handler=bytes(M[irq:irq+21]);assert handler[-2:]==b'\xed\x4d'
M[irq+19]=0xc9
cpu.r=[12,34,56,78,90,123,0,234];cpu.alt=[1,2,3,4,5,6,0,7];cpu.z=True;cpu.c=True;cpu.ix=0x4567;cpu.iy=0x9876
state=(cpu.r[:],cpu.alt[:],cpu.z,cpu.c,cpu.ix,cpu.iy,cpu.sp,M.page,M.visible);t=cpu.v('irq_tick')
cpu.push(0x1234);cpu.pc=irq;cpu.until(0x1234)
assert state==(cpu.r[:],cpu.alt[:],cpu.z,cpu.c,cpu.ix,cpu.iy,cpu.sp,M.page,M.visible)
assert cpu.v('irq_tick')==(t+1)&255 and M.ay[8:11]==[13,11,15]
M[irq+19]=0xed
print('PASS: IM2 handler register/flag preservation, AY port writes, bank unchanged (RETI modeled as RET)')

# Final burst goes to the official victory image, holds 150 HALTs, then restarts.
cpu.w('boss_mode',2);cpu.w('boss_burst',6);cpu.w('explosion_active',0);cpu.w('round',0);cpu.pc=S['boss_destruction'];cpu.until(halt=True);assert M[0x4000:0x5b00]==(P/'assets/VICTRIX/TARRACO_VICTRIX.scr').read_bytes()
cpu.until(S['loop']);assert cpu.v('round')==1 and cpu.v('boss_mode')==0
print('PASS: final burst -> official victory screen -> next round')
