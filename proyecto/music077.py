# Original title theme: Legio Aeterna. D Phrygian dominant, 136 BPM, 8 bars.
# Bank 7 is paged exclusively while the title is on screen. ISR dispatch is fixed.
import math
melody=[
 [74,75,78,79,81,79,78,75],
 [74,74,78,81,82,81,79,78],
 [75,79,82,84,82,79,75,74],
 [78,81,84,81,79,78,75,74],
 [82,81,79,78,79,82,86,82],
 [84,82,81,79,78,79,81,84],
 [87,86,84,82,79,82,81,79],
 [78,75,74,81,79,78,75,74],
]
chords=[(50,57,66),(50,57,66),(51,58,67),(50,57,66),(46,53,62),(48,55,63),(51,58,67),(50,57,66)]
steps=[]
for m,(root,fifth,third) in zip(melody,chords):
 for i,n in enumerate(m):
  ar=[root+12,fifth+12,third+12,fifth+12,root+12,third+12,fifth+12,third+12][i]
  bass=[root-12,root,root-12,fifth-12,root-12,root,root-12,fifth-12][i]
  steps.append((n,ar,bass))
notes=sorted(set(n for step in steps for n in step))
periods=[round(1773400/(16*440*2**((n-69)/12))) for n in notes]
assert all(0<p<4096 for p in periods)
lab('music_init');emit(0xf3);call('sfx_clear');set8('sfx_silence',0);set8('music_phase',0);set16('music_ptr','music_data');
for reg,val in [(7,0x38),(6,9),(8,0),(9,0),(10,0)]:emit(0x3e,reg,0x1e,val);call('ay_write')
set8('music_active',1);emit(0xfb,0xc9)
lab('music_tick');lda('music_phase');emit(0xb7);jr(0x20,'music_env');ldh('music_ptr')
for reg in (0,2,4):emit(0x3e,reg);call('music_note')
# At end of 64 steps, wrap. Pointer remains within same 16K bank.
emit(0x7e,0xfe,255);jr(0x20,'music_store');ldhl('music_data');lab('music_store');sth('music_ptr')
lab('music_env');lda('music_phase');emit(0x6f,0x26,0);op(0x11,'music_vol');emit(0x19,0x5e,0x3e,8);call('ay_write');op(0x11,11);emit(0x19,0x5e,0x3e,9);call('ay_write');op(0x11,11);emit(0x19,0x5e,0x3e,10);call('ay_write')
# Short noise transient on bass on each eighth; tone-only for remainder.
lda('music_phase');emit(0xb7,0x1e,0x38);jr(0x20,'music_mix');emit(0x1e,0x18);lab('music_mix');emit(0x3e,7);call('ay_write');lda('music_phase');emit(0x3c,0xfe,11);jr(0x38,'music_phase_store');emit(0xaf);lab('music_phase_store');sta('music_phase');emit(0xc9)
lab('music_note');emit(0xf5,0x7e,0x23,0xe5,0x87,0x6f,0x26,0);op(0x11,'music_periods');emit(0x19,0x5e,0x23,0x56,0xe1,0xf1);call('ay_write');emit(0x3c,0x5a);call('ay_write');emit(0xc9)
lab('music_phase');emit(0);lab('music_ptr');word('music_data')
lab('music_vol');emit(12,13,12,11,11,10,10,9,9,8,7, 0,10,12,10,8,6,4,2,0,0,0, 15,14,12,11,9,8,6,5,4,3,2)
lab('music_periods');
for p in periods:word(p)
lab('music_data');
for step in steps:emit(*(notes.index(n) for n in step))
emit(255)
