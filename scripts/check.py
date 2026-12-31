"""Validate pre-existing archives, local library paths, JS and Python render dependencies without sending media."""
from pathlib import Path, PureWindowsPath
import math
import re
import subprocess,json,os,sys,hashlib,zipfile,shutil,collections,io,tempfile
from archive import BASE,sha
def unique_fields(pairs):
    result = {}
    for field, value in pairs:
        if field in result:
            raise ValueError(f"Duplicate JSON field: {field}")
        result[field] = value
    return result


def load(name):
    return json.loads((BASE / "清单" / name).read_text("utf-8-sig"), object_pairs_hook=unique_fields)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def positive(value):
    return type(value) in (float, int) and math.isfinite(value) and value > 0


def catalog_index(cards, studio, waves, scenes):
    """Validate public metadata only. Private fonts, demos and models are optional."""
    require(isinstance(cards, list) and isinstance(studio, list), "Expected card arrays")
    all_cards = cards + studio
    index = {}
    for item in all_cards:
        require(isinstance(item, dict), "Invalid card")
        for field in ("key", "zh", "name", "group", "type", "state", "level", "use", "input", "output", "how", "avoid"):
            require(isinstance(item.get(field), str) and item[field].strip(), f"{item.get('key')}: missing {field}")
        key = item["key"]
        require(key not in index, f"Duplicate card key: {key}")
        require(re.fullmatch(r"[A-LN-Z][0-9]{2,4}", key), f"Invalid or reserved card key: {key}")
        require(item["level"] in {"tested", "guide", "source", "installed"}, f"{key}: unknown level")
        tags = item.get("tags")
        require(isinstance(tags, list) and tags and all(isinstance(x, str) and x.strip() for x in tags), f"{key}: invalid tags")
        index[key] = item

    fields = {
        "K": "model command runtime engine gender pitch pace variation demo repo license version",
        "A": "model command runtime engine gender pitch pace variation demo repo license version",
        "T": "family postscript script license license_file repo version",
        "C": "script demo",
        "R": "repo license url version",
    }
    for item in studio:
        key = item["key"]
        kind = key[0]
        require(kind in fields, f"{key}: unknown studio card kind")
        for field in ["file", "detail", *fields[kind].split()]:
            require(isinstance(item.get(field), str) and item[field].strip(), f"{key}: invalid {field}")
        for field in ("file", "demo", "engine", "script", "runtime", "license_file"):
            if field in item:
                path = PureWindowsPath(item[field])
                require(not path.anchor and ".." not in path.parts, f"{key}: expected relative {field}")
        require(type(item.get("audio")) is bool and item["audio"] == (kind in "KA"), f"{key}: audio flag")
        if kind in "KAC":
            require(positive(item.get("duration")), f"{key}: invalid duration")
        if kind in "KA":
            require(type(item.get("sid")) is int and key == f"{kind}{item['sid']:03}", f"{key}: speaker ID")
            require(positive(item.get("sampleRate")) and positive(item.get("pitchHz")), f"{key}: voice measurements")
        if kind == "T":
            require(type(item.get("weight")) is int and 1 <= item["weight"] <= 1000, f"{key}: weight")
        if kind == "C":
            require(item["file"].lower().endswith(".ass") and item["demo"].lower().endswith(".mp4"), f"{key}: expected ASS and MP4")
        if kind == "R":
            require(re.fullmatch("[0-9a-f]{40}", item.get("commit", "")), f"{key}: commit")
        for field in (["sha256", "modelSha256"] if kind in "KA" else ["sha256"] if kind in "TR" else []):
            require(re.fullmatch("[0-9a-f]{64}", item.get(field, "")), f"{key}: {field}")

    require(isinstance(waves, dict), "waves.json must be an object")
    expected = {r["key"] for r in studio if r["key"][0] in "KA"}
    expected.update(r["key"] for r in cards if r["key"] in ("V01", "V02", "V09", "V10", "V11", "V12"))
    require(set(waves) == expected, f"Waveform key mismatch: {sorted(set(waves) ^ expected)}")
    for key, data in waves.items():
        require(isinstance(data, dict) and set(data) == {"duration", "waves"}, f"{key}: waveform fields")
        require(positive(data["duration"]), f"{key}: waveform duration")
        samples = data["waves"]
        require(isinstance(samples, list) and len(samples) == 100, f"{key}: need 100 waveform samples")
        require(all(type(x) is int and 0 <= x <= 100 for x in samples) and any(samples), f"{key}: invalid waveform")
        if "duration" in index[key]:
            require(abs(index[key]["duration"] - data["duration"]) < 0.01, f"{key}: waveform timing mismatch")

    names = set()
    for i, scene in enumerate(scenes, 1):
        require(scene.get("name") and scene["name"] not in names, f"M{i:02}: missing or duplicate scene name")
        names.add(scene["name"])
        require(scene.get("keys") and all(k in index for k in scene["keys"]), f"M{i:02}: unknown scene card")
    return index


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
    studio, waves = load("studio.json"), load("waves.json")
    by = catalog_index(load("cards.json"), studio, waves, load("scenes.json"))
    for n, item in enumerate(load("horn.json"), 1):
        k = item["key"]
        require(k == f"N{n:03}" and k not in by, "Duplicate or unexpected skill key")
        require(item["file"] == "skills/" + item["name"] + "/SKILL.md", f"{k}: skill path")
        require((BASE/item["file"]).is_file() and "## 验收" in (BASE/item["file"]).read_text("utf8"), f"{k}: missing skill")
        by[k] = item
    require(n == 8, "Incomplete skill set")
    for src in load("horn-sources.json"):
        require(src["url"].startswith("https://") and src["version"] and src["license"], "Source missing metadata")
    for x in skills+projects:assert (x.get("key") or x["code"]) in by
    print(f"Verified {len(by)} public cards, including {len(studio)} studio entries and {len(waves)} waveforms.")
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
