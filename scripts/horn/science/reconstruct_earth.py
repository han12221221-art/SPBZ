"""Reconstruct today's coastlines for local review with GPlates' bundled rotation model.
The result is a teaching model. It does not recreate actual ancient shorelines.
See https://www.earthbyte.org/gplates-2-5-software-and-data-sets/ for credits and license notes.
"""
from pathlib import Path
import sys, argparse
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parent
sys.path.insert(0, str(root/'python'/'package'))
import pygplates
geo=root/'portable'/'gplates_2.5.0_win64'/'GeoData'/'FeatureCollections'
coast=geo/'Coastlines'/'Global_EarthByte_GPlates_PresentDay_Coastlines_Polyline.gpmlz'
rot=geo/'Rotations'/'Zahirovic_etal_2022_OptimisedMantleRef_and_NNRMantleRef.rot'
def model():
    parser=argparse.ArgumentParser()
    parser.add_argument('ma',nargs='*',default=[0,66],type=int)
    parser.add_argument('--output',type=Path,default=root/'preview')
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    feat=pygplates.FeatureCollection(str(coast))
    r=pygplates.RotationModel(str(rot))
    print('pyGPlates',pygplates.Version.get_imported_version(),'features',len(feat),flush=True)
    for ma in args.ma:
        if not 0<=ma<=200:
            raise ValueError('This preview is designed for the last 200 Ma.')
        objs=[]
        pygplates.reconstruct(feat,r,objs,ma,anchor_plate_id=0)
        if not objs:raise RuntimeError('No geometries reconstructed.')
        pic=Image.new('RGB',(3200,1600),'#102335')
        draw=ImageDraw.Draw(pic)
        for x in range(0,12):
            draw.line((x*3200/12,0,x*3200/12,1600),fill='#264053',width=1)
        for y in range(0,6):
            draw.line((0,y*1600/6,3200,y*1600/6),fill='#264053',width=1)
        lines=0
        for item in objs:
            points=item.get_reconstructed_geometry().to_lat_lon_array()
            line=[]
            for lat,lon in points:
                x=(180+float(lon))*3200/360
                y=(90-float(lat))*1600/180
                if line and abs(x-line[-1][0])>1600:
                    if len(line)>1:draw.line(line,fill='#74e0ed',width=3)
                    line=[]
                line.append((x,y))
            if len(line)>1:
                draw.line(line,fill='#74e0ed',width=3)
                lines+=1
        plate=pic.resize((1456,728),Image.Resampling.LANCZOS)
        pic=Image.new('RGB',(1600,800),'#102335')
        pic.paste(plate,(72,0))
        d=ImageDraw.Draw(pic)
        d.line((72,733,1528,733),fill='#264053')
        try:
            font=ImageFont.truetype('msyh.ttc',23)
            age='现代' if ma==0 else f'距今 {ma*100} 万年'
            title=f'{age}   |   现代岸线随板块回推的示意图，未还原当时的海岸线'
            d.text((72,751),title,fill='#ffd281',font=font)
        except OSError:
            title=f'{ma} Ma   |   Modern coastlines projected with the plate model'
            d.text((72,751),title,fill='#ffd281',font_size=22)
        d.text((1528,756),'EarthByte / Zahirovic et al. (2022)  |  GPlates 2.5',fill='#b1d1e4',font_size=18,anchor='ra')
        dst=args.output/f'coast-{ma}Ma.png'
        pic.save(dst)
        print(ma,len(objs),lines,dst.name,flush=True)
if __name__=='__main__':
    model()
