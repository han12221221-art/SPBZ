"""Mix a local voice track and a local, licensed music track. Ends with the voice track."""
import argparse,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description='单声道人声居中，双声道背景音乐自动闪避')
p.add_argument('voice',type=Path)
p.add_argument('music',type=Path)
p.add_argument('-o','--output',required=True,type=Path)
p.add_argument('--bg-db',type=float,default=-14)
a=p.parse_args()
for path in (a.voice,a.music):
    if not path.is_file() or str(path).startswith(('\\\\','//')):p.error('请指定本地文件')
if a.output.suffix.lower()!='.wav' or a.output.exists():p.error('请指定新的 WAV 输出路径')
if not -60<=a.bg_db<=0:p.error('配乐增益应介于 -60 与 0 dB')
filters=(
'[0:a:0]aresample=48000,aformat=channel_layouts=mono,asplit=2[sc][m];'
'[m]pan=stereo|c0=c0|c1=c0[voice];'
f'[1:a:0]aresample=48000,aformat=channel_layouts=stereo,volume={a.bg_db}dB,apad[bg];'
'[bg][sc]sidechaincompress=threshold=0.025:ratio=4:attack=12:release=260:makeup=1[soft];'
'[voice][soft]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=false:latency=true[mixed]')
cmd=['ffmpeg','-nostdin','-v','error','-n']
for path in (a.voice,a.music):cmd+=['-protocol_whitelist','file,pipe','-i',str(path.resolve())]
subprocess.run(cmd+['-filter_complex',filters,'-map','[mixed]','-ar','48000','-c:a','pcm_s24le',str(a.output.resolve())],check=True)
