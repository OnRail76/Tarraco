from pathlib import Path
P=Path(__file__).parent
src=(P/'test128.py').read_text();exec(src[:src.index('from PIL import Image')])
from PIL import Image
import numpy as np
own=[0x5b00+32*i for i in range(3)];host=[0x5c00+32*i for i in range(6)]
# Full fire button, verify four projectiles, cadence and independent movement.
cpu.w('live_mask',0);cpu.w('boss_mode',0);cpu.w('x',88);cpu.w('y',152);cpu.keys={(0x7ffe,0)};cpu.call('slots_reset');cpu.w('shot_active',0)
maxown=0; launches=[];last=set()
for t in range(75):
 cpu.call('shot_tick');active={i for i,a in enumerate(own) if M[a]};active|={3} if cpu.v('shot_active') else set();maxown=max(maxown,len(active))
 if active-last:launches.append(t)
 last=active
assert maxown==4 and launches[:4]==[0,7,14,21],(maxown,launches)
print('PASS: 4 simultaneous independent player projectiles; seven-iteration controlled cadence')
# Phase tests: use real entry routine, four turrets with separate hit points.
cpu.keys=set();cpu.w('phase',0);cpu.writew(S['map_ptr'],0);cpu.call('check_boss_start');cpu.w('x',88);cpu.w('y',152);cpu.w('invuln',1)
assert cpu.v('live_mask')==15 and [cpu.v('hp'+str(i)) for i in range(4)]==[6]*4
# Observe complete pattern cycles in all three phases, comparing actual screen and ring.
base_step=cpu.step; pending=None; frames=0
screen_offsets=[((y&192)<<5)+((y&7)<<8)+((y&56)<<2) for y in range(192)]
def checked_step():
 global pending,frames
 if cpu.pc==S['present']:
  off=cpu.readw(S['offset'])-0x6000;ring=bytes(banks[5][0x2000:0x3200]);pending=ring[off:]+ring[:off]
 if cpu.pc==S['show_target'] and pending is not None:
  v=banks[7 if cpu.v('target') else 5]
  for y,k in enumerate(screen_offsets):assert v[k:k+24]==pending[y*24:y*24+24],('boss composition',frames,y)
  frames+=1;pending=None
 return base_step()
cpu.step=checked_step
cpu.w('dirty',1);cpu.w('scroll_ready',0);cpu.w('old_x',88);cpu.w('old_y',152);cpu.call('frame_draw')
for phase in (0,1,2):
 cpu.call('slots_clear');cpu.w('boss_timer',0);cpu.w('live_mask',15 if phase==0 else 0);cpu.w('boss_hp',24 if phase<2 else 12);sources=set();vel=set();types=set();maxhost=0
 # First frame redraws background after forced phase transition in harness.
 cpu.w('dirty',1);cpu.call('frame_draw')
 for t in range(128):
  cpu.call('snapshot_entities');cpu.w('dirty',0);cpu.w('old_x',88);cpu.w('old_y',152);cpu.w('x',88);cpu.w('y',152);cpu.call('boss_bullets');active=[a for a in host if M[a]];maxhost=max(maxhost,len(active))
  for a in active:
   assert M[a+1]<=176 and M[a+2]<=184
   if M[a+2] in (38,78,84):sources.add((M[a+1],M[a+2]))
   vel.add((M[a+6],M[a+7]));types.add(M[a+24])
  before=bytes(M[0x6000:0x7200]);cpu.call('frame_draw');assert bytes(M[0x6000:0x7200])==before
 assert maxhost>=2 and len(vel)>=2 and types==({1} if phase==2 else {0}),(phase,maxhost,vel,types)
 if phase==0:assert {(20,38),(164,38),(20,78),(164,78)}<=sources,sources
 print('PASS: boss phase',phase+1,'peak orbs',maxhost,'velocities',sorted(vel),'shot types',types)
assert frames==388,frames
# Real gameplay ticks with both bullet systems active, no forced collision changes.
cpu.call('slots_clear');cpu.w('shot_active',0);cpu.w('shot_cooldown',0);cpu.w('weapon',0);cpu.w('live_mask',0);cpu.w('boss_hp',12);cpu.w('boss_timer',0);cpu.w('x',0);cpu.w('y',152);cpu.w('dirty',1);cpu.call('frame_draw');cpu.keys={(0x7ffe,0)};combined=0
for t in range(90):
 cpu.call('snapshot_entities');cpu.w('dirty',0);cpu.w('old_x',0);cpu.w('old_y',152);cpu.w('x',0);cpu.w('y',152);cpu.call('game_tick');combined=max(combined,sum(bool(M[a]) for a in own+host)+bool(cpu.v('shot_active')));before=bytes(M[0x6000:0x7200]);cpu.call('frame_draw');assert bytes(M[0x6000:0x7200])==before
assert combined>=7,combined
cpu.keys=set();cpu.step=base_step
print('PASS:',frames,'boss frames compared byte-for-byte; exact ring restoration; peak concurrent projectiles',combined)
# Player projectile collision must destroy the four turrets independently, then core.
cpu.call('slots_clear');cpu.w('live_mask',15);cpu.w('boss_hp',24);cpu.w('boss_mode',1);cpu.w('weapon',0);cpu.w('x',88);cpu.w('y',152)
for i in range(4):
 cpu.w('hp'+str(i),6);xx=cpu.v('ex'+str(i));yy=cpu.v('ey'+str(i));
 for n in range(6):
  cpu.w('shot_active',1);cpu.w('shot_x',xx-8);cpu.w('shot_y',yy+4);cpu.call('collisions');assert cpu.v('hp'+str(i))==5-n
 assert not(cpu.v('live_mask')&(1<<i));assert cpu.v('boss_hp')==24
assert cpu.v('live_mask')==0
for n in range(24):
 cpu.w('shot_active',1);cpu.w('shot_x',80);cpu.w('shot_y',55);cpu.call('collisions');assert cpu.v('boss_hp')==23-n
assert cpu.v('boss_mode')==2 and cpu.v('boss_burst')==0
print('PASS: four turrets with 6 HP each, core protected until all gone, 24 independent core hits')
# Last life triggers game over only after full death/recovery interval.
cpu.w('boss_mode',0);cpu.w('invuln',0);cpu.w('grace',0);cpu.w('death',0);cpu.w('lives',1);cpu.w('irq_tick',250);cpu.call('lose_life');assert cpu.v('lives')==0 and all(M[a]==0 for a in own+host)
for i in range(124):cpu.w('irq_tick',(250+i)&255);cpu.call('game_tick');assert cpu.v('game_over')==0
cpu.w('irq_tick',(250+124)&255);cpu.call('game_tick');assert cpu.v('game_over')==1
print('PASS: last life -> full death/recovery -> GAME OVER')
cpu.w('game_over',0);h=cpu.halts;cpu.call('gameover_screen');assert cpu.halts-h==150;assert M[0x4000:0x5b00]==(P/'gameover.scr').read_bytes()
print('PASS: full GAME OVER screen decoded by Z80')
