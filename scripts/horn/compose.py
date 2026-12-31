"""合并本机可编辑角色与布景，保留原文件。用 Blender --background --python place.py -- 布景工程 角色工程 新工程 首帧编号"""
from pathlib import Path
import bpy as b,os,sys,json,math
from mathutils import Vector
def assemble(setting,action,dst,frame):
 if not 1<=frame<=48:raise ValueError("预览帧号范围为 1 到 48")
 if dst.exists() or dst.with_suffix(".png").exists():raise FileExistsError(dst)
 if not setting.is_file() or not action.is_file():raise FileNotFoundError('请核对两个工程的路径')
 dst.parent.mkdir(parents=True,exist_ok=True)
 b.ops.wm.open_mainfile(filepath=str(setting),load_ui=False,use_scripts=False)
 s=b.context.scene
 folder=b.data.collections.new("添加的角色 · 单独编辑");s.collection.children.link(folder)
 with b.data.libraries.load(str(action),link=False) as (src,target):target.objects=list(src.objects)
 actors=[]
 for obj in target.objects:
  if not obj:continue
  p=obj
  while p.parent:p=p.parent
  if p.type!='ARMATURE':continue
  if obj.type=='ARMATURE':actors.append(obj)
  folder.objects.link(obj)
 assert len(actors)==2 and len(folder.objects)>60
 s.frame_start=1;s.frame_end=48;s.render.fps=24
 def alignment():
  samples=[]
  for i in range(1,49):
   s.frame_set(i)
   kid=next(o for o in actors if o.name.startswith('姐姐'))
   mum=next(o for o in actors if o.name.startswith('妈妈'))
   v=kid.matrix_world@kid.pose.bones['手1'].head-mum.matrix_world@mum.pose.bones['手-1'].head
   samples.append(v.length)
  assert max(samples)<.03
  return max(samples)
 error=alignment()
 s.frame_set(frame)
 for alt in s.objects:
  if alt.type=="CAMERA" and alt.name.startswith("C · "):s.camera=alt
 s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=4
 s.render.resolution_x=600;s.render.resolution_y=768;s.render.resolution_percentage=100
 s.render.filepath='//试渲/'+dst.stem+'_'
 s.render.image_settings.file_format='PNG'
 b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
 s.render.filepath=str(dst.with_suffix('.png'));b.ops.render.render(write_still=True)
 b.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
 assert len([o for o in b.context.scene.objects if o.type=='ARMATURE'])==2
 print('EXPORTED',dst.name,round(error,6),flush=True)
if __name__=='__main__':
 paths=sys.argv[sys.argv.index('--')+1:]
 if len(paths)!=4: raise ValueError("依次传入空场工程、动作工程、新工程、预览帧号")
 assemble(*[Path(p).resolve() for p in paths[:3]],int(paths[3]))
