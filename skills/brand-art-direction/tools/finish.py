"""What a lens and a sensor would add: a little softness, a little glow, fine grain. If you can see it, it is too much.
python3 finish.py in.png out.png [--night]     (needs pillow and numpy)"""
import sys, numpy as np
from PIL import Image, ImageFilter
def blur(a,r): return np.asarray(Image.fromarray(a.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)
def finish(src,dst,night=False):
    a=np.asarray(Image.open(src).convert('RGB')).astype(float); k=a.shape[1]/1620
    if night:                                         # glow around lamps
        L=a.max(2)*.6+a.min(2)*.4; m=np.clip((L-196)/40,0,1)[...,None]*a
        for r,w in((9,.34),(38,.24),(120,.20)): a=255-(255-a)*(1-w*blur(m,r*k)/255*2.2).clip(0,1)
    a=a*.55+blur(a,.6)*.45; a=a+blur(np.maximum(a-205,0)*4,14*k)*.045
    r=np.random.default_rng(5); n=r.normal(0,1,a.shape[:2]); n=n+.6*(np.roll(n,1,0)+np.roll(n,-1,0)+np.roll(n,1,1)+np.roll(n,-1,1)); n/=n.std(); L=a.mean(2)/255
    a=a+(n*(2.4*(1-abs(L-.45))+.5))[...,None]+r.normal(0,.7,a.shape); Image.fromarray(a.clip(0,255).astype('uint8')).save(dst)
if __name__=='__main__': finish(sys.argv[1],sys.argv[2],'--night' in sys.argv)
