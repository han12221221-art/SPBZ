# 字幕字体库

在项目根目录运行下面的命令。使用 Python 3.10 或更新版本，下载 T03 还需要 7-Zip。脚本会查找库内的 7-Zip 或系统命令 7z、7zz，也可以用 `--sevenzip` 指定本机可执行文件。

```powershell
python -B scripts/studio_fonts.py T01 T03 T06
python -B scripts/studio_fonts.py
python -B scripts/studio_fonts.py --check
```

第一行只下载选中的三款，第二行补全所有字体，第三行离线核查全部字体及许可。需要只检查一款时运行 `python -B scripts/studio_fonts.py --check T01`。脚本从指定的 GitHub 发布版本或提交获取文件，核对原始下载包、选中的 TTF 和许可的 SHA-256。已有不同版本时保留原文件并报告差异。不会安装系统字体，也不会运行压缩包中的程序。

每款字体存放在 `本机配置/字幕字体/T编号/`，里面有原始 TTF 和对应的 `OFL.txt`。T03 和 T06 从上游压缩包中读取指定字体，其余直接使用上游文件。复现所需的路径和校验值都在 [studio_fonts.py](studio_fonts.py) 中。

## 按镜头选择

| 编号 | 字体与来源 | 字重 | ASS 字族 | 建议使用场景 | 许可 |
|---|---|---:|---|---|---|
| T01 | [霞鹜 975 黑体](https://github.com/lxgw/975Hei/releases/tag/26.06.20) | 700 | `LXGW 975 Hei SC 400W` | 工程口播正文和白字黑边的连续字幕 | [OFL 1.1](https://raw.githubusercontent.com/lxgw/975Hei/26.06.20/OFL.txt) |
| T02 | [霞鹜 975 圆体](https://github.com/lxgw/975Yuan/releases/tag/26.07.26) | 500 | `LXGW 975 Yuan SC 500W` | 生活科普问答或师徒对白 | [OFL 1.1](https://raw.githubusercontent.com/lxgw/975Yuan/26.07.26/OFL.txt) |
| T03 | [等距更纱黑体 SC](https://github.com/be5invis/Sarasa-Gothic/releases/tag/v1.0.44) | 600 | `Sarasa Mono SC SemiBold` | 设备参数表、口径清单和数值对比 | [OFL 1.1](https://raw.githubusercontent.com/be5invis/Sarasa-Gothic/v1.0.44/LICENSE) |
| T04 | [猫啃硬笔楷书简体](https://github.com/maoken-fonts/MaokenYingBiKaiShuJ/tree/862082834f1f8686db122f20bebc69d2bd787467) | 400 | `MaokenYingBiKaiShuJ` | 图纸边的“注意坡向”和引线旁的短批注 | [OFL 1.1](https://raw.githubusercontent.com/maoken-fonts/MaokenYingBiKaiShuJ/862082834f1f8686db122f20bebc69d2bd787467/OFL.txt) |
| T05 | [霞鹜文楷屏幕版](https://github.com/lxgw/LxgwWenKai-Screen/releases/tag/v1.530) | 400 | `LXGW WenKai GB Screen` | 图解旁的一句经验提示或师傅点评 | [OFL 1.1](https://raw.githubusercontent.com/lxgw/LxgwWenKai-Screen/v1.530/OFL.txt) |
| T06 | [得意黑](https://github.com/atelier-anchor/smiley-sans/releases/tag/v2.0.1) | 400 | `Smiley Sans Oblique` | 封面问题或片头反问 | [OFL 1.1](https://raw.githubusercontent.com/atelier-anchor/smiley-sans/v2.0.1/LICENSE) |
| T07 | [站酷庆科黄油体](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolqingkehuangyou) | 400 | `ZCOOL QingKe HuangYou` | 倒计时、金额和尺寸的大数字 | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolqingkehuangyou/OFL.txt) |
| T08 | [WD-XL 滑油字简体](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/wdxllubrifontsc) | 400 | `WDXL Lubrifont SC` | 设备旁空间有限的参数标签、阀门编号 | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/wdxllubrifontsc/OFL.txt) |
| T09 | [站酷小薇](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolxiaowei) | 400 | `ZCOOL XiaoWei` | 章节名、案例回顾或段落过场 | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolxiaowei/OFL.txt) |
| T10 | [站酷快乐](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolkuaile) | 400 | `ZCOOL KuaiLe` | 轻松提问、易错提醒和趣味插话 | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolkuaile/OFL.txt) |
| T11 | [马善政楷书](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/mashanzheng) | 400 | `Ma Shan Zheng` | 片尾总结和师傅寄语 | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/mashanzheng/OFL.txt) |
| T12 | [龙藏体](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/longcang) | 400 | `Long Cang` | 便签、回忆旁白和手写提示 | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/longcang/OFL.txt) |
| T13 | [志莽行书](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zhimangxing) | 400 | `Zhi Mang Xing` | 答案反转或结论揭晓时突出的两三个字 | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zhimangxing/OFL.txt) |
| T14 | [刘建毛草](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/liujianmaocao) | 400 | `Liu Jian Mao Cao` | 画面结束时的手写落款、签名式短语 | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/liujianmaocao/OFL.txt) |

## 用在字幕里

- 用 FFmpeg 烧录 ASS 时，将 `fontsdir` 指向所选编号的目录，并用上表的字族填入 ASS 的 Fontname。若混用多种字体，可把各自的 TTF 连同许可复制到本期工程的同一个字体目录，给不同 ASS 样式分别指定字族。
- T01 的 ASS 字族名以 `400W` 结尾。设置 `Bold=-1` 后实际选中 `LXGW975HeiSC-700W`。其他 13 款的测试使用 `Bold=0`。T06 自带斜势，无需再设置斜体。
- 网页动画通过 `@font-face` 引用卡片的 `file` 路径和 `weight` 字重。字体链接相对工具库根目录，网页另存到项目目录后要重新计算相对路径。等 `document.fonts.ready` 完成并检查加载状态后再渲染。
- 例句“水泵停了，管道为什么还在响？”、数字 0 到 9 和“DN100、1.6 MPa、90°”在 14 款中都有对应字形。单字符“㎡”仅 T01、T02、T03、T05、T06 支持。涉及面积时，可单独给单位套用 T03，并核对最终排版，避免替代字体改变数字位置。
- 14 款均用 fontTools 检查字形映射，并在本机用 FFmpeg 的 libass 逐一渲染样句，核对选中字体。浏览器也分别通过了本地 TTF 加载测试。样句之外的生僻字和特殊符号需逐片复查。

## 许可与出处

每款字体均采用 [SIL Open Font License 1.1](https://openfontlicense.org/open-font-license-official-text/)。如需再分发字体，请一并保留该款原始版权声明和完整许可，不得单独出售字体。修改后另行发布时，遵守上游的保留字体名规定。成片本身不因使用这些字体而必须采用 OFL。
