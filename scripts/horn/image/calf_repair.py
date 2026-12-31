"""Local Telea brush repair for an exported PNG with transparent cutouts."""
import torch, cv2, numpy as np
def repair(image,mask,radius=4):
    x=(image.detach().cpu().clamp(0,1).numpy()*255).round().astype('uint8')
    m=(mask.detach().cpu().numpy()>.5).astype('uint8')*255
    if m.ndim!=3 or x.ndim!=4 or x.shape[-1]!=3 or x.shape[1:3]!=m.shape[1:]:
        raise ValueError('请导出带有透明擦除区域的 RGBA PNG，或提供与原图等大的蒙版')
    if m.shape[0] not in (1,x.shape[0]):raise ValueError('图像和蒙版批次数不匹配')
    result=[]
    for i,frame in enumerate(x):
        a=m[min(i,m.shape[0]-1)]
        if a.all() or not a.any():raise ValueError('需要一部分透明、一部分不透明的区域')
        result.append(cv2.inpaint(frame,a,radius,cv2.INPAINT_TELEA))
    return torch.from_numpy(np.stack(result,axis=0)).float()/255
class LocalRepair:
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{'image':('IMAGE',),'mask':('MASK',),'radius':('INT',{'default':4,'min':1,'max':20})}}
    RETURN_TYPES=('IMAGE',)
    FUNCTION='apply'
    CATEGORY='SPBZ/Repair'
    def apply(self,image,mask,radius):return (repair(image,mask,radius),)
NODE_CLASS_MAPPINGS={'CalfLocalRepair':LocalRepair}
NODE_DISPLAY_NAME_MAPPINGS={'CalfLocalRepair':'本机局部修复 · 透明区域'}

def main():
    import argparse
    from pathlib import Path
    from PIL import Image
    p=argparse.ArgumentParser(description="使用透明区域标记要修复的位置，不联网")
    p.add_argument("source",type=Path)
    p.add_argument("target",type=Path)
    p.add_argument("--radius",type=int,choices=range(1,21),default=4)
    a=p.parse_args()
    if a.source.suffix.lower()!=".png" or a.target.suffix.lower()!=".png":p.error("输入和输出均使用 PNG")
    src=Image.open(a.source)
    if max(src.size)>8192:p.error("长边上限为 8192 像素")
    x=torch.from_numpy(np.array(src.convert("RGBA"))).float()[None]/255
    result=repair(x[:,:,:,:3],1-x[:,:,:,3],a.radius)
    with a.target.open("xb") as f:
        Image.fromarray((result[0].numpy()*255).round().astype("uint8")).save(f,"PNG")
if __name__=="__main__":main()
