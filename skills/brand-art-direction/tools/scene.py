"""Small toolbox for rendered pictures in Blender (Cycles). Meters everywhere.
Run:  Blender -b -P your_scene.py -- out.png 0.5 40
In your scene:  import sys; sys.path.insert(0, "<this folder>"); from scene import *; from parts import *
Order: reset() first, build, flush(), light, cam(), save().
"""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector, noise
MAT=os.environ.get('ART_MATERIALS',os.path.expanduser('~/art-materials'))   # folder with scanned surfaces
_m={}   # material cache
B={}    # merged boxes and rods waiting for flush()
def args():
    a=sys.argv[sys.argv.index('--')+1:]; return a[0],float(a[1]),int(a[2])   # out, scale (1 = 1200 x 1500), samples
# ---------- scene, materials, camera, light
def gpu():
    p=bpy.context.preferences.addons['cycles'].preferences
    for kind in('METAL','OPTIX','CUDA','HIP','ONEAPI'):
        try: p.compute_device_type=kind; p.get_devices()
        except TypeError: continue
        got=[d for d in p.devices if d.type==kind]
        if got:
            for d in p.devices: d.use=d.type==kind
            return True
    return False
def reset(res=(1200,1500),samples=128):
    """empty scene. Everything made before this call is gone."""
    _m.clear(); B.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'
    c=s.cycles; c.device='GPU' if gpu() else 'CPU'; c.samples=samples; c.use_denoising=True; c.adaptive_threshold=0.01
    c.max_bounces=16; c.transmission_bounces=14; c.sample_clamp_indirect=6
    s.render.resolution_x,s.render.resolution_y=res
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    return s
def world(col,st):
    b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st
def mat(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def N(t,typ,**k):
    n=t.nodes.new(typ)
    for a,b in k.items():
        if a.startswith('i_'):
            n.inputs[a[2:].replace('_',' ')].default_value=b
        else: setattr(n,a,b)
    return n
def ramp(t,fac,stops):
    r=N(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1) if len(c)==3 else c
    t.links.new(fac,r.inputs[0]); return r.outputs[0]
def bump(t,b,h,strength,dist,prev=None):
    n=N(t,'ShaderNodeBump'); n.inputs['Strength'].default_value=strength; n.inputs['Distance'].default_value=dist
    t.links.new(h,n.inputs['Height'])
    if prev: t.links.new(prev,n.inputs['Normal'])
    t.links.new(n.outputs[0],b.inputs['Normal']); return n.outputs[0]
def lathe(name,prof,seg=160,wob=0.0,seed=0):
    vs=[];fs=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof:
            k=1+wob*noise.noise(Vector((math.cos(a)*1.3+seed,math.sin(a)*1.3,z*14)))
            vs.append((r*k*math.cos(a),r*k*math.sin(a),z+wob*.25*r*noise.noise(Vector((math.cos(a)+seed,math.sin(a),5)))))
    for i in range(seg):
        for j in range(n-1):
            a=i*n+j;b=((i+1)%seg)*n+j; fs.append((a,b,b+1,a+1))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.validate()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    for p in me.polygons: p.use_smooth=True
    o.select_set(False); return o
def smooth_profile(pts,k=10):
    out=[]
    P=[pts[0]]+pts+[pts[-1]]
    for i in range(1,len(P)-2):
        for s in range(k):
            t=s/k; r=[]
            for d in (0,1):
                a,b,c,e=P[i-1][d],P[i][d],P[i+1][d],P[i+2][d]
                r.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-e)*t*t+(-a+3*b-3*c+e)*t**3))
            out.append((max(r[0],0),r[1]))
    out.append(pts[-1]); return out
def look(o,tgt): o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(loc,tgt,mm,f,focus):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o)
    o.location=loc; look(o,tgt); c.lens=mm; c.clip_start=.001; c.clip_end=2000; c.sensor_width=36; c.sensor_fit='HORIZONTAL' if bpy.context.scene.render.resolution_x>=bpy.context.scene.render.resolution_y else 'VERTICAL'
    c.sensor_height=36
    c.dof.use_dof=bool(f)
    if f: c.dof.aperture_fstop=f; c.dof.focus_distance=(Vector(focus)-o.location).length; c.dof.aperture_blades=9
    bpy.context.scene.camera=o; return o
def area(loc,tgt,size,power,col=(1,1,1),spread=180):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=col; l.spread=math.radians(spread); o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc; look(o,tgt); return o
def sun(direction,st,col,angle=.53):
    l=bpy.data.lights.new('s','SUN'); l.energy=st; l.color=col; l.angle=math.radians(angle); o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler(); return o
def box(name,c,s):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.name=name; o.scale=s; bpy.ops.object.transform_apply(scale=True,location=False); return o
def save(path): 
    bpy.context.scene.render.filepath=path; bpy.context.scene.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
def scan(t,b,name,size,col=None,sat=1.,val=1.,tint=None,nstr=1.,rough=(0,1),map_=None,coord='Object',rot=(0,0,0),loc=(0,0,0),prev=None,metal=False):
    """scanned surface; size = width of the scan in real meters. Needs NAME_Diffuse.jpg, NAME_Rough.jpg, NAME_Displacement.jpg in ART_MATERIALS"""
    if not os.path.exists(os.path.join(MAT,name+'_Rough.jpg')): raise FileNotFoundError(f'{name} is not in {MAT}. Run get_material.py first')
    tc=N(t,'ShaderNodeTexCoord'); mp=N(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=((1/size,)*3 if not isinstance(size,tuple) else size); mp.inputs['Rotation'].default_value=rot; mp.inputs['Location'].default_value=loc
    t.links.new(tc.outputs[coord],mp.inputs[0])
    def tex(k,data):
        p=os.path.join(MAT,f'{name}_{k}.jpg')
        n=N(t,'ShaderNodeTexImage'); n.image=bpy.data.images.load(p,check_existing=True)
        if data: n.image.colorspace_settings.name='Non-Color'
        if map_ is None and coord=='Object': n.projection='BOX'; n.projection_blend=.25
        t.links.new(mp.outputs[0],n.inputs[0]); return n
    out={}
    if os.path.exists(os.path.join(MAT,name+'_Diffuse.jpg')):
        d=tex('Diffuse',False); h=N(t,'ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; t.links.new(d.outputs[0],h.inputs['Color']); c=h.outputs[0]
        if tint: m=N(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m.inputs[0].default_value=1; t.links.new(c,m.inputs[6]); m.inputs[7].default_value=(*tint,1); c=m.outputs[2]
        out['col']=c; t.links.new(c,b.inputs['Base Color'])
    r=tex('Rough',True); mr=N(t,'ShaderNodeMapRange'); mr.inputs[3].default_value,mr.inputs[4].default_value=rough; t.links.new(r.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],b.inputs['Roughness']); out['rough']=mr.outputs[0]
    di=tex('Displacement',True); bp=N(t,'ShaderNodeBump'); bp.inputs['Strength'].default_value=nstr; bp.inputs['Distance'].default_value=.002; t.links.new(di.outputs[0],bp.inputs['Height'])
    if prev: t.links.new(prev,bp.inputs['Normal'])
    out['bump']=bp; t.links.new(bp.outputs[0],b.inputs['Normal']); return out
# ---------- simple shapes
C=dict(G=(.030,.042,.056),D=(.012,.016,.022),M=(.20,.245,.29),L=(.46,.51,.56),S=(.70,.745,.79),W=(.86,.875,.89),wood=(.30,.19,.11),red=(.33,.035,.035),pink=(.80,.30,.40),gold=(.60,.42,.16),green=(.10,.17,.09),conc=(.33,.34,.34),grass=(.085,.13,.075),warm=(1,.72,.42))
def mm(c,r=.75,e=0,metal=0,bump_=0,bs=20):
    k=(c,r,e,metal,bump_,bs)
    if k in _m: return _m[k]
    m,t,b=mat(str(k)); col=C[c] if isinstance(c,str) else c; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    if e: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=e
    if bump_: tc=N(t,'ShaderNodeTexCoord'); n=N(t,'ShaderNodeTexNoise',i_Scale=float(bs),i_Detail=6.); t.links.new(tc.outputs['Object'],n.inputs['Vector']); bump(t,b,n.outputs[0],.5,bump_)
    _m[k]=m; return m
def pm(o,m): o.data.materials.clear(); o.data.materials.append(mm(m) if isinstance(m,(str,tuple)) else m); return o
def bx(c,s,m='S',rot=(0,0,0),bev=0): 
    o=box('b',c,s); o.rotation_euler=rot; pm(o,m)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    return o
def cy(a,b,r,m='S',seg=16):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2,vertices=seg); o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object,'shade_smooth_by_angle') else None; return pm(o,m)
def sp(c,r,m='S',s=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=32,ring_count=16); o=bpy.context.object; o.scale=s; bpy.ops.object.shade_smooth(); return pm(o,m)
def to(c,R_,r,m='S',rot=(0,0,0)): bpy.ops.mesh.primitive_torus_add(major_radius=R_,minor_radius=r,location=c,rotation=rot,major_segments=48); bpy.ops.object.shade_smooth(); return pm(bpy.context.object,m)
def tx(s_,c,size,m='G',ext=.01,rot=(math.pi/2,0,0),al='CENTER',bev=0,sp_=1.02,font=None,line=1.):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s_; cu.font=bpy.data.fonts.load(font,check_existing=True) if font else cu.font; cu.size=size; cu.align_x=al; cu.align_y='CENTER'; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=4; cu.space_character=sp_; cu.space_line=line
    o=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(o); o.location=c; o.rotation_euler=rot; o.data.materials.append(mm(m) if isinstance(m,(str,tuple)) else m); return o
def mesh(vs,fs,m,smooth=False,name='m'):
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); pm(o,m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
def prism(pts,depth,m,loc=(0,0,0),rot=(math.pi/2,0,0),bev=0,s=1.):
    cu=bpy.data.curves.new('p','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2; cu.bevel_depth=bev; q=cu.splines.new('POLY'); q.points.add(len(pts)-1); q.use_cyclic_u=True
    for p,(x,y) in zip(q.points,pts): p.co=(x*s,y*s,0,1)
    o=bpy.data.objects.new('p',cu); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(mm(m) if isinstance(m,(str,tuple)) else m); return o
def ground(m='S',size=600,z=0): bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); return pm(bpy.context.object,m)
def rect(x0,y0,x1,y1,z,m,): return mesh([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],m)
def line(pts,w,z,m):
    vs=[];fs=[]
    for i,(x,y) in enumerate(pts):
        a=Vector(pts[max(i-1,0)]);b=Vector(pts[min(i+1,len(pts)-1)]); d=(b-a).normalized(); n=Vector((-d.y,d.x)); ww=w if not callable(w) else w(i/(len(pts)-1)); vs+=[(x+n.x*ww/2,y+n.y*ww/2,z),(x-n.x*ww/2,y-n.y*ww/2,z)]
        if i: fs.append((2*i-2,2*i-1,2*i+1,2*i))
    return mesh(vs,fs,m)
def cam(loc,tgt,mm_,f=0,focus=None): return camera(loc,tgt,mm_,f,focus or tgt)
def day(d=(.7,.5,-.45),st=4.2,col=(1,.86,.68),sky=(.62,.72,.85),k=.55,ang=.6): world(sky,k); return sun(d,st,col,ang)
def night(k=.03): world((.35,.5,.8),k)
def spot(loc,tgt,power,deg,col=(1,.95,.88),blend=.25,r=.15):
    l=bpy.data.lights.new('sp','SPOT'); l.energy=power; l.spot_size=math.radians(deg); l.spot_blend=blend; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('sp',l); bpy.context.collection.objects.link(o); o.location=loc; look(o,tgt); return o
# ---------- many boxes (fb) and rods (fc), merged into one mesh per material. Call flush() before save()
def _add(m,V,F):
    m=mm(m) if isinstance(m,(str,tuple)) else m; vs,fs=B.setdefault(m.name,(m,[],[]))[1:]; n=len(vs); vs+=V; fs+=[tuple(i+n for i in f) for f in F]
def fb(c,s,m='S',rot=None,bev=0):
    x,y,z=[v/2 for v in s]; b=min(bev,x*.45,y*.45,z*.45) if bev else 0; C=Vector(c); V=[]
    M=None
    if rot and any(rot): from mathutils import Euler; M=Euler(rot).to_matrix()
    if not b: P=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]; F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    else:                                                     # one bevel step: 24 points
        P=[];ix={}
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for ax in range(3): q=[sx*(x-b),sy*(y-b),sz*(z-b)]; q[ax]=(sx*x,sy*y,sz*z)[ax]; ix[sx,sy,sz,ax]=len(P); P.append(tuple(q))
        F=[]
        for ax in range(3):
            o=[k for k in range(3) if k!=ax]
            for sg in(-1,1):
                L=[]
                for p,q in((-1,-1),(1,-1),(1,1),(-1,1)): t=[0,0,0]; t[ax]=sg; t[o[0]]=p; t[o[1]]=q; L.append(ix[(*t,ax)])
                F.append(tuple(L) if (sg>0)==(ax!=1) else tuple(L[::-1]))
            for p in(-1,1):
                for q in(-1,1):
                    t0=[0,0,0]; t0[ax]=-1; t0[o[0]]=p; t0[o[1]]=q; t1=list(t0); t1[ax]=1; F.append((ix[(*t0,o[0])],ix[(*t1,o[0])],ix[(*t1,o[1])],ix[(*t0,o[1])]))
        for k in {k[:3] for k in ix}: F.append(tuple(ix[(*k,a)] for a in range(3)))
    for p in P: v=Vector(p); v=M@v if M else v; V.append(tuple(v+C))
    _add(m,V,F)
def fc(a,b,r,m='S',seg=10):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.cross(Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0))).normalized(); w=d.cross(u); V=[]
    for p in(a,b):
        for i in range(seg): t=6.28319*i/seg; V.append(tuple(p+u*r*math.cos(t)+w*r*math.sin(t)))
    _add(m,V,[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]+[tuple(range(seg))[::-1],tuple(range(seg,2*seg))])
def flush():
    for m,vs,fs in B.values():
        me=bpy.data.meshes.new('mg'); me.from_pydata(vs,[],fs); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); b.to_mesh(me); b.free(); o=bpy.data.objects.new('mg',me); bpy.context.collection.objects.link(o); me.materials.append(m)
    B.clear()
