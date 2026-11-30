from pathlib import Path
P=Path(__file__).parent
src=(P/'test128.py').read_text();exec(src[:src.index('from PIL import Image')])
# Test nominal hit rectangles with all real white horizontal shot lanes.
# Width/height are 16 for the light craft and turret; 24 for TITAN.
lanes={0:(1,),1:(0,2),2:(0,1,2)}
def reset(t,i,weapon=0):
 for n,v in [('x',0),('y',152),('death',0),('invuln',1),('boss_mode',0),('live_mask',1<<i),('weapon',weapon),('shot_active',1),('hit_pending',0),('hit_previous',0),('explosion_active',0)]:cpu.w(n,v)
 for n,v in [('ex',80),('ey',80),('etype',t),('hp',4)]:cpu.w(n+str(i),v)
def overlap(dx,dy,size,weapon):
 return -5<=dy<size and any(dx+8*l+5>=0 and dx+8*l+2<size for l in lanes[weapon])
checks=0
for t in range(4):
 size=24 if t==2 else 16
 for weapon in range(3):
  for dx in range(-24,26):
   for dy in range(-7,26):
    i=(dx+dy)%4;reset(t,i,weapon);cpu.w('shot_x',80+dx);cpu.w('shot_y',80+dy);cpu.call('collisions')
    expected=overlap(dx,dy,size,weapon)
    assert (cpu.v('hp'+str(i))==3)==expected,(t,weapon,dx,dy,i)
    assert (not cpu.v('shot_active'))==expected
    assert cpu.v('hit_pending')==(1<<i if expected else 0)
    checks+=1
for t in range(4):
 size=24 if t==2 else 16
 for dx in range(-16,26):
  for dy in range(-7,26):
   i=(dx+dy)%4;reset(t,i,2);cpu.w('shot_active',0);addr=0x5b00+32*((dx+dy)%3);M[addr]=1;M[addr+1]=80+dx;M[addr+2]=85+dy;cpu.writew(S['slot_ptr'],addr);cpu.call('own_step');expected=overlap(dx,dy,size,0)
   assert (cpu.v('hp'+str(i))==3)==expected,(t,dx,dy,i)
   assert (M[addr]==0)==expected
   assert cpu.v('weapon')==2
   checks+=1
print('PASS:',checks,'primary, upgraded and extra shot collision cases across all four enemy families and slots')
# Boss core: double shot must not hit through empty central lane; edges use actual lanes.
for weapon in range(3):
 for sx in range(40,129):
  cpu.w('boss_mode',1);cpu.w('live_mask',0);cpu.w('boss_x',32);cpu.w('boss_hp',24);cpu.w('weapon',weapon);cpu.w('shot_active',1);cpu.w('shot_x',sx);cpu.w('shot_y',55);cpu.w('explosion_active',0);cpu.call('collisions')
  expected=any(sx+8*l+5>=80 and sx+8*l+2<112 for l in lanes[weapon]);assert (cpu.v('boss_hp')==23)==expected
  assert cpu.v('explosion_active')==(26 if expected else 0)
print('PASS: 267 boss core lane/edge cases and brief spark trigger')
# Direct flash art: mask must be identical and pixels equal to its complement.
for t in (1,2,3):
 reset(t,0);cpu.w('player_x',0);cpu.w('player_y',152);M.page=7;cpu.call('setup_enemy0');ptr=cpu.readw(S['entityptr']);n={1:48,2:72,3:32}[t];original=bytes(M[ptr:ptr+2*n]);cpu.call('flash_sprite');assert cpu.readw(S['entityptr'])==0x5d00
 flash=bytes(M[0x5d00:0x5d00+2*n]);assert flash[::2]==original[::2] and all(x==255-y for x,y in zip(flash[1::2],original[::2]))
 before=bytes(M[0x6000:0x7200]);cpu.call('ring_save_draw');cpu.call('ring_restore');assert bytes(M[0x6000:0x7200])==before
print('PASS: three resistant enemy masks preserved, solid flash and exact background restoration')
# A two-render-frame hit, then normal art. Stationary enemy means comparable visible pixels.
reset(2,0);cpu.w('shot_active',0);cpu.w('hit_pending',1);cpu.w('hit_previous',0);cpu.w('dirty',1);cpu.w('scroll_ready',0);cpu.w('old_x',0);cpu.w('old_y',152);cpu.call('slots_clear')
# Test harness may have changed coordinates; restore player and set consistent flags.
cpu.w('x',0);cpu.w('y',152);cpu.w('power_active',0);cpu.w('enemy_shot_active',0)
def crop():
 v=banks[M.visible];return b''.join(v[((y&192)<<5)+((y&7)<<8)+((y&56)<<2)+10:((y&192)<<5)+((y&7)<<8)+((y&56)<<2)+13] for y in range(80,104))
shots=[]
for j in range(3):
 cpu.call('snapshot_entities');cpu.w('dirty',1 if j==0 else 0);cpu.call('frame_draw');shots.append(crop())
assert shots[0]==shots[1] and shots[1]!=shots[2]
assert cpu.v('hit_pending')==cpu.v('hit_previous')==0
print('PASS: actual visible TITAN flash lasts two rendered frames and normal art returns')
# Spark expiry and true explosion priority.
cpu.w('explosion_active',26);cpu.call('explosion_tick');assert cpu.v('explosion_active')==25;cpu.call('explosion_tick');assert cpu.v('explosion_active')==0
cpu.w('explosion_active',24);cpu.call('core_impact');assert cpu.v('explosion_active')==24
print('PASS: core spark expires after two frames; never displaces a full explosion')
