"""Validate pre-existing archives, local library paths, JS and Python render dependencies without sending media."""
from pathlib import Path
import subprocess,json,os,sys,hashlib,zipfile,shutil,collections,io,tempfile
from archive import BASE,sha
def load(name):return json.loads((BASE/'清单'/name).read_text('utf8'))
def audit():
    projects=load('projects.json');skills=load('skills.json')
    assert sorted(p['a'] for p in projects if 'a' in p)==list(range(1,21))
    assert sorted(p['b'] for p in projects if 'b' in p)==list(range(1,41))
    assert len(set(x['repo'].casefold() for x in projects))==len(projects)
    assert len(set(x['sha256'] for x in skills))==len(skills)
    expected=collections.defaultdict(dict)
    for s in skills:
        for a in [s]+s['copies']:expected[a['id']][a['path']]=s['sha256']
    ct=0
    for item in projects:
        pos=item['id'];folder=item['folder'];pack=BASE/'技能包'/(folder+'.zip')
        assert len(expected[pos])==item['paths']
        if item.get('pack'):
            assert sha(pack)==item['pack'],pack
            with zipfile.ZipFile(pack) as z:
                assert z.testzip() is None,pack
                for n,h in expected[pos].items():
                    assert hashlib.sha256(z.read(n)).hexdigest()==h,n
                    ct+=1
                    for f in ['技能','源码']:
                        if (BASE/f/folder).is_dir():assert sha(BASE/f/folder/n)==h,n
        zf=BASE/'源码包'/(folder+'.zip')
        if zf.exists():
            with zipfile.ZipFile(zf) as zz:
                assert zz.comment.decode()==item['commit']
                assert sorted([x.partition('/')[2] for x in zz.namelist() if x.split('/')[-1].lower()=='skill.md'])==sorted(item.get('source_skill_paths',list(expected[pos]))),pos
            if '--deep' in sys.argv:assert sha(zf)==item['sha256'],zf
    cards=load("cards.json")
    by={x["key"]:x for x in cards}
    assert len(cards)==len(by)
    for x in cards:
        assert all(x.get(k) for k in ["key","zh","name","use","input","output","how","avoid","tags"]),x["key"]
    for x in skills+projects:assert (x.get("key") or x["code"]) in by
    for m in load("scenes.json"):assert all(key in by for key in m["keys"])
    for field,n in [("course_no",170),("book_no",100)]:
        assert sorted(r[field] for r in projects if field in r)==list(range(1,n+1))
    print(f"Verified {len(projects)} pinned projects, {sum('pack' in p for p in projects)} skill bundles, {ct} paths, {len(skills)} unique documents.")
def run_tests():
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
    import numpy as np,cv2,moviepy,manim,edge_tts,faster_whisper
    print('Python OK',sys.version.split()[0],'Manim',manim.__version__,'MoviePy',moviepy.__version__,'OpenCV',cv2.__version__,'faster-whisper',faster_whisper.__version__)
    web=BASE/'运行环境/web'
    js="""const fs=require('fs'),z=require('node:assert'); const packages=Object.keys(require('./package.json').dependencies); for(const n of packages)z(fs.existsSync('node_modules/'+n+'/package.json'),n);
const THREE=require('three'); const mesh=new THREE.Mesh(new THREE.CylinderGeometry(1,1,3), new THREE.MeshBasicMaterial()); const box=new THREE.Box3().setFromObject(mesh); z(box.max.y-box.min.y===3);const svg=require('echarts').init(null,null,{renderer:'svg',ssr:true,width:320,height:160});svg.setOption({series:[{type:'pie',data:[{value:4},{value:2}]}]});z(svg.renderToSVGString().includes('<svg'));svg.dispose();console.log('Node OK',packages.length,'packages, Three.js cylinder, ECharts SVG')"""
    subprocess.run(['node','-e',js],cwd=web,check=True)
    with tempfile.TemporaryDirectory(prefix='spbz-') as t:
        f=Path(t)/'test.mp4'
        with manim.tempconfig(dict(media_dir=t,verbosity='ERROR',quality='low_quality',pixel_width=360,pixel_height=640,frame_rate=15,write_to_movie=False,save_last_frame=False)):
            label=manim.Text('视频包装 24 米',font='Microsoft YaHei',font_size=28)
            assert label.width>0
        def run(args):return subprocess.run(args,capture_output=True,check=True).stdout
        run(['ffmpeg','-nostdin','-loglevel','error','-f','lavfi','-i','testsrc2=size=360x640:rate=15:duration=1','-an','-c:v','libx264','-pix_fmt','yuv420p',str(f)])
        meta=json.loads(run(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams'][0]
        assert (meta['codec_name'],meta['width'],meta['height'],int(meta['nb_frames']))==('h264',360,640,15)
        cap=cv2.VideoCapture(str(f))
        assert cap.read()[0];cap.release()
        with moviepy.VideoFileClip(str(f),audio=False) as clip:assert clip.get_frame(0.4).shape==(640,360,3)
        print('Manim Chinese layout, H.264 encode, FFprobe, OpenCV and MoviePy decoding: OK')
if __name__=='__main__':
    audit()
    if '--runtime' in sys.argv:run_tests()
