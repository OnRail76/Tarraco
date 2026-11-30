# Additional projectiles in reusable BASIC/loader RAM, after boot. 32-byte records.
OWN=[0x5b00+32*i for i in range(3)]
HOST=[0x5c00+32*i for i in range(6)]
ALL=OWN+HOST
lab('slots_reset');set8('shot_cooldown',0);op(0x21,0x5b00);op(0x11,0x5b01);op(0x01,0x1bf);emit(0x36,0,0xed,0xb0,0xc9)
lab('slots_clear');emit(0xaf)
for addr in ALL:sta(addr)
emit(0xc9)
# Walk fixed address lists; no nested invocation. All callers restore state.
for name,func,table,count in [('slots_snapshot','slot_snapshot','all_slots',9),('slots_compose','slot_compose','all_slots',9),('slots_restore','slot_restore','reverse_slots',9),('slots_present','slot_present','all_slots',9),('own_extra_tick','own_step','all_slots',3),('boss_bullets_move','host_step','host_slots',6)]:
 lab(name);ldhl(func);op(0x11,table);emit(0x06,count)
 if count==9:
  lda('boss_mode');emit(0xb7);jr(0x20,name+'_full');emit(0x06,3)
  if table=='reverse_slots':op(0x11,'reverse_own')
  lab(name+'_full')
 jp('slot_walk')
lab('slot_walk');sth('slot_call_addr');lab('slot_walk_next');emit(0x1a,0x6f,0x13,0x1a,0x67,0x13);sth('slot_ptr');emit(0xc5,0xd5,0xcd);lab('slot_call_addr');word(0);emit(0xd1,0xc1);jr(0x10,'slot_walk_next');emit(0xc9)
lab('all_slots');
for addr in OWN:word(addr)
lab('host_slots')
for addr in HOST:word(addr)
lab('reverse_slots')
for addr in reversed(HOST):word(addr)
lab('reverse_own')
for addr in reversed(OWN):word(addr)
lab('slot_ptr');word(0);lab('shot_cooldown');emit(0)
lab('slot_snapshot');ldh('slot_ptr');emit(0x54,0x5d,0x13,0x13,0x13);op(0x01,3);emit(0xed,0xb0,0xc9)
# Setup position from current or old coordinates. H denotes projectile family.
lab('slot_position');emit(0x23,0x7e,0x47,0x23,0x7e);sta('y');emit(0x7c,0xfe,0x5b,0x78);jr(0x20,'slot_host_pos');emit(0xc6,8);sta('x');set8('entity',6);emit(0xc9);lab('slot_host_pos');sta('x');set8('entity',4);emit(0xc9)
lab('slot_setup');ldh('slot_ptr');call('slot_position');ldh('slot_ptr');op(0x11,8);emit(0x19);sth('saveptr');lda('entity');emit(0xfe,6);jr(0x20,'slot_host_art');set16('entityptr','shot_base_sprite');emit(0xc9);lab('slot_host_art');ldh('slot_ptr');op(0x11,24);emit(0x19,0x7e,0xb7);op(0x11,'enemy_shot_ptr');jr(0x28,'slot_art_selected');op(0x11,'heavy_shot_ptr');lab('slot_art_selected');lda('x');emit(0xe6,7,0x87,0x6f,0x26,0,0x19,0x5e,0x23,0x56,0xeb);sth('entityptr');emit(0xc9)
lab('heavy_shot_ptr')
for sh in range(8):word('heavy_shot'+str(sh))
for sh in range(8):
 lab('heavy_shot'+str(sh))
 for m,pix in zip((0xe7,0xc3,0x81,0,0,0x81,0xc3,0xe7),(0,0x18,0x3c,0x7e,0x7e,0x3c,0x18,0)):
  m16=((m<<8)|255)>>sh | ((65535<<(16-sh))&65535);p16=(pix<<8)>>sh;assert not(m16&p16);emit(m16>>8,p16>>8,m16&255,p16&255)
for n,fn in [('compose','ring_save_draw'),('restore','ring_restore')]:
 lab('slot_'+n);ldh('slot_ptr');emit(0x7e,0xb7,0xc8);call('slot_setup');jp(fn)
lab('slot_present');lda('dirty');emit(0xb7);jr(0x20,'slot_present_new');ldh('slot_ptr');emit(0x23,0x23,0x23,0x7e,0xb7);jr(0x28,'slot_present_new');call('slot_position');call('dirty_copy');lab('slot_present_new');ldh('slot_ptr');emit(0x7e,0xb7,0xc8);call('slot_position');jp('dirty_copy')
# Own extra projectiles reuse the collision routine with weapon=0. Preserve primary state.
lab('own_step');lda('death');emit(0xb7,0xc0);lda('boss_mode');emit(0xfe,2,0xc8);ldh('slot_ptr');emit(0x7e,0xb7,0xc8,0x23,0x23,0x7e,0xfe,5);jr(0x30,'own_move');ldh('slot_ptr');emit(0x36,0,0xc9);lab('own_move');emit(0xd6,5,0x77)
lda('shot_active');emit(0xf5);lda('shot_x');emit(0xf5);lda('shot_y');emit(0xf5);lda('weapon');emit(0xf5);set8('weapon',0);ldh('slot_ptr');emit(0x7e);sta('shot_active');emit(0x23,0x7e);sta('shot_x');emit(0x23,0x7e);sta('shot_y');call('collisions');lda('shot_active');ldh('slot_ptr');emit(0x77);emit(0xf1);sta('weapon');emit(0xf1);sta('shot_y');emit(0xf1);sta('shot_x');emit(0xf1);sta('shot_active');lda('death');emit(0xb7);jr(0x28,'own_no_death');set8('shot_active',0);set8('weapon',0);lab('own_no_death');lda('boss_mode');emit(0xfe,2,0xc0);set8('shot_active',0);emit(0xc9)
# At most 4 visible player balls: primary has 1/2/3 lanes, extras have one each.
lab('extra_fire');lda('weapon');emit(0x47,0x3e,3,0x90,0x47);ldhl(OWN[0]);lab('extra_find');emit(0x7e,0xb7);jr(0x28,'extra_found');op(0x11,32);emit(0x19);jr(0x10,'extra_find');emit(0xc9)
lab('extra_found');emit(0x36,1,0x23);lda('x');emit(0xe6,0xf8,0xfe,161);jr(0x38,'extra_x_ok');emit(0x3e,160);lab('extra_x_ok');emit(0x77,0x23);lda('y');emit(0xd6,12,0x77);set8('shot_cooldown',6);jp('sfx_fire')
# Boss orbs move independently, with signed x and positive y velocity.
lab('host_step');lda('death');emit(0xb7,0xc0);ldh('slot_ptr');emit(0x7e,0xb7,0xc8,0x23,0x46,0x23,0x4e);op(0x11,4);emit(0x19,0x7e,0x80,0xfe,177);jr(0x30,'host_expire');emit(0x47,0x23,0x7e,0x81,0xfe,185);jr(0x30,'host_expire');emit(0x4f);ldh('slot_ptr');emit(0x23,0x70,0x23,0x71);lda('y');emit(0x57,0x79,0xd6,2,0x92,0xfe,13,0xd0);lda('x');emit(0x57,0x78,0xd6,2,0x92,0xfe,13,0xd0);ldh('slot_ptr');emit(0x36,0);jp('lose_life');lab('host_expire');ldh('slot_ptr');emit(0x36,0,0xc9)
# Patterns: clock, required phase (0 turrets/1 core/2 fury), source mask (0 for core), x,y,dx,dy.
# 6 balls maximum. Sequential waves, fan, spaced curtain, crossfire and aimed bursts.
lab('boss_bullets');lda('boss_mode');emit(0xfe,1,0xc0);call('boss_bullets_move');lda('death');emit(0xb7,0xc0);lda('boss_timer');emit(0x3c,0x47);lda('difficulty');emit(0xb7,0x78);jr(0x20,'boss_hard_clock');emit(0xfe,192);jr(0x38,'boss_clock_store');emit(0xaf);jr(0x18,'boss_clock_store');lab('boss_hard_clock');emit(0xe6,127);lab('boss_clock_store');sta('boss_timer');lda('live_mask');emit(0xb7);jr(0x28,'boss_core_phase');emit(0xaf);jr(0x18,'boss_phase_set');lab('boss_core_phase');lda('boss_hp');emit(0xfe,13,0x3e,1);jr(0x30,'boss_phase_set');emit(0x3e,2);lab('boss_phase_set');sta('attack_phase');ldhl('attack_table');lab('attack_next');emit(0x7e,0xfe,255,0xc8,0x47,0x23);lda('difficulty');emit(0xb7);jr(0x28,'attack_clock');emit(0x46);lab('attack_clock');lda('boss_timer');emit(0xb8);jr(0x20,'attack_skip');emit(0x23,0x46);lda('attack_phase');emit(0xb8);jr(0x20,'attack_skip_phase');emit(0x23,0x46);lda('live_mask');emit(0xa0);jr(0x20,'attack_valid');emit(0x78,0xb7);jr(0x20,'attack_skip_mask');lab('attack_valid');emit(0x23,0xe5);call('boss_spawn_orb');emit(0xe1);op(0x11,4);emit(0x19);jr(0x18,'attack_next');lab('attack_skip_mask');emit(0x2b);lab('attack_skip_phase');emit(0x2b);lab('attack_skip');op(0x11,7);emit(0x19);jr(0x18,'attack_next')
lab('attack_phase');emit(0)
lab('boss_spawn_orb');emit(0xe5);ldhl(HOST[0]);emit(0x06,len(HOST));lab('boss_find');emit(0x7e,0xb7);jr(0x28,'boss_found');op(0x11,32);emit(0x19);jr(0x10,'boss_find');emit(0xe1,0xc9);lab('boss_found');sth('spawn_ptr');emit(0xeb,0xe1,0x3e,1,0x12,0x13,0x7e,0x12,0x47,0x13,0x23,0x7e,0x12,0x23,0x7e,0xfe,127);jr(0x20,'boss_velocity');lda('x');emit(0xc6,8,0x90);jr(0x38,'boss_aim_left');emit(0xfe,10,0x3e,0);jr(0x38,'boss_velocity');emit(0x3e,2);jr(0x18,'boss_velocity');lab('boss_aim_left');emit(0x2f,0x3c,0xfe,10,0x3e,0);jr(0x38,'boss_velocity');emit(0x3e,254);lab('boss_velocity');emit(0x47,0x23,0x4e);lda('difficulty');emit(0xb7);jr(0x20,'boss_speed_store');emit(0x0d);lab('boss_speed_store');ldh('spawn_ptr');op(0x11,6);emit(0x19,0x70,0x23,0x71);op(0x11,17);emit(0x19);lda('attack_phase');emit(0xfe,2,0x3e,0);jr(0x20,'boss_shot_type');emit(0x3c);lab('boss_shot_type');emit(0x77,0xb7);op(0xc2,'sfx_heavy_fire');jp('sfx_enemy')
lab('spawn_ptr');word(0)
lab('attack_table')
att=[]
def event(t,p,mask,x,y,dx,dy):att.append((t,p,mask,x,y,dx&255,dy))
for i,(x,y) in enumerate(((20,38),(164,38),(20,78),(164,78))):
 for t in (8+i*8,48+i*8,88+i*8):event(t,0,1<<i,x,y,127,3)
for t in (10,78):
 for dx in (-3,-1,0,1,3):event(t,1,0,92,84,dx,3)
for x,t in ((48,38),(88,44),(128,50)):event(t,1,0,x,84,0,4)
for t in (8,70):
 for x,dx in ((40,3),(64,1),(92,0),(120,-1),(144,-3)):event(t,2,0,x,84,dx,4)
for t in (30,39,48,92,101,110):event(t,2,0,92,84,127,4)
for rec in att:emit(rec[0]*3//2,rec[0],*rec[1:])
emit(255)
