import sys,hashlib,json
from pathlib import Path
P=Path(sys.argv[1]); mode=int(sys.argv[2]); output=Path(sys.argv[3]); __file__=str(P/'test128.py'); src=(P/'test128.py').read_text();exec(src[:src.index('\ncpu=CPU();')].replace('P=Path(__file__).parent','P=Path(sys.argv[1])'))
cpu=CPU();cpu.until(halt=True);cpu.until(halt=True);cpu.keys={(0x7ffe,0)};cpu.until(halt=True);cpu.keys=set();cpu.until(halt=True)
cpu.keys={(0xf7fe,mode)};cpu.until(halt=True);cpu.keys=set();cpu.until(halt=True);cpu.keys={(0x7ffe,0)};cpu.until(halt=True);cpu.keys=set();cpu.until(S['loop']);assert cpu.v('difficulty')==mode and cpu.v('lives')==3
names=['x','y','phase','tick','wave_y','wave_type','wave_delay','live_mask','shot_active','shot_x','shot_y','enemy_shot_active','enemy_shot_x','enemy_shot_y','enemy_dx','enemy_dy','enemy_fire_timer','power_active','explosion_active','lives','weapon','boss_mode','boss_timer','boss_hp','death','ground_seen']+[n+str(i) for i in range(4) for n in ('ex','ey','hp','etype','emode','age')]
def record():return [cpu.v(n) for n in names]+[cpu.readw(S['map_ptr']),cpu.readw(S['offset']),hashlib.sha256(bytes(banks[M.visible][:6912])).hexdigest()]
rows=[];cpu.w('invuln',1)
for i in range(400):
 cpu.keys={(0x7ffe,0)} if i%7<4 else set()
 if i%50<15:cpu.keys.add((0xdffe,0))
 if 25<=i%50<40:cpu.keys.add((0xdffe,1))
 cpu.step();cpu.until(S['loop']);rows.append(record())
# Compare actual boss event timing, active projectile positions and types through all phases.
for phase in range(3):
 cpu.w('boss_mode',1);cpu.w('boss_timer',0);cpu.w('live_mask',15 if phase==0 else 0);cpu.w('boss_hp',24 if phase<2 else 12);cpu.call('slots_clear')
 for i in range(256):
  cpu.call('boss_bullets');rows.append([cpu.v('boss_timer')]+[list(M[a:a+8])+[M[a+24]] for a in range(0x5c00,0x5cc0,32) if M[a]])
output.write_text(json.dumps(rows))
