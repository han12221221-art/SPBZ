# 牛角上的问号 · 制作工具

[打开离线专区](../../牛角上的问号.html) · [八项技能](../../分类/技能索引.md) · [上游、版本及许可](../../清单/horn-sources.json)

## 公开收藏版

本目录提供自行编写的脚本、制作方法与来源索引。软件、模型、素材各自遵循上游条款。实测仅代表说明中涉及的功能在制作电脑上运行过。标作参考的条目不能作为已验证工具使用。公开下载包不含角色设计、选题库、声音文件、测试影片、第三方模型或个人配置。

- [图像工具](image/README.md)演示矩形框分割、局部修补、分色和工作流生成。
- [声音工具](sound/README.md)提供离线试声、字幕时间、分轨与质量核对。将 sound 下的文件放入独立声音工作目录的 publish 子目录，按说明准备自有环境。
- [科学素材](science/素材来源与使用条件.md)按来源列出用途和使用条件。[观察实验](science/亲子观察实验.md)和[科学核对](science/五栏目选题与核对.md)供构思镜头。将 optical.py 放到本地光学工具目录，将 reconstruct_earth.py 放到本地 GPlates 目录，按源码中的相对路径提供本地文件。
- [八轨草稿](draft.py)使用已有剪映编辑技能环境。JY_SKILL_ROOT 指向含 scripts/jy_wrapper.py 的技能，首个参数为包含 tracks.json 的本机工程目录。请先复核草稿版本、字体与安全区。脚本生成并回读草稿，客户端最终适配须另测。
- [组合角色与布景](compose.py)用 Blender 的后台 Python 将两套母女骨架及子物件追加到空场景，保留原有摄影机和灯光。依次传入布景、动作工程、新工程、预览帧号。角色骨架名需以“妈妈”“姐姐”开头，牵手骨名分别为“手-1”和“手1”。脚本检查全段接触间距，写入新 .blend 与 PNG，重新打开并验证骨架数。
- [动作迁移](retarget.py)适用于局部坐标轴一致的两套骨架。使用 Blender 5.3.1 的 Python，环境变量 HORN_ROKOKO 指向包含 core/utils.py 的离线组件目录。只读入指定摘要的 [Rokoko 工具模块](https://github.com/Rokoko/rokoko-studio-live-blender/tree/a0741767d1be631dec889c7bf4e164e64b3cd9b6)，许可 LGPL-3.0。直接运行会用名为“姐姐”开头的源骨架在内存中新建测试目标并写出 verify.json。没有打包上游代码或接入登录组件。

## 在有本机素材的电脑上

将私有目录放在 SPBZ 同级，命名为“牛角上的问号”。可用环境变量 HORN_HOME 指定任务单工具读取的其他目录。本机索引放在 SPBZ 的 本机配置/问号专区 下，catalog.json 供检索，catalog.js 供工作台读取。只将通过验证的功能、制作方法和制作参考放入可检索清单。待评估项在专区单独显示。

在仓库根目录使用 Python 3.11 或更高版本。图像核验使用 FFmpeg 和 FFprobe。

~~~powershell
python -X utf8 skills/spbz/scripts/find.py --horn --limit 0 --json
python -X utf8 skills/spbz/scripts/find.py --episode 16 --json
python -X utf8 scripts/horn/episode.py 16 --out "制作单-16-v1"
python -X utf8 scripts/horn/episode.py 16 --video "样片.mp4" --srt "对白.srt"
~~~

episode.py 读取 13_ 开头目录中的 episodes.json 以及 02_ 开头目录中的角色参考索引.json（仅列该目录的相对文件名，格式为 JSON 字符串数组），输出镜头、科学与授权、声音三张表和制作顺序。初始时长按镜头数均分，供排练前估时，最终切点应按台词和表演制定。文件核验检查解码、时长及字幕重叠和越界，画面、口型和事实需按 N008 复核。

运行 scripts/site.py 从模板和可公开清单重建两个离线页面。运行 scripts/check.py 校验编号、卡片字段、离线原包与来源记录。私人索引不会写入公开页面。
