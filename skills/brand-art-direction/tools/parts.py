"""Parts that took the longest to get right. All fast, all in meters, all with small differences built in."""
from scene import *
rs=np.random.default_rng(5)
def fast(V,F4,m,cols=None,name='c',smooth=False):
    """big mesh from arrays: V (n,3), F4 (k,3 or 4), cols (k,4) one color per face"""
    me=bpy.data.meshes.new(name); V=np.asarray(V,'float32').reshape(-1,3); F=np.asarray(F4,'int32'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,F.shape[1],dtype='int32'))
    if cols is not None: ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.repeat(cols,F.shape[1],axis=0).astype('float32').ravel())
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    me.update(calc_edges=True); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); pm(o,m); return o
def vcol(name,rough,spec=.3):
    """material that takes its color from fast(cols=...)"""
    m,t,b=mat(name); v=N(t,'ShaderNodeVertexColor'); v.layer_name='Col'; t.links.new(v.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; return m
_g=rs.random((64,64))
def patches(x,y,f=.5):
    """soft random patches, -.5 to .5. Use it wherever nature or people are never even"""
    u=(x*f)%64; v=(y*f)%64; i=u.astype(int)%64; j=v.astype(int)%64; fu,fv=u-u.astype(int),v-v.astype(int); fu=fu*fu*(3-2*fu); fv=fv*fv*(3-2*fv); return ((_g[i,j]*(1-fu)+_g[(i+1)%64,j]*fu)*(1-fv)+(_g[i,(j+1)%64]*(1-fu)+_g[(i+1)%64,(j+1)%64]*fu)*fv)-.5
def _blades(P,L,W,lean,cols,m):
    n=len(P); an=rs.uniform(0,6.283,n); W=W*rs.uniform(.7,1.3,n); t=P+np.c_[lean*L[:,None],L]; mid=P*.45+t*.55+np.c_[-lean*L[:,None]*.12,L*.10]; o=np.c_[np.cos(an)*W,np.sin(an)*W,np.zeros(n)]
    V=np.stack([P-o,P+o,mid+o*.75,mid-o*.75,t+o*.12,t-o*.12],1); i=np.arange(n)[:,None]*6; F=np.concatenate([i+np.array([[0,1,2,3]]),i+np.array([[3,2,4,5]])],0); return fast(V,F,m,np.concatenate([cols,cols],0))
def _rgba(c): return np.c_[np.clip(c,0,1),np.ones(len(c))]
def grass(n,x0,x1,y0,y1,height=.04,width=.002,color=(.08,.17,.042),paint=None):
    """real blades. Near the camera: thin and many. Far away: wider and fewer. paint(x,y) -> bool array for white lines"""
    x,y=rs.uniform(x0,x1,n),rs.uniform(y0,y1,n); L=height*rs.uniform(.65,1.25,n)*(1+.5*patches(x,y,1.5)); c=np.array([color])*rs.uniform(.65,1.35,n)[:,None]+np.array([[.03,.02,0]])*(rs.random(n)[:,None]<.10)
    if paint is not None: w=paint(x,y); c[w]=np.array([.72,.74,.70])*rs.uniform(.8,1.1,w.sum())[:,None]
    return _blades(np.c_[x,y,np.zeros(n)],L,width,rs.normal(0,.35,(n,2)),_rgba(c),vcol('blade',.42,.45))
def carpet(n,x0,x1,y0,y1,z=0,length=.0085,color=(.17,.009,.015),wear=None):
    """carpet fibers, about 150,000 per square meter. wear(x,y) -> 0 new to 1 gone. Put a woven backing under it"""
    x,y=rs.uniform(x0,x1,n),rs.uniform(y0,y1,n); L=length*(1+.35*patches(x,y,14))
    if wear is not None: w=wear(x,y); k=rs.random(n)>np.clip((w-.44)/.26,0,1)**1.2; x,y,L,w=x[k],y[k],L[k],w[k]; L=L*np.maximum(.25,1-1.25*np.maximum(0,w-.12))
    n=len(x); c=np.array([color])*(rs.uniform(.6,1.3,n)*(1+.5*patches(x,y,5)))[:,None]; m=vcol('pile',.95,.12); return _blades(np.c_[x,y,np.full(n,z)],L,.00095,rs.normal(0,.42,(n,2)),_rgba(c),m)
PAPER=[(.80,.80,.78),(.62,.05,.07),(.78,.50,.07),(.06,.16,.34),(.10,.36,.40),(.74,.28,.36),(.85,.72,.42)]
def confetti(n,x0,x1,y0,y1,size=.05,depth=.08,palette=PAPER,seg=3):
    """curled paper that lies in drifts. depth = how deep the pile is where it is deepest"""
    x,y=rs.uniform(x0,x1,n),rs.uniform(y0,y1,n); k=rs.random(n)<np.clip(.6+1.15*patches(x,y,.9)+.45*patches(x,y,3.7),.05,1); x,y=x[k],y[k]; n=len(x); D=np.maximum(.01,depth*(.6+1.3*patches(x,y,.45))); z=D*rs.random(n)**.35+.004
    L=size*rs.uniform(.75,1.3,n); W=L*rs.uniform(.28,.62,n); a=rs.uniform(0,6.283,n); tl=np.clip(rs.normal(0,.42,n),-1.3,1.3); ro=rs.normal(0,.40,n); cu=rs.normal(0,.9,n)
    u=np.stack([np.cos(a)*np.cos(tl),np.sin(a)*np.cos(tl),np.sin(tl)],1); w=np.stack([-np.sin(a),np.cos(a),0*a],1); up=np.cross(u,w); w=w*np.cos(ro)[:,None]+up*np.sin(ro)[:,None]; up=np.cross(u,w); P=np.c_[x,y,z]; V=[]
    for q in range(seg+1): t=q/seg-.5; c=P+u*(L*t)[:,None]+up*(cu*L*(t*t-.08))[:,None]; V+=[c-w*(W/2)[:,None],c+w*(W/2)[:,None]]
    V=np.stack(V,1); V[...,2]=np.maximum(V[...,2],.004); b=np.arange(n)[:,None]*(2*(seg+1)); F=np.concatenate([b+np.array([[2*q,2*q+2,2*q+3,2*q+1]]) for q in range(seg)],0); c=_rgba(np.array(palette)[rs.integers(0,len(palette),n)]*rs.uniform(.82,1.12,n)[:,None]); return fast(V,F,vcol('paper',.72,.35),np.concatenate([c]*seg,0))
def lampboard(picture,center,width,color=(1,.56,.20),power=13.,dead=.0035):
    """a sign made of lamps. picture = 2D array 0..1 (make it with lamps.py); most lamps off, a few broken. Faces -Y"""
    G=np.asarray(picture); gh,gw=G.shape; px=width/gw; cx,cy_,cz=center; iy,ix=np.mgrid[0:gh,0:gw]; X=cx+(ix-(gw-1)/2)*px; Z=cz+((gh-1)/2-iy)*px; on=(G>.5)&(rs.random(G.shape)>dead); fb((cx,cy_+.06*px*10,cz),(width*1.05,px*.8,gh*px*1.06),mm((.006,.007,.009),.6)); T=np.linspace(0,2*np.pi,9)[:-1]
    h,t,b=mat('lamp on'); b.inputs['Base Color'].default_value=(*color,1); b.inputs['Emission Color'].default_value=(*color,1); b.inputs['Emission Strength'].default_value=power
    for mask,r,m in((on,px*.37,h),(~on,px*.36,mm((.014,.013,.012),.5))):
        P=np.stack([X[mask],np.full(mask.sum(),cy_),Z[mask]],1); ring=np.stack([np.cos(T)*r,0*T,np.sin(T)*r],1); fast(P[:,None,:]+ring[None],np.arange(len(P))[:,None]*8+np.arange(8)[None,::-1],m)
def gold():
    """old gold leaf: dirt in the depths, red clay where hands rubbed it"""
    m,t,b=mat('gold'); b.inputs['Metallic'].default_value=1; ge=N(t,'ShaderNodeNewGeometry'); tc=N(t,'ShaderNodeTexCoord'); ao=N(t,'ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.045; ao.samples=8; n1=N(t,'ShaderNodeTexNoise',i_Scale=28.,i_Detail=9.,i_Roughness=.65); n2=N(t,'ShaderNodeTexNoise',i_Scale=3.5,i_Detail=5.)
    for x in(n1,n2): t.links.new(tc.outputs['Object'],x.inputs['Vector'])
    def mix(f,a,c): q=N(t,'ShaderNodeMix',data_type='RGBA'); t.links.new(f,q.inputs[0]); t.links.new(a,q.inputs[6]); q.inputs[7].default_value=(*c,1); return q.outputs[2]
    c=mix(ramp(t,ao.outputs[1],[(.15,(1,1,1)),(.70,(0,0,0))]),ramp(t,n2.outputs[0],[(.3,(.70,.44,.13)),(.7,(.90,.62,.24))]),(.085,.042,.016)); ru=N(t,'ShaderNodeMath',operation='MULTIPLY'); t.links.new(ramp(t,ge.outputs['Pointiness'],[(.515,(0,0,0)),(.56,(1,1,1))]),ru.inputs[0]); t.links.new(ramp(t,n1.outputs[0],[(.53,(0,0,0)),(.62,(1,1,1))]),ru.inputs[1]); t.links.new(mix(ru.outputs[0],c,(.32,.075,.035)),b.inputs['Base Color'])
    r=N(t,'ShaderNodeMapRange'); r.inputs[3].default_value=.20; r.inputs[4].default_value=.62; t.links.new(n1.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Roughness']); bump(t,b,n1.outputs[0],.16,.004); return m
