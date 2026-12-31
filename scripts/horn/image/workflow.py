"""仅生成 ComfyUI 的 API 工作流 JSON，不联网、不运行服务。"""
from pathlib import Path
import argparse,json
def node(kind,**kw):return {'class_type':kind,'inputs':kw}
def graph(prompt='A single small brown cow in profile standing beside a quiet meadow. The cow shifts its weight, gently turns its head towards us and flicks its ears. Bright afternoon sun touches the grass. Realistic smooth subtle movement. The camera is stationary.'):
 return {
 '1':node('LoadImage',image='Calf.png'),
 '2':node('VAELoader',vae_name='wan2.2_vae.safetensors'),
 '3':node('Wan22ImageToVideoLatent',vae=['2',0],width=640,height=352,length=33,batch_size=1,start_image=['1',0]),
 '4':node('UNETLoader',unet_name='wan2.2_ti2v_5B_fp16.safetensors',weight_dtype='default'),
 '5':node('ModelSamplingSD3',model=['4',0],shift=8.0),
 '6':node('CLIPLoader',clip_name='umt5_xxl_fp8_e4m3fn_scaled.safetensors',type='wan',device='cpu'),
 '7':node('CLIPTextEncode',clip=['6',0],text=prompt),
 '8':node('CLIPTextEncode',clip=['6',0],text='extra limbs, deformed horns, blur, camera shake, duplicate, text, watermark'),
 '9':node('KSampler',model=['5',0],seed=73541,steps=20,cfg=5.0,sampler_name='uni_pc',scheduler='simple',positive=['7',0],negative=['8',0],latent_image=['3',0],denoise=1.0),
 '10':node('VAEDecode',samples=['9',0],vae=['2',0]),
 '11':node('VHS_VideoCombine',images=['10',0],frame_rate=24,loop_count=0,filename_prefix='Wan_preview',format='video/h264-mp4',pingpong=False,save_output=True,pix_fmt='yuv420p',crf=18,save_metadata=False,trim_to_audio=False)}

def plan(kind):
    if kind=="wan":return graph()
    if kind=="repair":
        return {"1":node("LoadImage",image="scratch.png"),
                "2":node("CalfLocalRepair",image=["1",0],mask=["1",1],radius=4),
                "3":node("SaveImage",images=["2",0],filename_prefix="repair")}
    return {"1":node("VHS_LoadVideo",video="CalfDemo.mp4",force_rate=0,custom_width=0,custom_height=0,frame_load_cap=33,skip_first_frames=0,select_every_nth=1,format="None"),
            "2":node("VHS_VideoCombine",images=["1",0],frame_rate=24,loop_count=0,filename_prefix="VHS_calf",format="video/h264-mp4",pingpong=False,save_output=True,pix_fmt="yuv420p",crf=18,save_metadata=False,trim_to_audio=False)}
if __name__=="__main__":
    p=argparse.ArgumentParser(description="输出纯文本工作流，不发送请求")
    p.add_argument("kind",choices=["repair","video","wan"])
    p.add_argument("output",type=Path)
    a=p.parse_args()
    with a.output.open("x",encoding="utf8") as f:json.dump(plan(a.kind),f,indent=2)
