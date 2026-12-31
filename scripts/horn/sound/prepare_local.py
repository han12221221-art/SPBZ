"""Apply small, pinned compatibility edits to *fresh local copies* of three dependencies."""
import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "deps"
PATCHES = {
    "MOSS-TTS-Nano/onnx_tts_runtime.py": (
        "712d6737949fb18cc08c6d2802ebaf0876afd2636945ac560073bc2fd38264b9",
        "6952d284b8674745dc37a678870aca424a68c763fb92a17989c828017607fc6c",
    ),
    "Qwen3-ASR/qwen_asr/inference/qwen3_forced_aligner.py": (
        "fb586127507c5980d11c6d848b530e652afad3ae0707cba6eb0c90377b2a2111",
        "3faef111647166053650719b4ed5fd39411e7c09b981fb0c4a8ebe50578d0e05",
    ),
    "sox-1.5.0/sox/__init__.py": (
        "0c3e15258ce1f95ca050e045af634d1b16956af2b47ff7670f78b08567d19d47",
        "cf2d77e7a24ffeb6811520bbb0d753d2821391f2a74cc2871d5f63ab0d154657",
    ),
}


def patched(name, data):
    text = data.decode("utf8").replace("\r\n", "\n")
    if name.startswith("MOSS"):
        text = text.replace("import torch\nimport torchaudio\n",
                            "# SPBZ: built-in voice synthesis does not need torch.\n")
        text = text.replace("        waveform, sample_rate = torchaudio.load",
                            "        import torch, torchaudio\n        waveform, sample_rate = torchaudio.load")
        text = text.replace("spm.SentencePieceProcessor(model_file=str(tokenizer_path))",
                            "spm.SentencePieceProcessor(model_proto=tokenizer_path.read_bytes())  # SPBZ: Unicode Windows paths")
    elif name.startswith("Qwen"):
        text = text.replace("\nimport nagisa\n", "\n# SPBZ: Japanese tokenizer imported only in tokenize_japanese.\n")
        text = text.replace("        words = nagisa.tagging", "        import nagisa\n        words = nagisa.tagging")
    else:
        text = (text[:text.index("# Check that SoX")]
                + "# SPBZ: 12 Hz model does not call SoX. No shell probe on import.\nNO_SOX = True\n"
                + text[text.index("from . import file_info"):])
    return text.replace("\n", "\r\n").encode("utf8")


def prepare(root, apply):
    pending = []
    for name, (before, after) in PATCHES.items():
        p = root / name
        if not p.resolve().is_relative_to(root.resolve()) or p.is_symlink() or p.stat().st_nlink != 1:
            raise RuntimeError("只接受 deps 下独立的普通文件 " + name)
        raw = p.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest == after:
            print("已检查", name)
            continue
        if digest != before:
            raise RuntimeError("源文件版本不同，请核对原始压缩包 " + name)
        new = patched(name, raw)
        if hashlib.sha256(new).hexdigest() != after:
            raise RuntimeError("兼容处理结果摘要异常 " + name)
        pending.append((p, new))
    for p, new in pending:
        if apply:
            tmp = p.with_name(p.name + ".spbz-new")
            with tmp.open("xb") as fp:
                fp.write(new)
            tmp.replace(p)
        print("已处理" if apply else "等待 --apply", p.relative_to(root))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="仅用于重新部署环境时的中文路径与可选依赖兼容处理")
    cli.add_argument("--apply", action="store_true", help="只改动版本完全匹配的三份独立副本")
    prepare(ROOT, cli.parse_args().apply)
