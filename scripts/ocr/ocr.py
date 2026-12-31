"""SPBZ local Tesseract runner. Only child processes receive the private tool path."""
from pathlib import Path
import argparse, os, subprocess
ROOT=Path(__file__).resolve().parent
BIN=ROOT/'engine'
ap=argparse.ArgumentParser(description='中英图片转文本及扫描 PDF 文字层')
ap.add_argument('input',type=Path)
ap.add_argument('-o','--output',required=True,type=Path)
ap.add_argument('-l','--lang',choices=['chi_sim','eng','chi_sim+eng'],default='chi_sim+eng')
args=ap.parse_args()
if not args.input.is_file():ap.error('输入文件不存在')
if args.output.exists():ap.error('请使用新输出文件名')
env=os.environ.copy()
env.update(PATH=str(BIN)+os.pathsep+env.get('PATH',''),TESSDATA_PREFIX='tessdata',OMP_THREAD_LIMIT='2',TEMP=str(ROOT),TMP=str(ROOT),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
if args.input.suffix.lower()=='.pdf':
    if args.output.suffix.lower()!='.pdf':ap.error('扫描件需输出 PDF')
    exe=ROOT.parent/'studio-py/Scripts/ocrmypdf.exe'
    subprocess.run([str(exe),'--output-type','pdf','--pdf-renderer','sandwich','--optimize','0','--jobs','1','-l',args.lang,str(args.input.resolve()),str(args.output.resolve())],cwd=str(BIN),env=env,check=True)
else:
    if args.output.suffix.lower()!='.txt':ap.error('图片需输出 TXT')
    data=subprocess.check_output([str(BIN/'tesseract.exe'),str(args.input.resolve()),'stdout','-l',args.lang,'--psm','6'],cwd=str(BIN),env=env)
    with args.output.open('xb') as f:f.write(data)
