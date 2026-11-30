# Three independent AY voices; updated at 50 Hz by IM2 (fixed RAM only).
# A: player's weapon; B: enemy fire, pickups, cues; C: noise+tone impacts.
# Four bytes per tick: fine period, coarse period, volume, noise. 0 fine = end.
# Only ISR writes AY during live play, no busy waits and no bank paging.
lab('ay_write');op(0x01,0xfffd);emit(0xed,0x79);op(0x01,0xbffd);emit(0xed,0x59,0xc9)
lab('sfx_reset');lab('sfx_clear');ldhl(0)
for ch in 'abc':sth('sfx_ptr_'+ch)
# Request silence on next IRQ; no contention with ISR ports.
set8('sfx_silence',1);emit(0xc9)
lab('sfx_tick');lda('music_active');emit(0xb7);op(0xc2,'music_tick');lda('sfx_silence');emit(0xb7);jr(0x28,'sfx_running');set8('sfx_silence',0)
for reg,val in [(7,0x18),(8,0),(9,0),(10,0),(6,12)]:emit(0x3e,reg,0x1e,val);call('ay_write')
lab('sfx_running')
for i,ch in enumerate('abc'):
 ldh('sfx_ptr_'+ch);emit(0x7c,0xb5);jr(0x28,'sfx_next_'+ch);emit(0x7e,0xb7);jr(0x20,'sfx_play_'+ch)
 ldhl(0);sth('sfx_ptr_'+ch);emit(0x3e,8+i,0x1e,0);call('ay_write');jr(0x18,'sfx_next_'+ch)
 lab('sfx_play_'+ch)
 for reg in (2*i,2*i+1,8+i):emit(0x5e,0x23,0x3e,reg);call('ay_write')
 if ch=='c':emit(0x5e,0x23,0x3e,6);call('ay_write')
 else:emit(0x23)
 sth('sfx_ptr_'+ch);lab('sfx_next_'+ch)
emit(0xc9)
for ch in 'abc':lab('sfx_ptr_'+ch);word(0)
lab('sfx_silence');emit(1)
lab('music_active');emit(0)
lab('music_stop');emit(0xf3,0xaf);sta('music_active');call('sfx_clear');call('sfx_tick');emit(0xfb,0xc9)
# Atomic pointer assignment; enemy fire cannot interrupt a pickup/cue,
# a mere hit cannot interrupt an explosion.
for name,ch,skip in [('fire','a',False),('enemy','b',True),('power','b',False),('explode','c',False),('death','c',False),('boss','c',False),('warning','b',False),('victory','b',False),('gameover','b',False),('ready','b',False)]:
 lab('sfx_'+name)
 if skip:ldh('sfx_ptr_'+ch);emit(0x7c,0xb5,0xc0)
 ldhl('ayseq_'+name);sth('sfx_ptr_'+ch);emit(0xc9)
# Impact uses C when free; otherwise B carries the confirmation tone.
# Never interrupt an explosion in C; A remains available for the player's weapon.
lab('sfx_hit');ldh('sfx_ptr_c');emit(0x7c,0xb5);ldhl('ayseq_hit');jr(0x20,'hit_on_b');sth('sfx_ptr_c');emit(0xc9);lab('hit_on_b');sth('sfx_ptr_b');emit(0xc9)
# Original non-musical effects, frequency in AY period units (clock ~1.773 MHz).
def seq(name,frames):
 lab('ayseq_'+name)
 for period,vol,noise in frames:
  assert 0<period<4096 and period%256 and 0<=vol<=15 and 0<=noise<=31
  emit(period&255,period>>8,vol,noise)
 emit(0)
def sweep(p0,p1,vols,n0=1,n1=1):
 n=len(vols);return [(max(1,round(p0+(p1-p0)*i/max(1,n-1))) or 1,v,round(n0+(n1-n0)*i/max(1,n-1))) for i,v in enumerate(vols)]
def safe(frames):return [(p+(p%256==0),v,n) for p,v,n in frames]
seq('fire',[(38,13,1),(57,11,1),(86,8,1),(125,4,1)])
seq('enemy',[(190,11,1),(140,9,1),(100,7,1),(76,4,1)])
seq('power',[(160,10,1),(120,12,1),(90,13,1),(65,14,1),(45,11,1),(40,7,1),(35,3,1)])
seq('hit',[(115,12,5),(170,9,9),(220,5,14)])
seq('explode',safe(sweep(110,650,[15,15,14,13,12,11,10,9,8,7,5,3],4,25)))
seq('death',safe(sweep(155,1400,[15,15,15,15,14,14,13,13,12,12,11,11,10,10,9,9,8,7,6,5,4,3,2,1],6,31)))
seq('boss',safe(sweep(180,1100,[15,15,15,14,14,13,13,12,11,10,9,8,7,6,5,4,3,2],7,31)))
seq('warning',[(240,12,1)]*4+[(420,9,1)]*4+[(240,12,1)]*4+[(420,6,1)]*4)
seq('victory',safe(sweep(180,42,[11,12,13,14,14,13,12,10,8,6,4,2])))
seq('gameover',safe(sweep(180,800,[12,12,11,11,10,10,9,8,7,6,5,4,3,2])))
seq('ready',[(180,12,1),(120,13,1),(80,11,1),(60,9,1),(60,6,1),(60,3,1)])

lab('sfx_heavy_fire');ldh('sfx_ptr_b');emit(0x7c,0xb5,0xc0);ldhl('ayseq_heavy');sth('sfx_ptr_b');emit(0xc9)
seq('heavy',[(260,14,1),(390,12,1),(160,10,1),(120,7,1),(80,4,1)])
