from pathlib import Path
P=Path(__file__).parent
src=(P/'test_arcade.py').read_text();exec(src[:src.index('# Independent simultaneous events')])
# Enter actual title, with music enabled and bank 7 mapped. The harness counts HALTs,
# but does not execute the hardware ISR automatically: invoke the real handler below.
cpu.keys=set();cpu.pc=S['title'];cpu.until(halt=True)
assert cpu.v('music_active')==1 and M.page==7 and M.visible==5
assert M.ay[7]==0x38 and M.ay[8:11]==[0,0,0]
import math
melody=[];all_frames=[];pointers=[]
for t in range(704*2):
 cpu.call('sfx_tick')
 all_frames.append(M.ay[:])
 if t%11==0:
  melody.append(tuple(M.ay[i]+256*M.ay[i+1] for i in (0,2,4)))
  pointers.append(cpu.readw(S['music_ptr']))
  assert all(0<p<4096 for p in melody[-1])
  assert M.ay[7]==0x18 and M.ay[8:11]==[12,0,15]
 else:assert M.ay[7]==0x38
assert len(set(melody[:64]))>30 and melody[:64]==melody[64:]
assert all_frames[:704]==all_frames[704:]
assert pointers[63]==S['music_data'] and pointers[127]==S['music_data']
# Verify the actual 3-channel score first chord: D5 D4 D2.
expected=tuple(round(1773400/(16*440*2**((n-69)/12))) for n in (74,62,38))
assert melody[0]==expected,(melody[0],expected)
print('PASS: 64 eighth-note steps / 704 interrupts / three melodic channels, dynamic envelopes and seamless loop; two identical complete loops')
# Verify the fixed IRQ dispatch preserves all registers while banked music plays.
irq=0xbdbd;M[irq+19]=0xc9
cpu.r=[12,34,56,78,90,123,0,234];cpu.alt=[1,2,3,4,5,6,0,7];cpu.z=True;cpu.c=True;cpu.ix=0x4567;cpu.iy=0x9876
state=(cpu.r[:],cpu.alt[:],cpu.z,cpu.c,cpu.ix,cpu.iy,cpu.sp,M.page,M.visible)
cpu.push(0x1234);cpu.pc=irq;cpu.until(0x1234)
assert state==(cpu.r[:],cpu.alt[:],cpu.z,cpu.c,cpu.ix,cpu.iy,cpu.sp,M.page,M.visible)
M[irq+19]=0xed
# Actual title exits to normal play, no banked accesses or music in gameplay.
cpu.call('music_stop');assert cpu.v('music_active')==0 and M.ay[8:11]==[0,0,0] and M.ay[7]==0x18
cpu.call('screen5');assert M.page==0
cpu.call('sfx_fire');cpu.call('sfx_tick');assert M.ay[8:11]==[13,0,0]
print('PASS: actual IM2 music dispatch preserves registers, immediate silence and safe return to game SFX')
# Directional movement at every phase, including boundaries. Shared routine used by both controls.
for axis in 'xy':
 for direction in [-1,1]:
  for phase in range(4):
   for pos in range(168):
    cpu.w(axis,pos);cpu.w('move_tick',phase);cpu.call('move_'+axis+str(direction));assert cpu.v(axis)==max(0,min(167,pos+direction*(2 if phase==0 else 1)))
  cpu.w(axis,80)
  for phase in range(4):cpu.w('move_tick',phase);cpu.call('move_'+axis+str(direction))
  assert cpu.v(axis)==80+5*direction
print('PASS: all 2688 position/phase/direction movement cases; 5 pixels per 4 iterations; saturated limits')
# Render an approximate AY preview from the exact register trace. Real chip/emulator filters differ.
import numpy as np,wave
rate=44100;length=rate//50;out=[];phase=np.zeros(3);rng=np.random.default_rng(26)
# AY logarithmic amplitude table normalized to 1 (approximate).
levels=np.array([0,0.009,0.014,0.020,0.029,0.042,0.061,0.087,0.125,0.177,0.25,0.354,0.50,0.63,0.80,1.0])
for reg in all_frames[:704]:
 mix=np.zeros(length);i=np.arange(length)
 for ch in range(3):
  freq=1773400/(16*max(1,reg[2*ch]+256*reg[2*ch+1]));p=(phase[ch]+i*freq/rate)%1;phase[ch]=(phase[ch]+length*freq/rate)%1
  tone=np.where(p<.5,1.,-1.)
  if not (reg[7]&(8<<ch)):
   # approximate clocked noise gate rather than a recording of an actual AY
   hold=max(1,round(rate*16*max(1,reg[6])/1773400));noise=np.repeat(rng.integers(0,2,size=length//hold+1),hold)[:length];tone=np.where((tone>0)&(noise>0),1.,-1.)
  mix+=tone*levels[reg[8+ch]&15]
 out.append(mix)
x=np.concatenate(out);x-=x.mean();x=x/max(abs(x))*.8
with wave.open(str(P/'LEGIO_AETERNA_PREVIEW.wav'),'wb') as w:w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes((x*32767).astype('<i2').tobytes())
print('PASS: 14.08 s approximate AY register-trace audio preview exported')
