# Entity modes: 0 player (24 high), 1 enemy/power (16 high), 2 shot (6 high).
lab('entity_height');lda('entity');emit(0x06,24,0xb7,0xc8,0x06,16,0xfe,1,0xc8,0xfe,3,0xc8,0xfe,5,0x06,24,0xc8,0xfe,4,0x06,8,0xc8,0x06,6,0xc9)
lab('joystick');emit(0xdb,0x1f,0x47,0xe6,0xe0,0xc0,0x78);sta('joy')
for bit,var,limit,delta in [(3,'y',0,-1),(2,'y',167,1),(1,'x',0,-1),(0,'x',167,1)]:
 n='joy_skip'+str(bit);lda('joy');emit(0xcb,0x47+8*bit);jr(0x28,n);call('move_'+var+str(delta));lab(n)
emit(0xc9)
# Shared, saturating movement for QAOP and Kempston.
for var,limit,delta in [('y',0,-1),('y',167,1),('x',0,-1),('x',167,1)]:
 n='move_'+var+str(delta);lab(n);lda(var);emit(0xfe,limit,0xc8,0x3d if delta<0 else 0x3c,0x47);lda('move_tick');emit(0xb7,0x78);jr(0x20,n+'_store');emit(0xfe,limit);jr(0x28,n+'_store');emit(0x3d if delta<0 else 0x3c);lab(n+'_store');sta(var);emit(0xc9)
lab('snapshot_entities')
for i in range(4):
 for n in ('ex','ey'):lda(n+str(i));sta('old_'+n+str(i))
for n in ('live_mask','wave_y','shot_active','shot_x','shot_y','power_active','power_x','power_y','enemy_shot_active','enemy_shot_x','enemy_shot_y','explosion_active','explosion_x','explosion_y'):
 lda(n);sta('old_'+n)
call('slots_snapshot');emit(0xc9)
# Present only affected regions between scroll steps. All current sprites are already in the ring.
lab('present');lda('dirty');emit(0xb7);jr(0x28,'present_partial');lda('scroll_ready');emit(0xb7);op(0xca,'draw');ldh('offset');op(0x11,0x4000);lda('screen_hi');emit(0xb2,0x57);emit(*([0xed,0xa0]*24));
for n in ('old_live_mask','old_shot_active','old_power_active','old_enemy_shot_active','old_explosion_active'):set8(n,0)
lda('player_x');sta('old_x');lda('player_y');sta('old_y');lab('present_partial');set8('entity',0);lda('player_x');emit(0x47);lda('old_x');emit(0x4f);lda('player_y');emit(0x57);lda('old_y');emit(0x5f);call('present_union');jr(0x38,'present_player_done');lab('present_player_old');lda('old_x');sta('x');lda('old_y');sta('y');call('dirty_copy');lab('present_player_new');lda('player_x');sta('x');lda('player_y');sta('y');call('dirty_copy');lab('present_player_done')
for i in range(4):
 lda('etype'+str(i));call('enemy_entity');emit(0xdd,0x21);word('ex'+str(i));emit(0x0e,1<<i);call('present_enemy')
for n,mode in [('shot',2),('power',1),('enemy_shot',4),('explosion',5)]:
 if n in ('shot','enemy_shot'):
  height=8 if n=='enemy_shot' else 6
  lda('old_'+n+'_active');emit(0xb7);jr(0x28,'present_old_'+n);lda(n+'_active');emit(0xb7);jr(0x28,'separate_'+n);lda('old_'+n+'_x');emit(0xe6,0xf8,0x47);lda(n+'_x');emit(0xe6,0xf8,0xb8);jr(0x20,'separate_'+n);lda('old_'+n+'_y');emit(0x47);lda(n+'_y');emit(0xb8);jr(0x38,'new_low_'+n);emit(0x90);jr(0x18,'dy_'+n);lab('new_low_'+n);emit(0x4f,0x78,0x91,0x41);lab('dy_'+n);emit(0xfe,height);jr(0x30,'separate_'+n);emit(0xc6,height,0xf5,0x78);sta('y');lda(n+'_x');sta('x');set8('entity',mode);emit(0xf1);call('dirty_copy_count');jr(0x18,'present_new_'+n);lab('separate_'+n)
 lda('old_'+n+'_active');emit(0xb7);jr(0x28,'present_old_'+n);set8('entity',mode);lda('old_'+n+'_x');sta('x');lda('old_'+n+'_y');sta('y');call('dirty_copy');lab('present_old_'+n)
 lda(n+'_active');emit(0xb7);jr(0x28,'present_new_'+n);call('setup_'+n);call('dirty_copy');lab('present_new_'+n)
call('slots_present');emit(0xc9)
# IX points to the enemy state. C is its occupancy bit. Merge old/new vertical
# rectangles if X is unchanged, and do nothing for stationary, unanimated enemies.
lab('enemy_entity');emit(0xfe,3);jr(0x20,'enemy_air_entity');emit(0x3e,1);jr(0x18,'enemy_entity_ok');lab('enemy_air_entity');emit(0xfe,2,0x3e,3);jr(0x20,'enemy_entity_ok');emit(0x3e,5);lab('enemy_entity_ok');sta('entity');emit(0xc9)
lab('present_enemy');lda('old_live_mask');emit(0xa1);jr(0x28,'present_only_new');lda('live_mask');emit(0xa1);jr(0x28,'present_enemy_old');emit(0xdd,0x46,0,0xdd,0x4e,2,0xdd,0x56,1,0xdd,0x5e,3);call('present_union');emit(0xd8)
lab('present_both');emit(0xdd,0xe5);call('present_enemy_old');emit(0xdd,0xe1);jr(0x18,'present_enemy_new');lab('present_only_new');lda('live_mask');emit(0xa1,0xc8);lab('present_enemy_new');emit(0xdd,0x7e,0);sta('x');emit(0xdd,0x7e,1);sta('y');jp('dirty_copy');lab('present_enemy_old');emit(0xdd,0x7e,2);sta('x');emit(0xdd,0x7e,3);sta('y');jp('dirty_copy')
# B/C=new/old x, D/E=new/old y. Merge overlapping dirty rectangles,
# including one-byte horizontal transitions when vertical separation <=4.
# Failure leaves IX and entity intact; success returns carry set.
lab('present_union');emit(0x78,0xe6,0xf8,0x47,0x79,0xe6,0xf8,0x4f,0x90);jr(0x28,'union_same_x');emit(0xfe,8);jr(0x28,'union_adjacent');emit(0xfe,248);jr(0x20,'union_fail');emit(0x41);lab('union_adjacent');emit(0x0e,1);jr(0x18,'union_x_ready');lab('union_same_x');emit(0x0e,0);lab('union_x_ready');emit(0x78);sta('x');emit(0x7a,0x93);jr(0x30,'union_y_ready');emit(0x2f,0x3c,0x5a);lab('union_y_ready');emit(0x57,0x7b);sta('y');call('entity_height');emit(0x7a,0xb8);jr(0x30,'union_fail');emit(0x79,0xb7);jr(0x28,'union_count');emit(0x7a,0xfe,5);jr(0x30,'union_fail');emit(0x80,0xf5);lda('entity');emit(0xb7,0x3e,7);jr(0x28,'union_mode');lda('entity');emit(0xfe,1,0x3e,3);jr(0x28,'union_mode');emit(0xaf);lab('union_mode');sta('entity');emit(0xf1);jr(0x18,'union_copy');lab('union_count');emit(0x7a,0x80);lab('union_copy');call('dirty_copy_count');emit(0x3e,0,0xfe,1,0xc9);lab('union_fail');emit(0xb7,0xc9)
# Compose the extra two entities after player, wave, and own shot.
lab('extra_compose')
for n in ('power','enemy_shot','explosion'):
 lda(n+'_active');emit(0xb7);jr(0x28,'compose_skip_'+n);call('setup_'+n);call('ring_save_draw');lab('compose_skip_'+n)
emit(0xc9)
lab('extra_restore')
for n in ('explosion','enemy_shot','power'):
 lda(n+'_active');emit(0xb7);jr(0x28,'extra_restore_skip_'+n);call('setup_'+n);call('ring_restore');lab('extra_restore_skip_'+n)
emit(0xc9)
lab('setup_power');set8('entity',1);lda('power_x');sta('x');lda('power_y');sta('y');set16('saveptr','power_saved');ldhl('power_sprite0');lda('anim_frame');emit(0xb7);jr(0x28,'power_sprite_ptr');ldhl('power_sprite1');lab('power_sprite_ptr');sth('entityptr');emit(0xc9)
lab('setup_enemy_shot');set8('entity',4);lda('enemy_shot_x');sta('x');emit(0xe6,7,0x87,0x6f,0x26,0);op(0x11,'enemy_shot_ptr');emit(0x19,0x5e,0x23,0x56,0xeb);sth('entityptr');lda('enemy_shot_y');sta('y');set16('saveptr','enemy_shot_saved');emit(0xc9)
lab('lose_life');lda('death');emit(0xb7,0xc0);lda('invuln');emit(0xb7,0xc0);lda('grace');emit(0xb7,0xc0);lda('lives');emit(0xb7,0xc8,0x3d);sta('lives');set8('death',1);set8('hud_dirty',1);set8('weapon',0);set8('shot_active',0);set8('enemy_shot_active',0);call('slots_clear');lda('x');sta('explosion_x');lda('y');sta('explosion_y');call('start_explosion');lda('explosion_start');sta('death_start');call('sfx_death');emit(0xc9)
# One readable hostile orb, aimed on creation; never tracks the player after launch.
lab('enemy_bullet_tick');lda('boss_mode');emit(0xb7);op(0xc2,'boss_bullets');lda('enemy_shot_active');emit(0xb7);jr(0x28,'enemy_fire_wait');lda('enemy_dy');emit(0x47);lda('enemy_shot_y');emit(0x80,0xfe,185);jr(0x30,'enemy_bullet_expire');sta('enemy_shot_y');lda('enemy_dx');emit(0x47);lda('enemy_shot_x');emit(0x80,0xfe,177);jr(0x30,'enemy_bullet_expire');sta('enemy_shot_x');lda('enemy_shot_y');emit(0xd6,2,0x47);lda('y');emit(0x4f,0x78,0x91,0xfe,13,0xd0);lda('enemy_shot_x');emit(0xd6,2,0x47);lda('x');emit(0x4f,0x78,0x91,0xfe,13,0xd0);set8('enemy_shot_active',0);call('lose_life');emit(0xc9)
lab('enemy_bullet_expire');set8('enemy_shot_active',0);emit(0xc9)
lab('enemy_fire_wait');lda('enemy_fire_timer');emit(0x3c);sta('enemy_fire_timer');emit(0x47);lda('difficulty');emit(0xb7,0x78);jr(0x28,'fire_easy');emit(0xfe,38);jr(0x18,'fire_compare');lab('fire_easy');emit(0xfe,64);lab('fire_compare');emit(0xd8);set8('enemy_fire_timer',0);set8('enemy_dx',0);lda('difficulty');emit(0xc6,2);sta('enemy_dy');lab('enemy_normal_fire');lda('fire_turn');emit(0xee,1);sta('fire_turn');jr(0x28,'air_first');lda('live_mask');emit(0xe6,8);jr(0x28,'air_first');lda('etype3');emit(0xfe,3);op(0xca,'turret_fire');lab('air_first')
for i in range(4):
 lda('live_mask');emit(0xe6,1<<i);jr(0x28,'fire_next'+str(i));lda('ey'+str(i));emit(0xfe,165);jr(0x30,'fire_next'+str(i));lda('etype'+str(i));emit(0xfe,3);op(0xca,'turret_fire');lda('ex'+str(i));emit(0xc6,8,0xfe,177);jr(0x38,'fire_x_ok'+str(i));emit(0x3e,176);lab('fire_x_ok'+str(i));sta('enemy_shot_x');lda('ey'+str(i));emit(0xc6,14);sta('enemy_shot_y');set8('enemy_shot_active',1);call('sfx_enemy');jp('enemy_air_aim');lab('fire_next'+str(i))
emit(0xc9)
lab('enemy_air_aim');lda('enemy_shot_x');emit(0x47);lda('x');emit(0xc6,8,0x90);jr(0x38,'aim_left');emit(0xfe,8,0xd8,0x3e,1);jr(0x18,'aim_store');lab('aim_left');emit(0x2f,0x3c,0xfe,8,0xd8,0x3e,255);lab('aim_store');sta('enemy_dx');emit(0xc9)
# Fixed turret fires along its displayed cardinal direction.
lab('turret_fire');lda('ey3');emit(0xfe,168,0xd0,0xc6,5);sta('enemy_shot_y');lda('ex3');emit(0xc6,4);sta('enemy_shot_x');call('turret_direction');emit(0x87,0x6f,0x26,0);op(0x11,'turret_velocities');lda('difficulty');emit(0xb7);jr(0x20,'turret_velocity_table');op(0x11,'turret_velocities_easy');lab('turret_velocity_table');emit(0x19,0x7e);sta('enemy_dx');emit(0x23,0x7e);sta('enemy_dy');set8('enemy_shot_active',1);jp('sfx_enemy')
lab('turret_velocities');emit(0,253,3,0,0,3,253,0);lab('turret_velocities_easy');emit(0,254,2,0,0,2,254,0)
lab('enemy_dx');emit(0);lab('enemy_dy');emit(3);lab('fire_turn');emit(0)
lab('power_tick');lda('power_active');emit(0xb7,0xc8);lda('anim_tick');emit(0xe6,1);jr(0x20,'power_check');lda('power_y');emit(0x3c,0xfe,176);jr(0x38,'power_store');set8('power_active',0);emit(0xc9);lab('power_store');sta('power_y');lab('power_check');lda('power_x');emit(0x47);lda('x');emit(0xc6,23,0x90,0xfe,39,0xd0);lda('power_y');emit(0x47);lda('y');emit(0xc6,23,0x90,0xfe,39,0xd0);set8('power_active',0);lda('weapon');emit(0xfe,2);jr(0x30,'power_bonus');emit(0x3c);sta('weapon');call('sfx_power');emit(0xc9);lab('power_bonus');emit(0x06,5);lab('power_bonus_loop');emit(0xc5);call('add_score');emit(0xc1);jr(0x10,'power_bonus_loop');call('sfx_power');emit(0xc9)
# Boss stays composed in the ring during its stationary/slow movement battle.
lab('check_boss_start');lda('phase');emit(0xb7,0xc0);ldh('map_ptr');op(0x11,'map');emit(0xb7,0xed,0x52,0xc0);set8('boss_mode',1);set8('boss_x',32);set8('boss_timer',0);set8('boss_hp',24);set8('live_mask',15);set8('enemy_shot_active',0);set8('power_active',0);call('slots_clear')
for i,(tx,ty) in enumerate(((16,24),(160,24),(16,64),(160,64))):
 set8('ex'+str(i),tx);set8('ey'+str(i),ty);set8('etype'+str(i),3);set8('hp'+str(i),6);set8('emode'+str(i),6)
call('boss_save_pos');call('boss_draw');call('boss_restore_pos');call('sfx_warning');emit(0xc9)
lab('boss_save_pos');lda('x');sta('boss_tmp_x');lda('y');sta('boss_tmp_y');emit(0xc9)
lab('boss_restore_pos');lda('boss_tmp_x');sta('x');lda('boss_tmp_y');sta('y');emit(0xc9)
lab('boss_setup');lda('boss_x');sta('x');set8('y',8);call('ring_setup');emit(0x06,80,0xc9)
lab('boss_draw');emit(0x3e,7);call('page_bank');call('boss_setup');ldhl('boss_data');lab('boss_draw_row');emit(0x0e,16);lab('boss_draw_byte');emit(0xdd,0x7e,0,0xa6,0x23,0xb6,0x23,0xdd,0x77,0,0xdd,0x23,0x0d);jr(0x20,'boss_draw_byte');op(0x11,8);emit(0xdd,0x19,0xdd,0x7c,0xfe,0x72);jr(0x20,'boss_draw_nowrap');emit(0xdd,0x26,0x60);lab('boss_draw_nowrap');jr(0x10,'boss_draw_row');emit(0xc9)
lab('boss_tick');lda('y');emit(0xfe,96);jr(0x30,'boss_player_ok');set8('y',96);lab('boss_player_ok');jp('shot_tick')
lab('boss_hit');lda('shot_active');emit(0xb7,0xc8);lda('shot_y');emit(0xfe,84,0xd0,0xfe,8,0xd8);lda('boss_x');emit(0xc6,48,0x47,0x0e,35);call('shot_hits_x');emit(0xd0);set8('shot_active',0);lda('boss_hp');emit(0x3d);sta('boss_hp');call('sfx_hit');lda('boss_hp');emit(0xb7);op(0xc2,'core_impact');set8('boss_mode',2);set8('boss_burst',0);set8('enemy_shot_active',0);call('slots_clear');call('boss_burst_start');emit(0xc9)
# A brief spark at the strike, unless a full explosion is already being displayed.
lab('core_impact');lda('explosion_active');emit(0xb7,0xc0);lda('shot_x');sta('explosion_x');lda('shot_y');emit(0xd6,8);sta('explosion_y');set8('explosion_active',26);emit(0xc9)
lab('boss_burst_start');lda('boss_burst');emit(0x87,0x6f,0x26,0);op(0x11,'boss_burst_positions');emit(0x19,0x46,0x23,0x7e);sta('explosion_y');lda('boss_x');emit(0x80);sta('explosion_x');call('start_explosion');lda('boss_burst');emit(0xfe,6);op(0xca,'sfx_death');jp('sfx_boss')
lab('boss_destruction');lda('explosion_active');emit(0xb7,0xc0);lda('boss_burst');emit(0x3c,0xfe,7);jr(0x28,'boss_victory');sta('boss_burst');emit(0xfe,6);jr(0x20,'boss_next_burst');call('boss_clear_hull');lab('boss_next_burst');jp('boss_burst_start')
lab('boss_clear_hull');set16('map_ptr',24);set8('phase',0);emit(0x06,192);lab('boss_clean_loop');emit(0xc5);call('advance');emit(0xc1);jr(0x10,'boss_clean_loop');set8('dirty',1);set8('scroll_ready',0);emit(0xc9)
lab('boss_burst_positions');emit(16,24,80,40,40,56,56,24,8,56,96,16,48,36);lab('boss_burst');emit(0)
lab('boss_victory');emit(0x06,20);lab('boss_bonus');emit(0xc5);call('add_score');emit(0xc1);jr(0x10,'boss_bonus');call('sfx_clear');call('screen5');emit(0x3e,7);call('page_bank');ldhl('victory_data');op(0x11,0x4000);call('unpack_data');call('sfx_victory');emit(0x06,150);lab('victory_wait');emit(0x76);jr(0x10,'victory_wait');lda('round');emit(0x3c);sta('round');jp('new_round')
# State and compact graphics for the remaining entities.
for n in ('joy','weapon','round','boss_mode','boss_x','boss_dir','boss_timer','boss_hp','boss_tmp_x','boss_tmp_y','enemy_fire_timer','power_active','power_x','power_y','enemy_shot_active','enemy_shot_x','enemy_shot_y','explosion_active','explosion_x','explosion_y'):
 lab(n);emit(0)
for n in ('live_mask','wave_y','shot_active','shot_x','shot_y','power_active','power_x','power_y','enemy_shot_active','enemy_shot_x','enemy_shot_y','explosion_active','explosion_x','explosion_y'):
 lab('old_'+n);emit(0)
labels['power_saved']=0x5f52;labels['enemy_shot_saved']=0x5f72
for i in range(2):
 lab('power_sprite'+str(i));pix=(P/'assets/POWERUP'/f'power_{i}.bin').read_bytes();msk=(P/'assets/POWERUP'/f'power_{i}_mask.bin').read_bytes()
 for yy in range(16):
  for xx in range(2):emit(msk[yy*2+xx],pix[yy*2+xx])
lab('enemy_shot_ptr')
for sh in range(8):word('enemy_shot_sprite'+str(sh))
for sh in range(8):
 lab('enemy_shot_sprite'+str(sh))
 for m,pix in zip((0xc3,0x81,0,0,0,0,0x81,0xc3),(0,0x3c,0x7e,0x66,0x66,0x7e,0x3c,0)):
  m16=((m<<8)|255)>>sh | ((65535<<(16-sh))&65535);p16=(pix<<8)>>sh;emit(m16>>8,p16>>8,m16&255,p16&255)

# 24x24, byte aligned. Six expanding frames, duration 24 IRQ ticks.
lab('start_explosion');lda('explosion_x');emit(0xe6,0xf8,0xfe,169);jr(0x38,'expl_x_ok');emit(0x3e,168);lab('expl_x_ok');sta('explosion_x');lda('explosion_y');emit(0xfe,169);jr(0x38,'expl_y_ok');emit(0x3e,168);lab('expl_y_ok');sta('explosion_y');lda('irq_tick');sta('explosion_start');set8('explosion_active',24);emit(0xc9)
lab('explosion_start');emit(0)
lab('explosion_tick');lda('explosion_active');emit(0xb7,0xc8,0xfe,25);jr(0x38,'explosion_regular');emit(0x3d,0xfe,25);jr(0x28,'spark_store');emit(0xaf);lab('spark_store');sta('explosion_active');emit(0xc9);lab('explosion_regular');lda('explosion_start');emit(0x47);lda('irq_tick');emit(0x90,0xfe,24);jr(0x38,'expl_still');emit(0xaf);sta('explosion_active');emit(0xc9);lab('expl_still');emit(0x47,0x3e,24,0x90);sta('explosion_active');emit(0xc9)
lab('setup_explosion');set8('entity',5);lda('explosion_x');sta('x');lda('explosion_y');sta('y');set16('saveptr','explosion_saved');lda('explosion_active');emit(0xfe,25);jr(0x38,'explosion_frame');emit(0x3e,20);lab('explosion_frame');emit(0x47,0x3e,24,0x90,0xcb,0x3f,0xcb,0x3f,0x87,0x6f,0x26,0);op(0x11,'explosion_table');emit(0x19,0x5e,0x23,0x56,0xeb);sth('entityptr');emit(0xc9)
labels['explosion_saved']=0x5f82;lab('explosion_table')
for i in range(6):word('explosion_sprite'+str(i))
exec((P/'explosions.py').read_text())
lab('gameover_screen');call('sfx_clear');ldhl('gameover_data');call('unpack_screen');call('sfx_gameover');emit(0x06,150);lab('gameover_wait');emit(0x76);jr(0x10,'gameover_wait');emit(0xc9)
