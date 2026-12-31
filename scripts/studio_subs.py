"""Write editable ASS tracks or burn them into an offline H.264 preview."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "本机配置/字幕工具"
FONTS = ROOT / "本机配置/字幕字体"
STYLES = dict(zip(
    [f"C{i:02}" for i in range(1, 13)],
    "工程大字 逐字点亮 青蓝下划线 荧光标记 数字聚焦 黑底字幕条 双行对照 居中标题 上滑入场 左侧提示 警示重点 打字显现".split(),
))
WHITE, INK, CYAN, GOLD, ORANGE = "FFFFFF", "071A32", "37E5FF", "FFDC55", "FF9F40"
NUMBERS = re.compile(
    r"[+−-]?(?:\d+(?:[.,]\d+)*|\.\d+)(?:\s*(?:MPa|kPa|Pa|kN|N|mm|cm|km|m²|m³|m2|m3|m/s|m|kW|kV|V|W|kg|t|s|h|℃|°C|°|%|％|毫米|厘米|千米|米|兆帕|千帕|帕|平方(?:米)?|立方(?:米)?|秒|分钟|小时|吨|公斤|千克|千瓦|伏|度|根|个|层|条|孔))?",
    re.I,
)
SAFE_TEXT = str.maketrans({"\\": "＼", "{": "｛", "}": "｝", "\t": "  "})


def family(path: Path, aliases: set[str] | None = None) -> str:
    """Read the OpenType name table without installing or executing font files."""
    with path.open("rb") as f:
        head = f.read(16)
        start = struct.unpack(">I", head[12:16])[0] if head[:4] == b"ttcf" else 0
        f.seek(start)
        signature, count = struct.unpack(">4sH", f.read(6))
        if signature not in (b"OTTO", b"\x00\x01\x00\x00", b"true") or count > 4096:
            raise ValueError("请使用本机 TTF、OTF 或 TTC 字体。")
        f.seek(start + 12)
        records = [struct.unpack(">4sIII", f.read(16)) for _ in range(count)]
        offset = next((off for tag, _, off, _ in records if tag == b"name"), None)
        if offset is None:
            raise ValueError("字体没有可用的名称表。")
        f.seek(offset)
        _, n, storage = struct.unpack(">HHH", f.read(6))
        entries = [struct.unpack(">6H", f.read(12)) for _ in range(n)]
        names = []
        for platform, _, lang, key, length, off in entries:
            if key not in (1, 4, 6, 16) or platform not in (0, 1, 3):
                continue
            f.seek(offset + storage + off)
            value = f.read(length).decode("mac_roman" if platform == 1 else "utf-16-be", "ignore").strip()
            if value:
                if aliases is not None:
                    aliases.add(value.casefold())
                if key in (1, 16):
                    names.append(((platform == 3, key == 1, lang == 0x409), value))
        if not names:
            raise ValueError("无法识别字体系列名称。")
        return max(names)[1]


def resolve_font(value: str) -> tuple[str, Path | None]:
    value = value.strip()
    supported = (".otf", ".ttf", ".ttc")
    font = None
    if value.lower().endswith(supported):
        p = Path(value)
        if not p.is_file() and not p.is_absolute():
            p = FONTS / p
        if not p.is_file():
            found = [p for p in FONTS.rglob("*") if p.is_file() and p.name.casefold() == Path(value).name.casefold()]
            if len(found) != 1:
                raise ValueError("字体文件未找到或存在同名文件，请提供完整路径。")
            p = found[0]
        font = p.resolve()
        value = family(font)
    elif FONTS.is_dir():
        matched = []
        for p in FONTS.rglob("*"):
            if p.suffix.lower() not in supported or not p.is_file():
                continue
            try:
                aliases = set()
                family(p, aliases)
                if value.casefold() in aliases:
                    matched.append(p)
            except (OSError, ValueError, struct.error):
                continue
        if matched:
            font = min(matched, key=lambda f: (not re.search("bold|heavy|semibold|medium", f.stem, re.I), len(f.name)))
            value = family(font)
    if not value or any(x in value for x in ",\r\n{}\\") or len(value) > 140:
        raise ValueError("字体名称无效。")
    return value, font


def cues(a):
    if a.text is not None:
        items = [(0, round(1000 * a.duration), a.text.replace(r"\n", "\n"))]
    else:
        internal = TOOLS / ("py/Lib/site-packages" if sys.platform == "win32" else f"py/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages")
        if (internal / "pysubs2").is_dir():
            sys.path.insert(0, str(internal))
        try:
            import pysubs2
        except ImportError as exc:
            raise ValueError("读取 SRT 需要安装 pysubs2，参见 studio_subs.md。") from exc
        text = a.srt.read_text(encoding="utf-8-sig").translate(SAFE_TEXT)
        src = pysubs2.SSAFile.from_string(text, format_="srt")
        items = [(x.start, x.end, x.plaintext) for x in src if x.plaintext.strip()]
    out = []
    for start, end, text in items:
        text = text.translate(SAFE_TEXT).strip()
        if not text or start < 0 or end <= start or end >= 36_000_000:
            raise ValueError("字幕应有文字，时间须在 0 至 10 小时内，且结束晚于开始。")
        t0 = (start + 5) // 10
        out.append((t0, max(t0 + 1, (end + 5) // 10), text))
    if not out:
        raise ValueError("输入缺少可用字幕。")
    out.sort(key=lambda x: x[0])
    if any(x[1] > y[0] for x, y in zip(out, out[1:])):
        print("提示：字幕有时间重叠，ASS 已保留原时间，交付前请校对。", file=sys.stderr)
    return out


def width(s):
    return sum(.34 if c.isspace() else 1 if unicodedata.east_asian_width(c) in "WF" else .63 for c in s)


def split_line(s):
    splits = []
    for i in range(1, len(s)):
        a, b = s[:i], s[i:]
        if b[0] in "，。！？,.%％、：；）" or re.fullmatch(r"[a-zA-Z0-9.]{2}", a[-1] + b[0]):
            continue
        sep = a[-1] in "，。！？,、：； " or b[0] == " "
        splits.append((abs(width(a) - width(b)) - (1.8 if sep else 0), i))
    if not splits:
        return [s]
    n = min(splits)[1]
    return [s[:n].strip(), s[n:].strip()]


def layout(text, twin):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    if twin and len(lines) == 1:
        lines = split_line(lines[0])
    blocks = []
    for s in lines:
        pending = [s]
        while pending:
            value = pending.pop(0)
            pieces = split_line(value) if width(value) > 13 else [value]
            if len(pieces) == 2:
                pending[0:0] = pieces
            else:
                blocks.append(value)
    return blocks


def clock(cs):
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def bgr(rgb):
    return rgb[4:] + rgb[2:4] + rgb[:2]


def color(rgb, n=1):
    return rf"\{n}c&H{bgr(rgb)}&"


def make_ass(a, subtitles, face):
    w, h, c = a.width, a.height, a.style
    lines = [
        "[Script Info]", f"Title: {c} {STYLES[c]}", "ScriptType: v4.00+",
        f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 2",
        "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Main,{face},64,&H00FFFFFF,&H00FFFFFF,&H00{bgr(INK)},&H80000000,-1,0,0,0,100,100,0,0,1,2,0,5,0,0,0,1", "",
        "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for start, end, raw in subtitles:
        total = end - start
        dur = 10 * total
        span = min(320, max(1, dur // 3))
        def event(layer, body):
            lines.append(f"Dialogue: {layer},{clock(start)},{clock(end)},Main,,0,0,0,,{body}")
        def rect(x, y, bw, bh, fill, opacity=1.0, anim=""):
            x, y, bw, bh = round(x), round(y), round(bw), max(1, round(bh))
            alpha = round(255 * (1 - opacity))
            tags = rf"\an7\pos({x},{y})\p1\bord0\shad0{color(fill)}\1a&H{alpha:02X}&{anim}"
            event(0, "{" + tags + "}" + f"m 0 0 l {bw} 0 {bw} {bh} 0 {bh}")
        text = layout(raw, c == "C07")
        amount = len(text)
        base = a.font_size or min(.112 * w, .093 * h)
        if not a.font_size and c in ("C01", "C08", "C11"):
            base *= 1.12
        longest = max(width(s) for s in text)
        fit = .79 if c in ("C05", "C10", "C11") else .88
        fs = max(1, round(min(base, fit * w / max(1, longest), .39 * h / amount)))
        mid = round(h * (.5 if c == "C08" else .65 if c == "C11" else .755))
        pitch = round(fs * 1.12)
        extent = (amount - 1) * pitch / 2 + .63 * fs
        if c == "C06":
            rect(0, mid - extent, w, 2 * extent, "000000", .82)
        if c == "C08":
            rect(0, mid - extent - .42*fs, w, 2*extent + .84*fs, "04142B", .80)
            for sign in (-1, 1):
                rect(.35 * w, mid + sign * (extent + .13 * fs), .30 * w, fs * .053, CYAN)
        if c == "C10":
            x0 = .064 * w
            rect(x0, mid - extent, min(.88 * w, (longest + 1.15) * fs), 2 * extent, "06172E", .94)
            rect(x0, mid - extent, .102 * fs, 2 * extent, ORANGE)
        count = sum(len(s) for s in text)
        char_index = 0
        for i, s in enumerate(text):
            y = round(mid + (i - (amount - 1) / 2) * pitch)
            x = round(.5 * w)
            sw = min(.945 * w, fs * (width(s) + .39))
            size, fg, bg = fs, WHITE, INK
            stroke, shadow = max(1, fs * .041), 0
            if c == "C01":
                stroke, shadow = fs * .076, fs * .049
            if c == "C03":
                x1, x2 = round(x - sw / 2), round(x + sw / 2)
                anim = rf"\clip({x1},0,{x1+1},{h})\t(0,{round(dur*.65)},\clip({x1},0,{x2},{h}))"
                rect(x1, y + fs*.42, sw, fs*.068, CYAN, anim=anim)
            if c == "C04":
                rect(x - sw / 2, y - .495 * fs, sw, fs * 1.04, "E7FF55")
                fg, stroke = INK, 0
            if c in ("C06", "C10"):
                stroke = 0
            if c == "C07" and i > 0:
                size, fg = round(.78 * fs), CYAN
            if c == "C10":
                x = round(.064 * w + .41 * fs)
            if c == "C11":
                fg, bg, stroke = "FFE14D", "811F2B", fs * .081
            align = 4 if c == "C10" else 5
            pos = rf"\pos({x},{y})"
            if c == "C09":
                pos = rf"\move({x},{y+round(fs*1.2)},{x},{y},0,{span})\fad({span},{min(125,span)})"
            tags = rf"\an{align}{pos}\fs{size}\bord{stroke:.2f}\shad{shadow:.2f}" + color(fg) + color(bg, 3)
            if c == "C11":
                half = max(1, span // 2)
                tags += rf"\fscx94\fscy94\t(0,{half},\fscx109\fscy109)\t({half},{span},\fscx100\fscy100)"
            if c in ("C02", "C12"):
                char_tags = []
                if c == "C02":
                    tags += color(GOLD) + color(WHITE, 2)
                else:
                    tags += color("CCFBFF") + r"\2a&HFF&"
                pace = max(1, round(total * .81))
                prior = round(char_index * pace / count)
                if prior:
                    char_tags.append(r"{\k" + str(prior) + "}")
                for ch in s:
                    a0, a1 = round(char_index * pace / count), round((char_index + 1) * pace / count)
                    key = "k" if c == "C02" else "ko"
                    char_tags.append("{" + chr(92) + key + str(a1-a0) + "}" + ch)
                    char_index += 1
                s = "".join(char_tags)
            if c == "C05":
                def highlight(match):
                    return "{" + color(ORANGE) + rf"\fs{round(fs*1.20)}" + "}" + match[0] + "{" + color(WHITE) + rf"\fs{fs}" + "}"
                s = NUMBERS.sub(highlight, s)
            event(1, "{" + tags + "}" + s)
    return "\n".join(lines) + "\n"


def render(a, font, duration):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("输出视频需要支持 ass 滤镜的 FFmpeg。")
    with tempfile.TemporaryDirectory(dir=a.preview.parent, prefix="subs-") as temp:
        work = Path(temp)
        shutil.copyfile(a.output, work / "track.ass")
        flt = "ass=track.ass"
        if font:
            (work / "fonts").mkdir()
            shutil.copyfile(font, work / "fonts" / ("chosen" + font.suffix.lower()))
            flt += ":fontsdir=fonts"
        cmd = [ffmpeg, "-nostdin", "-v", "warning", "-n"]
        if a.video:
            cmd += ["-protocol_whitelist", "file,pipe", "-i", str(a.video.resolve(strict=True))]
        else:
            cmd += ["-f", "lavfi", "-i", f"color=c=0x0D2442:s={a.width}x{a.height}:r={a.fps}:d={duration:.2f}"]
        cmd += ["-map", "0:v:0", "-map", "0:a:0?", "-vf", flt, "-c:v", "libx264",
                "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-movflags", "+faststart", "final.mp4"]
        subprocess.run(cmd, cwd=work, check=True)
        with (work / "final.mp4").open("rb") as src, a.preview.open("xb") as dst:
            shutil.copyfileobj(src, dst)


def main():
    p = argparse.ArgumentParser(description="将短句或 SRT 变成可编辑工程字幕，可用 FFmpeg 本机渲染预览。")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help=r"短句，使用 \n 手动换行")
    src.add_argument("--srt", type=Path, help="UTF-8 SRT 路径")
    p.add_argument("--style", choices=STYLES, type=str.upper, default="C01")
    p.add_argument("--font", default="Microsoft YaHei", help="字体系列名、本机字体目录中的文件名或路径")
    p.add_argument("--font-size", type=int, help="最大字号，单位为 ASS 设计像素")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--duration", type=float, default=4, help="短句时长，秒")
    p.add_argument("-o", "--output", type=Path, required=True, help="新的 ASS 文件路径")
    p.add_argument("--preview", type=Path, help="新的 MP4 文件路径")
    p.add_argument("--video", type=Path, help="可选本机底片。保留原时长、分辨率与第一条音轨。")
    a = p.parse_args()
    if a.width < 128 or a.height < 128 or a.width % 2 or a.height % 2:
        p.error("画幅须为不小于 128 的偶数。")
    if not 1 <= a.fps <= 120 or not .01 <= a.duration < 36000 or (a.font_size is not None and a.font_size < 1):
        p.error("请检查帧率、时长和字号。")
    if a.video and (not a.preview or not a.video.is_file()):
        p.error("--video 需要本机视频文件及 --preview。")
    for dst, suffix in ((a.output, ".ass"), (a.preview, ".mp4")):
        if dst and (dst.suffix.lower() != suffix or dst.exists() or not dst.parent.is_dir()):
            p.error(f"请给出已建目录下的新 {suffix} 文件名，已有文件不会被覆盖。")
    try:
        face, font = resolve_font(a.font)
        seq = cues(a)
        with a.output.open("x", encoding="utf-8-sig", newline="\n") as f:
            f.write(make_ass(a, seq, face))
        if a.preview:
            render(a, font, max(x[1] for x in seq) / 100)
        print(a.style, STYLES[a.style], face, len(seq), str(a.output), str(a.preview or ""))
    except (OSError, ValueError, struct.error, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
