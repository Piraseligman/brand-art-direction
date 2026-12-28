# Example: words painted on a surface inside a real clip. Frames in f/001.png and up. Step 1: follow the surface. Set risers/pts to points on your surface.
# follow the stairs: one homography per frame, from patches of carpet, robust to the dog
import numpy as np
from PIL import Image
REF=30; S=112; N_=160
rs=np.random.default_rng(1)
im=lambda i: Image.open(f'f/{i:03d}.png').convert('L')
risers=[(565,320,805),(622,300,820),(688,280,838),(762,252,857),(850,220,880),(955,182,907),(1080,134,942),(1235,75,985),(1420,20,1040)]
pts=[(x0+(x1-x0)*t,y+(-8)) for y,x0,x1 in risers for t in(.03,.14,.26,.38,.5,.62,.74,.86,.97)]
pts=np.array([(x,y+30) for x,y in pts if S/2<x<1080-S/2]); w=np.outer(np.hanning(S),np.hanning(S))
R=np.asarray(im(REF)).astype(float)
def H4(a,b):
    A=[];
    for (x,y),(u,v) in zip(a,b): A+=[[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.svd(np.array(A))[2][-1].reshape(3,3)
def fit(a,b):
    c=np.array([540,950.]); s=500.; h=H4((a-c)/s,(b-c)/s); T=np.array([[1/s,0,-c[0]/s],[0,1/s,-c[1]/s],[0,0,1]]); h=np.linalg.inv(T)@h@T; return h/h[2,2]
def ap(H,p): q=np.c_[p,np.ones(len(p))]@H.T; return q[:,:2]/q[:,2:]
def measure(i,H):
    F=im(i); a=[];b=[];C=np.array([(-S/2,-S/2),(S/2,-S/2),(S/2,S/2),(-S/2,S/2)])
    # bring the frame back to the reference with the last known position, then measure what is left
    c=(H/H[2,2]).ravel()[:8]; B=np.asarray(F.transform((1080,1920),Image.PERSPECTIVE,list(c),Image.BICUBIC)).astype(float)
    for p in pts:
        x,y=(p-S/2).astype(int); P=R[y:y+S,x:x+S]; Q=B[y:y+S,x:x+S]
        if P.shape!=(S,S) or (Q<1).mean()>.05: continue
        f=np.fft.fft2((P-P.mean())*w)*np.conj(np.fft.fft2((Q-Q.mean())*w)); r=np.fft.ifft2(f/(abs(f)**.8+1e-6)).real; k=np.unravel_index(r.argmax(),r.shape); pk=r.max()/r.std()
        if pk<9: continue
        d=[]
        for ax in(0,1):
            g=[r[tuple((k[j]+(o if j==ax else 0))%S for j in(0,1))] for o in(-1,0,1)]; v=k[ax]+.5*(g[0]-g[2])/(g[0]-2*g[1]+g[2]+1e-9); d.append(v if v<S/2 else v-S)
        a.append((x+S/2,y+S/2)); b.append((x+S/2-d[1],y+S/2-d[0]))
    return np.array(a),np.array(b)
def step(i,H):
    n=(0,0,0)
    for it in range(3):
        a,b=measure(i,H)
        if len(a)<8: return H,(len(a),0,99)
        best=None
        for _ in range(300):
            s=rs.choice(len(a),4,replace=False)
            try: h=fit(a[s],b[s])
            except Exception: continue
            ok=np.hypot(*(ap(h,a)-b).T)<1.5
            if best is None or ok.sum()>best.sum(): best=ok
        if best.sum()<7: return H,(len(a),int(best.sum()),99)
        h=fit(a[best],b[best]); e=np.hypot(*(ap(h,a[best])-b[best]).T).mean(); H=H@h; H=H/H[2,2]; n=(len(a),int(best.sum()),round(float(e),2))
    return H,n
Hs={REF:np.eye(3)}; q={}
for rng in(range(REF+1,N_+1),range(REF-1,0,-1)):
    H=np.eye(3)
    for i in rng: H,q[i]=step(i,H); Hs[i]=H
np.save('H.npy',np.stack([Hs[i] for i in range(1,N_+1)]))
for i in sorted(q):
    if i%10==0 or q[i][1]<12: print(i,q[i],np.round(ap(Hs[i],np.array([(130,1235.),(940,1235),(560,650)])).ravel()).astype(int).tolist())
