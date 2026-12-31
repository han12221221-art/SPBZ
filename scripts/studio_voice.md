# 选用离线普通话音色

在 SPBZ 根目录运行。优先用 K 系列做正式旁白。A 系列文件较小，适合先试时长和分镜，其中有些音色发音含混，尤其需要复听设备名称。

| 编号 | 候选数 | 原生采样率 | 选择依据 |
|---|---:|---|---|
| K003–K057 | 55 | 24 kHz | Kokoro 中文女声 |
| K058–K102 | 45 | 24 kHz | Kokoro 中文男声 |
| A000–A173 | 174 | 8 kHz | AISHELL-3 中文女声 138 个、男声 36 个，按说话人编号排列 |

K 系列的 0–2 号是英语音色，未纳入这组普通话选项。各编号对应模型中的说话人位置，保留前导零。原有 MeloTTS 和在线音色仍按各自的卡片调用。

## 生成一条旁白

在 Windows PowerShell 中使用装好依赖的本地 Python。脚本从自身位置定位模型，保留已有输出，支持 WAV 和 MP3。

```powershell
$python = '.\运行环境\voice-lab\Scripts\python.exe'
& $python -B -X utf8 .\scripts\studio_voice.py --voice K003 --text "水泵已经停了，管道里为什么还会响？" -o .\提问.wav
& $python -B -X utf8 .\scripts\studio_voice.py --voice K058 --script .\文稿.txt --speed 1.05 -o .\演示.wav
& $python -B -X utf8 .\scripts\studio_voice.py --voice A000 --text "请看这三个步骤。" -o .\试音.mp3
```

用 UTF-8 保存长稿，按句子或段落分行，每句尽量不超过 120 个字符。语速倍率默认为 1，数值越大越快，默认使用两个 CPU 线程。选定音色后，先用完整句子试读，核对多音字、数字和单位，再按新音频校正字幕时间。成片保留 AI 合成配音标识。

## 在另一台电脑恢复

在仓库根目录打开 PowerShell。首次使用可用以下命令建立独立的 Python 3.12 环境并安装实测版本的依赖。安装依赖需要联网或自备离线 wheel。已有同名环境时跳过创建步骤。

```powershell
py -3.12 -m venv .\运行环境\voice-lab
$python = '.\运行环境\voice-lab\Scripts\python.exe'
& $python -m pip install sherpa-onnx==2.0.4 numpy==2.3.5 soundfile==0.14.0
```

### 有本地压缩包时

把原名的两份 `.tar.bz2` 放在同一目录。以下命令以仓库下的 `模型缓存` 文件夹为例，用实际路径替换。脚本默认离线，只校验和补齐模型文件。未传 `--cache` 时默认读取 `运行环境/voice-lab/cache/`。

```powershell
$python = '.\运行环境\voice-lab\Scripts\python.exe'
& $python -B -X utf8 .\scripts\studio_voice_restore.py --cache .\模型缓存
```

### 没有缓存时

显式加 `--download` 才会从 GitHub 官方发布页获取缺少的压缩包，两个包共约 170 MiB。先校验压缩包，再从允许清单提取模型、词典、规则及许可资料，并对每个文件单独校验。不会运行包内脚本。已有同名文件与预期内容不符时保留原件并停止，请先核对来源。

```powershell
& $python -B -X utf8 .\scripts\studio_voice_restore.py --download
```

### 生成试听

下面是三种独立用法。第一条仅生成两条指定试听，第二条补齐所有 274 个音色，第三条只补 K 系列。缺少模型时会先检查其本地缓存。可加 `--cache .\模型缓存` 指向自备安装包，或加 `--download` 允许下载。只生成缺少的 MP3，可中断后继续，不替换已有试听。模型合成有随机性，重新生成的时长和声调可能与原索引测量值略有不同。

```powershell
& $python -B -X utf8 .\scripts\studio_voice_restore.py --sample K003 A042
& $python -B -X utf8 .\scripts\studio_voice_restore.py --samples
& $python -B -X utf8 .\scripts\studio_voice_restore.py --pack K --samples
```

本地声音输出到 `本机配置/声音样例/`。刷新本地 `视频包装.html` 后按编号定位。如需旁白成片音轨，请用上文的 `studio_voice.py` 生成独立 WAV。

## 安装包与来源

可从 [GitHub 官方发布文件](https://github.com/k2-fsa/sherpa-onnx/releases/expanded_assets/tts-models) 获取对应版本。模型和试听留在个人电脑中。

- [Kokoro v1.1 中文 int8](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-int8-multi-lang-v1_1.tar.bz2) 约 140.27 MiB，主文件为 `kokoro-int8-multi-lang-v1_1/model.int8.onnx`。[原始模型与训练资料说明](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh/tree/01e7505bd6a7a2ac4975463114c3a7650a9f7218) 标注 Apache-2.0。编号按 [官方映射](https://github.com/k2-fsa/sherpa-onnx/pull/1942) 确认。[官方示例](https://k2-fsa.github.io/sherpa/onnx/tts/all/Chinese-English/kokoro-multi-lang-v1_1.html) 提供对应音色名称。
- [Icefall AISHELL-3](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-icefall-zh-aishell3.tar.bz2) 约 30.10 MiB，主文件为 `vits-icefall-zh-aishell3/model.onnx`。[原模型](https://huggingface.co/csukuangfj/icefall-tts-aishell3-vits-low-2024-04-06/tree/57345c004e13ed640e408c4c29ab56187b18f065/exp) 和 [训练语料](https://openslr.org/93) 标注 Apache-2.0。用模型自带的 speakers.txt 对照 [语料说话人标签](https://huggingface.co/datasets/shenyunhang/AISHELL-3/blob/main/spk-info.txt) 整理男声、女声分类。

| 核查对象 | SHA-256 |
|---|---|
| Kokoro 压缩包，与 GitHub 发布摘要一致 | `6ea79a9e7384721688b715d0fd4075a057559ca98e82b17760ead993918c777c` |
| AISHELL-3 压缩包，本次实测 | `ab468db3a3308cdd861495e0db2f25d79418a0c00639f74944c7cdf5dd8c6ec1` |
| AISHELL-3 模型文件，与原始 ONNX 摘要一致 | `5511d651b7840c0a93a6bbfd4afd070a2c7f39ca1ec3ff2ecd73191519bbb852` |

## 试听数据的含义

统一试听文稿为“水泵已经停了，管道里为什么还会响？我们把阀门打开看一看。”每条使用默认语速，本地索引指向 `本机配置/声音样例/编号.mp3`。可用文件名直接查找。每个样本都单独核对 MP3 格式、单声道、采样率、完整解码、时长与非静音。朗读效果仍要靠试听和实际文稿确认。

- **节奏**按解码后的同句时长分组。少于 5.6 秒为明快，达到 7 秒为舒缓，其余为适中。
- **音高**取本句有声帧的基频中位数。男声低于 130 Hz 或高于 155 Hz、女声低于 205 Hz 或高于 235 Hz 分别标为偏低或偏高，其余为中等。
- **语调变化**按有声帧基频第 15 到第 85 百分位的间距估算。低于 4 个半音为平稳，达到 7 个半音为起伏明显，其余为起伏适中。
- **用途**由节奏和语调变化推荐。以上阈值只方便比较本批样音，换文稿后可能不同。男声和女声分类依据模型或语料标签，未用音高推断。

生产环境建议留存未压缩 WAV 作为混音母带，预览使用 MP3。提高采样率无法恢复低采样率音源缺失的细节。
