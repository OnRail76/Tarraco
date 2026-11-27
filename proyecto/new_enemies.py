from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from scipy.ndimage import binary_fill_holes,binary_dilation
P=Path(__file__).parent
# Approved references, copied into assets for reproducible builds.
A=P/'assets'/'ENEMIGOS'; A.mkdir(exist_ok=True)
def sample(name,half,size,fit):
 im=Image.open(A/(name+'_reference.png')).convert('L');w,h=im.size
 a=np.asarray(im.crop((half*w//2,0,(half+1)*w//2,h)))>128
 ys,xs=np.where(a); im=Image.fromarray(a[ys.min():ys.max()+1,xs.min():xs.max()+1].astype('uint8')*255)
 im=im.resize(fit,Image.Resampling.BOX);p=np.zeros((size,size),bool);x=(size-fit[0])//2;y=(size-fit[1])//2;p[y:y+fit[1],x:x+fit[0]]=np.array(im)>100
 return p
# preserve rigid wings and airframes. Only exhaust changes.
def rgba(p,solid=None):
 if solid is None:solid=binary_dilation(binary_fill_holes(p),structure=np.ones((3,3),bool))
 out=np.zeros((*p.shape,4),np.uint8);out[:,:,:3]=p[:,:,None]*255;out[:,:,3]=solid*255
 return out
orbs=[sample('orbis',i,16,(14,14)) for i in range(2)]
# fill circular opacity across the segment joints, which must be black rather than transparent.
y,x=np.ogrid[:16,:16];disc=(x-7.5)**2+(y-7.5)**2<=7.9**2
frames=[ [rgba(p,disc|binary_dilation(p)) for p in orbs] ]
for name,size,fit in [('falx',16,(14,11)),('titan',24,(22,20))]:
 p=sample(name,0,size,fit);q=p.copy();
 # exhaust at rear (top), within sprite bounds, wings identical
 top=np.where(p)[0].min(); xs=np.where(p[top])[0];
 for x0 in [int(xs.min()+1),int(xs.max()-1)]:
  if top>0:q[top-1,x0]=1
 frames.append([rgba(p),rgba(q)])
# turret base centred in all four orientations. Barrel drawn above base; rotation preserves centre.
im=Image.new('1',(16,16));d=ImageDraw.Draw(im);d.ellipse((2,2,13,13),fill=1);d.ellipse((4,4,11,11),fill=0);d.ellipse((5,5,10,10),fill=1);d.rectangle((6,0,9,7),fill=1);d.line((7,1,7,4),fill=0);d.line((8,1,8,4),fill=0)
p=np.asarray(im,dtype=bool);tur=[]
for i in range(4):
 q=np.rot90(p,-i);tur.append(rgba(q))
frames.append(tur)
for family in frames:
 for art in family:
  # Only grow the opaque black region: original white pixels and black interior remain untouched.
  art[:,:,3]=binary_dilation(art[:,:,3]>0,structure=np.ones((3,3),bool))*255
blob=bytearray();ptr=[];preview=Image.new('RGB',(192,112),'#444444')
for t,name in enumerate(('orbis','falx','titan','bastion')):
 fs=frames[t]; offsets=[]
 for f,art in enumerate(fs):
  im=Image.fromarray(art);im.save(A/f'{name}_{f}.png');preview.paste(im,(f*48+8,t*28),im)
  ps=[];size=art.shape[0];width=3 if t<3 else 2
  for shift in range(8 if t<2 else 1):
   pix=np.zeros((size,width*8),np.uint8);mask=np.ones_like(pix);pix[:,shift:shift+size]=art[:,:,0]>0;mask[:,shift:shift+size]=art[:,:,3]==0
   p=np.packbits(pix,axis=1);m=np.packbits(mask,axis=1);assert not np.any(p&m);ps.append(0xdb00+len(blob));blob.extend(np.stack([m,p],axis=-1).tobytes())
  offsets.append(ps if t<2 else ps*8)
 if len(offsets)==2:offsets+=offsets
 ptr.extend(v for frame in offsets for v in frame)
assert len(ptr)==128 and len(blob)<=0xf00
(P/'enemy_bank.bin').write_bytes(blob);(P/'enemy_ptr.bin').write_bytes(np.array(ptr,dtype='<u2').tobytes());preview.resize((768,448),Image.Resampling.NEAREST).save(P/'enemy_preview.png');print('enemy bank',len(blob))
