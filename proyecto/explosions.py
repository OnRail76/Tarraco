# Hand-built native bitmap effects; black perimeter around individual debris.
import math,random
frames=[]
for i in range(6):
 im=Image.new('L',(24,24));d=ImageDraw.Draw(im);cx=cy=11.5
 if i==0:
  d.polygon([(12,1),(14,7),(20,3),(18,9),(23,12),(17,14),(20,21),(14,18),(12,23),(9,17),(3,20),(6,14),(0,12),(6,9),(3,3),(9,7)],fill=255)
 elif i==1:
  d.polygon([(12,1),(15,5),(20,3),(20,8),(23,11),(20,15),(21,20),(15,19),(12,23),(8,19),(3,21),(4,15),(0,12),(4,8),(3,3),(8,5)],fill=255);d.ellipse((9,9,14,14),fill=0)
 elif i==2:
  d.ellipse((1,1,22,22),fill=255);d.ellipse((6,6,17,17),fill=0);d.polygon([(12,0),(14,5),(10,5)],fill=255);d.line((2,4,5,7),fill=0,width=2);d.line((18,17,21,20),fill=0,width=2)
 else:
  rng=random.Random(301+i);rad=(9,10,11)[i-3]
  for j in range(12 if i==3 else 9 if i==4 else 6):
   a=j*math.tau/(12 if i==3 else 9 if i==4 else 6)+rng.uniform(-.12,.12);r=rad-rng.randint(0,3);x=round(cx+math.cos(a)*r);y=round(cy+math.sin(a)*r);d.rectangle((x,y,min(23,x+(1 if i<5 else 0)),min(23,y+(1 if i==3 else 0))),fill=255)
  if i==3:d.ellipse((10,10,13,13),fill=255)
 # mask dilate individual shapes, plus opaque black interior of early fireball.
 opacity=im.filter(ImageFilter.MaxFilter(3))
 if i in (0,1,2):ImageDraw.Draw(opacity).ellipse((7,7,16,16),fill=255)
 pix=im.convert('1').tobytes();msk=bytes(v^255 for v in opacity.convert('1').tobytes());assert all(not(a&b) for a,b in zip(pix,msk))
 lab('explosion_sprite'+str(i));emit(*(v for a,b in zip(msk,pix) for v in (a,b)))
 rgba=Image.new('RGBA',(24,24));rgba.paste((0,0,0,255),(0,0,24,24),opacity);rgba.paste((255,255,255,255),(0,0,24,24),im);rgba.save(P/f'explosion075_{i}.png');frames.append(rgba)
 preview=Image.new('RGB',(24*6,48),'#333333')
for i,im in enumerate(frames):
 for y in range(48):
  for x in range(i*24,(i+1)*24):preview.putpixel((x,y),(255,255,255) if (x+y)%2==0 and y>=24 else (0,0,0))
 preview.paste(im,(24*i,0),im);preview.paste(im,(24*i,24),im)
preview.resize((864,288),Image.Resampling.NEAREST).save(P/'explosion_preview.png')
