# One grade for the whole set: neutral, light walls and stone; skin, wood, orange and green keep their colour.  grade.py IN OUT [lift] [base chroma] [extra chroma]
import sys,numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)/255; g=float(sys.argv[3]) if len(sys.argv)>3 else .74
lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]],np.float32)
M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.4505937099-.0,-.8086757660]],np.float32); M2[2]=[.0259040371,.7827717662,-.8086757660]
ok=np.cbrt(lin@M1.T)@M2.T; L,A,B=ok[...,0],ok[...,1],ok[...,2]; C=np.hypot(A,B)
t=np.clip((C-.030)/.040,0,1); t=t*t*(3-2*t); f=float(sys.argv[4])+float(sys.argv[5])*t if len(sys.argv)>5 else .50+.50*t
L2=np.clip(L,0,1)**g; L2=L2-.042*np.sin(np.clip(L2,0,1)*2*np.pi)*.9   # lift, then a little contrast
L2=np.where(L2>.93,.93+(L2-.93)*.75,L2)
ok=np.stack([L2,A*f,B*f],-1); lms=(ok@np.linalg.inv(M2).T.astype(np.float32))**3; r=lms@np.linalg.inv(M1).T.astype(np.float32); r=np.clip(r,0,1)
o=np.where(r<=.0031308,r*12.92,1.055*r**(1/2.4)-.055)
Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(sys.argv[2])
