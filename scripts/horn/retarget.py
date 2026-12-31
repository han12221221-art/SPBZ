"""Transfer local-pose animation between matching axes, optionally remapping bone names."""
import pathlib,importlib.util,os,hashlib,json
import bpy as b
from mathutils import Vector
def load(module,source,sha):
 assert hashlib.sha256(source.read_bytes()).hexdigest()==sha
 spec=importlib.util.spec_from_file_location(module,source)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def transfer(src,dst,bone_map,frames,multiplier=1):
 assert src!=dst and dst.animation_data is None
 old=b.context.scene.frame_current
 assert src.type==dst.type=='ARMATURE' and src.animation_data
 curves=utils.get_fcurves_from_action(src.animation_data.action,src)
 assert len(curves)>0
 for f in frames:
  b.context.scene.frame_set(f)
  for origin,target in bone_map.items():
   a=src.pose.bones[origin];z=dst.pose.bones[target];z.rotation_mode='QUATERNION'
   z.rotation_quaternion=a.matrix_basis.to_quaternion()
   z.location=a.location*multiplier
   z.scale=a.scale
   for c in ['location','rotation_quaternion','scale']:z.keyframe_insert(c,frame=f)
 utils.assign_action_slot(dst);b.context.scene.frame_set(old)
 return len(curves),len(utils.get_fcurves_from_action(dst.animation_data.action,dst))
folder=pathlib.Path(os.environ['HORN_ROKOKO']).resolve()
utils=load('rokoko_utils',folder/'core/utils.py','6f39536132e220f367ffc164704429f171c7829680e90626d808c6a5f10cbee7')
if __name__=='__main__':
 src=next(o for o in b.context.scene.objects if o.type=='ARMATURE' and o.name.startswith('姐姐'))
 dst=b.data.objects.new('测试目标',src.data.copy());b.context.scene.collection.objects.link(dst)
 dst.location.x=1.5
 mapping={p.name:'B_'+p.name for p in src.pose.bones}
 for a,c in mapping.items():dst.data.bones[a].name=c
 counts=transfer(src,dst,mapping,range(1,49))
 errors=[]
 for i in range(1,49):
  b.context.scene.frame_set(i)
  for a,c in mapping.items():
   da=src.pose.bones[a];db=dst.pose.bones[c]
   errors.append((da.head-db.head).length+(da.tail-db.tail).length)
 print('CURVES',counts,'ERROR',max(errors))
 assert max(errors)<.0001
 (folder/'verify.json').write_text(json.dumps({'frames':48,'mapped':len(mapping),'fcurves':counts,'max_error':max(errors),'blender':b.app.version_string}),encoding='utf8')
