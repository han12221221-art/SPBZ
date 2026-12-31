# 离线画面处理示例

目录只含独立编写的调用程序和说明。使用 Python 3.12 测试。运行前请准备可信的本地依赖、源码和有权使用的权重。示例目录名称可换成自己的路径。程序不会代为下载模型、授权登录或开启服务。

## 抠出道具

准备 PyTorch、torchvision、Pillow、NumPy 和 [SAM 2](https://github.com/facebookresearch/sam2) 所需的 Hydra、iopath 等依赖。测试代码对应提交 2b90b9f5ceec。模型选用 [SAM 2.1 Tiny](https://huggingface.co/facebook/sam2.1-hiera-tiny) 的 sam2.1_hiera_tiny.pt，程序在加载前校验文件哈希。省略图片时自动绘制苹果和干扰物，在新目录输出透明前景、掩膜统计和交并比。传入自己的图时同时指定矩形左、上、右、下四个像素坐标。

~~~text
python box_cutout.py --sam2 sam2 --weights sam2.1_hiera_tiny.pt --out apple-test
python box_cutout.py --sam2 sam2 --weights sam2.1_hiera_tiny.pt --out cutout --image prop.png --box 69 20 336 327
~~~

## 修补平涂区域的细小划痕

在画图软件把需要填补的区域擦成透明，保留其余背景不透明。导出 scratch.png 后使用 OpenCV Telea 修补。该方法会填补所有透明区域，适合小面积划痕。保留透明背景的角色图请单独准备修补区域。

~~~text
python calf_repair.py scratch.png fixed.png
~~~

调用依赖为 OpenCV、PyTorch、Pillow 和 NumPy。也可把 calf_repair.py 放到可信的 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 自定义节点目录。在 LoadImage 后接 CalfLocalRepair 节点的图像和蒙版两个输入，再接 SaveImage。

## 分离多色蒙版

需要 [WanGP](https://github.com/deepbeepmeep/WanGP) 源码、NumPy 和 Pillow。测试对应提交 2f8de1aa48df。未指定图片时自绘黑底红蓝两区，拆为两张蒙版，再检查互不重叠及覆盖完整性。可将自己的分色 PNG 作为位置参数。帧数示例按 4n+1 向上对齐。上游源码及使用条件请查看 WanGP Community License 2.0。

~~~text
python separate_masks.py --wangp WanGP --out layers --frames 16
~~~

## 生成本地工作流

只需 Python 标准库。输出为 ComfyUI 接口使用的节点字典，可供本机接口的 prompt 字段调用。准备相应的输入文件后再运行工作流。程序本身只写入新 JSON。

~~~text
python workflow.py repair repair.json
python workflow.py video video.json
python workflow.py wan wan.json
~~~

- repair 读取 scratch.png，需前述局部修复节点。
- video 读取 CalfDemo.mp4 并处理前 33 帧，需 [VideoHelperSuite](https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite) 和 FFmpeg。按每秒 24 帧输出无声样片。
- wan 使用 Calf.png、[Wan 2.2 TI2V 5B](https://huggingface.co/Comfy-Org/Wan-2.2) 的主模型、UMT5 文本编码器和 VAE。使用 CPU 文本编码与低显存模式。实测 640 × 352、33 帧，经完整解码与画面抽查。旧版超低分辨率样片存在彩色条纹，不沿用旧参数。仅验证短时预演。该示例未包含模型及第三方安装文件。

所有外部项目及权重沿用上游各自许可。
