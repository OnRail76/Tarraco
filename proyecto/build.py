from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
import struct, functools, operator, zipfile
P=Path(__file__).parent; src=P
# Minimal bytecode assembler, absolute addresses and relative branches.
b=bytearray(); labels={}; fix=[]; org=32768
def emit(*v): b.extend(v)
def lab(s): labels[s]=org+len(b)
def word(v):
 if isinstance(v,str): fix.append((len(b),v,False)); v=0
 emit(v&255,v>>8)
def op(o,v): emit(o); word(v)
def jr(o,s): emit(o,0);fix.append((len(b)-1,s,True))
def call(s):op(0xcd,s)
def lda(s):op(0x3a,s)
def sta(s):op(0x32,s)
def ldhl(s):op(0x21,s)
def ldh(s):op(0x2a,s)
def sth(s):op(0x22,s)
# BASIC returns never; ROM interrupt handler with original IY retained.
lab('start'); emit(0xf3,0x31,0xf0,0xbf); op(0x21,0xbe00); op(0x11,0xbe01); op(0x01,256); emit(0x36,0xbd,0xed,0xb0); emit(0x3e,0xbe,0xed,0x47,0xed,0x5e); call('screen5');emit(0xaf,0xd3,0xfe);call('sfx_reset');emit(0xfb);call('sfx_ready');call('release_fire');call('wait_fire');call('title');lab('new_game');emit(0xf3,0x31,0xf0,0xbf);call('reset_game');lab('new_round');emit(0xf3,0x31,0xf0,0xbf);call('screen5');call('reset_round');call('init_hud');call('init_shadow');ldhl('map_end');sth('map_ptr');op(0x21,0x6000);sth('offset');emit(0x06,192);lab('fill_ring');emit(0xc5);call('advance');emit(0xc1);jr(0x10,'fill_ring');emit(0x3e,1);sta('dirty');call('frame_draw');call('prefill_tick');emit(0xfb)
lab('loop');lda('irq_tick');emit(0x47);lda('last_irq');emit(0xb8);jr(0x20,'frame_ready');emit(0x76);lab('frame_ready');lda('irq_tick');sta('last_irq');call('snapshot_entities');lda('x');sta('old_x');lda('y');sta('old_y');emit(0xaf);sta('dirty');sta('scroll_ready');
# Speed keys: 1=3, 2=5, 3=7 iterations per pixel (default 5).
for i,delay in enumerate((3,5,7)):
 op(0x01,0xf7fe);emit(0xed,0x78,0xcb,0x47+8*i);jr(0x20,'speed'+str(i));emit(0x3e,delay);sta('speed');lab('speed'+str(i))
lda('tick');emit(0x3c);sta('tick');emit(0x47);lda('speed');emit(0xb8);jr(0x38,'scroll');jr(0x28,'scroll');jr(0x18,'noscroll')
lab('scroll');lda('boss_mode');emit(0xb7);jr(0x20,'scroll_reset');lda('death');emit(0xb7);jr(0x20,'scroll_reset');lda('prefill_y');emit(0xfe,192);jr(0x20,'noscroll');emit(0xaf);sta('tick');emit(0x3e,1);sta('scroll_ready');emit(0x3e,1);sta('prefill_y');call('advance');emit(0x3e,1);sta('dirty');call('check_boss_start');lda('boss_mode');emit(0xb7);jr(0x28,'noscroll');emit(0xaf);sta('scroll_ready');jr(0x18,'noscroll');lab('scroll_reset');emit(0xaf);sta('tick');lab('noscroll')
# movement every 4 frame ticks, using character coordinates
# Movement each iteration, one pixel; every fourth iteration, two.
lda('move_tick');emit(0x3c,0xe6,3);sta('move_tick')
for port,bit,var,limit,delta in [(0xfbfe,0,'y',0,-1),(0xfdfe,0,'y',167,1),(0xdffe,1,'x',0,-1),(0xdffe,0,'x',167,1)]:
 name='key'+str(port)+str(bit);op(0x01,port);emit(0xed,0x78,0xcb,0x47+8*bit);jr(0x20,name);call('move_'+var+str(delta));lab(name)
call('joystick');lda('death');emit(0xb7);jr(0x28,'no_move');lda('old_x');sta('x');lda('old_y');sta('y');lab('no_move');lda('anim_tick');emit(0x3c,0xe6,3);sta('anim_tick');jr(0x20,'anim_done');lda('anim_frame');emit(0xee,1);sta('anim_frame');lab('anim_done');call('game_tick');call('frame_draw');call('prefill_tick');op(0xc3,'loop')
# 128K paging and presentation. Screen 5 fixed at $4000, screen 7 mapped $C000.
lab('page_bank');emit(0xf5,0xc5,0x47);lda('visible');emit(0xb0,0xf6,0x10);op(0x01,0x7ffd);emit(0xed,0x79,0xc1,0xf1,0xc9)
lab('screen5');emit(0xaf);sta('visible');sta('screen_hi');call('page_bank');emit(0xc9)
lab('init_shadow');emit(0x3e,7);call('page_bank');op(0x21,0x4000);op(0x11,0xc000);op(0x01,6912);emit(0xed,0xb0);emit(0xaf);call('page_bank');emit(0xc9)
lab('select_target');emit(0x3e,7);call('page_bank');lda('visible');emit(0x47);lda('dirty');emit(0xb7,0x78);jr(0x28,'target_same');emit(0xee,8);lab('target_same');sta('target');emit(0x87,0x87,0x87,0x87);sta('screen_hi');emit(0xc9)
lab('show_target');lda('target');sta('visible');emit(0xaf);call('page_bank');emit(0xc9)
lab('irq_tick');emit(0);lab('last_irq');emit(0);lab('visible');emit(0);lab('target');emit(0);lab('screen_hi');emit(0)
# Width-specific row transfers. No intermediate naked sprite draw in VRAM.
def width_dispatch(prefix):
 lda('entity');emit(0xb7);op(0xca,prefix+'4');emit(0xfe,1);op(0xca,prefix+'2');emit(0xfe,4);op(0xca,prefix+'2');emit(0xfe,6);op(0xca,prefix+'1');op(0xc3,prefix+'3')
def ring_next_de(w,tag,alt=True):
 # A is the row counter, alternate AF holds it while adjusting the ring address.
 
 if alt:emit(0x08)
 emit(0x7b,0xc6,24-w,0x5f);jr(0x30,tag+'_nocarry');emit(0x14);lab(tag+'_nocarry');emit(0x7a,0xfe,0x72);jr(0x20,tag);emit(0x16,0x60);lab(tag);emit(0x08)
# Convert ring IX and screen table IX into linear HL and screen DE pointers.
lab('dirty_copy_count');emit(0xf5);call('dirty_setup');emit(0xf1);sta('copy_rows');jr(0x18,'dirty_dispatch')
lab('dirty_copy');call('dirty_setup');emit(0x78);sta('copy_rows')
lab('dirty_dispatch');lda('entity');emit(0xfe,7);op(0xca,'dirty_w5');width_dispatch('dirty_w')
# Reuse the X-byte and entity height already calculated by ring_setup.
lab('dirty_setup');call('ring_setup');emit(0xdd,0xe5,0x4b);lda('y');emit(0x6f,0x26,0,0x29);op(0x11,'rowtab');emit(0x19,0x7e,0x81,0x5f,0x23,0x56);lda('screen_hi');emit(0xb2,0x57,0xe1,0xc9)
for w in (1,2,3,4,5):
 lab('dirty_w'+str(w));lda('copy_rows');lab('dirty_row'+str(w));emit(*([0xed,0xa0]*w));emit(0x08);emit(*([0x1d]*w) if w<=3 else [0x7b,0xd6,w,0x5f]);emit(0x14,0x7a,0xe6,7);jr(0x20,'screen_next'+str(w));emit(0x7b,0xc6,32,0x5f);jr(0x38,'screen_next'+str(w));emit(0x7a,0xd6,8,0x57);lab('screen_next'+str(w));op(0x01,24-w);emit(0x09,0x7c,0xfe,0x72);jr(0x20,'dirty_nowrap'+str(w));emit(0x26,0x60);lab('dirty_nowrap'+str(w));emit(0x08,0x3d);jr(0x20,'dirty_row'+str(w));emit(0xc9)
lab('copy_rows');emit(0)
# Start at bottom of map, move source pointer upwards by 8 scanlines (192 bytes).
# Ring: 256 scanlines of 32 bytes, 24 visible. Insert preceding map line.
# Logical map pointer = tile row (0..582). Each bank has six 25-row dictionaries.
lab('advance');lda('phase');emit(0x3d,0xe6,7);sta('phase');emit(0xfe,7);jr(0x20,'same_tile_row')
ldh('map_ptr');emit(0x7c,0xb5);jr(0x20,'map_dec');ldhl('map_end');lab('map_dec');emit(0x2b);sth('map_ptr');call('select_map_row');lab('same_tile_row')
ldh('offset');op(0x11,24);emit(0xb7,0xed,0x52,0x7c,0xfe,0x5f);jr(0x20,'ring_ok');op(0x21,0x71e8);lab('ring_ok');sth('offset')
# BC is the ring destination, DE the tile-index stream, H the dictionary page.
# Four pixels-bytes per loop, no indexed stores and no per-byte DJNZ.
lda('map_bank');call('page_bank');ldh('map_addr');emit(0xeb);lda('dict_page');emit(0x47);lda('phase');emit(0x80,0x67,0xed,0x4b);word('offset');emit(0x3e,6);lab('decode_line');emit(0x08)
for _ in range(4):emit(0x1a,0x6f,0x7e,0x02,0x03,0x13)
emit(0x08,0x3d);jr(0x20,'decode_line');emit(0xc9)
lab('select_map_row');emit(0x06,0);op(0x11,120);lab('bank_div');emit(0xb7,0xed,0x52);jr(0x38,'bank_remainder');emit(0x04);jr(0x18,'bank_div');lab('bank_remainder');emit(0x19,0xe5,0x68,0x26,0);op(0x11,'map_bank_table');emit(0x19,0x7e);sta('map_bank');emit(0xe1,0x06,0);op(0x11,20);lab('seg_div');emit(0xb7,0xed,0x52);jr(0x38,'seg_remainder');emit(0x04);jr(0x18,'seg_div');lab('seg_remainder');emit(0x19,0x78,0x87,0x87,0x87,0xc6,0xc0);sta('dict_page');emit(0x29,0x29,0x29,0x54,0x5d,0x29,0x19);op(0x11,0xf000);emit(0x19,0x78,0xb7);jr(0x28,'map_addr_done');op(0x11,480);lab('map_seg_add');emit(0x19);jr(0x10,'map_seg_add');lab('map_addr_done');sth('map_addr');emit(0xc9)
lab('map_bank_table');emit(0,1,3,4,6);lab('map_bank');emit(0);lab('dict_page');emit(0xc0);lab('map_addr');word(0xf000)
# Initialize only HUD bitmap and all attributes, leaving playfield to draw.
lab('init_hud');ldhl('initial');op(0x11,0x6000);call('unpack_data');ldhl(0x6000);emit(0xdd,0x21);word('rowtab');emit(0x3e,192);lab('hudrow');emit(0xf5,0xdd,0x7e,0,0xc6,24,0x5f,0xdd,0x56,1,0xdd,0x23,0xdd,0x23);emit(*([0xed,0xa0]*8));emit(0xf1,0x3d);jr(0x20,'hudrow');op(0x21,0x5800);emit(0x06,24);lab('attr_row');emit(0x0e,24,0x3e,0x47);lab('attr_game');emit(0x77,0x23,0x0d);jr(0x20,'attr_game');emit(0x0e,8,0x3e,6);lab('attr_hud');emit(0x77,0x23,0x0d);jr(0x20,'attr_hud');jr(0x10,'attr_row');emit(0xc9)
# render 192 rows, 24 bytes each. 24 unrolled LDI instructions, BC irrelevant (not loop counter).
# GRIT vertical_bench stack_blaster: two 12-byte transfers per scanline.
# Compact implementation uses self-modifying SP operands and IX destination table.
# Full scroll: direct sequential screen address stepping, eliminating 192 row-table lookups.
lab('draw');ldh('offset');op(0x11,0x4000);lda('screen_hi');emit(0xb2,0x57,0x3e,192);lab('drawrow');emit(*([0xed,0xa0]*24));emit(0x08,0x7b,0xd6,24,0x5f,0x14,0x7a,0xe6,7);jr(0x20,'draw_screen_next');emit(0x7b,0xc6,32,0x5f);jr(0x38,'draw_screen_next');emit(0x7a,0xd6,8,0x57);lab('draw_screen_next');emit(0x7c,0xfe,0x72);jr(0x20,'draw_nowrap');emit(0x26,0x60);lab('draw_nowrap');emit(0x08,0x3d);jr(0x20,'drawrow');emit(0xc9)
# Prepare the hidden screen's next background in advance, using the pristine ring.
# Dest y=1..191 comes from current y=0..190. At scroll, only row 0 and sprites are missing.
# Prepare also on scroll frames (not boss): at speed 3/5/7, use up to 64/39/28 rows per iteration.
lab('prefill_tick');lda('boss_mode');emit(0xb7,0xc0);lda('prefill_y');emit(0xfe,192,0xd0,0x47);lda('speed');emit(0xfe,5,0x3e,64);jr(0x38,'prefill_size');emit(0x3e,39);jr(0x28,'prefill_size');emit(0x3e,28);lab('prefill_size');emit(0x4f,0x3e,192,0x90,0xb9);jr(0x38,'prefill_clamp');emit(0x79);lab('prefill_clamp');sta('prefill_count');emit(0x80);sta('prefill_y');emit(0x78,0xf5,0x3d,0x6f,0x26,0,0x29,0x29,0x29,0x54,0x5d,0x29,0x19,0xeb);ldh('offset');emit(0x19,0x7c,0xfe,0x72);jr(0x38,'prefill_src_ok');emit(0xd6,0x12,0x67);lab('prefill_src_ok');emit(0xf1,0xe5,0x6f,0x26,0,0x29);op(0x11,'rowtab');emit(0x19,0x5e,0x23,0x56);lda('visible');emit(0xee,8,0x87,0x87,0x87,0x87,0xb2,0x57,0xe1,0x3e,7);call('page_bank');lda('prefill_count');call('drawrow');emit(0xaf);op(0xc3,'page_bank')
lab('prefill_y');emit(1);lab('prefill_count');emit(0);lab('scroll_ready');emit(0)
# Compose before copying, then restore the clean ring in reverse sprite order.
lab('ring_setup');lda('y');emit(0x6f,0x26,0,0x29,0x29,0x29,0x54,0x5d,0x29,0x19,0xeb);ldh('offset');emit(0x19,0x7c,0xfe,0x72);jr(0x38,'ring_setup_ok');emit(0xd6,0x12,0x67);lab('ring_setup_ok');lda('x');emit(0xcb,0x3f,0xcb,0x3f,0xcb,0x3f,0x5f,0x16,0,0x19,0xe5,0xdd,0xe1);op(0xc3,'entity_height')
# HL = mask/pixels, DE = ring, HL' = saved background. EXX switches only for
# the background store, reducing indexed operations and keeping a true single pass.
lab('ring_save_draw');call('ring_setup');call('sprite_ptr');emit(0x78);sta('save_rows');emit(0xe5,0xdd,0xe5,0xd1);ldh('restore_cursor');emit(0x73,0x23,0x72,0x23,0xed,0x4b);word('saveptr');emit(0x71,0x23,0x70,0x23);lda('entity');emit(0x77,0x23);sth('restore_cursor');emit(0xe1);width_dispatch('save_draw_w');lab('save_rows');emit(0)
# Each record holds ring address, saved-background address and entity mode.
# Maximum 17 records = 85 bytes, in $5B60..$5BFF (160 bytes).
lab('restore_cursor');word(0x5b60)
lab('restore_all');ldh('restore_cursor');emit(0x7d,0xfe,0x60,0xc8);call('ring_restore');jr(0x18,'restore_all')
for w in (1,2,3,4):
 lab('save_draw_w'+str(w));lda('save_rows');lab('save_draw_row'+str(w))
 if w==4:
  emit(0xfe,2);jr(0x20,'normal_tail');emit(0x08);lda('anim_frame');emit(0xb7);jr(0x28,'tail_done');emit(0xd5);lda('x');emit(0xe6,7,0x87,0x87,0x87,0x87,0x6f,0x26,0);op(0x11,'engine_tail');emit(0x19,0xd1);lab('tail_done');emit(0x08);lab('normal_tail')
 emit(0x08)
 for j in range(w):emit(0x1a,0x02,0x03,0xa6,0x23,0xb6,0x23,0x12,0x13)
 ring_next_de(w,'save_draw_nowrap'+str(w),False);emit(0x3d);jr(0x20,'save_draw_row'+str(w));emit(0xc9)
# LIFO restoration; no sprite lookup, address multiplication or slot scan.
lab('ring_restore');ldh('restore_cursor');emit(0x2b,0x7e);sta('entity');emit(0x2b,0x46,0x2b,0x4e,0x2b,0x56,0x2b,0x5e);sth('restore_cursor');emit(0x60,0x69);call('entity_height');width_dispatch('restore_w')
for w in (1,2,3,4):
 lab('restore_w'+str(w));emit(0x78);lab('restore_row'+str(w));emit(*([0xed,0xa0]*w));ring_next_de(w,'restore_nowrap'+str(w));emit(0x3d);jr(0x20,'restore_row'+str(w));emit(0xc9)
lab('next_src');word(0);lab('rows_left');emit(0)
for name,val in [('x',88),('y',152),('speed',5),('tick',0),('move_tick',0),('phase',0),('old_x',0),('old_y',0),('dirty',0),('anim_tick',0),('anim_frame',0)]:lab(name);emit(val)
lab('offset');word(0);lab('map_ptr');word(0);labels['saved']=0x5dc0
# Lookup eight phase pointers. Preserves BC and IX.
lab('sprite_ptr');lda('entity');emit(0xb7);jr(0x28,'player_ptr');ldh('entityptr');emit(0xc9);lab('player_ptr');lda('x');emit(0xe6,7,0x87,0x6f,0x26,0);op(0x11,'phase_ptr');emit(0x19,0x5e,0x23,0x56,0xeb,0xc9)
lab('phase_ptr');
for k in range(8):word('sprite_phase'+str(k))
lab('rowtab');
for y in range(192):word(0x4000+((y&192)<<5)+((y&7)<<8)+((y&56)<<2))
exec((P/'game_code.py').read_text())
# 24x24 original arcade-inspired silhouette. Red INK on black PAPER.
ship=Image.new('L',(24,24));d=ImageDraw.Draw(ship)
d.polygon([(11,1),(12,1),(14,5),(15,10),(17,13),(22,18),(22,20),(18,19),(16,17),(16,22),(13,22),(12,19),(11,19),(10,22),(7,22),(7,17),(5,19),(1,20),(1,18),(6,13),(8,10),(9,5)],fill=255)
d.line((11,5,11,12),fill=0);d.line((12,5,12,12),fill=0)
d.line((4,17,8,14),fill=0);d.line((19,17,15,14),fill=0)
d.line((8,19,9,19),fill=0);d.line((14,19,15,19),fill=0)
# True silhouette mask: dilate original solid shape by one pixel; preserve cockpit black.
mask=Image.new('L',(24,24));md=ImageDraw.Draw(mask)
md.polygon([(11,1),(12,1),(14,5),(15,10),(17,13),(22,18),(22,20),(18,19),(16,17),(16,22),(13,22),(12,19),(11,19),(10,22),(7,22),(7,17),(5,19),(1,20),(1,18),(6,13),(8,10),(9,5)],fill=255)
mask=mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MaxFilter(3))
lab('sprite_data')
for shift in range(8):
 lab('sprite_phase'+str(shift))
 for yy in range(24):
  for xx in range(0,32,8):
   m=255; pix=0
   for j in range(8):
    sx=xx+j-shift
    if 0<=sx<24:
     if mask.getpixel((sx,yy)):m &= ~(128>>j)
     if ship.getpixel((sx,yy)):pix |= 128>>j
   assert not(m&pix)
   emit(m,pix)
lab('engine_tail')
anim=ship.copy()
ad=ImageDraw.Draw(anim)
for xx in (8,9,14,15): ad.point((xx,22),fill=0)
for xx in (8,15): ad.point((xx,23),fill=255)
for shift in range(8):
 for yy in (22,23):
  for xx in range(0,32,8):
   m=255; pix=0
   for j in range(8):
    sx=xx+j-shift
    if 0<=sx<24:
     if mask.getpixel((sx,yy)):m &= ~(128>>j)
     if anim.getpixel((sx,yy)):pix |= 128>>j
   assert not(m&pix)
   emit(m,pix)
# Save and restore original attributes, variable 3/4 columns and rows.
# Restore uses saved address/dimensions, independent of current coordinates.
# assets for editing and review
rgba=Image.new('RGBA',(24,24));mono=Image.new('RGBA',(24,24))
for y in range(24):
 for x in range(24):
  if mask.getpixel((x,y)):
   rgba.putpixel((x,y),(255,0,0,255) if ship.getpixel((x,y)) else (0,0,0,255));mono.putpixel((x,y),(255,255,255,255) if ship.getpixel((x,y)) else (0,0,0,255))
mono.save(P/'nave_mono.png');mask.save(P/'mascara_opacidad.png')
(P/'nave_bitmap_mask.bin').write_bytes(bytes(b[labels['sprite_data']-org:labels['sprite_data']-org+1536]))
frame2=mono.copy()
for yy in (22,23):
 for xx in range(24):
  if mask.getpixel((xx,yy)): frame2.putpixel((xx,yy),(255,255,255,255) if anim.getpixel((xx,yy)) else (0,0,0,255))
frame2.save(P/'nave_motor_frame2.png')
(P/'motor_tail.bin').write_bytes(bytes(b[labels['engine_tail']-org:labels['engine_tail']-org+128]))
preview=Image.open(P/'map.png').convert('RGB').crop((0,4664-192,192,4664));preview.paste(mono,(91,149),mono);
preview.resize((768,768),Image.Resampling.NEAREST).save(P/'nave_sobre_tarragona.png')
# initial screen only HUD required, use existing SCR. Full 6912 costs memory, so 768px route fits.
lab('initial');scr=(P/'initial.scr').read_bytes();
font=(P/'assets/FUENTE/TARRACO_ROMANA_8x8.bin').read_bytes()
# Original HUD V2 already contains headings and dedicated blank boxes.
raw=(P/'assets/HUD_V2/HUD_RAW.bin').read_bytes();assert len(raw)==1536
hud=Image.frombytes('1',(64,192),raw)
assert hud.tobytes()==Image.open(P/'assets/HUD_V2/HUD.png').convert('1').tobytes()
assert not any(hud.crop((8,60,56,68)).tobytes())
assert not any(hud.crop((16,94,48,102)).tobytes())
hud.save(P/'hud.png');b.extend(packbits(raw))
lab('digits');b.extend(font[16*8:26*8]);
# Full-screen GAME OVER, authentic ROMAN 8x8 scaled 2x, native SCR, red bright.
go=Image.new('1',(256,192)); gd=ImageDraw.Draw(go)
for i,ch in enumerate('GAME OVER'):
 glyph=Image.frombytes('1',(8,8),font[(ord(ch)-32)*8:(ord(ch)-31)*8]);go.paste(glyph.resize((16,16),Image.Resampling.NEAREST),(56+i*16,88))
gd.line((56,76,199,76),fill=1);gd.line((56,115,199,115),fill=1)
scr=bytearray(6912);linear=go.tobytes()
for yy in range(192):
 k=((yy&192)<<5)+((yy&7)<<8)+((yy&56)<<2);scr[k:k+32]=linear[yy*32:yy*32+32]
scr[6144:]=bytes([0x42])*768
labels['gameover_data']=0x7200+len(lower_data);lower_data+=packbits(scr)
assert len(lower_data)<=0xe00,len(lower_data)
(P/'gameover.scr').write_bytes(scr);go.save(P/'gameover.png')
labels['map']=0;labels['map_end']=583
# Assemble the title player into the unused end of bank 7, after victory data.
fixed_b,fixed_fix,fixed_org=b,fix,org
org=0xf500+len(victory_blob);b=bytearray();fix=[]
exec((P/'music077.py').read_text())
music_org=org;music_b=b;music_fix=fix
b,fix,org=fixed_b,fixed_fix,fixed_org
for i,s,r in music_fix:
 v=labels[s]
 if r:
  v-=music_org+i+1;assert -128<=v<=127,(s,v);music_b[i]=v&255
 else:music_b[i:i+2]=struct.pack('<H',v)
assert music_org+len(music_b)<=0x10000,(hex(music_org),len(music_b))
for i,s,r in fix:
 v=labels[s]
 if r:
  v-=org+i+1;assert -128<=v<=127,(s,v);b[i]=v&255
 else:b[i:i+2]=struct.pack('<H',v)
assert org+len(b)<0xbdbd,(len(b),hex(org+len(b)))
# 128K snapshot format: initial banks 5,2,0, then PC/7FFD/TRDOS, remaining banks.
pack=lambda n:struct.pack('<H',n)
banks={i:bytearray(16384) for i in range(8)}
for i in (0,1,3,4,6):banks[i][:]=(P/f'bank{i}.bin').read_bytes()
banks[5][:6912]=(P/'assets/CARGA/TARRACO_CARGA.scr').read_bytes()
banks[5][0x3200:0x3200+len(lower_data)]=lower_data
banks[2][:len(b)]=b
addr=labels['irq_tick']; sound=labels['sfx_tick']; irq=bytes([0xf5,0xc5,0xd5,0xe5,0x3a,addr&255,addr>>8,0x3c,0x32,addr&255,addr>>8,0xcd,sound&255,sound>>8,0xe1,0xd1,0xc1,0xf1,0xfb,0xed,0x4d]); banks[2][0x3dbd:0x3dbd+len(irq)]=irq
banks[7][0x1b00:0x1b00+len((P/'enemy_bank.bin').read_bytes())]=(P/'enemy_bank.bin').read_bytes()
banks[7][0x2a00:0x2b00]=(P/'enemy_ptr.bin').read_bytes()
banks[7][0x2b00:0x3500]=boss_blob
banks[7][0x3500:0x3500+len(victory_blob)]=victory_blob
banks[7][music_org-0xc000:music_org-0xc000+len(music_b)]=music_b
hdr=bytearray(27);hdr[23:25]=pack(0xbff0);hdr[25]=1
snap=hdr+banks[5]+banks[2]+banks[0]+pack(org)+bytes([0x10,0])+b''.join(banks[i] for i in (1,3,4,6,7))
assert len(snap)==131103
(P/'TARRACO_128_V140.sna').write_bytes(snap);(P/'fixed.bin').write_bytes(b);(P/'lower.bin').write_bytes(lower_data)
import json
(P/'symbols.json').write_text(json.dumps(labels,indent=2))
print('fixed',len(b),hex(org+len(b)),'title music',len(music_b),hex(music_org),'lower',len(lower_data),'SNA',len(snap))
