# 牛角上的问号 · 声音工具

在已配置的声音目录中打开 PowerShell。脚本默认使用 CPU，本地模型离线运行，无需原始录音。示例对白、轻琴旋律和林间拟音均为本次自写。成片保留 AI 合成配音标识。

## 先听两段母女问答

| 本地试听 | 适用情境 | 试声组合 |
|---|---|---|
| `demo/soft/试听.mp3` | 想让孩子问完后留出思考时间 | Vivian 提问，Lingyu 回答，约 10.00 秒 |
| `demo/scene/试听.mp3` | 需要轻快的短镜头和靠近耳边的提问 | Xiaoyu 提问，Yuewen 回答，约 8.89 秒 |

两版都使用同一对台词。不同模型的停顿、音高和咬字不同，请先听完整问答，再决定是否换其中一句。公开仓库只保留脚本和复现信息，不包含音频、运行环境或权重。

## 替换某一句

以下各命令均新建文件。如果已有同名文件，请换一个输出名。一次只试一条短句，数字和单位建议写出读法。

```powershell
$py = '.\venv\Scripts\python.exe'
$question = '妈妈，树叶也会说话吗？'
$answer = '别急，咱们停一停，听听树叶在说什么。'
& $py -B -X utf8 publish/voice.py qwen --voice Vivian --text $question -o 提问.wav
& $py -B -X utf8 publish/voice.py nano --voice Lingyu --text $answer -o 妈妈.wav
& $py -B -X utf8 publish/voice.py kokoro --voice K025 --text $answer -o 慢读.wav
& $py -B -X utf8 publish/voice.py design --seed 37 --style '成年女性，用普通话轻轻回答，像在孩子耳边说话，尾音自然落下。' --text $answer -o 试声.wav
```

- `nano` 走 ONNX Runtime 的 CPU 后端。可选 Xiaoyu、Lingyu、Yuewen、Junhao、Zhiming、Weiguo。这里仅接入内置普通话音色。
- `qwen` 复用 SPBZ P51 源码和 0.6B CustomVoice 模型。对比 Serena、Vivian，0.6B 模型没有启用任意风格指令。
- `kokoro` 复用 SPBZ 已有的 voice-lab 与离线音色，本次试声速度为 0.96 倍。
- `design` 使用 MOSS-VoiceGenerator 的文字描述设计新音色。CPU 推理较慢，模型和编解码器同时占用内存。固定种子有助于复核，跨句音色仍要复听。
- V11 晓晓、V12 晓伊沿用 SPBZ 中的在线音色。本轮仅离线复核已有试听的解码与程序版本。后续启用在线服务前，确认服务条款及台词是否允许提交。请勿把原始录音或私人素材交给在线服务。

## 制作剪映可用的音轨和字幕

```powershell
& $py -B -X utf8 publish/soundstage.py --first 提问.wav --second 妈妈.wav --question $question --answer $answer --out 新对白
& $py -B -X utf8 publish/voice.py align --audio 新对白/05_干声.wav --text "$question$answer" -o 新对白/words.json
& $py -B -X utf8 publish/soundstage.py --out 新对白 --words 新对白/words.json
& $py -B -X utf8 publish/check_audio.py --scene 新对白
```

1. 导入 01 提问、02 妈妈、03 轻琴、04 脚步与树叶，四条 WAV 从同一零点开始。它们均为 48 kHz、24 位、立体声。
2. 05 是对白干声，06 是成品混音。只需要快速试听时，可直接播放 MP3 或 06。避免把合并轨与分轨叠放。
3. 根据剪辑需要选一份 UTF-8 BOM 字幕。按句版沿用两个角色的声轨边界，逐字对齐版使用字词时点按中文标点切成短行。换台词后须重新对齐。
4. Qwen3-ForcedAligner 需要与音频一致的文本，不会判断是否说错、识别角色、生成口型。脚本限制 0.5 至 180 秒。过长的字幕先按停顿切句。
5. 检查脚本需要 FFmpeg。它核对音轨相加结果、时长、峰值、完整解码及字幕正文与边界。实际剪映导入、咬字、轻声和镜头同步需另行复核。

## 运行条件与来源

本地结构为 `publish/`、`venv/`、`deps/`、`models/`、`demo/` 并列。若 SPBZ 不在专题的上级目录，请把环境变量 `SPBZ_ROOT` 设为本机 SPBZ 根目录。公开脚本不会下载依赖或权重，不会自动安装任何程序。使用另一台电脑时，需按下表准备资源。

| 模块 | 官方来源和固定版本 | 本地位置 |
|---|---|---|
| Nano | [OpenMOSS/MOSS-TTS-Nano](https://github.com/OpenMOSS/MOSS-TTS-Nano/tree/dc75ef90620157bc73cd2950614c79b4eba3ee01) · [100M ONNX](https://modelscope.cn/models/OpenMOSS/MOSS-TTS-Nano-100M-ONNX) · [编解码器](https://modelscope.cn/models/OpenMOSS/MOSS-Audio-Tokenizer-Nano-ONNX) | `deps/MOSS-TTS-Nano`、`models/MOSS-TTS-Nano-100M-ONNX`、`models/MOSS-Audio-Tokenizer-Nano-ONNX` |
| 设计音色 | [OpenMOSS/MOSS-TTS](https://github.com/OpenMOSS/MOSS-TTS/tree/6d24d68d3cb785c9ce8b627e18e1ae83c162c7f0) · [VoiceGenerator](https://modelscope.cn/models/OpenMOSS/MOSS-VoiceGenerator) · [编解码器](https://modelscope.cn/models/OpenMOSS/MOSS-Audio-Tokenizer) | `models/MOSS-VoiceGenerator`、`models/MOSS-Audio-Tokenizer` |
| 逐字对齐 | [QwenLM/Qwen3-ASR](https://github.com/QwenLM/Qwen3-ASR/tree/7c6daf77a2421100f5fb066495372c00129d39ff) · [ForcedAligner](https://modelscope.cn/models/Qwen/Qwen3-ForcedAligner-0.6B) | `deps/Qwen3-ASR`、`models/Qwen3-ForcedAligner-0.6B` |
| 预设音色 | [P51 已有源码](https://github.com/QwenLM/Qwen3-TTS/tree/022e286b98fbec7e1e916cb940cdf532cd9f488e) · [CustomVoice](https://modelscope.cn/models/Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice) | SPBZ 内的 P51 源码、`models/Qwen3-TTS-12Hz-0.6B-CustomVoice` |
| 既有工具 | [Kokoro v1.1 中文 int8](https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models) · [edge-tts](https://github.com/rany2/edge-tts) | 沿用 SPBZ 的 voice-lab 和 py |

表内四个上游项目的代码及对应模型卡标注 Apache-2.0。Kokoro 原模型卡同样标注 Apache-2.0。edge-tts 7.4.3 客户端包标注 LGPL-3.0-only 与 MIT，在线服务条款和音色许可另计。不要将软件许可理解为真人授权。

- 本机基础环境为 Python 3.12、PyTorch 与 torchaudio 2.9.1 CPU、Transformers 4.57.6、Accelerate 1.12.0、NumPy 2.1.0、SciPy 1.16.2、ONNX Runtime 1.23.2、SentencePiece 0.2.1、SoundFile 0.13.1。P51 进程在 `deps/ttsdep` 单独加载 Transformers 4.57.3，VoiceGenerator 在 `deps/tf5` 加载 Transformers 5.0.0。各子命令以独立进程运行。
- `source-lock.json` 保存模型仓库名、各文件来源版本和 SHA-256。使用本地模型目录时，不要执行下载包中的安装脚本。VoiceGenerator 的 Transformers 加载器会运行上游 Python 代码，因此调用前核验本地源码摘要，且强制关闭模型仓库网络访问。更换版本时先审查代码及模型。
- Windows 中文路径兼容处理仅限声音目录中新下载的依赖。在 Nano 的 `onnx_tts_runtime.py` 中由 Python 读分词器字节，并延后导入仅参考音频所需的 torch 和 torchaudio。对齐器仅在进入日文处理时导入 nagisa，本工具只使用中文。P51 所需的 SoX Python 包使用官方 1.5.0 源码，关闭导入时调用外部可执行文件的探测，本工具的 12 Hz 路径不调用 SoX 命令。
- 运行 `& $py -B -X utf8 publish/check_audio.py --models` 可完整复核模型摘要。大文件读取需要一些时间。

## 在另一台 Windows 电脑准备兼容环境

先保留官方发行包中的许可、署名和源目录结构。GitHub 源码请用表中固定提交的源码 ZIP，解压到相应目录。解压包根目录省去提交后缀，保留文件原始换行。SoX 只需从 [PyPI 官方包](https://pypi.org/project/sox/1.5.0/#files) 解出 `sox-1.5.0/sox` 和 LICENSE，放在 `deps` 中。原压缩包 SHA-256 为 `12c7be5bb1f548d891fe11e82c08cf5f1a1d74e225298f60082e5aeb2469ada0`。不需要运行安装脚本。

`source-lock.json` 中的每项模型文件可从 `https://www.modelscope.cn/models/{仓库名}/resolve/{revision}/{path}` 获取，按相对路径放到表中的模型目录。检查摘要后再运行模型。首次配置可用安装好 Python 3.12 和 uv 的 PowerShell。以下安装命令需要联网，已有相同环境时跳过。

```powershell
$env:UV_CACHE_DIR = "$PWD\cache\uv"
$env:TEMP = "$PWD\tmp"
$env:TMP = "$PWD\tmp"
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null
uv venv --python python --no-project --no-managed-python venv
$py = '.\venv\Scripts\python.exe'
uv pip install --python $py --no-build --torch-backend cpu torch==2.9.1 torchaudio==2.9.1 numpy==2.1.0 onnxruntime==1.23.2 transformers==4.57.6 accelerate==1.12.0 sentencepiece==0.2.1 scipy==1.16.2 librosa==0.11.0 soundfile==0.13.1 einops==0.8.1 safetensors==0.6.2 tiktoken==0.12.0 setuptools==80.10.2 pytz
uv pip install --python $py --no-build --target deps/ttsdep --no-deps transformers==4.57.3
uv pip install --python $py --no-build --target deps/tf5 --no-deps transformers==5.0.0 huggingface_hub==1.4.1 typer-slim==0.21.1 httpx==0.29.0 httpcore anyio h11 sniffio click shellingham rich markdown-it-py mdurl pygments
& $py -B -X utf8 publish/prepare_local.py
& $py -B -X utf8 publish/prepare_local.py --apply
& $py -B -X utf8 publish/check_audio.py --models
```

`prepare_local.py` 默认仅检查。加上 `--apply` 后仅更新三份版本和摘要完全匹配的独立副本。不同摘要、链接文件或已被修改的源代码均不会直接替换。现有 SPBZ 代码、音色和主环境不在其修改范围内。
