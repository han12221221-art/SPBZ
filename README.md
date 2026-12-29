![SPBZ 视频包装 · 工程图解、三维剖切和旁白字幕](./assets/banner.svg)

做一条工程视频，可以按镜头找工具，也可以从整片模板开始。这里把 **59 个项目** 分成 **9 类**，另有 **165 份制作技能说明** 可按用途和编号查找。

**[查技能索引](分类/技能索引.md)　·　[浏览技能包](技能包/)　·　[项目表](清单/项目表.csv)　·　[技能表](清单/技能表.csv)　·　[下载离线检索页](https://github.com/han12221221-art/SPBZ/raw/refs/heads/main/视频包装.html)**

## 第一次使用

1. **挑选工具**　下载 `视频包装.html` 后用浏览器打开。选一个场景，或查找单个编号，点「生成调用指令」再复制。页面本身不会联网调用模型或启动渲染。
2. **查看来源**　单独下载检索页就能筛选和组合，点「上游」可查看原项目。要打开本地的「技能原文」或「打开目录」，请先按[查询与恢复](#查询与恢复)准备对应文件。
3. **开始制作**　把指令和口播稿、时长、画幅一起交给制作工具。如果已在 Codex 安装 [spbz 技能](skills/spbz/)，可以直接试下面这条指令。

> 请用 $spbz 为这期工程图解选工具。先按口播拆分镜，剖开路面后逐根编号，再沿管轴标尺寸。用同一份参数生成画面和算式，保留可编辑源文件并检查成片。

## 按制作环节查找

| 分类 | 项目数 | 部分项目 |
|---|---:|---|
| [拆片与分镜](分类/01_拆片与分镜.md) | 4 | GPT 代码视频技能包、Video Spec Builder、rea-video |
| [整片与视频模板](分类/02_整片与视频模板.md) | 6 | Explainer Video、HyperFrames、Video Explainer |
| [三维建模与剖切](分类/03_三维建模与剖切.md) | 8 | Three.js、Blender、FreeCAD |
| [动效与图文包装](分类/04_动效与图文包装.md) | 11 | Motion Skills、Bang Motion、Remocn |
| [流程与数据图表](分类/05_流程与数据图表.md) | 8 | Excalidraw、draw.io、Mermaid |
| [剪辑录屏与导出](分类/06_剪辑录屏与导出.md) | 7 | FFmpeg、MoviePy、OBS Studio |
| [配音字幕与口型](分类/07_配音字幕与口型.md) | 7 | Video Podcast Maker、edge-tts、Whisper |
| [AI画面生成](分类/08_AI画面生成.md) | 3 | ComfyUI、Diffusers、Wan2.1 |
| [配套引擎与旧版](分类/09_配套引擎与旧版.md) | 5 | OpenCut Classic、Remotion、GSAP |

## 常用组合

| 想完成的画面 | 可选编号 | 怎么配合 |
|---|---|---|
| 剖开路面、显示管道 | S028 · S001 · S129 · P13 · P21 | 先写镜头表，用 Three.js 或 Blender 建模。分离路面与管道，保留零件位置。 |
| 新增量与总量对比 | S029 · S031 · P15 · P37 | 用同一份数据画计数卡、尺寸和公式。改动数值后重新检查。 |
| 录音配字幕和动效 | P49 · L04 · S002 · P42 | 本地转录、核对数字、编排卡片，再合成音画。 |
| 讲解成片 | S159 · S038 · S020 · P43 | 对齐旁白和画面，用模板组织镜头并检查导出时长。 |

P 是项目，S 是上游说明，L 是本机专用入口。四个本机入口分别对应工程动效、韩工 4K 栏目、剪映编辑和 Overlay Studio Pro 字幕动效。个人授权程序、配置和成片只保存在本机。GPT、Codex、Meta Muse Code 和 Azure 语音属于助手或服务，未作为本地项目重复计数。

## 保存了哪些内容

两套资料共列出 60 项，合并 6 个重复项目后有 54 个主项目，另收录 5 个配套项目。

- **技能包** 目录按项目保留 23 个 ZIP，包含技能目录、配套文件及上游根目录许可说明。317 份说明按文件内容去重后有 267 份，其中制作相关 165 份，开发、维护和测试参考 102 份。相同名称可能对应不同项目。
- **清单** 记录上游项目、提交号、SHA-256、原始路径、分类、页码和整理时的本机状态。状态只代表制作此目录时的环境，未逐项渲染所有项目。
- **源码包** 与 **源码** 是本机离线副本。全部 59 个 GitHub 源码归档约 3.25 GiB。原始 ZIP 保留链接和 Windows 不便解压的路径，共 48 个条目。全部技能说明均已解压。GitHub 上保存技能包与可还原的源码版本清单，未重复上传整套源码、运行环境、模型或 PPT。
- **运行环境** 单独放在本机。主环境为 Python 3.12，Blender bpy 使用 Python 3.13，Web 依赖和 HyperFrames 分开安装。系统 FFmpeg 与 FFprobe 可直接使用。离线转录使用 faster-whisper 的多语种 base 模型。桌面软件源码、云服务、专用模型权重和其他构建依赖需要按项目确认。
- **许可** 请以相应版本的上游文件为准。源码、素材、底层框架、模型和声音的授权范围可能不同。独立制作目录可避免覆盖原文件。不要把账号、授权码、客户资料或私人工作台传入仓库。

## 查询与恢复

在 SPBZ 根目录用 Python 3.11 或以上版本执行。完整克隆本仓库后即可离线恢复技能目录。完整上游源码从 GitHub 按固定提交下载，仍依赖对应版本在上游可访问。

```powershell
python -X utf8 skills/spbz/scripts/find.py 剖切
python -X utf8 skills/spbz/scripts/find.py S001 S029 P13
python -X utf8 scripts/archive.py skills
python -X utf8 scripts/archive.py source 1 13
python -X utf8 scripts/check.py --deep
```

省略 source 后的编号可下载清单内全部项目。已有目录内的自定义修改请先另存。归档只包含上游当时提供的源码快照，Git 子模块、LFS 内容或外部模型如未打包，需要另行准备。GitHub 的[源码归档说明](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives)解释了按提交还原的条件。

本机可以用 `运行环境\py\Scripts\python.exe -X utf8 scripts/check.py --runtime` 检查编码、中文和程序依赖。换机器时可参考 [环境清单](环境/)，把 [spbz](skills/spbz) 安装到本机个人技能目录。默认库路径为 `~/Desktop/SPBZ`，也可通过 `SPBZ_HOME` 指定。仅本机资源需按新电脑的实际安装位置重新连接。
