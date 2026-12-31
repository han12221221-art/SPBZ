![SPBZ 视频包装](./assets/banner.svg)

# SPBZ 视频包装工具库

下载并解压仓库，在新版 Edge 或 Chrome 中打开 [视频包装.html](视频包装.html)。左侧挑选效果，中间预览，右侧查看用途、输入、输出和限制。点「替换」或「加入本期」确认，再点「生成调用指令」。单独试用一张卡不会改变已选方案。

[下载仓库](https://github.com/han12221221-art/SPBZ/archive/refs/heads/main.zip)　·　[清单版](视频包装·清单版.html)　·　[选卡指南](清单/选卡指南.csv)　·　[技能索引](分类/技能索引.md)　·　[技能包](技能包/)　·　[课件对照](清单/课件核对.csv)

## 《牛角上的问号》亲子科普专区

在工作台顶部打开 [专区](牛角上的问号.html)，选择分镜、人物、动作、声音、科学素材与剪映模板。公开版提供八份制作方法、[上游来源和验证范围](清单/horn-sources.json)及[复用脚本说明](scripts/horn/README.md)。角色图、未发布的选题、成片、音色样本、模型及本机环境只留在创作者本机。检索器用 `--horn` 只查本系列，`--episode 16` 按期号查本机任务单。

## 选择声音和字幕

| 在哪里选 | 能做什么 | 下载与使用 |
|---|---|---|
| 配音 | 280 个音色可用同一句话对比。原来的 6 个音色保留，新增 K 系列 100 个普通话音色和 A 系列 174 个试音选项。K 为 24 kHz，A 为 8 kHz，部分读音含混。 | [模型和样音恢复](scripts/studio_voice.md) |
| 文本 → 字体 | 14 款中文字体，适合正文、标题、手写批注。用自己的句子检查数字和单位，部分字体需把 ㎡ 写成“平方米”。 | [固定版本和许可](scripts/studio_fonts.md) |
| 字幕 → 样式预设 | 12 款样式，包括逐字点亮、下划线、数字聚焦和双行对照。页面可即时试字，实渲样片固定使用 T01。 | [原始 ASS 和 MP4 样片](assets/studio-subs/) · [生成工具](scripts/studio_subs.md) |

例如，给制作助手发送「调用 SPBZ，配音换成 K058，字体用 T06 得意黑，字幕用 C05 数字聚焦，其余不变」。网页用于选择搭配和生成指令。试听采用固定句子，自填文字只改变试字画面。正式配音、字幕校时和导出由本机工具完成。

工作台有 **832 张公开卡** 和 **44 组搭配方案**。其中 [原始清单](清单/cards.json) 包含 521 张卡，涵盖 180 个项目、194 份制作技能、102 份维护说明等。[新增清单](清单/studio.json) 包含 303 张卡，记录配音、字体、字幕预设和 3 项字幕工具的用法、来源及适用条件。[栏目清单](清单/horn.json) 包含 8 张亲子科普技能卡。551 张授权动效卡和创作者个人的专区资源仅在配置过的本机载入，卡片总数随验证状态变化。动效分组示意用于选型，具体参数以授权软件为准。

公开仓库提供原创建模预览、字幕样片、清单、版本及恢复脚本。模型、试听音频和字体文件由本机单独恢复，单独下载网页只能浏览说明和部分预览。原有在线音色需要联网生成新旁白。AI 配音应在成片中标识。

## 从场景选工具

| 场景 | 推荐入口 | 怎样配合 |
|---|---|---|
| 工程剖切 | L01、S001、S129、P13 | 先拆分壳体与内部件，再控制剖面和镜头。 |
| 图表算量 | P15、S029、P37、O16 | 让数量、算式和图形共用一份校对过的数据。 |
| 封面与标注 | O08、O22、P114 | 标出读图区域和关键尺寸，保留标题安全区。 |
| 字幕动效 | V04、C02、C05、L04、O01、O27 | 根据最终人声生成并校对 SRT，编排文字和导航。 |
| 配音与声音 | V02、K058、K003、V01、V07、V06 | 先试听普通话男声、女声或保留原声，再做人声处理、配乐闪避和响度复核。 |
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
python -X utf8 skills/spbz/scripts/find.py K058 T06 C05 --json
python -X utf8 skills/spbz/scripts/find.py M01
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
