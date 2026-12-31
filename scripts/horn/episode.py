"""Create a checked local production brief for an episode without sending any material."""
import argparse,csv,json,os,re,subprocess as sp,hashlib
from pathlib import Path
PUBLIC=Path(__file__).resolve().parents[2]
ROOT=Path(os.environ.get("HORN_HOME",PUBLIC.parent/"牛角上的问号"))
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def folder(n):
 matches=list(ROOT.glob(f"{n:02d}_*"))
 if len(matches)!=1:raise ValueError(f"缺少或重复目录 {n:02d}_，请核实 HORN_HOME")
 return matches[0]
def verify(video):
 cmd=["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]
 data=json.loads(sp.check_output(cmd))
 t=float(data["format"]["duration"])
 v=next(r for r in data["streams"] if r["codec_type"]=="video")
 assert t>0 and v["width"]>0
 sp.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(video),"-f","null","-"],check=True)
 return dict(w=v['width'],h=v['height'],secs=t,fps=v['avg_frame_rate'],audio=any(r['codec_type']=='audio' for r in data['streams']),sha256=hashlib.file_digest(video.open('rb'),'sha256').hexdigest())
def main():
 p=argparse.ArgumentParser(description="生成制作任务单或核验导出视频。所有输出都保留在指定的新目录。")
 p.add_argument("episode",type=int,choices=range(1,31))
 p.add_argument("--out",type=Path)
 p.add_argument("--video",type=Path)
 p.add_argument("--srt",type=Path)
 p.add_argument("--seconds",type=float,default=45.)
 a=p.parse_args()
 if not 8<=a.seconds<=600:p.error("片长须在 8 和 600 秒之间")
 rows=read(folder(13)/'episodes.json');row=next(r for r in rows if int(r['n'])==a.episode)
 methods=read(PUBLIC/'清单/horn.json')
 skills=[r for r in methods if r['key'] in [f'N{i:03}' for i in range(1,9)]]
 if len(skills)!=8:raise ValueError('请更新专区制作方法')
 for r in skills:
  f=PUBLIC/r['file'];assert f.is_file() and '## 验收' in f.read_text('utf8')
 roles=folder(2)
 selected=read(roles/'角色参考索引.json')
 if not isinstance(selected,list) or not selected:raise ValueError('角色参考清单为空')
 refs=[(roles/entry).resolve() for entry in selected]
 if any(not f.is_relative_to(roles.resolve()) for f in refs):raise ValueError('仅使用角色库内的文件')
 missing=[x.name for x in refs if not x.exists()]
 scenes=[v.strip() for v in row['order'].split('→') if v.strip()]
 d={'episode':row,'draft_seconds':a.seconds,'tools':[r['key'] for r in skills],'reference_check':missing or f'{len(refs)} 张角色图已找到','status':'分镜初稿，具体节奏以最终人声为准'}
 if a.video:d["decode"]=verify(a.video)
 if a.srt:
  def sec(h,m,s,ms):return int(h)*3600+int(m)*60+int(s)+int(ms)/1000
  r=r"(\d+):(\d+):(\d+)[,.](\d{3})"
  times=[(sec(*v[:4]),sec(*v[4:])) for v in re.findall(r+r'\s+-->\s+'+r,a.srt.read_text('utf-8-sig'))]
  if not times or any(y<=x or i>0 and x<times[i-1][1] for i,(x,y) in enumerate(times)):raise ValueError("字幕有重叠、空段或格式不正确")
  if a.video and times[-1][1]>d['decode']['secs']+.04:raise ValueError("字幕超出片尾")
  d['srt']={"cues":len(times),"end":times[-1][1]}
 if a.out:
  a.out.mkdir(parents=True,exist_ok=False)
  def table(n,rows):
   with (a.out/n).open('x',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
  table('镜头.csv',[['镜头','起点秒','终点秒','画面','动作确认','参考图','声音','验收']]+[[i+1,round(i*a.seconds/len(scenes),2),round((i+1)*a.seconds/len(scenes),2),u,'待排练','待选','待配',row['check']] for i,u in enumerate(scenes)])
  table('科学与授权.csv',[['画面','主张','证据或假设','来源页','发布日期','作者','许可与署名','修改记录','审核状态']]+[[u,'','','','','','','','待核查'] for u in scenes])
  table('声音.csv',[['轨道','候选','标识','复核']]+[[n,m,'AI 合成须标识' if n in ['妈妈','姐姐'] else '核对来源','待听'] for n,m in [('妈妈','V11 / K025 / 原创候选'),('姐姐','V12 / 原创候选'),('环境','按镜头选择'),('音乐','轻琴与弦乐'),('拟音','脚步与互动')]])
  (a.out/'任务单.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
  (a.out/'制作顺序.md').write_text('# '+row['title']+'\n\n'+row['order']+'\n\n'+'\n\n'.join(r['key']+'　'+r['use']+' '+r['how'] for r in skills),encoding='utf8')
 print(json.dumps(d,ensure_ascii=False,indent=1))
if __name__=='__main__':main()
