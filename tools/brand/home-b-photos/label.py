# Puts the real LAMININE label, at its true proportions, on the bottle of a generated photo, in that photo's light.
# label.py NAME x0 y0 x1 y1   (box around the bottle)
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
n=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6])
full=np.asarray(Image.open(n+'.png').convert('RGB')).astype(np.float32).copy(); H=full[y0:y1,x0:x1].copy()
pk=np.asarray(Image.open('cut/laminine.png').convert('RGBA')).astype(np.float32)
a=pk[...,3:]/255; pr=pk[...,:3]*a+245*(1-a)
def orange(a): r,g,b=a[...,0],a[...,1],a[...,2]; return (r>105)&(r-b>75)&(g>.36*r)&(g<.78*r)
def geo(a):
    o=nd.binary_opening(orange(a),np.ones((3,9))); s=o.sum(1); rows=np.where(s>.6*s.max())[0]; sp=np.where(np.diff(rows)>20)[0]
    t,b=rows[:sp[0]+1],rows[sp[-1]+1:]; oo=orange(a); cols=np.where((oo[max(t[0]-14,0):t[-1]+14].sum(0)>=len(t)*.35)&(oo[b[0]-14:b[-1]+14].sum(0)>=len(b)*.35))[0]
    def bend(r):
        z=slice(max(r[0]-14,0),r[-1]+14); m=oo[z].astype(float); yy=np.arange(z.start,z.stop)[:,None]; c=(m*yy).sum(0)/np.maximum(m.sum(0),1)
        x=np.arange(len(c)); g=(x>cols.min()+4)&(x<cols.max()-4); u=(x-(cols.min()+cols.max())/2)/((cols.max()-cols.min())/2); return np.polyfit(u[g],c[g],2)
    return bend(t),bend(b),cols.min(),cols.max()
Pt,Pb,pl,prr=geo(pr); Ht,Hb,hl,hr=geo(H)
L,R=3.0,590.0                                   # label edges in the packshot
s=(hr-hl)/(R-L); cx=(hl+hr)/2; hw=(hr-hl)/2; pcx=(L+R)/2
hmid=(Ht[2]+Hb[2])/2; pmid=(Pt[2]+Pb[2])/2; k=((Ht[0]-Pt[0]*s)+(Hb[0]-Pb[0]*s))/2; tilt=(Ht[1]+Hb[1])/2-(Pt[1]+Pb[1])/2*s
print(n,'scale %.3f  bands photo %.0f  real %.0f  bend %.1f tilt %.1f'%(s,Hb[2]-Ht[2],(Pb[2]-Pt[2])*s,k,tilt))
hh,ww=H.shape[:2]; Y,X=np.mgrid[:hh,:ww].astype(np.float32); u=(X-cx)/hw; off=k*u*u+tilt*u
sm=max(0,.42/s-.35); pf=nd.gaussian_filter(pr,(sm,sm,0))
V=(Y-hmid-off)/s+pmid; U=(X-cx)/s+pcx
W=np.stack([nd.map_coordinates(pf[...,c],[V,U],order=3,mode='nearest') for c in range(3)],-1).clip(0,255)
sat=lambda a:a.max(-1)-a.min(-1)
ins=(np.abs(u)<.985)&(Y>Ht[2]+off-60*s*2)&(Y<Hb[2]+off+50*s*2)
w=nd.binary_erosion((sat(W)<22)&(W.min(-1)>212)&(sat(H)<42)&(H.min(-1)>95)&ins,iterations=2).astype(np.float32)
# the light: brightness of the photo's plain plastic, smooth along the height, finer across the width
w=w*(~nd.binary_dilation((sat(H)>30)&ins,iterations=4))
# the photo's own plastic, with its drawn label taken off, then only the ink of the real label laid on it
def plastic(A,w):
    o=np.empty_like(A)
    for c in range(3):
        v=0;q=0
        for f,z in ((1,1.),(3,1e-3)):
            sg=(hw*.16*f,hw*.045*f); v=v+z*nd.gaussian_filter(A[...,c]*w,sg); q=q+z*nd.gaussian_filter(w,sg)
        o[...,c]=v/(q+1e-9)
    return o
wW=nd.binary_erosion((sat(W)<22)&(W.min(-1)>205)&ins,iterations=2).astype(np.float32)
base=plastic(H,w); ink=np.clip(W/plastic(W,wW),0,1.03); ink=np.where((ink.min(-1,keepdims=True)>.965),1,ink)
out=base*ink
box=ins&(Y>Ht[2]+20*s)&(Y<Hb[2]-20*s)
lift=max(0,np.percentile(H.mean(-1)[box],.4)-np.percentile(out.mean(-1)[box],.4)); out=lift+out*(1-lift/255)
hp=(H[...,1]-nd.gaussian_filter(H[...,1],1.5))[w>0]; g=1.48*np.median(np.abs(hp)); nz=nd.gaussian_filter(np.random.default_rng(3).normal(0,1,(hh,ww)),.6); out+=(nz/nz.std()*g*.6)[...,None]
# coloured slivers on the outline: rebuilt from the same column above and below
ru=(np.abs(u)>.975)&(np.abs(u)<1.08); neutral=np.median(H-H.mean(-1,keepdims=True),axis=0,keepdims=True); rim=ru&(np.abs(H-H.mean(-1,keepdims=True)-neutral).max(-1)>9)&(Y>Ht[2]-45*s+off)&(Y<Hb[2]+45*s+off); rim=nd.binary_dilation(rim,np.ones((5,1)))&ru
for x in np.where(rim.any(0))[0]:
    bad=rim[:,x]; yy=np.arange(hh)
    for c in range(3): H[bad,x,c]=np.interp(yy[bad],yy[~bad],nd.uniform_filter1d(H[:,x,c],3)[~bad])
top=min(Ht[2],hmid-(pmid-Pt[2])*s)-46*s; bot=max(Hb[2],hmid+(Pb[2]-pmid)*s)+40*s
m=nd.gaussian_filter(((Y>top+off)&(Y<bot+off)).astype(np.float32),(6*s,0))*nd.gaussian_filter((np.abs(u)<1.0).astype(np.float32),(0,.8))
m=m[...,None]; full[y0:y1,x0:x1]=H*(1-m)+out*m
im=Image.fromarray(np.clip(full,0,255).astype(np.uint8)); im.save(n+'_L.png')
B=im.crop((x0,y0,x1,y1)); B.resize((round(B.width*900/B.height),900),Image.LANCZOS).save('r_'+n+'.jpg',quality=92)
