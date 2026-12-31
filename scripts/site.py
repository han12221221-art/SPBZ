from pathlib import Path
import json
base=Path(__file__).resolve().parents[1]
def insert(file):
    obj=json.loads((base/'清单'/file).read_text('utf-8-sig'))
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
page=(base/'scripts/portal.html').read_text('utf8')
page=page.replace('/*CODE*/',(base/'scripts/portal.js').read_text('utf8')).replace('/*CARDS*/',insert('cards.json')).replace('/*MIXES*/',insert('scenes.json'))
(base/'视频包装.html').write_text(page,encoding='utf8',newline='\n')
