"""仅使用本地 SAM 2.1 Tiny 权重，校验 SHA256。"""
import argparse,hashlib,sys,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
def sample(folder):
    x=Image.new('RGB',(512,384),'#eaf8f9')
    d=ImageDraw.Draw(x)
    d.ellipse((82,81,325,318),fill='#da4036')
    d.ellipse((127,111,159,151),fill='#ffd8ab')
    d.ellipse((197,30,285,86),fill='#659c2a')
    d.rounded_rectangle((193,45,208,93),6,fill='#7d5129')
    d.rounded_rectangle((360,143,469,315),9,fill='#1065a6')
    x.save(folder/'apple.png')
    return x
def run():
    p=argparse.ArgumentParser(description='使用 SAM 2.1 通过矩形框提取主体，生成透明背景 PNG。未指定图片时生成并测试示意图。')
    p.add_argument('--image',type=Path)
    p.add_argument('--box',nargs=4,type=int,metavar=('LEFT','TOP','RIGHT','BOTTOM'))
    p.add_argument("--sam2",type=Path,required=True,help="已核验的 SAM 2 根目录")
    p.add_argument("--weights",type=Path,required=True,help="官方 sam2.1_hiera_tiny.pt")
    p.add_argument("--out",type=Path,required=True,help="尚不存在的新目录")
    a=p.parse_args()
    if not (a.sam2/"sam2/build_sam.py").is_file():p.error("请指定 SAM 2 源代码目录")
    a.out.mkdir(parents=True,exist_ok=False)
    if a.image:
        if str(a.image).startswith(('\\\\','//')) or not a.image.is_file():p.error('请选择本机图片')
        if not a.box:p.error('请指定 --box 左 上 右 下')
        x=Image.open(a.image).convert('RGB')
    else:x=sample(a.out)
    box=a.box or [69,20,336,327]
    l,t,r,b=box
    if not 0<=l<r<=x.width or not 0<=t<b<=x.height:p.error('矩形超出原图或没有面积')
    f=a.weights
    if not f.exists() or hashlib.file_digest(f.open('rb'),'sha256').hexdigest()!='7402e0d864fa82708a20fbd15bc84245c2f26dff0eb43a4b5b93452deb34be69':
        raise RuntimeError('模型文件缺失或校验失败，已停止')
    sys.path.insert(0,str(a.sam2.resolve()))
    import torch
    from sam2.build_sam import build_sam2
    from sam2.sam2_image_predictor import SAM2ImagePredictor
    device='cuda' if torch.cuda.is_available() else 'cpu'
    model=build_sam2('configs/sam2.1/sam2.1_hiera_t.yaml',str(f), device=device,apply_postprocessing=False)
    with torch.inference_mode():
        predictor=SAM2ImagePredictor(model)
        predictor.set_image(np.array(x))
        masks,scores,_=predictor.predict(box=np.array(box),multimask_output=False)
    m=masks[0].astype(bool)
    result={'device':device,'score':float(scores[0]),'pixels':int(m.sum())}
    if not a.image:
        ref=(np.asarray(x)!=[234,248,249]).any(axis=2)
        ref[:,345:]=False
        result['IoU']=float((m & ref).sum()/(m | ref).sum())
    x.putalpha(Image.fromarray(m.astype('uint8')*255))
    q=a.out/'mask.png'
    with q.open('xb') as fout:x.save(fout,'PNG')
    q.with_suffix('.json').write_text(json.dumps(result),encoding='utf-8')
    print(q.name,result)
if __name__=='__main__':run()
