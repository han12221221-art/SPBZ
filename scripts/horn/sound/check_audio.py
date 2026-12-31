"""Offline delivery checks for voice.py and soundstage.py."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import subprocess
from voice import HOME, check_local_code


def verify_models():
    source = Path(__file__).with_name('source-lock.json')
    lock = json.loads(source.read_text('utf8'))
    for path in ('models/MOSS-VoiceGenerator','models/MOSS-Audio-Tokenizer',
                 'deps/MOSS-TTS-Nano','deps/Qwen3-ASR'):
        check_local_code(path)
    for model, files in lock['models'].items():
        base = HOME / 'models' / model.split('/')[1]
        for f in files:
            p = base / f['path']
            if not p.resolve().is_relative_to(base.resolve()) or p.stat().st_size != f['size']:
                raise ValueError(str(p))
            with p.open('rb') as fp:
                if hashlib.file_digest(fp, 'sha256').hexdigest() != f['sha256'].lower():
                    raise ValueError('SHA-256 异常 '+str(p))
        print(model, len(files), 'files verified', flush=True)


def check_scene(root):
    import numpy as np
    import soundfile as sf
    stems = []
    for track in range(1,7):
        p, = root.glob(f'{track:02d}_*.wav')
        x, sr = sf.read(p, always_2d=True)
        assert sr == 48000 and x.shape[1] == 2 and sf.info(p).subtype == 'PCM_24'
        assert np.isfinite(x).all() and .0001 < np.max(abs(x)) < .995
        stems.append(x)
    total = len(stems[-1])/48000
    assert len({len(x) for x in stems}) == 1
    assert np.max(abs(stems[0] + stems[1] - stems[4])) < 1e-6
    assert np.max(abs(sum(stems[:4]) - stems[-1])) < 1e-6
    mp3 = root / '试听.mp3'
    data = subprocess.check_output(['ffmpeg','-nostdin','-xerror','-v','error','-i',str(mp3),
                                    '-ar','48000','-ac','2','-f','f32le','pipe:1'])
    audio = np.frombuffer(data, dtype='<f4')
    assert np.isfinite(audio).all() and 0 < np.max(abs(audio)) < 1
    assert abs(len(audio)/96000-total) < .05
    timeline = json.loads((root/'timeline.json').read_text('utf8'))
    valid = ''.join(part['text'] for part in timeline)
    def seconds(value):
        h,m,s,ms = [int(v) for v in re.split('[:,]',value)]
        return 3600*h+60*m+s+.001*ms
    lines={}
    for srt in ['剪映_按句.srt','剪映_逐字对齐.srt']:
        chunks=(root/srt).read_text('utf-8-sig').strip().split('\n\n')
        prev=0
        text=''
        for i,block in enumerate(chunks):
            key,span,phrase=block.splitlines()
            start,end=map(seconds,span.split(' --> '))
            assert int(key)==i+1 and prev<=start<end<=total
            prev=end
            text+=phrase
        assert text==valid
        lines[srt]=len(chunks)
    print(json.dumps(dict(scene=root.name,seconds=round(total,3),stems=6,sample_rate=48000,
                          wav_peak_dbfs=round(20*np.log10(np.max(abs(stems[-1]))),2),
                          mp3_peak_dbfs=round(float(20*np.log10(np.max(abs(audio)))),2),
                          subtitles=lines),ensure_ascii=False))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--models', action='store_true', help='逐个核对模型文件的 SHA-256')
    ap.add_argument('--scene', type=Path, action='append')
    args=ap.parse_args()
    if not args.models and not args.scene:
        ap.error('请指定 --models 或 --scene 目录')
    if args.models:
        verify_models()
    for scene in args.scene or []:
        check_scene(scene)
