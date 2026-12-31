"""Offline SPBZ narration for the two Chinese voice packs. No network access."""
from pathlib import Path
from contextlib import chdir
import argparse
import json
import re

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "运行环境/voice-lab/models"
VOICE_PACKS = {
    "K": ("kokoro-int8-multi-lang-v1_1", "model.int8.onnx", 3, 102),
    "A": ("vits-icefall-zh-aishell3", "model.onnx", 0, 173),
}


def parse_key(key):
    key = key.upper()
    if not re.fullmatch(r"[AK][0-9]{3}", key):
        raise ValueError("请选择音色 K003–K102 或 A000–A173")
    family, sid = key[0], int(key[1:])
    _, _, lo, hi = VOICE_PACKS[family]
    if not lo <= sid <= hi:
        raise ValueError("中文音色范围为 K003–K102 和 A000–A173")
    return family, sid


def load_engine(family, threads=2):
    """Load one local CPU model. Create separate processes for concurrent use."""
    import sherpa_onnx as so
    pack, model, lo, hi = VOICE_PACKS[family]
    base = MODEL_DIR / pack
    if not (base / model).is_file():
        raise FileNotFoundError(f"缺少 {pack}/{model}，请参阅 scripts/studio_voice.md")
    options = dict(num_threads=threads, provider="cpu")
    # Relative names also work with a library root that contains Chinese characters.
    with chdir(base):
        if family == "K":
            options["kokoro"] = so.OfflineTtsKokoroModelConfig(
                model=model, tokens="tokens.txt", voices="voices.bin",
                lexicon="lexicon-us-en.txt,lexicon-zh.txt",
            )
            rules = ["phone-zh.fst", "date-zh.fst", "number-zh.fst"]
        else:
            options["vits"] = so.OfflineTtsVitsModelConfig(
                model=model, tokens="tokens.txt", lexicon="lexicon.txt",
            )
            rules = ["phone.fst", "date.fst", "number.fst", "new_heteronym.fst"]
        config = so.OfflineTtsConfig(
            model=so.OfflineTtsModelConfig(**options),
            rule_fsts=",".join(fn for fn in rules if Path(fn).is_file()),
            max_num_sentences=1,
        )
        if not config.validate():
            raise ValueError(f"模型配置检查未通过，请核对 {pack} 的模型与词典")
        engine = so.OfflineTts(config)
        if engine.num_speakers != hi + 1:
            raise ValueError(f"模型含 {engine.num_speakers} 个音色，与 {pack} 的编号不匹配")
    return engine


def synth(engine, sid, text, speed=1.0):
    import numpy as np
    if not text.strip() or not 0.6 <= speed <= 1.8:
        raise ValueError("请提供非空文稿，语速范围为 0.6–1.8")
    chunks = []
    # Split at punctuation to avoid feeding very long paragraphs to either model.
    for block in re.split(r"(?<=[。！？!?])|[\r\n]+", text.strip()):
        block = block.strip()
        if not re.search(r"[\w\u3400-\u9fff]", block):
            continue
        for start in range(0, len(block), 120):
            part = block[start:start+120].strip()
            if not part:
                continue
            result = engine.generate(text=part, sid=sid, speed=speed)
            samples = np.asarray(result.samples, dtype=np.float32)
            if result.sample_rate != engine.sample_rate or not samples.size or not np.isfinite(samples).all() or not np.any(samples):
                raise ValueError("合成出现空白或异常音频，请检查文稿和模型")
            if chunks:
                chunks.append(np.zeros(round(engine.sample_rate * .12), dtype=np.float32))
            chunks.append(samples)
    if not chunks:
        raise ValueError("未找到可朗读的文字")
    samples = np.concatenate(chunks)
    samples *= .84 / max(float(np.max(abs(samples))), 1e-6)
    return samples, int(engine.sample_rate)


def write_audio(out, samples, rate):
    import soundfile as sf
    path = Path(out)
    formats = {".mp3": ("MP3", "MPEG_LAYER_III"), ".wav": ("WAV", "PCM_16")}
    if path.suffix.lower() not in formats:
        raise ValueError("输出格式请选择 .wav 或 .mp3")
    fmt, subtype = formats[path.suffix.lower()]
    with path.open("xb") as fp:
        sf.write(fp, samples, rate, format=fmt, subtype=subtype)


def main():
    parser = argparse.ArgumentParser(description="SPBZ 中文离线配音，K003–K102 或 A000–A173")
    parser.add_argument("--voice", required=True, help="音色编号，如 K003 或 A042")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="短句")
    source.add_argument("--script", type=Path, help="UTF-8 文稿")
    parser.add_argument("--speed", type=float, default=1., help="语速倍率，默认 1")
    parser.add_argument("--threads", type=int, default=2, help="CPU 线程数")
    parser.add_argument("-o", "--output", type=Path, required=True, help="新建 WAV 或 MP3")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("输出文件已存在，请换一个文件名")
    if args.threads < 1:
        parser.error("至少使用 1 个 CPU 线程")
    family, sid = parse_key(args.voice)
    text = args.text if args.text is not None else args.script.read_text("utf-8-sig")
    engine = load_engine(family, args.threads)
    samples, rate = synth(engine, sid, text, args.speed)
    write_audio(args.output, samples, rate)
    print(json.dumps(dict(voice=args.voice.upper(), sid=sid, sample_rate=rate,
                          seconds=round(len(samples)/rate, 3), output=str(args.output)),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
