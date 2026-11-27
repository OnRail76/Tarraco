from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
from sklearn.cluster import MiniBatchKMeans
P=Path(__file__).parent
original=np.array(Image.open(P/'original.png').convert('1'),dtype=np.uint8)
a=original.copy();h,w=a.shape
# Conceal three unrelated strip boundaries with irregular cloud banks. Preserve 4664 rows.
y,x=np.mgrid[0:h,0:w]
for j,seam in enumerate((1216,2416,3600)):
    rng=np.random.default_rng(128+j)
    center=seam+4*np.sin(np.arange(w)*.055)+3*np.sin(np.arange(w)*.17)
    delta=np.abs(y-center[None,:]); edge=15+5*np.sin(x*.09+j)+3*np.cos(x*.17)
    alpha=np.clip((edge+12-delta)/12,0,1); alpha[np.abs(y-seam)<=2]=1
    # ordered 4x4 transparency around the perimeter; cloud white with dithered edge
    bayer=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
    use=alpha>bayer[y%4,x%4]; cloud=np.ones_like(a)
    cloud[(delta>edge-5)&((x+y)%4==0)]=0
    a[use]=cloud[use]
Image.fromarray(a*255).convert('1').save(P/'map_transitions.png')
rows=h//8; tiles=a.reshape(rows,8,24,8).transpose(0,2,1,3).reshape(rows,24,64)
rec=np.zeros_like(tiles); banks={n:bytearray(16384) for n in (0,1,3,4,6)};banklist=list(banks)
for seg,start in enumerate(range(0,rows,20)):
    chunk=tiles[start:start+20].reshape(-1,64); n=min(256,len(chunk));
    km=MiniBatchKMeans(n_clusters=n,random_state=2026+seg,batch_size=512,n_init=2,max_iter=40).fit(chunk.astype('float32'))
    d=(km.cluster_centers_>=.5).astype(np.uint8)
    if n<256:d=np.pad(d,((0,256-n),(0,0)))
    for v in (0,1):d[np.argmin(((d.astype(int)-v)**2).sum(1))]=v
    dist=chunk.sum(1)[:,None]+d.sum(1)[None,:]-2*(chunk.astype('int16')@d.T.astype('int16'))
    ids=np.argmin(dist,axis=1).astype('uint8'); rec[start:start+20]=d[ids].reshape(-1,24,64)
    bank=banks[banklist[seg//6]];local=seg%6
    bank[local*2048:(local+1)*2048]=np.packbits(d.reshape(256,8,8),axis=2).reshape(256,8).T.tobytes()
    off=0x3000+local*480;bank[off:off+len(ids)]=ids.tobytes()
for n,data in banks.items():(P/f'bank{n}.bin').write_bytes(data)
recon=rec.reshape(rows,24,8,8).transpose(0,2,1,3).reshape(h,w)
Image.fromarray(recon*255).convert('1').save(P/'map.png')
print('original accuracy',np.mean(original==recon),'target accuracy',np.mean(a==recon),'banks',len(banks),'segments',seg+1)
