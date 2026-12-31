"""Build a NEW Jianying test draft from local tracks.json, without modifying an existing draft."""
from pathlib import Path
import json,os,sys,datetime,subprocess
root=Path(sys.argv[1]).resolve()
config=json.loads((root/'tracks.json').read_text('utf-8-sig'))
assert len(config["video"])>0
def local(p):
 path=(root/p).resolve()
 if not path.is_file() or not path.is_relative_to(root.parent):raise ValueError(p)
 return str(path)
scripts=Path(os.environ['JY_SKILL_ROOT']).resolve()/'scripts'
assert (scripts/'jy_wrapper.py').exists()
sys.path.insert(0,str(scripts))
from jy_wrapper import JyProject
import pyJianYingDraft as draft
work=root/'草稿';work.mkdir(exist_ok=True)
name='SPBZ_测试_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
assert not (work/name).exists()
w,h,fps=config['canvas']
project=JyProject(name,width=w,height=h,drafts_root=str(work),overwrite=False)
project.script.fps=fps
us=lambda x:round(x*1e6)
for path,start,length in config['video']:
 project.add_media_safe(local(path),us(start),us(length),'画面')
for label,path in config['stems']:
 project.add_audio_safe(local(path),0,us(config['length']),label)
for i,(a,b,t) in enumerate(config['lines']):
 project.add_text_simple(t,us(a),us(b-a),'对白字幕',style=draft.TextStyle(size=5.9,color=(1.,.83,.52) if i<2 else (1.,.966,.889)),clip_settings=draft.ClipSettings(transform_y=-.58))
project.add_text_simple('AI 动画与配音',0,us(config['length']),'合成标识',style=draft.TextStyle(size=3.1,color=(1.,1.,1.)),clip_settings=draft.ClipSettings(transform_x=.61,transform_y=.81))
res=project.save()
p=Path(res['draft_path'])
file=next((p/n for n in ('draft_info.json','draft_content.json') if (p/n).is_file()))
data=json.loads(file.read_text('utf-8-sig'))
tracks=data['tracks']
report=[(t['name'],t['type'],len(t['segments'])) for t in tracks]
print('TRACKS',report,'seconds',data['duration']/1e6,flush=True)
assert len([t for t in tracks if t['type']=='audio' and t['segments']])==len(config['stems'])
assert sum(len(t['segments']) for t in tracks if t['type']=='video')==len(config['video'])
sub=next(t for t in tracks if t['name']=='对白字幕')
assert len(sub['segments'])==len(config['lines'])
for t,(a,b,_) in zip(sub['segments'],config['lines']):
 r=t['target_timerange'];assert abs(r['start']-us(a))<2000 and abs(r['duration']-us(b-a))<2000
assert abs(data['duration']-us(config['length']))<40000
for k in ['videos','audios']:
 for clip in data['materials'][k]:
  assert Path(clip['path']).is_file()
(root/'草稿验证.json').write_text(json.dumps({'directory':str(p.relative_to(root)),'draft':file.name,'tracks':report,'duration':data['duration']/1e6,'fps':data['fps'],'scope':'已回读草稿文件并核对轨道、时长和引用，剪映客户端导出另验。'},ensure_ascii=False,indent=1),encoding='utf8')
