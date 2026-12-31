"""使用本地已有 WanGP 的独立工具模块。没有自动安装或下载步骤。"""
from pathlib import Path
import argparse,sys
import numpy as np
from PIL import Image,ImageDraw
def run():
    p=argparse.ArgumentParser(description='WanGP 本机工具，分离多色遮罩并换算合法帧数')
    p.add_argument('image',nargs='?',type=Path)
    p.add_argument('--frames',type=int,default=16)
    p.add_argument("--wangp",required=True,type=Path,help="已核验的 WanGP 源代码目录")
    p.add_argument("--out",required=True,type=Path,help="一个尚不存在的新目录")
    a=p.parse_args()
    if not (a.wangp/"shared/utils/object_masks.py").is_file():p.error("请指定本机 WanGP 根目录")
    sys.path.insert(0,str(a.wangp.resolve()))
    from shared.utils.object_masks import split_mask,INSTANCE_COLORS
    from shared.utils.frame_scheduler import normalize_frame_count
    folder=a.out
    folder.mkdir(parents=True,exist_ok=False)
    if a.image:
        if str(a.image).startswith(('\\\\','//')) or a.image.suffix.lower()!='.png' or not a.image.is_file():p.error('请使用本机 PNG')
        x=Image.open(a.image)
        if max(x.size)>4096:p.error('请将长边控制在 4096 像素以内')
    else:
        x=Image.new('RGB',(512,384),'black')
        d=ImageDraw.Draw(x)
        d.ellipse((80,80,335,320),fill=(255,0,0))
        d.rectangle((361,140,470,316),fill=(0,0,255))
        x.save(folder/'instances.png')
    masks=split_mask(x,x.size,INSTANCE_COLORS)
    if not a.image:
        assert len(masks)==2 and not (masks[0]&masks[1]).any()
        assert np.array_equal(masks[0]|masks[1],np.asarray(x).any(axis=2))
    for i,m in enumerate(masks,1):
        Image.fromarray(m.astype('uint8')*255).save(folder/f'mask_{i:02d}.png')
    frames=normalize_frame_count(a.frames,5,4)
    print('原生 WanGP 工具拆分完成，共',len(masks),'层。按 4n+1 对齐为',frames,'帧。')
    print(folder.name)
if __name__=='__main__':run()
