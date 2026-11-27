from pathlib import Path
P=Path(__file__).parent
src=(P/'test128.py').read_text();exec(src[:src.index('from PIL import Image')])
from PIL import Image
raw=(P/'assets/HUD_V2/HUD_RAW.bin').read_bytes()
font=(P/'assets/FUENTE/TARRACO_ROMANA_8x8.bin').read_bytes()
def glyph(ch):return Image.frombytes('1',(8,8),font[(ord(ch)-32)*8:(ord(ch)-31)*8])
def expected(score,lives):
 im=Image.frombytes('1',(64,192),raw)
 for i,ch in enumerate(score):im.paste(glyph(ch),(8+i*8,60))
 for i,ch in enumerate(f'{lives:02d}'):im.paste(glyph(ch),(24+8*i,94))
 return im

def screen_hud(bank):
 d=banks[bank];return bytes(v for y in range(192) for v in d[((y&192)<<5)+((y&7)<<8)+((y&56)<<2)+24:((y&192)<<5)+((y&7)<<8)+((y&56)<<2)+32])
assert screen_hud(M.visible)==expected('000000',3).tobytes()
for bank in (5,7):
 M.page=7;cpu.w('screen_hi',0 if bank==5 else 128)
 for score in ('000000','012345','678901','999999'):
  for lives in (0,1,2,3,9,10,42,99):
   for i,ch in enumerate(score):cpu.w('score' if i==0 else 'score'+str(i),int(ch))
   cpu.w('lives',lives);before=bytes(banks[bank]);cpu.call('hud_values')
   assert screen_hud(bank)==expected(score,lives).tobytes(),(bank,score,lives)
   d=banks[bank];assert d[6144:6912]==before[6144:6912]
   for y in range(192):
    k=((y&192)<<5)+((y&7)<<8)+((y&56)<<2);assert d[k:k+24]==before[k:k+24]
print('PASS: 64 actual Z80 HUD cases in banks 5/7; every artwork pixel preserved; scores and all life counts centered; no playfield or attribute changes')
# Preview the exact tested layout, native RGB and enlarged, plus full screen.
im=expected('012345',3);color=Image.new('RGB',im.size);color.paste((205,205,0),(0,0,64,192),im);color.save(P/'hud_preview_native.png');color.resize((256,768),Image.Resampling.NEAREST).save('/mnt/data/TARRACO_HUD_V076.png')
