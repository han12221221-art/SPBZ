# 中英文 OCR

本机入口支持图片转 TXT，也可给扫描 PDF 添加可搜索的文字层。把 ocr.py 放在 SPBZ 的 运行环境/ocr 目录，engine 子目录放入 [Tesseract](https://github.com/tesseract-ocr/tesseract/releases) 的 Windows 程序及其依赖，engine/tessdata 内放 [官方语言包](https://github.com/tesseract-ocr/tessdata_fast) chi_sim、eng 和 osd。OCRmyPDF 的命令行应在 运行环境/studio-py/Scripts。程序只给子进程设置搜索路径。中文路径下使用相对 tessdata 目录和 sandwich 文字层，避免中间文件名编码影响解析。

    运行环境/studio-py/Scripts/python.exe 运行环境/ocr/ocr.py 图片.png -o 文字.txt
    运行环境/studio-py/Scripts/python.exe 运行环境/ocr/ocr.py 扫描.pdf -o 可检索.pdf

在原始资料上核对单位、编号、表格列和小数点，再用于字幕或算量。
