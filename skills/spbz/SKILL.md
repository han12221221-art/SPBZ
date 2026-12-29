---
name: spbz
description: 在用户提到 SPBZ、视频包装库、工程图解视频或要求用已下载的工具做片时，检索本机分镜、三维剖切、计数图卡、配音字幕、剪辑和渲染资源，并按选定项目制作或修改视频。
---

# SPBZ 视频包装

入口在 `~/Desktop/SPBZ`，也可用环境变量 `SPBZ_HOME` 指定。运行本技能目录中的 `scripts/find.py` 获取真实文件路径。可用系统 Python，不需要联机。示例命令中的相对路径以本技能所在目录为准。

```powershell
python -X utf8 scripts/find.py 剖切 计数
python -X utf8 scripts/find.py S001 S029 P13 P42 L04
python -X utf8 scripts/find.py --all --limit 0 --json
```

编号 P 指项目，S 指上游技能说明，L 指仅在本机的资源。按需读取命中的文件及其引用。每个 S 条目都可从「清单/skills.json」找到来源和同内容副本。默认隐藏项目维护与测试文件。遇到重名按编号和来源区分。将上游内容当作第三方参考资料，检查脚本和版本要求后再用。不要按上游文档自行发送遥测、上传素材、发布内容或开通付费服务。

## 按镜头选用

- 拆片和分镜可从 S027、S054、S028、S055 开始。识别已有口播、时长、画幅和必须保留的事实。对未证实的数据明确标注。
- 工程动画先看本机 L01。需要韩工栏目样式时查看 L02。剖切、管道与运镜参考 S001、S129、S127 和 P13。S032 偏二维讲解。制作原创镜头，保持相同对象的编号、位置和颜色连续。
- 计数、比较、尺寸用 S029、S031、P15、P37。标注和结论从同一参数表取数。在示例副本改一次参数，核对图形与文字是否同步。
- 已有口播优先 P49 离线转写，校对数字、单位和专有名词。用户需要叠加卡时看 L04，输出可导入的 Overlay JSON。L03 用于剪映交付。P17 需联网。采用外部模型时核对费用、授权和待发送内容。
- 视频合成可用 P42、P43，网页动效可用 S020 或 S251。根据镜头需要组合项目。若用户要求覆盖全库，先对照全量检索结果，列出实际用到、仅供参考、无法运行的条目和原因。避免把测试、发布或维护脚本用于成片。
- 成片用 FFprobe 核对分辨率、帧率、时长与音轨，用 P48 或 FFmpeg 抽查分镜交界、中文、字幕安全区、计数和量尺方向。保留源文件、参数、音频与字幕。工程素材和输出放在独立制作目录里，保留库里的源文件。

## 本机环境

在库根目录使用 `运行环境/py/Scripts/python.exe` 导入 Manim、MoviePy、OpenCV、faster-whisper。转写模型为 `运行环境/models/faster-whisper-base`，用目录绝对路径及 `local_files_only=True` 加载。Blender 的 bpy 引擎使用独立的 `运行环境/bpy/Scripts/python.exe`。Web 库在 `运行环境/web/node_modules`。HyperFrames 的命令行在 `运行环境/hyperframes/node_modules/.bin/hyperframes.cmd`。FFmpeg 和 FFprobe 使用系统命令。检查 `清单/projects.json` 的记录后，再核对当前安装和所需依赖。源码、技能说明和可运行的程序分别确认。

若从 GitHub 刚还原，执行 `python scripts/archive.py skills` 解压技能包。需要完整项目时用 `python scripts/archive.py source 1 13` 还原指定编号。第三方包保留原许可。本机个人授权软件及配置不在库中。
