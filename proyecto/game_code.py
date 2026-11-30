# Additional game logic. All entity sprites are byte aligned for this prototype.
def jp(s):op(0xc3,s)
def jz(s):op(0xca,s)
def jnz(s):op(0xc2,s)
def set8(s,v):emit(0x3e,v);sta(s)
def set16(s,v):ldhl(v);sth(s)
def getkey(port,bit):op(0x01,port);emit(0xed,0x78,0xcb,0x47+8*bit)
# Fire returns Z when pressed, keyboard or Kempston with upper bits clear.
lab('fire');getkey(0x7ffe,0);emit(0xc8,0xdb,0x1f,0x47,0xe6,0xe0);jr(0x20,'not_fire');emit(0x78,0xe6,16);jr(0x28,'not_fire');emit(0xaf,0xc9);lab('not_fire');emit(0x3e,1,0xb7,0xc9)
lab('release_fire');emit(0x76);call('fire');jr(0x28,'release_fire');emit(0xc9)
lab('wait_fire');emit(0x76);call('fire');jr(0x20,'wait_fire');emit(0xc9)
exec((P/'audio_ay.py').read_text())
# PackBits decoder with end pointer implicit in exact encoded output length, sentinel 128.
lab('unpack_screen');emit(0xe5);call('screen5');emit(0xe1);op(0x11,0x4000);lab('unpack_data');lab('pack_next');emit(0x7e,0x23,0xfe,128,0xc8);jr(0x38,'pack_literal');emit(0x2f,0x3c,0x3c,0x47,0x7e,0x23);lab('pack_repeat');emit(0x12,0x13);jr(0x10,'pack_repeat');jr(0x18,'pack_next');lab('pack_literal');emit(0x3c,0x47);lab('pack_copy');emit(0x7e,0x23,0x12,0x13);jr(0x10,'pack_copy');jr(0x18,'pack_next')
lab('title');ldhl('title_data');call('unpack_screen');emit(0x3e,7);call('page_bank');call('music_init');call('release_fire');set8('cheat_count',0);set8('down_latch',0);set8('invuln',0);set8('difficulty',0);call('difficulty_labels');call('difficulty_attrs')
lab('title_loop');emit(0x76);call('difficulty_input');getkey(0xfdfe,0);jr(0x28,'down_pressed');emit(0xdb,0x1f,0x47,0xe6,0xe0);jr(0x20,'down_released');emit(0x78,0xe6,4);jr(0x20,'down_pressed');lab('down_released');set8('down_latch',0);jr(0x18,'title_fire');lab('down_pressed');lda('down_latch');emit(0xb7);jr(0x20,'title_fire');set8('down_latch',1);lda('cheat_count');emit(0xfe,2);jr(0x30,'title_fire');emit(0x3c);sta('cheat_count');lab('title_fire');call('fire');jr(0x20,'title_loop');call('music_stop');lda('cheat_count');emit(0xfe,2);jr(0x20,'title_start');set8('invuln',1);call('sfx_ready');lab('title_start');call('release_fire');emit(0xc9)
lab('difficulty');emit(0)
lab('difficulty_input');getkey(0xf7fe,0);jr(0x28,'select_easy');getkey(0xf7fe,1);jr(0x28,'select_hard');getkey(0xdffe,1);jr(0x28,'select_easy');getkey(0xdffe,0);jr(0x28,'select_hard');emit(0xdb,0x1f,0x47,0xe6,0xe0,0xc0,0x78,0xe6,2);jr(0x20,'select_easy');emit(0x78,0xe6,1,0xc8)
lab('select_hard');emit(0x3e,1);jr(0x18,'difficulty_store');lab('select_easy');emit(0xaf);lab('difficulty_store');sta('difficulty');jp('difficulty_attrs')
lab('difficulty_attrs');lda('difficulty');emit(0xb7,0x3e,0x46,0x0e,7);jr(0x28,'difficulty_colors');emit(0x3e,7,0x0e,0x46);lab('difficulty_colors');op(0x21,0x5a85);emit(0x06,7);lab('difficulty_attr_a');emit(0x77,0x23);jr(0x10,'difficulty_attr_a');op(0x21,0x5a91);emit(0x79,0x06,10);lab('difficulty_attr_b');emit(0x77,0x23);jr(0x10,'difficulty_attr_b');emit(0xc9)
lab('difficulty_labels');ldhl('difficulty_art');op(0x11,0x5085);emit(0x06,7);call('difficulty_label_run');op(0x11,0x5091);emit(0x06,10);lab('difficulty_label_run');emit(0xc5,0xd5);call('glyph');emit(0xd1,0x13,0xc1);jr(0x10,'difficulty_label_run');emit(0xc9)
lab('difficulty_art');_f=(P/'assets/FUENTE/TARRACO_ROMANA_8x8.bin').read_bytes()
for ch in '1 FACIL2 HARDCORE':emit(*_f[(ord(ch)-32)*8:(ord(ch)-31)*8])
lab('reset_game');set8('weapon',0);set8('round',0);set8('x',88);set8('y',152);set8('phase',0);set8('tick',0);set8('wave_y',0);set8('wave_type',0);set8('wave_delay',60);set8('live_mask',0);set8('shot_active',0);lda('difficulty');emit(0xb7,0x3e,5);jr(0x28,'initial_lives');emit(0x3e,3);lab('initial_lives');sta('lives');set8('grace',0);set8('game_over',0);ldhl('score');emit(0x06,6,0xaf);lab('score_reset');emit(0x77,0x23);jr(0x10,'score_reset');emit(0xc9)
lab('reset_round');call('slots_reset');emit(0xaf);sta('hit_pending');sta('hit_previous');set8('hud_dirty',1);set8('prefill_y',1);set8('scroll_ready',0);call('sfx_reset');set8('ground_seen',0);set8('ground_reserve',0);set8('death',0);set8('x',88);set8('y',152);set8('phase',0);set8('tick',0);set8('wave_y',0);set8('wave_type',0);set8('wave_delay',40);set16('wave_ptr','wave_table');set8('live_mask',0);set8('shot_active',0);set8('enemy_shot_active',0);set8('enemy_fire_timer',0);set8('power_active',0);set8('explosion_active',0);set8('grace',0);set8('boss_mode',0);set8('old_live_mask',0);set8('old_shot_active',0);set8('old_enemy_shot_active',0);set8('old_power_active',0);set8('old_explosion_active',0);emit(0xc9)
# Formation timer. Four slots, successive waves of the four art types.
lab('game_tick');call('explosion_tick');lda('death');emit(0xb7);jr(0x28,'alive_tick');lda('death_start');emit(0x47);lda('irq_tick');emit(0x90,0xfe,124,0xd8);lda('lives');emit(0xb7);jr(0x20,'respawn');set8('game_over',1);emit(0xc9);lab('respawn');set8('death',0);set8('x',88);set8('y',152);set8('grace',100);lda('irq_tick');sta('grace_start');emit(0xc9);lab('alive_tick');lda('boss_mode');emit(0xfe,2);op(0xca,'boss_destruction');call('enemy_bullet_tick');lda('death');emit(0xb7,0xc0);call('power_tick');lda('grace');emit(0xb7);jr(0x28,'grace_done');lda('grace_start');emit(0x47);lda('irq_tick');emit(0x90,0xfe,100);jr(0x38,'grace_done');set8('grace',0);lab('grace_done');lda('boss_mode');emit(0xb7);op(0xc2,'boss_tick');call('waves_step');call('ground_spawn');jp('shot_tick')
# Adaptation of Neptuno Ataca's scheduled per-slot wave table.
# Each record: starting x (byte aligned), delay, mode, sprite type.
# Active slots survive wave transitions, including ground targets tied to the scroll.
lab('waves_step');lda('wave_delay');emit(0xb7);jr(0x28,'waves_active');emit(0x3d);sta('wave_delay');emit(0xc9)
lab('waves_active')
for i in range(4):
 ldh('wave_ptr');op(0x11,4*i);emit(0x19,0xdd,0x21);word('ex'+str(i));emit(0x0e,1<<i);call('step_enemy')
lda('wave_y');emit(0x3c,0x47);lda('difficulty');emit(0xb7,0x78);jr(0x28,'wave_easy');emit(0xfe,120);jr(0x18,'wave_compare');lab('wave_easy');emit(0xfe,160);lab('wave_compare');jr(0x38,'wave_clock_store');set8('wave_y',0);lda('wave_type');emit(0x3c,0xfe,12);jr(0x38,'wave_next');set8('wave_type',0);set16('wave_ptr','wave_table');emit(0xc9);lab('wave_next');sta('wave_type');ldh('wave_ptr');op(0x11,16);emit(0x19);sth('wave_ptr');emit(0xc9);lab('wave_clock_store');sta('wave_y');emit(0xc9)
# Manually selected world anchors on the existing map. X byte aligned, Y is the original map coordinate.
GROUND=[(40,4264),(56,3720),(88,3264),(136,2744),(32,2520),(80,2224),(40,1592),(64,808)]
lab('ground_spawn');set8('ground_reserve',0)
for i,(gx,gy) in enumerate(GROUND):
 lda('ground_seen');emit(0xfe,i);jr(0x20,'ground_next'+str(i));ldh('map_ptr');op(0x11,gy//8-1);emit(0xb7,0xed,0x52);jr(0x30,'ground_not_past'+str(i));set8('ground_seen',i+1);emit(0xc9);lab('ground_not_past'+str(i));emit(0x7c,0xb7,0xc0,0x7d,0xfe,6,0xd0);set8('ground_reserve',1);emit(0x7d,0xb7,0xc0);lda('live_mask');emit(0xe6,8,0xc0);set8('ground_seen',i+1);set8('ex3',gx);lda('phase');emit(0x47,0x3e,8,0x90);sta('ey3');set8('etype3',3);set8('emode3',6);set8('hp3',4);set8('age3',0);lda('live_mask');emit(0xf6,8);sta('live_mask');emit(0xc9);lab('ground_next'+str(i))
emit(0xc9)
lab('ground_seen');emit(0);lab('ground_reserve');emit(0)
def ixget(d):emit(0xdd,0x7e,d)
def ixput(d):emit(0xdd,0x77,d)
def ixset(d,n):emit(0x3e,n);ixput(d)
lab('step_enemy');lda('live_mask');emit(0xa1);jnz('enemy_active');emit(0x79,0xfe,8);jr(0x20,'spawn_air');lda('ground_reserve');emit(0xb7,0xc0);lab('spawn_air');emit(0x23);lda('wave_y');emit(0xbe,0xc0,0x2b,0x7e);ixput(0);ixput(8);emit(0x23,0x23,0x7e);ixput(6);emit(0x23,0x7e);ixput(5);emit(0xb7,0x3e,1);jr(0x28,'hp_initial');ixget(5);emit(0xfe,1,0x3e,2);jr(0x28,'hp_initial');emit(0x3e,4);lab('hp_initial');ixput(4);ixset(1,0);ixset(7,0);lda('live_mask');emit(0xb1);sta('live_mask');emit(0xc9)
lab('enemy_active');ixget(6);emit(0xfe,6);jr(0x20,'enemy_air');lda('dirty');emit(0xb7,0xc8);ixget(1);emit(0x3c,0xfe,177);op(0xd2,'enemy_exit');ixput(1);emit(0xc9)
lab('enemy_air');lda('difficulty');emit(0xb7);jr(0x20,'age_move');lda('anim_tick');emit(0xb7,0xc8);lab('age_move');ixget(7);emit(0x3c);ixput(7);emit(0x47);ixget(6);emit(0xfe,4);jr(0x28,'enemy_incursion');emit(0x78,0xfe,85);op(0xd2,'enemy_exit');emit(0x87);ixput(1);ixget(6);emit(0xb7,0xc8,0xfe,1);jr(0x28,'enemy_sine');emit(0xfe,2);jr(0x28,'enemy_pincer_r');emit(0xfe,3);jr(0x28,'enemy_pincer_l');emit(0xfe,5);jr(0x28,'enemy_diag_r');jr(0x18,'enemy_diag_l')
lab('enemy_incursion');emit(0x78,0xfe,33);jr(0x38,'inc_down');emit(0xfe,49,0xd8,0xfe,81);op(0xd2,'enemy_exit');emit(0x3e,80,0x90);jr(0x18,'inc_y');lab('inc_down');emit(0x78);lab('inc_y');emit(0x87);ixput(1);emit(0xc9)
lab('enemy_sine');emit(0x78,0xe6,63,0x6f,0x26,0);op(0x11,'sine_table');emit(0x19,0x46);ixget(8);emit(0x80);ixput(0);emit(0xc9)
lab('enemy_pincer_r');emit(0x78,0xfe,48,0xd0,0x47);ixget(8);emit(0x80);ixput(0);emit(0xc9)
lab('enemy_pincer_l');emit(0x78,0xfe,48,0xd0,0x47);ixget(8);emit(0x90);ixput(0);emit(0xc9)
lab('enemy_diag_r');emit(0x78,0x47);ixget(8);emit(0x80,0xfe,161);jr(0x38,'diag_store');emit(0x3e,160);lab('diag_store');ixput(0);emit(0xc9)
lab('enemy_diag_l');emit(0x78,0x47);ixget(8);emit(0x90);jr(0x30,'diag_left_ok');emit(0xaf);lab('diag_left_ok');ixput(0);emit(0xc9)
lab('enemy_exit');emit(0x79,0x2f,0x47);lda('live_mask');emit(0xa0);sta('live_mask');emit(0xc9)
import math
lab('sine_table');emit(*[int(round(24*math.sin(2*math.pi*i/64)))&255 for i in range(64)])
lab('wave_ptr');word('wave_table')
for i in range(4):
 for n in ('ex','ey','old_ex','old_ey','hp','etype','emode','age','base'):lab(n+str(i));emit(0)
# Adapted V, sine, incursion, pincer, diagonal and mixed ground patterns.
E=lambda x,d,m,t=0:(x,d,m,t)
EMPTY=(0,255,0,0)
waves=[
 [E(40,12,1,0),E(88,0,1,0),E(136,12,1,0),E(88,24,1,0)], # ORBIS diamond
 [E(44,12,0,1),E(88,0,0,1),E(132,12,0,1),E(88,24,0,1)], # FALX V
 [E(40,8,4,0),E(80,0,4,2),E(136,8,4,0),EMPTY], # TITAN + ORBIS
 [E(16,0,2,1),E(40,10,2,1),E(152,0,3,1),E(128,10,3,1)], # FALX pincer
 [E(88,0,1,0),E(88,12,1,0),E(88,24,1,0),E(88,36,1,0)], # ORBIS serpent
 [E(16,0,5,1),E(40,18,5,1),E(152,8,7,1),E(128,26,7,1)], # staggered diagonal
 [E(40,12,0,1),E(80,0,4,2),E(136,12,0,1),EMPTY], # heavy escort
 [E(16,0,2,0),E(40,10,2,0),E(152,0,3,0),E(128,10,3,0)], # ORBIS pincer
 [E(104,0,1,1),E(104,12,1,1),E(104,24,1,1),EMPTY], # FALX serpent
 [E(40,12,0,0),E(88,0,0,0),E(136,12,0,0),E(88,24,0,0)], # ORBIS V
 [E(40,0,4,1),E(136,8,4,1),E(88,24,1,0),EMPTY], # raid and retreat
 [E(40,8,4,0),E(80,0,4,2),E(136,8,4,0),EMPTY], # command escort
]
lab('wave_table');emit(*[v for wave in waves for rec in wave for v in rec])
lab('shot_tick');call('shot_move_tick');lda('death');emit(0xb7,0xc0);call('own_extra_tick');lda('death');emit(0xb7,0xc0);lda('boss_mode');emit(0xfe,2,0xc8);lda('shot_cooldown');emit(0xb7);jr(0x28,'shot_fire');emit(0x3d);sta('shot_cooldown');emit(0xc9)
lab('shot_fire');call('fire');emit(0xc0);lda('y');emit(0xfe,12,0xd8);lda('shot_active');emit(0xb7);jp('extra_fire') if False else None;op(0xc2,'extra_fire');call('shot_spawn');emit(0xc9)
lab('shot_spawn');lda('y');emit(0xd6,12);sta('shot_y');lda('x');emit(0xe6,0xf8,0xfe,161);jr(0x38,'shot_x_ok');emit(0x3e,160);lab('shot_x_ok');sta('shot_x');set8('shot_active',1);set8('shot_cooldown',6);jp('sfx_fire')
lab('shot_move_tick');lda('shot_active');emit(0xb7);jz('collisions');lda('shot_y');emit(0xfe,5);jr(0x30,'shot_move');set8('shot_active',0);jp('collisions');lab('shot_move');emit(0xd6,5);sta('shot_y');jp('collisions')
# Collision: actual enemy footprint, each primary/extra projectile uses the same routine.
lab('collisions');lda('boss_mode');emit(0xb7);jr(0x28,'normal_collisions');emit(0xfe,2,0xc8);lda('live_mask');emit(0xb7);jz('boss_hit');lab('normal_collisions')
for i,xx in enumerate((16,56,96,136)):
 end='hit_end'+str(i); body='body'+str(i)
 lda('live_mask');emit(0xe6,1<<i);jz(end)
 lda('shot_active');emit(0xb7);op(0xca,body);emit(0xdd,0x21);word('ex'+str(i));call('enemy_shot_overlap');op(0xd2,body);set8('shot_active',0);lda('hp'+str(i));emit(0x3d);sta('hp'+str(i));jr(0x28,'enemy_destroyed'+str(i));lda('hit_pending');emit(0xf6,1<<i);sta('hit_pending');call('sfx_hit');jp(end);lab('enemy_destroyed'+str(i));lda('live_mask');emit(0xe6,255^(1<<i));sta('live_mask');call('add_score');call('sfx_explode');lda('ex'+str(i));sta('explosion_x');lda('ey'+str(i));sta('explosion_y');call('start_explosion');lda('etype'+str(i));emit(0xfe,3);jr(0x28,'award'+str(i));lda('live_mask');emit(0xb7);op(0xc2,end);lda('wave_y');emit(0xfe,30);op(0xda,end);lab('award'+str(i));lda('boss_mode');emit(0xb7);op(0xc2,end);lda('power_active');emit(0xb7);op(0xc2,end);set8('power_active',1);lda('ex'+str(i));sta('power_x');lda('ey'+str(i));sta('power_y');jp(end)
 lab(body);lda('etype'+str(i));emit(0xfe,3);op(0xd2,end);emit(0xfe,2,0x0e,21);jr(0x20,'body_width'+str(i));emit(0x0e,29);lab('body_width'+str(i));lda('ex'+str(i));emit(0x47);lda('ey'+str(i));emit(0x57);call('body_hit_center');lab(end)
lab('collision_done');emit(0xc9)
# IX enemy state; carry iff an actual active shot lane overlaps the nominal footprint.
lab('enemy_shot_overlap');ixget(5);emit(0xfe,2,0x0e,19,0x16,21);jr(0x20,'overlap_size');emit(0x0e,27,0x16,29);lab('overlap_size');ixget(0);emit(0x47);call('shot_hits_x');emit(0xd0);ixget(1);emit(0x47);lda('shot_y');emit(0xc6,5,0x90,0xba,0xc9)
# Two displayed frames, without touching source art or the clean ring.
lab('hit_pending');emit(0);lab('hit_previous');emit(0)
lab('flash_sprite');call('entity_height');lda('entity');emit(0xfe,1,0x78);jr(0x28,'flash_size');emit(0x80);lab('flash_size');emit(0x80,0x47);ldh('entityptr');op(0x11,0x5d00);lab('flash_byte');emit(0x7e,0x12,0x13,0x2f,0x12,0x13,0x23,0x23);jr(0x10,'flash_byte');set16('entityptr',0x5d00);emit(0xc9)

# SOL centre: inclusive x+9..14 / y+9..14; overlap against actual 16/24px enemy footprint.
lab('body_hit_center');lda('x');emit(0xc6,14,0x90,0xb9,0xd0);lda('y');emit(0xc6,14,0x92,0xb9,0xd0);jp('lose_life')
# Carry if at least one actual shot lane overlaps the enemy's width.
lab('shot_hits_x');lda('weapon');emit(0xb7);jr(0x28,'shot_middle');lda('shot_x');emit(0xc6,5,0x90,0xb9,0xd8);lda('shot_x');emit(0xc6,21,0x90,0xb9,0xd8);lda('weapon');emit(0xfe,2);jr(0x28,'shot_middle');emit(0xb7,0xc9);lab('shot_middle');lda('shot_x');emit(0xc6,13,0x90,0xb9,0xc9)
lab('add_score');set8('hud_dirty',1);ldhl('score');op(0x11,3);emit(0x19,0x06,4);lab('score_carry');emit(0x34,0x7e,0xfe,10,0xd8,0x36,0,0x2b);jr(0x10,'score_carry');emit(0xc9)
# Full composition with save/restore in reverse order. No direct naked sprite writes.
lab('frame_draw');emit(0x3e,7);call('page_bank');set16('restore_cursor',0x5b60);lda('x');sta('player_x');lda('y');sta('player_y');set8('entity',0);set16('saveptr','saved');lda('death');emit(0xb7);jr(0x20,'hide_player');call('ring_save_draw');lab('hide_player')
for i,xx in enumerate((16,56,96,136)):
 lda('live_mask');emit(0xe6,1<<i);jr(0x28,'draw_skip'+str(i));call('setup_enemy'+str(i));lda('hit_pending');emit(0x47);lda('hit_previous');emit(0xb0,0xe6,1<<i);op(0xc4,'flash_sprite');call('ring_save_draw');lab('draw_skip'+str(i))
lda('shot_active');emit(0xb7);jr(0x28,'draw_no_shot');call('setup_shot');call('ring_save_draw');lab('draw_no_shot');call('slots_compose');call('extra_compose');call('select_target');call('present');call('restore_all')
lda('player_x');sta('x');lda('player_y');sta('y');lda('dirty');emit(0x47);lda('hud_dirty');emit(0xb0);jr(0x28,'hud_unchanged');call('hud_values');set8('hud_dirty',0);lab('hud_unchanged');call('show_target');lda('hit_pending');sta('hit_previous');emit(0xaf);sta('hit_pending');emit(0xfb);lda('game_over');emit(0xb7,0xc8);call('gameover_screen');call('title');jp('new_game')
# Four cardinal directions, using centre deltas. 0 up,1 right,2 down,3 left.
lab('turret_direction');lda('player_x');emit(0xc6,4,0x47);lda('ex3');emit(0x4f,0x78,0x91);jr(0x30,'turret_right');emit(0x2f,0x3c,0x0e,3);jr(0x18,'turret_dx');lab('turret_right');emit(0x0e,1);lab('turret_dx');emit(0x47);lda('player_y');emit(0xc6,4,0x57);lda('ey3');emit(0x5f,0x7a,0x93);jr(0x30,'turret_down');emit(0x2f,0x3c,0x16,0);jr(0x18,'turret_compare');lab('turret_down');emit(0x16,2);lab('turret_compare');emit(0xb8,0x79,0xd8,0x7a,0xc9)
for i,xx in enumerate((16,56,96,136)):
 lab('setup_enemy'+str(i));lda('etype'+str(i));call('enemy_entity');lda('ex'+str(i));sta('x');lda('ey'+str(i));sta('y');set16('saveptr','entity_saved'+str(i));lda('etype'+str(i));emit(0xfe,3);jr(0x20,'air_frame'+str(i));lda('boss_mode');emit(0xb7);jr(0x28,'normal_turret'+str(i));emit(0x3e,2);jr(0x18,'turret_frame'+str(i));lab('normal_turret'+str(i));call('turret_direction');lab('turret_frame'+str(i));emit(0xc6,12);jr(0x18,'frame_index'+str(i));lab('air_frame'+str(i));emit(0x87,0x87,0x47);lda('anim_frame');emit(0xb0);lab('frame_index'+str(i));emit(0x87,0x87,0x87,0x87,0x47);lda('ex'+str(i));emit(0xe6,7,0x87,0xb0,0x6f,0x26,0);op(0x11,0xea00);emit(0x19,0x5e,0x23,0x56,0xeb);sth('entityptr');emit(0xc9)
lab('setup_shot');set8('entity',2);lda('shot_x');sta('x');lda('shot_y');sta('y');set16('saveptr','entity_saved4');lda('weapon');emit(0xb7);jr(0x20,'wide_shot');set8('entity',6);lda('x');emit(0xc6,8);sta('x');set16('entityptr','shot_base_sprite');emit(0xc9);lab('wide_shot');lda('weapon');emit(0x87,0x6f,0x26,0);op(0x11,'shot_table');emit(0x19,0x5e,0x23,0x56,0xeb);sth('entityptr');emit(0xc9)
# HUD numbers: output 8 rows at aligned character cell, rows increment H.
lab('hud_values')
for i in range(6):
 lda('score' if i==0 else 'score'+str(i));emit(0x87,0x87,0x87,0x6f,0x26,0);op(0x11,'digits');emit(0x19);op(0x11,0x4000+((60&192)<<5)+((60&7)<<8)+((60&56)<<2)+25+i);call('glyph')
# Two centered decimal digits, 0..99, at x=24 and 32 inside HUD.
lda('lives');emit(0x06,0);lab('life_div');emit(0xfe,10);jr(0x38,'life_div_done');emit(0xd6,10,0x04);jr(0x18,'life_div');lab('life_div_done');emit(0xf5,0x78);call('life_digit_ptr');op(0x11,0x4000+((94&192)<<5)+((94&7)<<8)+((94&56)<<2)+27);call('glyph');emit(0xf1);call('life_digit_ptr');op(0x11,0x4000+((94&192)<<5)+((94&7)<<8)+((94&56)<<2)+28);call('glyph');emit(0xc9)
lab('life_digit_ptr');emit(0x87,0x87,0x87,0x6f,0x26,0);op(0x11,'digits');emit(0x19)
emit(0xc9);lab('glyph');lda('screen_hi');emit(0xb2,0x57,0x06,8);lab('glyph_row');emit(0x7e,0x12,0x23,0x05,0xc8,0x14,0x7a,0xe6,7);jr(0x20,'glyph_row');emit(0x7b,0xc6,32,0x5f);jr(0x38,'glyph_row');emit(0x7a,0xd6,8,0x57);jr(0x18,'glyph_row')
for n in ('hud_dirty','death','death_start','grace_start','entity','player_x','player_y','wave_y','wave_type','wave_delay','live_mask','shot_active','shot_x','shot_y','lives','grace','game_over','cheat_count','down_latch','invuln'):lab(n);emit(0)
lab('saveptr');word('saved');lab('entityptr');word(0)
for i in range(6):lab('score' if i==0 else 'score'+str(i));emit(0)
for i in range(5):labels['entity_saved'+str(i)]=0x5e20+72*i
lab('shot_table');word('shot_sprite0');word('shot_sprite1');word('shot_sprite2')
for level in range(3):
 lab('shot_sprite'+str(level))
 for yy in range(6):
  for xx in range(3):
   active=(xx==1 if level==0 else xx in (0,2) if level==1 else xx<3)
   emit((0xc3,0x81,0x81,0x81,0x81,0xc3)[yy],(0x00,0x18,0x3c,0x3c,0x18,0x00)[yy]) if active else emit(255,0)
lab('shot_base_sprite')
for m,pix in zip((0xc3,0x81,0x81,0x81,0x81,0xc3),(0,0x18,0x3c,0x3c,0x18,0)):emit(m,pix)
exec((P/'extra_code.py').read_text())
exec((P/'slots076.py').read_text())
def packbits(data):
 out=bytearray();i=0
 while i<len(data):
  j=i+1
  while j<len(data) and data[j]==data[i] and j-i<128:j+=1
  if j-i>=3:out.extend([257-(j-i),data[i]]);i=j;continue
  start=i;i+=1
  while i<len(data) and i-start<128:
   if i+2<len(data) and data[i]==data[i+1]==data[i+2]:break
   i+=1
  out.append(i-start-1);out.extend(data[start:i])
 return bytes(out)+b'\x80'
labels['title_data']=0x7200;lower_data=packbits((P/'assets/TITULO/TARRACO_TITULO.scr').read_bytes());assert len(lower_data)<=0xe00
labels['victory_data']=0xf500;victory_blob=(P/'assets/VICTRIX/VICTRIX_RLE.bin').read_bytes()+b'\x80'
labels['boss_data']=0xeb00
# Rebuild from immutable V1.0 data, never repeatedly dilate the output.
import numpy as np
from scipy.ndimage import binary_dilation
boss_path=P/'assets/NODRIZA'; raw=np.frombuffer((boss_path/'mask_bitmap_original.bin').read_bytes(),dtype=np.uint8).reshape(80,16,2)
solid=~np.unpackbits(raw[:,:,0],axis=1).astype(bool); white=np.unpackbits(raw[:,:,1],axis=1).astype(bool)
solid=binary_dilation(solid,structure=np.ones((3,3),bool)); m=np.packbits(~solid,axis=1); pix=np.packbits(white,axis=1)
boss_blob=np.stack([m,pix],axis=-1).tobytes();assert len(boss_blob)==2560
(boss_path/'mask_bitmap.bin').write_bytes(boss_blob);(boss_path/'mask.bin').write_bytes(m.tobytes());(boss_path/'bitmap.bin').write_bytes(pix.tobytes())
art=np.zeros((80,128,4),np.uint8);art[:,:,:3]=white[:,:,None]*255;art[:,:,3]=solid*255
Image.fromarray(art).save(boss_path/'sprite_rgba.png')
