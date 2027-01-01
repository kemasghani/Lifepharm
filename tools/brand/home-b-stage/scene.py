"""The studio scenes of homepage B, version 2: soft daylight, a white stage, the real LAMININE packshot and an egg.

The bottle is always the official packshot (cut/<handle>.png, transparent, baked shadow removed) on a plane that keeps its own
colours; a hidden cylinder casts its shadow. Never model or redraw the label. No decorative shapes: the page has to read as a
photograph, not as an illustration (owner, 2027-01-01).

  blender -b -P tools/brand/home-b-stage/scene.py -- <kind> <out.png> <width> <height> <samples>

Kinds: hero 2880x1330, herom 1400x1260, orbit 1500x1400, tray 2000x600, pod 1200x480. Encode as WebP into assets/lp-hb-*.webp.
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
def window(t,power=1.35):
    """Low daylight through a window: a soft sun from the left, cut by mullions the camera does not see."""
    l=bpy.data.lights.new('sun','SUN'); l.energy=power; l.angle=math.radians(2.6); l.color=lin('#FFF3E0')[:3]; o=bpy.data.objects.new('sun',l); sc.collection.objects.link(o)
    d=Vector((.72,1,-.52)).normalized(); q=d.to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler(); C=Vector(t)-d*9; R=q.to_matrix(); m=mat('frame','#FFFFFF')
    for x,y,w,h in [(-2.05,0,.16,9),(.0,0,.16,9),(2.05,0,.16,9),(0,1.35,9,.13),(0,-1.2,9,.13),(0,5.6,16,4.6),(-4.1,0,.16,9),(6.4,0,4.6,14)]:
        bpy.ops.mesh.primitive_plane_add(size=1); b=bpy.context.object; b.scale=(w,h,1); b.location=C+R@Vector((x,y,0)); b.rotation_euler=q.to_euler(); b.data.materials.append(m)
        b.visible_camera=False; b.visible_diffuse=False; b.visible_glossy=False
def rig(X,k=1):
    area((X-5,-6,7),(X,0,1),3.5,330*k,'#FFFAF2'); area((X+5,-5,4),(X,0,1),4,110*k,'#FFFFFF'); area((X+1,3.5,7),(X,0,1),3,160*k,'#FFF0D6')

if kind in('hero','herom'):
    mob=kind=='herom'
    world('#FFFFFF',.7)
    X=1.72 if not mob else 0
    c=cam((0,-14,2.45),(0,0,1.44),62) if not mob else cam((0,-14,2.45),(0,0,1.52),98)
    cyc('#FFCF8F','#FAFAFA',X*1.2,7.5 if not mob else 6.5)
    podium((X,0,.46),1.62,.46,mat('p1','#FAFAFA',.55))
    bottle('laminine',(X,-.3,.385),2.45,c)
    egg((X+1.02,-.72,.46+.29),.225,(0,.10,0))
    area((X-5,-6,7),(X,0,1),4,110,'#FFF8EE')
    window((X,0,1.2))
if kind in('pod','tray','orbit'): sc.render.film_transparent=True; world('#FFFFFF',.55 if kind=='orbit' else .62)
if kind=='pod':
    cam((0,-14,2.45),(0,0,-.1),85); podium((0,0,0),1.6,.34,mat('p','#FFFFFF',.3,.3)); rig(0,.5)
if kind=='tray':
    cam((0,-14,2.6),(0,0,-.1),60); podium((0,0,0),3.1,.3,mat('p','#FFFFFF',.3,.3)); rig(0,.5)
if kind=='orbit':
    c=cam((0,-14,3.0),(0,0,1.12),112)
    podium((0,0,-.075),1.5,.42,mat('p1','#FAFAFA',.55)); bottle('laminine',(0,-.3,-.15),2.45,c); egg((.98,-.72,.17),.225,(0,.10,0)); area((-5,-6,7),(0,0,1),4,110,'#FFF8EE'); window((0,0,1.2),1.5)
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
