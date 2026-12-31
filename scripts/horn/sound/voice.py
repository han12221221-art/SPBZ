"""Offline Chinese voice previews. Each command runs in a separate CPU process."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys

HOME = Path(__file__).resolve().parents[1]
MODELS, DEPS = HOME / "models", HOME / "deps"
SPBZ = Path(os.environ.get("SPBZ_ROOT", HOME.parents[1] / "SPBZ"))
P51 = SPBZ / "源码/07_配音字幕与口型/51_Qwen3-TTS"
for key, path in {
    "HF_HOME": "cache/huggingface", "TORCH_HOME": "cache/torch",
    "XDG_CACHE_HOME": "cache", "NUMBA_CACHE_DIR": "cache/numba", "TEMP": "tmp", "TMP": "tmp"
}.items():
    dest = HOME / path
    dest.mkdir(parents=True, exist_ok=True)
    os.environ[key] = str(dest)
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                  CUDA_VISIBLE_DEVICES="-1", TOKENIZERS_PARALLELISM="false", PYTHONDONTWRITEBYTECODE="1",
                  HF_HUB_DISABLE_PROGRESS_BARS="1",
                  MKL_NUM_THREADS="4", OMP_NUM_THREADS="4", PYTHONUTF8="1")
sys.dont_write_bytecode = True


def check_local_code(group):
    # The upstream MOSS processor loads Python from local checkpoints. Check it before loading.
    files = json.loads(Path(__file__).with_name("source-lock.json").read_text("utf8"))["code"]
    for key, expected in files.items():
        if not key.startswith(group + "/"):
            continue
        p = HOME / key
        if p.is_symlink() or not p.resolve().is_relative_to(HOME) or hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            raise RuntimeError("请复核本地推理代码及版本 " + key)


def setup_torch(seed):
    import numpy as np
    import torch
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.manual_seed(seed)
    random.seed(seed)
    np.random.seed(seed)
    return torch


def pcm(path, audio, sr):
    import numpy as np
    import soundfile as sf
    x = np.asarray(audio, dtype="float32").squeeze()
    if x.ndim != 1 or not len(x) or not np.isfinite(x).all() or np.max(np.abs(x)) < 0.0001:
        raise ValueError("合成波形为空或异常")
    with path.open("xb") as f:
        sf.write(f, x * (0.83 / np.max(np.abs(x))), int(sr), format="WAV", subtype="PCM_16")


def nano(a):
    check_local_code("deps/MOSS-TTS-Nano")
    sys.path.insert(0, str(DEPS / "MOSS-TTS-Nano"))
    from onnx_tts_runtime import OnnxTtsRuntime
    voice = a.voice or "Yuewen"
    if voice not in ["Junhao", "Zhiming", "Weiguo", "Xiaoyu", "Yuewen", "Lingyu"]:
        raise ValueError("请选择内置普通话音色")
    engine = OnnxTtsRuntime(model_dir=str(MODELS), output_dir=str(a.output.parent), thread_count=4,
                            max_new_frames=240, do_sample=True, sample_mode="fixed", execution_provider="cpu")
    engine.synthesize(text=a.text, voice=voice, prompt_audio_path=None, output_audio_path=str(a.output),
                      sample_mode="fixed", do_sample=True, streaming=True, max_new_frames=240,
                      voice_clone_max_text_tokens=75, enable_wetext=False, enable_normalize_tts_text=True, seed=a.seed)


def qwen(a):
    sys.path[:0] = [str(DEPS / "ttsdep"), str(DEPS / "sox-1.5.0"), str(P51)]
    torch = setup_torch(a.seed)
    from qwen_tts import Qwen3TTSModel
    engine = Qwen3TTSModel.from_pretrained(str(MODELS / "Qwen3-TTS-12Hz-0.6B-CustomVoice"),
                                         device_map="cpu", dtype=torch.float32,
                                         attn_implementation="eager", local_files_only=True)
    audio, rate = engine.generate_custom_voice(text=a.text, language="Chinese",
                                              speaker=a.voice or "Serena", max_new_tokens=256)
    pcm(a.output, audio[0], rate)


def design(a):
    for name in ("MOSS-Audio-Tokenizer", "MOSS-VoiceGenerator"):
        check_local_code("models/" + name)
    sys.path.insert(0, str(DEPS / "tf5"))
    torch = setup_torch(a.seed)
    from transformers import AutoProcessor, AutoModel
    model = str(MODELS / "MOSS-VoiceGenerator")
    processor = AutoProcessor.from_pretrained(model, codec_path=str(MODELS / "MOSS-Audio-Tokenizer"),
                     normalize_inputs=True, trust_remote_code=True)
    engine = AutoModel.from_pretrained(model, trust_remote_code=True, local_files_only=True,
                                        dtype=torch.float32, attn_implementation="eager").eval()
    message = processor.build_user_message(text=a.text, instruction=a.style)
    batch = processor([[message]], mode="generation")
    with torch.inference_mode():
        pred = engine.generate(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"],
                               max_new_tokens=260)
        speech = processor.decode(pred)[0].audio_codes_list[0].detach().cpu().numpy()
    pcm(a.output, speech, processor.model_config.sampling_rate)


def align(a):
    import soundfile as sf
    if not a.audio or not a.audio.is_file():
        raise ValueError("请用 --audio 指定本地干声文件")
    check_local_code("deps/Qwen3-ASR")
    sys.path.insert(0, str(DEPS / "Qwen3-ASR"))
    torch = setup_torch(a.seed)
    from qwen_asr import Qwen3ForcedAligner
    x, rate = sf.read(a.audio, dtype="float32", always_2d=True)
    if not 0.5 <= len(x) / rate <= 180:
        raise ValueError("请按 0.5–180 秒切分每段干声")
    engine = Qwen3ForcedAligner.from_pretrained(str(MODELS / "Qwen3-ForcedAligner-0.6B"),
                  dtype=torch.float32, device_map="cpu", local_files_only=True, attn_implementation="eager")
    items = engine.align(audio=(x.mean(axis=1), rate), text=a.text, language="Chinese")[0]
    data = [dict(text=i.text, start=round(i.start_time, 3), end=round(i.end_time, 3)) for i in items]
    if not data or any(i["start"] > i["end"] or i["start"] < 0 or i["end"] > len(x)/rate + .1 for i in data):
        raise RuntimeError("时间轴不完整，请复听并检查文稿")
    with a.output.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"{len(data)} 个时间段 · {a.output}")


def kokoro(a):
    subprocess.run([str(SPBZ / "运行环境/voice-lab/Scripts/python.exe"), "-B", "-X", "utf8",
                    str(SPBZ / "scripts/studio_voice.py"), "--voice", a.voice or "K025",
                    "--speed", "0.96", "--text", a.text, "-o", str(a.output)], check=True)


def main():
    parser = argparse.ArgumentParser(description="普通话离线试声和对白对齐，保留 AI 合成标识")
    tools = dict(nano=nano, qwen=qwen, design=design, align=align, kokoro=kokoro)
    parser.add_argument("tool", choices=tools)
    parser.add_argument("--text", required=True)
    parser.add_argument("--voice")
    parser.add_argument("--style", default="温柔明亮的成年女声，普通话，像妈妈在身边轻轻回答孩子，语速稍慢，有一点笑意，尾音放轻。")
    parser.add_argument("--seed", type=int, default=37)
    parser.add_argument("--audio", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    a = parser.parse_args()
    a.output = a.output.resolve()
    if a.output.exists():
        parser.error("目标已存在，请另取文件名")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    if a.output.suffix.lower() != (".json" if a.tool == "align" else ".wav"):
        parser.error("对齐输出请选择 .json，试声请选择 .wav")
    if not a.text.strip() or (a.tool != "align" and len(a.text) > 55):
        parser.error("试声请按句切分，每句 1–55 字")
    tools[a.tool](a)
    if a.tool != "align":
        import soundfile as sf
        import numpy as np
        x, sr = sf.read(a.output, dtype="float32")
        if not np.isfinite(x).all() or len(x) < sr / 5 or np.max(np.abs(x)) < 0.001:
            raise ValueError("输出音频异常")
        print(f"AI 合成配音 · {a.tool} · {len(x)/sr:.3f} 秒 · {sr} Hz · {a.output}")


if __name__ == "__main__":
    main()
