import numpy as np
from PIL import Image
import os; A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../assets/')
def sv(im,w,n,q=82): im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(A+n,quality=q,method=6)
h=np.asarray(Image.open('hero1_G.png')).astype(np.float32); H,W=h.shape[:2]
# more plain wall on the left for the headline: the soft wall is stretched, the bottle and the person are untouched
E,K=330,1000; x=np.arange(W); xo=x+E*(1-(1-np.clip(x/K,0,1))**2); N=W+E; src=np.interp(np.arange(N),xo,x); i=np.floor(src).astype(int).clip(0,W-2); f=(src-i)[None,:,None]
o=h[:,i]*(1-f)+h[:,i+1]*f; o=Image.fromarray(o.clip(0,255).astype(np.uint8)).crop((0,0,N-170,H)); print('hero',o.size)
for w in (1440,2160,2880): sv(o,w,f'lp-hb-hero-{w}.webp')


b=Image.open('months1_G.png')
for w in (900,1500,2400): sv(b,w,f'lp-hb-orbit-{w}.webp')
s=Image.open('stage1_G.png'); print('stage',s.size)
sv(s.crop((300,0,2044,1744)),1000,'lp-hb-set.webp',80); sv(s.crop((0,500,2336,1744)),1600,'lp-hb-set-wide.webp',80)
# phone versions: their own framing and weight, not the desktop file scaled down
P=dict(quality=76,method=6)
m=Image.open('hero2_G.png').crop((317,0,2688,1520))
for w in (800,1000): m.resize((w,round(w*1520/2371)),Image.LANCZOS).save(A+f'lp-hb-hero-m-{w}.webp',**P)
Image.open('months1_G.png').crop((518,0,2170,1520)).resize((1000,920),Image.LANCZOS).save(A+'lp-hb-orbit-m.webp',**P)
for f,n in (('ingr1_G.png','lp-hb-laminine-ingredients'),('couple1_G.png','lp-hb-couple-kitchen')):
    for w in (800,1000,1400): Image.open(f).resize((w,w),Image.LANCZOS).save(A+f'{n}-{w}.webp',**P)
