"""Assemble a two-line Chinese dialogue scene and editable 48 kHz WAV stems."""
import argparse
import json
import math
import re
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

RATE = 48000


def samples(t):
    return round(t * RATE)


def blend_edge(x, seconds=.012):
    n = min(samples(seconds), len(x) // 3)
    ramp = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    x[:n] *= ramp
    x[-n:] *= ramp[::-1]
    return x


def voice(file):
    y, sr = sf.read(file, always_2d=True, dtype="float32")
    if not 0.25 <= len(y) / sr <= 60 or not np.isfinite(y).all():
        raise ValueError("请用 0.25–60 秒的本地人声短句")
    x = resample_poly(y.mean(axis=1), RATE, sr)
    x = sosfilt(butter(2, 68, btype="highpass", fs=RATE, output="sos"), x)
    peak = np.max(np.abs(x))
    if peak < .001:
        raise ValueError("未检测到人声波形")
    active = np.flatnonzero(np.abs(x) > peak * .017)
    x = x[max(0, active[0] - samples(.06)):active[-1] + samples(.105)]
    x = blend_edge(x)
    return x * min(.76 / peak, .118 / np.sqrt(np.mean(x*x)))


def add_to(stem, offset, mono, pan=0):
    start = max(0, samples(offset))
    length = min(len(mono), len(stem) - start)
    if length > 0:
        angle = (pan + 1) * np.pi / 4
        stem[start:start+length] += mono[:length,None] * np.array([np.cos(angle), np.sin(angle)])


def note(frequency, duration, level):
    t = np.arange(samples(duration)) / RATE
    env = (1 - np.exp(-t * 80)) * np.exp(-1.95 * t)
    y = sum(weight * np.sin(2*np.pi * frequency * partial * t) * np.exp(-.5*k*t)
            for k, (partial, weight) in enumerate([(1,1), (2.001,.28), (3.003,.13), (4.011,.042), (6.015,.015)]))
    return blend_edge(level * env * y)


def music(total, second, end):
    stem = np.zeros((total, 2))
    # Original answering motif on soft keys. A short early reflection gives the notes space.
    for anchor, chord in [(0, [50,57,64,66]), (second-.46, [47,54,62,69]), (end-.22, [43,55,62,71])]:
        for k, key in enumerate(chord):
            x = note(440 * 2 ** ((key-69)/12), 2.9, [.082,.062,.068,.057][k])
            onset = anchor + [0,.102,.32,.65][k]
            pan = [-.18,.22,-.12,.18][k]
            add_to(stem, onset, x, pan)
            add_to(stem, onset+.116, .18*x, -pan)
            add_to(stem, onset+.234, .07*x, pan)
    return stem


def ambience(total, second, end):
    rng = np.random.default_rng(105)
    stem = np.zeros((total, 2))
    # Rustling leaves, with independent flutter on each side.
    for ch in range(2):
        t = np.arange(total) / RATE
        wind = sosfilt(butter(2, [210,2100], fs=RATE, btype="bandpass", output="sos"), rng.standard_normal(total))
        leaf = sosfilt(butter(3, [2400,8500], fs=RATE, btype="bandpass", output="sos"), rng.standard_normal(total))
        tremolo = np.sin(2*np.pi*9.3*t+ch) ** 4
        gust = sum(np.exp(-((t-c)/w)**2) for c,w in [(second-.36,.25), (end+.31,.29), (end+.72,.23)])
        stem[:,ch] = .009*wind + (.0012 + .012*gust) * (.46 + .54*tremolo) * leaf
    for i, start in enumerate([.08, .52, second-.52]):
        t = np.arange(samples(.29))/RATE
        gravel = sosfilt(butter(2, [430,4300], fs=RATE, btype="bandpass", output="sos"), rng.normal(size=t.size))
        x = (np.sin(2*np.pi*(140*t-124*t*t))*.057 + gravel*.082) * (1-np.exp(-180*t)) * np.exp(-23*t)
        add_to(stem, start, x, .2*(-1)**i)
    return stem


def stamp(t):
    seconds, ms = divmod(round(t*1000), 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}"


def sub_file(dest, cues):
    lines = []
    for i,(start, end, text) in enumerate(cues):
        if end <= start or i and start < cues[i-1][1]:
            raise ValueError("字幕边界不合法，请对照人声修正")
        lines.append(f"{i+1}\n{stamp(start)} --> {stamp(end)}\n{text}\n")
    with dest.open("x",encoding="utf-8-sig") as f:
        f.write("\n".join(lines)+"\n")


def aligned(folder, words):
    timeline = json.loads((folder / "timeline.json").read_text("utf8"))
    units = json.loads(words.read_text("utf-8-sig"))
    def clean(s):
        return "".join(c.lower() for c in s if c.isalnum())
    if clean("".join(u["text"] for u in units)) != clean("".join(seg["text"] for seg in timeline)):
        raise ValueError("对齐文稿与混音文稿不同")
    spans = [u for u in units for _ in clean(u["text"])]
    cues = []
    offset = 0
    for seg in timeline:
        fragments = re.split(r"(?<=[，、；！？。])", seg["text"])
        chunks = []
        for s in fragments:
            if not clean(s):
                continue
            if chunks and len(clean(chunks[-1]+s)) <= 11:
                chunks[-1] += s
            else:
                chunks.append(s)
        for chunk in chunks:
            count = len(clean(chunk))
            first = spans[offset]["start"]
            last = spans[offset+count-1]["end"]
            if first < seg["start"] - .25 or last > seg["end"] + .25:
                raise ValueError("字词越过对白边界，请复听干声")
            end = min(last+.1, seg["end"]+.05)
            if offset+count < len(spans):
                end = min(end, spans[offset+count]["start"])
            cues.append((first,end,chunk))
            offset += count
    sub_file(folder / "剪映_逐字对齐.srt",cues)
    print("字词时间轴校验通过", len(spans), "字", len(cues), "条字幕")


def main():
    p = argparse.ArgumentParser(description="AI 合成对白分轨、原创短配乐与拟音")
    p.add_argument("--first", type=Path)
    p.add_argument("--second", type=Path)
    p.add_argument("--question", default="妈妈，树叶也会说话吗？")
    p.add_argument("--answer", default="别急，咱们停一停，听听树叶在说什么。")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--words", type=Path)
    a = p.parse_args()
    if a.words:
        return aligned(a.out, a.words)
    if not a.first or not a.second:
        p.error("请指定 --first、--second 两句对白")
    one, two = voice(a.first), voice(a.second)
    begin = .58
    turn = begin + len(one)/RATE + .58
    end = turn + len(two)/RATE
    total = samples(end + 1.62)
    t = np.arange(total)/RATE
    first, second = np.zeros((total,2)),np.zeros((total,2))
    add_to(first, begin, one, -.055)
    add_to(second, turn, two, .055)
    dry = first+second
    score = music(total, turn, end)
    air = ambience(total, turn, end)
    gates = [np.clip(np.minimum((t-start+.22)/.22, (stop+.31-t)/.31),0,1)
             for start,stop in [(begin,begin+len(one)/RATE),(turn,end)]]
    duck = np.maximum(*gates)[:,None]
    score *= (1-.6*duck)
    air *= (1-.41*duck)
    fade = np.minimum(np.clip(t/.07,0,1), np.clip((total/RATE-t)/.65,0,1))[:,None]
    score *= fade
    air *= fade
    mix = dry+score+air
    scale = min(1.36, .84/max(np.max(np.abs(mix)),np.max(np.abs(dry))))
    stems = {"01_提问":first, "02_妈妈":second, "03_轻琴":score, "04_脚步与树叶":air,
             "05_干声":dry, "06_合成试听":mix}
    a.out.mkdir(exist_ok=False,parents=True)
    for name,x in stems.items():
        assert np.isfinite(x).all() and 0 < np.max(np.abs(x*scale)) < .99
        sf.write(a.out/(name+".wav"), x*scale, RATE, subtype="PCM_24")
    sf.write(a.out/"试听.mp3", mix*scale, RATE, format="MP3", subtype="MPEG_LAYER_III")
    timeline=[(begin, begin+len(one)/RATE,a.question),(turn,end,a.answer)]
    sub_file(a.out/"剪映_按句.srt",timeline)
    records = [dict(text=c,start=round(s,3),end=round(e,3)) for s,e,c in timeline]
    (a.out/"timeline.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),"utf8")
    print("AI 合成配音", round(total/RATE,3), "秒", records)


if __name__ == "__main__":
    main()
