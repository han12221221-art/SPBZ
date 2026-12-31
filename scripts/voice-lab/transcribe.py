"""Use SPBZ's runtime py/Scripts/python.exe and local faster-whisper model."""
import argparse,os,subprocess
from pathlib import Path
os.environ['HF_HUB_OFFLINE']='1'
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
import numpy as np
from faster_whisper import WhisperModel

def srt(t):
    m,ms=divmod(round(t*1000),1000)
    h,sec=divmod(m,3600)
    minute,sec=divmod(sec,60)
    return f'{h:02}:{minute:02}:{sec:02},{ms:03}'

p=argparse.ArgumentParser(description='本机中文转写，生成待校对 SRT')
p.add_argument('input',type=Path)
p.add_argument('-o','--output',type=Path,required=True)
a=p.parse_args()
if not a.input.is_file() or str(a.input).startswith(('\\\\','//')):p.error('请提供本地媒体')
if a.output.exists() or a.output.suffix.lower()!='.srt':p.error('请提供尚不存在的 SRT 输出路径')
cmd=['ffmpeg','-v','error','-nostdin','-protocol_whitelist','file,pipe','-i',str(a.input.resolve()),'-map','0:a:0','-ac','1','-ar','16000','-f','f32le','pipe:1']
x=np.frombuffer(subprocess.check_output(cmd),dtype='<f4').copy()
w=WhisperModel(str(Path(__file__).resolve().parent.parent/'models/faster-whisper-base'),device='cpu',compute_type='int8',cpu_threads=3,local_files_only=True)
items,opts=w.transcribe(x,language='zh',beam_size=3,vad_filter=False)
rows=[]
prev=0
for seg in items:
    start=max(prev,seg.start)
    end=min(seg.end,len(x)/16000)
    if end-start<.001 or not seg.text.strip():continue
    rows.append(f'{len(rows)+1}\n{srt(start)} --> {srt(end)}\n{seg.text.strip()}\n\n')
    prev=end
if not rows:raise RuntimeError('未识别语音')
with a.output.open('x',encoding='utf8') as f:f.writelines(rows)
print(f'{len(rows)} 段字幕，需逐句校对。')
