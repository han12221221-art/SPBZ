"""Build the offline workbench. Private Overlay metadata and media are never embedded."""
from pathlib import Path
import json,gzip,base64,argparse
base=Path(__file__).resolve().parents[1]
def load(name):
    return json.loads((base/'清单'/name).read_text('utf-8-sig'))
def src(file):return (base/'scripts'/file).read_text('utf-8')
def legacy():
    def inline(name):return json.dumps(load(name),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
    return src('portal.html').replace('/*CODE*/',src('portal.js')).replace('/*CARDS*/',inline('cards.json')).replace('/*MIXES*/',inline('scenes.json'))
def workbench():
    data=load('cards.json')+load('studio.json')+load('horn.json')
    waves=load('waves.json')
    for row in data:row.update(waves.get(row['key'],{}))
    assert len({r['key'] for r in data})==len(data)
    assert all(r.get(k) for r in data for k in ('key','use','input','output','how','avoid'))
    raw=json.dumps([data,load('scenes.json')],ensure_ascii=False,separators=(',',':')).encode('utf-8')
    packed=base64.b64encode(gzip.compress(raw,compresslevel=9,mtime=0)).decode('ascii')
    img=base64.b64encode((base/'assets/studio-pump.jpg').read_bytes()).decode('ascii')
    css=src('workbench.css').replace('./assets/studio-pump.jpg','data:image/jpeg;base64,'+img)
    page=src('workbench.html').replace('/*CSS*/',css)
    page=page.replace('const baseCards=/*CARDS*/,scenes=/*MIXES*/;',f"const packed='{packed}';")
    code="""(async()=>{
const stream=new Blob([Uint8Array.from(atob(packed),s=>s.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'));
const [baseCards,scenes]=await new Response(stream).json();
"""+src('workbench.js')+"""
})().catch(e=>{ console.error(e); document.getElementById('stat').textContent='加载失败，请用新版 Edge 或 Chrome 打开，或点清单版';document.getElementById('details').textContent='工作台未能加载。请打开清单版。'+String(e) });"""
    return page.replace('/*CODE*/',code)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--preview',action='store_true',help='生成测试版，保留当前入口')
    ap.add_argument('--legacy',action='store_true',help='同时从保留的模板更新旧版')
    opt=ap.parse_args()
    name='工作台预检.html' if opt.preview else '视频包装.html'
    if opt.legacy or not (base/'视频包装·清单版.html').exists():
        (base/'视频包装·清单版.html').write_text(legacy(),encoding='utf-8',newline='\n')
    if not opt.preview:
        records=json.dumps([load('horn.json'),load('horn-sources.json')],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
        horn=src('horn/portal.html').replace('/*PUBLIC*/',records)
        (base/'牛角上的问号.html').write_text(horn,encoding='utf-8',newline='\n')
    out=base/name
    out.write_text(workbench(),encoding='utf-8',newline='\n')
    print(name,out.stat().st_size)
