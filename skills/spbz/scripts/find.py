"""Read the SPBZ video catalog. This reader never executes downloaded project code."""
from pathlib import Path
import sys,os,re,json,argparse
def locate():
    paths=[os.environ.get('SPBZ_HOME'),Path(__file__).resolve().parents[3],Path.home()/'Desktop/SPBZ']
    for p in paths:
        if p and (Path(p)/'清单/cards.json').is_file():return Path(p)
    raise SystemExit('未找到新版清单。请把 SPBZ_HOME 指向含 清单/cards.json 的目录。')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def main():
    arg=argparse.ArgumentParser(description='SPBZ 工具和效果检索。可查单一用途、多组关键词，或直接给编号。')
    arg.add_argument('keys',nargs='*');arg.add_argument('--all',action='store_true',help='含开发与维护')
    arg.add_argument('--json',action='store_true');arg.add_argument('--limit',type=int,default=15)
    arg.add_argument('--scene',help='精确选择场景名，例如 工程剖切 或 离线中文女声')
    arg.add_argument('--scenes',action='store_true');arg.add_argument('--tested',action='store_true')
    args=arg.parse_args();base=locate()
    kits=read(base/'清单/scenes.json')
    if args.scenes:
        if args.json:print(json.dumps(kits,ensure_ascii=False,indent=1))
        else:
            for m in kits:print(m['group'],m['name'],' '.join(m['keys']),m['how'])
        return
    if args.scene:
        match=next((m for m in kits if m['name']==args.scene),None)
        if not match:arg.error('场景不存在，请用 --scenes 查询。')
        args.keys=match['keys']
    root=base/'本机配置';loc=root/'local.json';ov=root/'Overlay助手/catalog.json'
    personal={p['key']:p for p in (read(loc) if loc.exists() else [])}
    cards=read(base/'清单/cards.json')
    if ov.exists():cards.extend(read(ov))
    alias={'剖切': 'L01 S001 S129 P13 P21', '计数': 'S029 S031 L01', '算量': 'S029 S103 P15 S001', '配音': 'V02 V01 V09 V10 V11 V12 P17 P150 V04 V05 V07 V06 S126 P51 P123 P124 P125 P126 P127 P128', '三维': 'S001 P13 S127 S129 S131', '包装': 'L04 S029 S034 S153 S020', '字幕': 'V04 P49 L04 O01 O27 S002 S252 P50', '分镜': 'S028 S027 S055', '运镜': 'S055 S127 S011', '管沟': 'L01 S001 S129 S029', '图表': 'S031 P37 P38 P39', '剪辑': 'P63 P42 P43 P151 P46 L03', '转场': 'S007 S048 S004', '导出': 'P42 S076 S261', '封面': 'S001 S040 S041', '口播': 'S159 S160 V02 V04 P49 L02', '片头': 'S153 S008 S012', '声音': 'V02 V01 V05 V07 V06 V08 S121 L05 P138', '拆片': 'P63 S054 S027 S023', '流程图': 'P36 S064 P40', '蓝图': 'L01 S001 S014', '核对': 'P48 P42', '台词': 'S028 P49', '转换': 'P42 P46', '标注': 'L01 S034 P41', '旁白': 'V02 V01 V04 V03 V07', '云希': 'V02 P17 L02', '混音': 'V07 V05 V06 P42 P138', '拟音': 'L05 S121 P132 P133', '工程': 'L01 L05 S001 S129', '动效': 'L04 O01 O06 O12 O15 O16 O22', '配乐': 'V07 V08 P129 P133 P130 S109', '音效': 'L05 P132 S121 P133', '转写': 'V04 P49 P148 V03 P141', '离线配音': 'V01 P150', '模板': 'L04 O01 O12 O27', 'overlay': 'L04 O01 O06 O12 O15 O16 O22 O27'}
    for s in kits:alias[s['name']]=' '.join(s['keys'])
    terms=[w.casefold() for w in args.keys];matches=[]
    exact=terms and all(re.fullmatch('[pslovf][0-9]{2,4}',word) for word in terms)
    hot='L01 L02 L04 L05 S027 S028 S001 S055 S029 V02 V01 V04 P49 S020 P42'.split()
    for item in cards:
        k=item['key'];kid=k.casefold();local=personal.get(k,{})
        if exact and kid not in terms:continue
        if item.get('type')=='开发维护' and not args.all and kid not in terms:continue
        if args.tested and item.get('level')!='tested':continue
        fields=[item.get(t,'') for t in ('zh','name','tags','use','repo','group','input','output','how','template','detail','state')]
        rank=0
        if not terms:rank=100-hot.index(k) if k in hot else 1 if args.all or args.tested else 0
        for i,word in enumerate(terms):
            extra=alias.get(word,'').split()
            if word==kid:v=10000-i
            elif word==item['name'].casefold():v=700
            elif k in extra:v=550-extra.index(k)
            else:v=max([180-10*j for j,t in enumerate(fields) if word in str(t).casefold()]+[0])
            rank+=v
        if not rank:continue
        if not exact and terms:rank+=int(item.get('level')=='tested')*18+int(not k.startswith('F'))*5
        entry=local.get('where') or item.get('where') or item.get('file')
        path=base/entry if entry else None
        if path and not path.exists() and k.startswith('S'):
            path=base/'技能'/Path(item['file']).relative_to('源码')
        ok=bool(path and path.exists())
        state=item.get('state','本机模板') if ok else ('需本机配置' if k[0] in 'LOVF' else '需还原')
        rec=dict(key=k,title=item['zh'],name=item['name'],source=item.get('repo','本机'),state=state,path=str(path or ''),group=item['group'],**{field:item[field] for field in ('use','input','output','how','avoid','tags','parent','template','params','command','url','detail','origin','project') if item.get(field)})
        if item.get('runtime'):
            rec['runtime']=str(base/item['runtime'])
            if not (base/item['runtime']).exists():rec['state']='需配置运行环境'
        matches.append((rank,rec))
    matches.sort(key=lambda p:-p[0]);out=[r for _,r in matches[:args.limit or None]]
    if args.json:print(json.dumps(out,ensure_ascii=False,indent=1))
    else:
        for v in out:print('{key}  {title}  ·  {name}  ·  {state}\n    {use}。输入 {input} → 输出 {output}\n    {how}\n    {path}'.format(**v))
        print(f'显示 {len(out)} / {len(matches)} 条，根目录 {base}')
    if not out:sys.exit(1)
if __name__=='__main__':main()
