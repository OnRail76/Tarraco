"""Count nominal Z80 instruction T-states in a deterministic worst-case frame.
Not ULA contention or real interrupts. Use with V071 or V072 project directory.
"""
import sys
from pathlib import Path
p=Path(sys.argv[1]).resolve(); g={'__file__':str(p/'test128.py')};s=(p/'test128.py').read_text();exec(s[:s.index('from PIL import Image')],g)
cpu=g['cpu'];M=g['M'];S=g['S'];base=cpu.step
cycles=0

def step():
 global cycles
 pc=cpu.pc;o=M[pc];q=M[pc+1];bc=cpu.get16(0);z=cpu.z;c=cpu.c
 v=base()
 if o in (0x00,0xf3,0xfb,0x76,0x08,0xd9,0xeb,0x2f):t=4
 elif o==0x10:t=13 if cpu.pc!=(pc+2)&65535 else 8
 elif o in (0x18,0x20,0x28,0x30,0x38):t=12 if o==0x18 or cpu.pc!=(pc+2)&65535 else 7
 elif o in (0xc3,0xc2,0xca,0xd2,0xda):t=10
 elif o==0xcd:t=17
 elif o==0xc4:t=10 if z else 17
 elif o in (0xc0,0xc8,0xd0,0xd8):t=5 if cpu.pc==(pc+1)&65535 else 11
 elif o==0xc9:t=10
 elif o in (0x01,0x11,0x21,0x31):t=10
 elif o in (0x03,0x13,0x23,0x0b,0x1b,0x2b):t=6
 elif o in (0x09,0x19,0x29,0x39):t=11
 elif o in (0xc5,0xd5,0xe5,0xf5):t=11
 elif o in (0xc1,0xd1,0xe1,0xf1):t=10
 elif o in (0x3a,0x32):t=13
 elif o in (0x2a,0x22):t=16
 elif o in (0x02,0x12,0x1a):t=7
 elif o in (0xdb,0xd3):t=11
 elif o&0xc7==0x06:t=10 if (o>>3)&7==6 else 7
 elif o&0xc7 in (4,5):t=11 if (o>>3)&7==6 else 4
 elif 0x40<=o<0x80:t=7 if ((o>>3)&7==6 or o&7==6) else 4
 elif 0x80<=o<0xc0:t=7 if o&7==6 else 4
 elif o in (0xc6,0xd6,0xe6,0xee,0xf6,0xfe):t=7
 elif o==0xcb:t=12 if q&7==6 and 0x40<=q<0x80 else 15 if q&7==6 else 8
 elif o in (0xdd,0xfd):t={0x21:14,0xe5:15,0xe1:14,0x23:10,0x19:15,0x7c:8,0x26:11}.get(q,19)
 elif o==0xed:t={0x47:9,0x5e:8,0x78:12,0x79:12,0x59:12,0x52:15,0xa0:16,0x4b:20}.get(q,21*(bc or 65536)-5 if q==0xb0 else 0)
 else:raise ValueError(hex(o))
 assert t>0,(hex(o),hex(q));cycles+=t;return v
cpu.step=step
for i in range(4):
 for n,val in [('ex',24+i*40+2),('ey',30+i*18),('old_ex',24+i*40+1),('old_ey',28+i*18),('etype',i%2),('hp',2)]:cpu.w(n+str(i),val)
for n,v in [('live_mask',15),('old_live_mask',15),('x',89),('y',152),('old_x',88),('old_y',153),('shot_active',1),('old_shot_active',1),('shot_x',88),('old_shot_x',88),('shot_y',120),('old_shot_y',125),('enemy_shot_active',1),('old_enemy_shot_active',1),('enemy_shot_x',64),('old_enemy_shot_x',64),('enemy_shot_y',90),('old_enemy_shot_y',87),('hud_dirty',0),('power_active',0),('old_power_active',0),('explosion_active',0),('old_explosion_active',0),('death',0),('game_over',0)]:cpu.w(n,v)
for dirty in [0,1]:
 cpu.w('dirty',dirty);cycles=0;cpu.call('frame_draw');print(p.name,'scroll' if dirty else 'normal',cycles)
if 'prefill_tick' in S:
 cpu.w('dirty',0);cpu.w('prefill_y',1);cpu.w('speed',5);cycles=0;cpu.call('prefill_tick');print(p.name,'prefill chunk',cpu.v('prefill_count'),'rows',cycles)
 while cpu.v('prefill_y')<192:cpu.call('prefill_tick')
 assert cpu.v('prefill_y')==192
 cpu.call('advance');cpu.w('dirty',1);cpu.w('scroll_ready',1);cycles=0;cpu.call('frame_draw');print(p.name,'prepared scroll',cycles)

if 'prefill_tick' in S:
 cpu.w('prefill_y',1);cycles=0;cpu.call('prefill_tick');print(p.name,'post-scroll prefill',cycles)
