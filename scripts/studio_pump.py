"""Render the original pump still used in the local subtitle viewer, with Blender bpy."""
import math,sys,os
from pathlib import Path
from math import sin,cos,pi
import bpy as b
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=100
try:
 p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):s.cycles.device='GPU'
except Exception:pass
s.world=b.data.worlds.new('studio');s.world.color=(.14,.2,.32)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def mat(col,metal=.65,rough=.29):
 m=b.data.materials.new(col);m.use_nodes=True
 v=m.node_tree.nodes.get('Principled BSDF').inputs
 v['Base Color'].default_value=tuple((int(col[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 v['Metallic'].default_value=metal;v['Roughness'].default_value=rough
 return m
blue=mat('23719E',.42);light=mat('3C9AC7',.42);black=mat('0A2034');iron=mat('475C6C');base=mat('253C53');silver=mat('B4C8D2',.8,.24);cu=mat('FF8738',.56,.26);gold=mat('FFC05A',.52,.21);edge=mat('65D8E7',.28)
orange=mat('F45522',.32);floor=mat('112437',.12,.51);grid=mat('25394C',.21,.59)
def done(m,r=0,smooth=False):
 ob=b.context.object;ob.data.materials.append(m)
 if smooth:
  for f in ob.data.polygons:f.use_smooth=abs(f.normal.z)<.9
 if r:
  be=ob.modifiers.new('machined edges','BEVEL');be.width=r;be.segments=3;be.harden_normals=True
  ob.modifiers.new('normals','WEIGHTED_NORMAL')
 return ob
def box(v,ds,m,r=.03,rot=0):
 b.ops.mesh.primitive_cube_add(location=v)
 ob=b.context.object;ob.dimensions=ds;b.ops.object.transform_apply(location=False, rotation=False,scale=True)
 ob.rotation_euler.x=rot
 return done(m,r)
def cyl(v,R,L,m,a='x',e=.018,n=72):
 b.ops.mesh.primitive_cylinder_add(vertices=n,radius=R,depth=L,location=v,rotation={'x':(0,pi/2,0),'z':(0,0,0),'y':(pi/2,0,0)}[a])
 return done(m,e,True)
def ring(v,R,th,m,a='x'):
 b.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=th,major_segments=92,minor_segments=16,location=v,rotation=(0,pi/2 if a=='x' else 0,0))
 ob=done(m)
 for f in ob.data.polygons:f.use_smooth=True
def x(x,r,l,m,z=1.56,y=0):return cyl((x,y,z),r,l,m)
def bolts(x,R,n,z=1.56):
 for k in range(n):
  t=k*2*pi/n;v=(x,R*cos(t),z+R*sin(t))
  cyl(v,.068,.09,silver,'x',.005,6)
def pipe(pts,r,m):
 c=b.data.curves.new('bend','CURVE');c.dimensions='3D';c.resolution_u=22;c.bevel_depth=r;c.bevel_resolution=5
 o=b.data.objects.new('bend',c);s.collection.objects.link(o);o.data.materials.append(m)
 sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for v,pt in zip(sp.points,pts):v.co=(*pt,1)
box((0,0,-.15),(180,180,.28),floor,0)
for k in range(-12,13):
 for xy in [0,1]:
  box((k*1.3 if xy else 0,0 if xy else k*1.3,-.008),(.008,36,.004) if xy else (36,.008,.004),grid,0)
box((-.78,0,.14),(6.35,2.4,.25),black,.09);box((-.78,0,.31),(6.55,2.5,.18),iron,.06)
for k in [-1,1]:
 box((-.8,k*1.04,.45),(6.1,.13,.13),silver)
 for a in [-3.85,-2.98,-1.4,.4,1.65,2.24]:
  cyl((a,1.03*k,.55),.092,.103,silver,'z',.008,6)
for a in [-2.94,-1.4,.32,1.38]:
 box((a,0,.61),(.39,1.9,.44),blue,.065)
 box((a,0,.47),(.62,2.01,.13),light)
x(-2.12,.83,2.9,blue);x(-3.59,.88,.47,blue);x(-3.83,.74,.09,iron)
for i in range(36):
 t=2*pi*i/36
 box((-2.13,.87*cos(t),1.56+.87*sin(t)),(2.23,.213,.065),light,.019,t)
for a,r in [(-3.44,.94),(-3.28,1),(-.96,1),(-.81,.92)]:x(a,r,.11,blue)
x(-.69,.8,.18,blue);x(-.57,.57,.15,light);x(-.21,.29,.81,silver);x(-.09,.45,.41,cu)
bolts(-.89,.886,10)
box((-2.2,0,2.54),(1.19,.83,.43),blue,.07);box((-2.2,0,2.8),(1.32,.95,.125),light)
for a in [-2.68,-1.72]:
 for v in [-.34,.34]:cyl((a,v,2.875),.043,.06,silver,'z',.008,6)
box((-2.03,-.996,1.61),(.99,.055,.46),iron)
for k in range(4):box((-2.03,-1.029,1.74-k*.079),(.82 if k==0 else .57,.012,.019),silver,0)
# Housing, mounting rings and coupling
for a,r,l,m in [(.38,.86,.28,blue),(.78,1.13,.73,blue),(.46,1.17,.12,light),(1.15,1.18,.18,light),(1.26,1.05,.105,iron),(1.33,.94,.08,black),(1.41,.78,.085,cu),(1.63,.58,.42,blue),(1.88,.5,.5,silver),(2.04,.74,.125,light),(2.13,.67,.05,black),(2.22,.74,.13,silver),(4.28,.48,4.1,iron)]:
 x(a,r,l,m)
ring((1.22,0,1.56),1.125,.042,blue);ring((1.377,0,1.56),.84,.042,gold)
bolts(1.26,1.009,16);bolts(2.305,.61,8)
for a in [2.48,3.19,4.2,4.35,5.25]:x(a,.504,.048,cu if a==3.19 else silver)
for a in [3.24,3.33,3.41]:x(a,.493,.032,edge)
# Elevated discharge pipe and handwheel
for z,r,l,m in [(2.49,.41,.55,blue),(2.83,.59,.14,blue),(2.93,.55,.066,black),(3.01,.59,.115,silver)]:cyl((.75,0,z),r,l,m,'z')
for i in range(8):
 t=pi*i/4;cyl((.75+.485*cos(t),.485*sin(t),3.085),.048,.07,silver,'z',.006,6)
pts=[(.75,0,2.98)]+[(1.29-.54*cos(i*pi/40),0,3.34+.54*sin(i*pi/40)) for i in range(21)]+[(6,0,3.88)]
pipe(pts,.365,silver)
for a,r,l,m in [(1.35,.39,.07,iron),(1.93,.51,.1,iron),(2.07,.51,.11,cu),(2.44,.458,.65,cu),(2.85,.51,.11,cu),(2.97,.51,.1,iron),(3.77,.402,.07,blue),(4.6,.402,.07,blue)]:x(a,r,l,m,3.88)
bolts(3.05,.445,8,3.88)
for z,r,l,m in [(4.27,.28,.41,cu),(4.5,.34,.115,iron),(4.67,.09,.32,silver),(4.866,.141,.145,orange)]:cyl((2.45,0,z),r,l,m,'z')
ring((2.45,0,4.85),.647,.062,orange,'z')
for a in range(3):
 ob=box((2.45,0,4.85),(1.27,.068,.063),orange,.026);ob.rotation_euler.z=a*pi/3
def track(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(v,energy,col,size):
 b.ops.object.light_add(type='AREA',location=v);o=b.context.object;o.data.energy=energy;o.data.color=col;o.data.shape='DISK';o.data.size=size;track(o,(0,0,1.6))
lamp((-3,-5,9),1450,(.76,.91,1),6);lamp((5,-3,6),825,(1,.87,.78),5)
lamp((-2,4,6),1780,(.23,.66,1),4);lamp((6,2,2.3),500,(.48,.82,1),3)
b.ops.object.camera_add(location=(9,-15,9.6));cam=b.context.object;track(cam,(0,0,1.65));cam.data.type='ORTHO';cam.data.ortho_scale=11.85;s.camera=cam
s.render.filepath=str(Path(sys.argv[1]).absolute());s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
b.ops.render.render(write_still=True)
