"""Find pinned SPBZ projects and skill instructions. Never executes downloaded content."""
from pathlib import Path
import sys,os,re,json,argparse
def locate():
    paths=[os.environ.get('SPBZ_HOME'),Path(__file__).resolve().parents[3],Path.home()/'Desktop/SPBZ']
    for candidate in paths:
        if candidate and (Path(candidate)/'清单/projects.json').exists():return Path(candidate)
    raise SystemExit('找不到 SPBZ。请设置 SPBZ_HOME，指向含 清单/projects.json 的目录。')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def main():
    arg=argparse.ArgumentParser(description='SPBZ 检索，例如 find.py 剖切 或 find.py S001 P13 L04')
    arg.add_argument('keys',nargs='*');arg.add_argument('--all',action='store_true',help='含开发、维护和测试说明')
    arg.add_argument('--json',action='store_true');arg.add_argument('--limit',type=int,default=15)
    args=arg.parse_args();base=locate()
    pages=read(base/'清单/projects.json');entries=read(base/'清单/skills.json')
    loc=base/'本机配置/local.json'
    personal=read(loc) if loc.is_file() else []
    aliases={'剖切':'L01 S001 S129 P13 P21','计数':'S029 S031 L01','算量':'S029 S103 P15 S001','配音':'P17 S160 S126 P51','三维':'S001 P13 S127 S129 S131','包装':'L04 S029 S034 S153 S020','字幕':'P49 L04 S002 S252 P50','分镜':'S028 S027 S055','运镜':'S055 S127 S011','管沟':'L01 S001 S129 S029','图表':'S031 P37 P38 P39','剪辑':'P42 P43 S076 L03','转场':'S007 S048 S004','导出':'P42 S076 S261','封面':'S001 S040 S041','口播':'S159 S160 P17 P49','片头':'S153 S008 S012','声音':'P17 S121 P49','拆片':'S054 S027 S023','流程图':'P36 S064 P40','蓝图':'L01 S001 S014','核对':'P48 P42','台词':'S028 P49','转换':'P42 P46','标注':'L01 S034 P41'}
    terms=[s.lower() for s in args.keys];matches=[]
    hot='L01 L02 S027 S028 S001 S055 S029 P49 L04 S020 P42'.split()
    for item in personal+entries+pages:
        key=item.get('key',item.get('code',''));fields=[item.get(k,'') for k in ['name','repo','zh','group','use','description','state','path']]
        if item.get('group')=='开发与维护' and not args.all and key.lower() not in terms:continue
        path=base/(item.get('where') or item['location'])
        if not path.exists() and key.startswith('S'):path=base/'技能'/Path(item['where']).relative_to('源码')
        score=0
        if not terms:score=100-hot.index(key) if key in hot else 1 if args.all else 0
        for idx,word in enumerate(terms):
            extra=aliases.get(word,'').split()
            if word==key.lower():rank=500-idx
            elif word==item['name'].lower():rank=300
            elif key in extra:rank=200-extra.index(key)
            else:rank=max([100-j*8 for j,f in enumerate(fields) if word in str(f).lower()]+[0])
            score+=rank
        if score<=0:continue
        label=item.get('zh') or item.get('use')
        matches.append((score,{'key':key,'title':label,'name':item['name'],'source':item.get('repo','本机'),'state':(item.get('state') or '可读取') if path.exists() else '需还原','path':str(path)}))
    matches.sort(key=lambda x:-x[0]);out=[v for _,v in matches[:args.limit or None]]
    if args.json:print(json.dumps(out,ensure_ascii=False,indent=1))
    else:
        for v in out:print('{key}  {title}  ·  {name}  ·  {source}  ·  {state}\n    {path}'.format(**v))
        print(f'显示 {len(out)} / {len(matches)} 条。目录位于 {base}')
    if not out:sys.exit(1)
if __name__=='__main__':main()
