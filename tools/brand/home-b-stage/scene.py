"""The 3D scenes of homepage B, version 2: amber studio, podiums, egg and the beads of the LAMININE label's dotted arc.

The bottle is always the official packshot (cut/<handle>.png, transparent, baked shadow removed) on a plane that keeps its own
colours; a hidden cylinder casts its shadow. Never model or redraw the label.

  blender -b -P tools/brand/home-b-stage/scene.py -- <kind> <out.png> <width> <height> <samples>
  blender -b -P tools/brand/home-b-stage/scene.py -- film <out-prefix> 900 900 20 116      (JPEG frames, 24 fps)

Kinds: hero 2880x1330, herom 1400x1260, orbit 1500x1400, tray 2000x600, pod 1200x480, beadl and beadr 700x933, film.
The film frames become assets/beads.mp4 in the HyperFrames project ~/Documents/Lifepharm-home-b-film, which adds the camera
move and the light sweep and renders lp-hb-film.mp4. Encode stills as WebP into assets/lp-hb-*.webp.
"""
import bpy, math, os, sys
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; kind=a[0]; out=a[1]; W=int(a[2]); H=int(a[3]); spp=int(a[4])
S=os.path.dirname(os.path.abspath(__file__))+'/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=True
sc.cycles.device='GPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.denoising_use_gpu=True; sc.cycles.denoising_quality="BALANCED"; sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=12
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
def lin(h):
    h=h.lstrip('#'); return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))+(1,)
def mat(n,col,rough=.3,coat=0,sss=0,emit=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.3,.15,.08)
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    return m
def smooth(o):
    for f in o.data.polygons: f.use_smooth=True
    return o
def sphere(loc,r,m,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=r,location=loc); o=smooth(bpy.context.object); o.scale=scale; o.data.materials.append(m); return o
def podium(loc,r,h,m,bev=.05):
    bpy.ops.mesh.primitive_cylinder_add(vertices=256,radius=r,depth=h,location=(loc[0],loc[1],loc[2]-h/2)); o=bpy.context.object
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=8; b.limit_method='ANGLE'; smooth(o)
    o.modifiers.new('wn','WEIGHTED_NORMAL'); o.data.materials.append(m); return o
def area(loc,tgt,size,power,col='#FFFFFF'):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=lin(col)[:3]; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,tgt,lens,sx=0,sy=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.shift_x=sx; c.shift_y=sy; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; return o
def world(col,s):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin(col); b.inputs[1].default_value=s
def bottle(name,loc,h=2.0,camo=None):
    """The real packshot on a plane that faces the camera, shown in its own colours; a hidden cylinder casts the shadow."""
    img=bpy.data.images.load(S+f'cut/{name}.png'); w=h*img.size[0]/img.size[1]
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.scale=(w,h,1)
    d=Vector(camo.location)-Vector((loc[0],loc[1],loc[2]+h/2)); yaw=math.atan2(d.x,-d.y)
    o.rotation_euler=(math.pi/2,0,yaw); o.location=(loc[0],loc[1],loc[2]+h/2)
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.interpolation='Cubic'; e=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); ou=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(t.outputs['Color'],e.inputs['Color']); nt.links.new(t.outputs['Alpha'],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0]); o.data.materials.append(m)
    o.visible_shadow=False; o.visible_diffuse=False
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=w*.47,depth=h*.98,location=(loc[0],loc[1]+w*.3,loc[2]+h*.5+.05)); q=bpy.context.object; q.visible_camera=False; q.visible_glossy=False; q.visible_diffuse=False; q.data.materials.append(mat('px','#FFFFFF'))
    return o
RB=['#9E1B5A','#D0213A','#EE4B2B','#F7772B','#FF9A1F','#FFB81C','#FFD100','#F4E21F','#C3D32E','#86BE3F','#3DAE2B','#14A35B','#00A087','#00A0BE','#1B86D1']
def grad(t):
    t=max(0,min(.9999,t))*(len(RB)-1); i=int(t); f=t-i; h=lambda s:[int(s[k:k+2],16) for k in (1,3,5)]
    A,B=h(RB[i]),h(RB[i+1]); return '#%02X%02X%02X'%tuple(round(x+(y-x)*f) for x,y in zip(A,B))
def arc(fn,n,rmin,rmax,rough=.16,rev=False):
    """The dotted rainbow arc of the LifePharm label, as glossy beads: small at the ends, large in the middle."""
    for k in range(n):
        t=k/(n-1); r=rmin+(rmax-rmin)*math.sin(math.pi*t)**.8; sphere(fn(t),r,mat(f'd{k}',grad(1-t if rev else t),rough,.6,.05))
def helix(c,R,z0,z1,t0,t1,sq=1.0):
    def f(t):
        g=math.radians(t0+(t1-t0)*t); e=t*t*(3-2*t); return (c[0]+R*math.cos(g),c[1]+R*sq*math.sin(g),c[2]+z0+(z1-z0)*e)
    return f
def backdrop(c1,c2,cx,cz,rad):
    """Seamless wall: a glow of c1 around the product fading to c2."""
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,7,4)); o=bpy.context.object; o.scale=(60,30,1); o.rotation_euler=(math.pi/2,0,0)
    m=bpy.data.materials.new('wall'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new
    g=N('ShaderNodeNewGeometry'); d=N('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(cx,7,cz); mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHERSTEP'; mr.inputs[1].default_value=0; mr.inputs[2].default_value=rad
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=lin(c1); mx.inputs[7].default_value=lin(c2); e=N('ShaderNodeEmission'); ou=N('ShaderNodeOutputMaterial'); L=nt.links.new
    L(g.outputs['Position'],d.inputs[0]); L(d.outputs['Value'],mr.inputs[0]); L(mr.outputs[0],mx.inputs[0]); L(mx.outputs[2],e.inputs[0]); L(e.outputs[0],ou.inputs[0]); o.data.materials.append(m); o.visible_shadow=False; return o
def cyc(c1,c2,cx,rad,cz=1.4,yb=5,r=2.5):
    """Studio sweep: floor curving into wall, lit by the scene, coloured by distance from the product."""
    pts=[(-14,0)]+[(yb-r+r*math.sin(math.radians(a)),r-r*math.cos(math.radians(a))) for a in range(0,91,5)]+[(yb,16)]
    v=[];f=[]
    for y,z in pts: v+=[(-40,y,z),(40,y,z)]
    for i in range(len(pts)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('cyc'); me.from_pydata(v,[],f); o=bpy.data.objects.new('cyc',me); sc.collection.objects.link(o); smooth(o)
    m=mat('cyc',c1,.75); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.15
    g=N('ShaderNodeNewGeometry'); d=N('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(cx,yb-.5,cz); mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHERSTEP'; mr.inputs[1].default_value=.6; mr.inputs[2].default_value=rad
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=lin(c1); mx.inputs[7].default_value=lin(c2)
    L(g.outputs['Position'],d.inputs[0]); L(d.outputs['Value'],mr.inputs[0]); L(mr.outputs[0],mx.inputs[0]); L(mx.outputs[2],b.inputs['Base Color']); o.data.materials.append(m); return o
def egg(loc,r,tilt=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=r,location=loc); o=smooth(bpy.context.object)
    for v in o.data.vertices:
        z=v.co.z/r; k=1-.13*z; v.co.x*=k; v.co.y*=k; v.co.z*=1.3
    o.rotation_euler=tilt; m=mat('egg','#F6DCC4',.38,.15,.2); o.data.materials.append(m); return o
def rig(X,k=1):
    area((X-5,-6,7),(X,0,1),3.5,330*k,'#FFFAF2'); area((X+5,-5,4),(X,0,1),4,110*k,'#FFFFFF'); area((X+1,3.5,7),(X,0,1),3,160*k,'#FFF0D6')

def fact(k,n,rmin,rmax): return rmin+(rmax-rmin)*math.sin(math.pi*k/(n-1))**.8
if kind in('hero','herom'):
    mob=kind=='herom'
    world('#FFFFFF',.72)
    X=1.72 if not mob else 0
    c=cam((0,-14,2.45),(0,0,1.44),62) if not mob else cam((0,-14,2.45),(0,0,1.52),98)
    cyc('#FFB84A','#FFFFFF' if not mob else '#FFE6B8',X*1.35,7.0 if not mob else 6)
    podium((X,0,.46),1.45,.3,mat('p1','#FFFFFF',.3,.3)); podium((X,0,.17),1.95,.3,mat('p2','#FFB53F',.3,.3))
    bottle('laminine',(X,-.3,.385),2.45,c)
    egg((X+.97,-.72,.46+.29),.225,(0,.10,0))
    arc(helix((X,0,0),2.15 if not mob else 1.75,.62,3.1,212,-20,.75),22,.05,.18)
    rig(X)
if kind in('pod','tray','orbit','beadl','beadr'): sc.render.film_transparent=True; world('#FFFFFF',.8 if kind in('orbit','beadl','beadr') else .62)
if kind=='pod':
    cam((0,-14,2.45),(0,0,-.1),85); podium((0,0,0),1.6,.34,mat('p','#FFFFFF',.3,.3)); rig(0,.5)
if kind=='tray':
    cam((0,-14,2.6),(0,0,-.1),60); podium((0,0,0),3.1,.3,mat('p','#FFFFFF',.3,.3)); rig(0,.5)
if kind=='orbit':
    c=cam((0,-14,3.0),(0,0,1.12),112)
    podium((0,0,0),1.15,.24,mat('p1','#FFFFFF',.3,.3)); podium((0,0,-.24),1.6,.22,mat('p2','#E2E3E4',.35,.2))
    bottle('laminine',(0,-.3,-.075),2.45,c)
    n=34
    for k in range(n):
        g=2*math.pi*k/n; r=.05+.10*(.5+.5*math.sin(g*1-.6)); R=1.95
        sphere((R*math.cos(g),R*.9*math.sin(g),1.28+.95*math.sin(g+.35)),r,mat(f'o{k}',grad(1-abs(2*k/n-1)),.16,.6,.05))
    rig(0)
if kind in('beadl','beadr'):
    s=1 if kind=='beadl' else -1; cam((s*-2.2,-14,1.4),(s*-2.2,0,1.2),100)
    def f(t):
        g=math.radians(-60+200*t); return (s*(-2.6+2.5*math.cos(g)*(.55+.45*t)),1.5*math.sin(g),-.9+4.1*t)
    for k in range(13): sphere(f(k/12),fact(k,13,.08,.42),mat(f'b{k}',grad(k/12 if s>0 else 1-k/12),.16,.6,.05))
    rig(0)
if kind=='film':
    world('#FFFFFF',.72)
    c=cam((0,-14,2.6),(-.02,0,1.42),100)
    cyc('#FFB84A','#FFE6B8',.75,6)
    podium((.55,0,.42),1.15,.3,mat('p1','#FFFFFF',.3,.3)); podium((.55,0,.13),1.55,.26,mat('p2','#FFB53F',.3,.3))
    podium((-1.5,-1.0,.22),.52,.3,mat('p3','#FFFFFF',.3,.3))
    bottle('laminine',(.55,-.3,.35),2.3,c); egg((-1.5,-1.0,.22+.44),.34)
    rig(.3,.95)
    n=24; A=Vector((-1.5,-1.0,1.0)); hx=helix((.55,0,0),1.75,1.15,2.95,205,-25,.8)
    def path(t):
        if t<.16: u=t/.16; P0=A;P2=Vector(hx(0)); P1=(P0+P2)/2+Vector((-.25,0,.45)); return (1-u)**2*P0+2*u*(1-u)*P1+u*u*P2
        return Vector(hx((t-.16)/.84))
    F=int(a[5]) if len(a)>5 else 0; fps=24; obs=[]
    for k in range(n): obs.append(sphere((0,0,-50),1,mat(f'd{k}',grad(k/(n-1)),.16,.6,.05)))
    def pose(fr):
        T=fr/fps
        for k,o in enumerate(obs):
            tk=.10+.90*k/(n-1); st=.45+(n-1-k)*.085; p=max(0,min(1,(T-st)/2.3)); e=1-(1-p)**3
            o.location=path(tk*e) if p>0 else (0,0,-50); r=fact(k,n,.05,.165)*min(1,p*6); o.scale=(r,)*3 if r>0 else (1e-4,)*3
    if F==0: pose(int(4.9*fps))
    else:
        sc.render.use_persistent_data=True; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.quality=95
        for fr in range(F):
            pose(fr); sc.render.filepath=out+'%04d.jpg'%fr; bpy.ops.render.render(write_still=True)
        sys.exit()
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
