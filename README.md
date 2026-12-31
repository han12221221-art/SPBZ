![SPBZ 视频包装](./assets/banner.svg)

# SPBZ 视频包装工具库

从要做的画面或声音开始，选工具、读输入和输出，再生成调用指令。整理时共有 **180 个项目、194 份制作技能、44 组场景方案**。另有 102 份维护说明，默认不参与选片。

[下载离线检索页](https://github.com/han12221221-art/SPBZ/raw/refs/heads/main/视频包装.html)　·　[完整选卡指南](清单/选卡指南.csv)　·　[项目清单](清单/项目表.csv)　·　[技能索引](分类/技能索引.md)　·　[技能包](技能包/)　·　[课件对照](清单/课件核对.csv)

## 从场景选工具

| 场景 | 推荐入口 | 怎样配合 |
|---|---|---|
| 工程剖切 | L01、S001、S129、P13 | 先拆分壳体与内部件，再控制剖面和镜头。 |
| 图表算量 | P15、S029、P37、O16 | 让数量、算式和图形共用一份校对过的数据。 |
| 封面与标注 | O08、O22、P114 | 标出读图区域和关键尺寸，保留标题安全区。 |
| 字幕动效 | V04、L04、O01、O27 | 根据最终人声生成并校对 SRT，编排文字和导航。 |
| 配音与声音 | V02、V01、V05、V07、V06 | 先选在线男声、离线女声或保留原声，再做人声处理、配乐闪避和响度复核。 |
| 口播成片 | S159、L02、P42 | 依照语音时长安排镜头，导出后核对节奏、字幕和数字。 |

打开本地 HTML 后可以切换分组、搜索、按状态筛选。点场景整组选入，也可以逐卡加减。生成指令后仍需由制作工具检查运行环境。网页本身无需网络，外部项目链接和在线服务需要联网。

## 项目分类

| 分类 | 数量 |
|---|---:|
| [拆片与分镜](分类/01_拆片与分镜.md) | 13 |
| [整片与视频模板](分类/02_整片与视频模板.md) | 8 |
| [三维建模与剖切](分类/03_三维建模与剖切.md) | 8 |
| [动效与图文包装](分类/04_动效与图文包装.md) | 11 |
| [流程与数据图表](分类/05_流程与数据图表.md) | 18 |
| [剪辑录屏与导出](分类/06_剪辑录屏与导出.md) | 17 |
| [配音字幕与口型](分类/07_配音字幕与口型.md) | 17 |
| [AI画面生成](分类/08_AI画面生成.md) | 13 |
| [配套引擎与旧版](分类/09_配套引擎与旧版.md) | 5 |
| [读图与课件](分类/10_读图与课件.md) | 10 |
| [设计与抠图](分类/11_设计与抠图.md) | 10 |
| [空间仿真与地图](分类/12_空间仿真与地图.md) | 10 |
| [音乐音效与混音](分类/13_音乐音效与混音.md) | 10 |
| [转写与字幕](分类/14_转写与字幕.md) | 10 |
| [识别与标注](分类/15_识别与标注.md) | 10 |
| [素材与自动化](分类/16_素材与自动化.md) | 10 |

## 收藏与使用范围

- 两份新增课件的 170 项和 100 项按仓库地址去重后共 170 项，49 项沿用原编号，新增 121 项。保留原库其他 10 项。固定版本、来源、页码、许可提示和源码归档校验值见 [projects.json](清单/projects.json)。
- [cards.json](清单/cards.json) 有 521 张公开选用卡，包含用途、输入、输出、步骤、限制和检索词。[scenes.json](清单/scenes.json) 提供组合。P 表示项目，S 表示技能文档，L 为本机工作流，O 为授权工作台的自写分组指南，V 为本机声音用法。
- 本次从新增项目中选取 29 份直接用于制作的上游技能。仓库共收录 34 个带上游许可的技能 ZIP。其余项目按固定提交和恢复脚本收藏，完整源码包、运行环境和模型保存在本机。仓库不分发个人授权软件、模板明细、课件和原始素材。
- 运行状态仅表示整理时的环境和样例范围。源码、应用、模型权重及商业服务各有使用条件。使用前检查相应项目的许可、设备和素材权限。语音合成标明 AI 配音，私有稿件使用离线流程。

## 在另一台电脑上恢复配音扩展

本库以脚本与版本清单保存声音工具。[使用说明](scripts/voice-lab/使用说明.md) 的示例以 SPBZ 为根目录。新机用 Python 3.12 创建 运行环境/voice-lab 虚拟环境，按 [版本锁](scripts/voice-lab/requirements.lock.txt) 安装依赖，把三个 Python 脚本复制到该目录。V03 另需将 [Silero VAD](https://github.com/snakers4/silero-vad) 的兼容 ONNX 模型放到该目录下的 models/silero_vad.onnx。转写脚本另依赖原有的 py 环境、FFmpeg 和本地 faster-whisper 模型。

离线配音使用 [sherpa-onnx 的中文 MeloTTS](https://k2-fsa.github.io/sherpa/onnx/tts/pretrained_models/vits.html#vits-melo-tts-zh-en-chinese-english-1-speaker)，目录为 运行环境/voice-lab/models/vits-melo-tts-zh_en。Vosk 中文小模型来自 [官方目录](https://alphacephei.com/vosk/models)，与其他语音识别模型分开保存。在线音色只提交允许外发的旁白。页面试听使用本机生成的音频，未随公开仓库分发。

[中英文图片和扫描件 OCR 配置](scripts/ocr/README.md)　·　[新增 Python 环境](环境/studio-py/requirements.txt)　·　[新增网页动效环境](环境/studio-web/package.json)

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


在 SPBZ 根目录执行以下命令，可查询场景、筛选有实测记录的配音方法，并按清单重建离线页。

```powershell
python -X utf8 skills/spbz/scripts/find.py --scenes
python -X utf8 skills/spbz/scripts/find.py --scene 图表算量 --json
python -X utf8 skills/spbz/scripts/find.py 配音 --tested
python -X utf8 scripts/site.py
```

换电脑时将 [spbz](skills/spbz/) 安装到个人技能目录，按需设置 SPBZ_HOME。使用本地扩展前需另行配置对应的软件和路径，公开版可单独检索项目和技能。
