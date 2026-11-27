from pathlib import Path
P=Path(__file__).parent
src=(P/'test128.py').read_text();exec(src[:src.index('from PIL import Image')])
# Test runtime collisions with each projectile's final coordinates; verify a 6x6 central
# rectangle against an 8x8 projectile, ignoring player's visual outline.
def reset():
 for n,v in [('x',80),('y',100),('death',0),('invuln',0),('grace',0),('lives',3),('live_mask',0),('shot_active',0),('boss_mode',0),('enemy_shot_active',0),('weapon',0)]:cpu.w(n,v)
 cpu.call('slots_clear')
checks=0
for dx in range(-8,25):
 for dy in range(-8,25):
  expected=2<=dx<=14 and 2<=dy<=14
  reset();cpu.w('enemy_shot_active',1);cpu.w('enemy_shot_x',80+dx);cpu.w('enemy_shot_y',100+dy);cpu.w('enemy_dx',0);cpu.w('enemy_dy',0);cpu.call('enemy_bullet_tick');assert (cpu.v('lives')==2)==expected,('normal projectile',dx,dy)
  reset();cpu.w('boss_mode',1);a=0x5c00;M[a]=1;M[a+1]=80+dx;M[a+2]=100+dy;M[a+6]=0;M[a+7]=0;cpu.writew(S['slot_ptr'],a);cpu.call('host_step');assert (cpu.v('lives')==2)==expected,('boss projectile',dx,dy)
  checks+=2
for t in range(3):
 size=24 if t==2 else 16
 for dx in range(-25,25):
  for dy in range(-25,25):
   reset();cpu.w('live_mask',1);cpu.w('etype0',t);cpu.w('ex0',80+dx);cpu.w('ey0',100+dy);cpu.call('collisions');expected=10-size<=dx<=14 and 10-size<=dy<=14;assert (cpu.v('lives')==2)==expected,('body',t,dx,dy)
   checks+=1
print('PASS:',checks,'central collision cases, ordinary/boss bullets and all airframes')
