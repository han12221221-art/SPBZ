"""SPBZ local voice tools. For online Yunxi use the separate edge-tts command."""
from pathlib import Path
import argparse, json, os, subprocess, sys, wave
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('NUMBA_CACHE_DIR',str(ROOT/'numba-cache'))
import numpy as np

def read(path,rate=16000):
    if not path.is_file() or str(path).startswith(('\\\\','//')):
        raise ValueError('请提供本地音频文件')
    cmd=['ffmpeg','-nostdin','-v','error','-protocol_whitelist','file,pipe','-i',str(path.resolve()),'-map','0:a:0','-ac','1','-ar',str(rate),'-f','f32le','pipe:1']
    return np.frombuffer(subprocess.check_output(cmd),dtype='<f4').copy()

def write(path,x,rate):
    x=np.asarray(x,dtype=np.float32)
    if x.size<1 or not np.isfinite(x).all() or not np.any(x):raise ValueError('音频为空或不合法')
    peak=float(np.max(abs(x)))
    if peak>0.99:x*=0.99/peak
    with path.open('xb') as f, wave.open(f,'wb') as out:
        out.setparams((1,2,int(rate),0,'NONE','not compressed'))
        out.writeframes(np.round(x*32767).astype('<i2').tobytes())
    print(json.dumps(dict(rate=rate,duration=round(len(x)/rate,3),peak=round(float(abs(x).max()),4))))

def tts(a):
    import sherpa_onnx as s
    text=(a.text or a.script.read_text('utf-8-sig')).strip()
    if not text or not .6<=a.speed<=1.8:raise ValueError('请提供有效文案，语速范围 0.6 到 1.8')
    old=Path.cwd()
    try:
        os.chdir(ROOT/'models/vits-melo-tts-zh_en')
        v=s.OfflineTtsVitsModelConfig(model='model.onnx',lexicon='lexicon.txt',tokens='tokens.txt')
        rules=','.join(i for i in ['phone.fst','date.fst','number.fst','new_heteronym.fst'] if Path(i).is_file())
        cfg=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=v,num_threads=3,provider='cpu'),rule_fsts=rules,max_num_sentences=1)
        if not cfg.validate():raise ValueError('离线模型配置错误')
        y=s.OfflineTts(cfg).generate(text,sid=0,speed=a.speed)
    finally:os.chdir(old)
    write(a.output,y.samples,y.sample_rate)

def detect(a):
    import sherpa_onnx as s
    x=read(a.input)
    cfg=s.VadModelConfig()
    cfg.silero_vad.model=str(ROOT/'models/silero_vad.onnx')
    cfg.silero_vad.min_silence_duration=.35
    cfg.silero_vad.min_speech_duration=.18
    if not cfg.validate():raise ValueError('检测模型配置错误')
    det=s.VoiceActivityDetector(cfg)
    spans=[]
    def drain():
        while not det.empty():
            seg=det.front
            spans.append(dict(start=round(seg.start/16000,3),end=round(min(len(x),seg.start+len(seg.samples))/16000,3)))
            det.pop()
    for n in range(0,len(x),512):
        det.accept_waveform(x[n:n+512])
        drain()
    det.flush()
    drain()
    return dict(seconds=round(len(x)/16000,3),speech=spans)

def voice(a):
    from pedalboard import Pedalboard,HighpassFilter,Compressor,Limiter
    board=Pedalboard([HighpassFilter(cutoff_frequency_hz=70),Compressor(threshold_db=-18,ratio=2,attack_ms=15,release_ms=130),Limiter(threshold_db=-1.5)])
    x=read(a.input,48000)
    # Keep the whole tail of the limiter and restore original clip duration.
    y=board(np.pad(x,(0,4800)),48000)
    write(a.output,y[:len(x)],48000)

def beats(a):
    import librosa
    x=read(a.input,22050)
    bpm,ts=librosa.beat.beat_track(y=x,sr=22050,units='time')
    return dict(bpm=round(float(np.asarray(bpm).reshape(-1)[0]),2),seconds=[round(float(t),3) for t in ts])

def main():
    parser=argparse.ArgumentParser(description='SPBZ 本地配音 | 短片音轨处理')
    sub=parser.add_subparsers(dest='task',required=True)
    p=sub.add_parser('tts',help='中文单女声离线合成，输出单声道 WAV')
    f=p.add_mutually_exclusive_group(required=True)
    f.add_argument('--text')
    f.add_argument('--script',type=Path,help='UTF-8 文案文件')
    p.add_argument('--speed',type=float,default=1.)
    p.add_argument('-o','--output',required=True,type=Path)
    for c,msg in [('vad','检测语音段，输出时间表 JSON'),('voice','高通、轻压缩与限幅，输出单声道 WAV'),('beats','估算拍速与拍点，输出时间表 JSON')]:
        p=sub.add_parser(c,help=msg)
        p.add_argument('input',type=Path)
        p.add_argument('-o','--output',required=True,type=Path)
    a=parser.parse_args()
    ext='.wav' if a.task in ('tts','voice') else '.json'
    if a.output.suffix.lower()!=ext:parser.error('输出扩展名应为 '+ext)
    if a.output.exists():parser.error('输出已存在，请改用新文件名')
    result={'tts':tts,'vad':detect,'voice':voice,'beats':beats}[a.task](a)
    if result is not None:
        with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
        print(json.dumps(result,ensure_ascii=False)[:300])
if __name__=='__main__':main()
