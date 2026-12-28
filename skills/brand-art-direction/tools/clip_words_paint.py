# Example: words painted on a surface inside a real clip. Frames in f/001.png and up. Step 2: paint the words, keep things in front in front. Set SETS, and measure your own colors for matte().
import numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
H=np.load('H.npy'); REF=30; LOST=139; FONT='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'; WH=(1080,1920)
bl=lambda a,r: np.asarray(Image.fromarray(a.astype('float32'),mode='F').filter(ImageFilter.GaussianBlur(r))) if False else np.asarray(Image.fromarray(np.clip(a*64,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype('float32')/64
SETS={'A':[('JANUARY',561,620,686,3),('FEBRUARY',553,764,845,4),('MARCH',545,958,1070,6),('TAX DAY',530,1242,1402,9)],'C':[('COME IN',553,762,846,5),("WHILE IT'S",545,955,1072,6),('STILL SMALL.',530,1244,1396,3)]}
def layer(k):                                          # words in the plane of the stairs, as seen in frame REF
    im=Image.new('L',WH,0); d=ImageDraw.Draw(im)
    for s,cx,top,bot,sp in SETS[k]:
        cap=(bot-top)*.86; f=ImageFont.truetype(FONT,100); b=f.getbbox('H'); f=ImageFont.truetype(FONT,int(100*cap/(b[3]-b[1]))); b=f.getbbox('H'); wd=[f.getlength(c) for c in s]; x=cx-(sum(wd)+sp*(len(s)-1))/2; y=(top+bot)/2+(bot-top)*.05-(b[1]+b[3])/2
        for c,w in zip(s,wd): d.text((x,y),c,fill=255,font=f); x+=w+sp
    return im
def warp(im,i,mode=Image.BICUBIC): c=np.linalg.inv(H[i-1]); c/=c[2,2]; return im.transform(WH,Image.PERSPECTIVE,list(c.ravel()[:8]),mode)
def load(i): return Image.open(f'f/{i:03d}.png').convert('RGB')
def chroma(a,r=3): b=np.asarray(Image.fromarray(a.astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype('float32')+6; return np.log(b[...,0]/b[...,2]),np.log(b[...,0]/b[...,1]),b.mean(2)
ss=lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def matte(i,a):                                        # 1 where the dog is: compare with the same stairs without a dog
    if i<62: return np.zeros(a.shape[:2],'float32')
    cl=np.asarray(warp(CLEAN,i)).astype('float32'); p,q,l=chroma(a,7); p0,q0,l0=chroma(cl,7); m=ss(q-q0,.062,.10)
    if i>=112:                                         # blurred fur is pale: ask for less color, and look for carpet that lost its grain
        m=np.maximum(m,ss(np.maximum((p-p0)-.25*np.clip(l0/l-1.15,0,2),2.2*(q-q0)),.10,.17))
        def grain(x): g=x.mean(2); f=lambda v,k: np.asarray(Image.fromarray(np.clip(v,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(k))).astype('float32'); return f(np.abs(g-f(g,2))*8,14)
        if i>=124: m=np.maximum(m,1-ss(grain(a)/(grain(cl)+2),.42,.62))
    if i>=124:
        t=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MedianFilter(9)).resize((270,480),Image.BOX).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))); t=np.where(np.arange(480)[:,None]>100,t,0); t=np.maximum.accumulate(np.where(t>140,255,0),0); m=np.maximum(m*0,np.asarray(Image.fromarray(t.astype('uint8')).resize(WH,Image.BICUBIC)).astype('float32')/255)
    n=9 if i<100 else 13; big=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).resize((270,480),Image.BOX).point(lambda v:255 if v>120 else 0).filter(ImageFilter.MaxFilter(n)).filter(ImageFilter.MinFilter(n)).resize(WH,Image.BICUBIC); m=np.maximum(m,np.asarray(big).astype('float32')/255); im=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(2.2)); return np.asarray(im).astype('float32')/255
def paint(i,k):
    a=np.asarray(load(i)).astype('float32')
    if i>=LOST: return a
    w=warp(LAY[k],i).filter(ImageFilter.GaussianBlur(1.6)); al=np.asarray(w).astype('float32')/255; L=a.mean(2); lo=np.asarray(Image.fromarray(L.astype('uint8')).filter(ImageFilter.GaussianBlur(9))).astype('float32'); tex=np.clip(L/(lo+4),.4,1.7)
    al=ss(al+.30*(tex-1),.30,.72)*.94*(1-matte(i,a)); col=lo[...,None]*np.array([2.75,2.60,2.24],'float32')*(.50+.50*tex[...,None])*(1+.75*ss(np.arange(1920.),1130,1230))[:,None,None]; col=255*(1-np.exp(-col/190)); return a*(1-al[...,None])+col*al[...,None]
CLEAN=load(REF); LAY={k:layer(k) for k in SETS}
def one_(t): Image.fromarray(paint(*t).clip(0,255).astype('uint8')).save(f'o/{t[1]}{t[0]:03d}.png',compress_level=1)
def sheet(ks,out,w=500):
    with Pool(4) as p: r=p.starmap(paint,ks)
    o=Image.new('RGB',(len(ks)*w,w*16//9))
    for n,x in enumerate(r): im=Image.fromarray(x.clip(0,255).astype('uint8')); im.save(f'k{n}.png'); o.paste(im.resize((w,w*16//9),Image.LANCZOS),(n*w,0))
    o.save(out)
if __name__=='__main__' and len(sys.argv)>1:
    # A: sit, look (30 frames, back and forth), then the run; hold the face; C: small again, ends on the first frame
    seq=[(i,'A') for i in list(range(1,19))+list(range(18,1,-1))+list(range(1,161))]+[(160,'A')]*34+[(i,'C') for i in list(range(42,0,-1))]
    seq=seq[:-42]+[(i,'C') for i in list(range(1,42))+list(range(42,0,-1))]
    u=sorted(set(seq)); os.makedirs('o',exist_ok=True)
    def nm(t): return f'o/{t[1]}{t[0]:03d}.png'
    import multiprocessing as mp; ctx=mp.get_context('fork')
    with ctx.Pool(5) as p: p.map(one_,u,chunksize=4)
    open('list.txt','w').write('\n'.join(nm(t) for t in seq)); print(len(seq),len(seq)/30)
elif __name__=='__main__':
    ks=[(i,'A') for i in (111,113,115,117,119,121,123,124,126,128,131,133,135,138)]
    with Pool(5) as p: rr=p.starmap(paint,ks)
    o=Image.new('RGB',(7*360,2*560))
    for n,x in enumerate(rr): o.paste(Image.fromarray(x.clip(0,255).astype('uint8')).crop((0,560,1080,1480+760-560)).resize((360,373),Image.LANCZOS),((n%7)*360,(n//7)*385))
    o.crop((0,0,2520,770)).save('run.png')
