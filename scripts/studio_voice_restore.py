"""Restore verified SPBZ voice data. Offline unless --download is specified."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import tarfile
import tempfile
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import studio_voice as voice

RELEASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/"
ARCHIVE = {
    "K": (147082503, "6ea79a9e7384721688b715d0fd4075a057559ca98e82b17760ead993918c777c"),
    "A": (31559701, "ab468db3a3308cdd861495e0db2f25d79418a0c00639f74944c7cdf5dd8c6ec1"),
}
# Strict allowlist of data for sherpa-onnx 2.0.4. Never extract or run package code.
FILES = {
    "K": {
        "README.md": "e2d39356ea4d67ac15c39a7e5a238ea12b0f6fb8a55bb0c87bc2f659eb1cf7ac",
        "LICENSE": "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
        "lexicon-us-en.txt": "7daaab53a181be9885b853a8582bf1838186317e5dadacbcef9c426d6fa0da14",
        "lexicon-zh.txt": "b8a5355d282c26b2e6b739c79dcf9a899f92abd7af3361f4039684b384da9486",
        "voices.bin": "e64a5a581d8c2a350d848f51c3121657cd83aa07ed6109172177345874a7244c",
        "number-zh.fst": "743f402181fcfebf76cc2f0546b71fa26476e626fbe4e460fb7b4c3a7a8bd5bd",
        "model.int8.onnx": "6fecfd4acbca77f759df4236dfd67b029942147cc04c033999e794d950cad467",
        "tokens.txt": "931ab2df2400cd65d580a22402024c2347ced8ae9ea300e545144b1aacc48e14",
        "phone-zh.fst": "1ac2b6fa56b1442320c4de7db08353bab8963a2b57f365eebcdd3a2d3562f8d7",
        "date-zh.fst": "eb8aa079ae3cb81d8f4404992f39d61a0cb990947512b5b8d1e54d1f6980e718"
    },
    "A": {
        "date.fst": "eb8aa079ae3cb81d8f4404992f39d61a0cb990947512b5b8d1e54d1f6980e718",
        "lexicon.txt": "ab2e61d357551e7b24ddd965d924aca784c20165ff58c150794e539c6b5e9e35",
        "number.fst": "743f402181fcfebf76cc2f0546b71fa26476e626fbe4e460fb7b4c3a7a8bd5bd",
        "speakers.txt": "50a825fc9a89172eee04a4d68869d933d0eca0d847f3b6fcffff9514cc72442d",
        "model.onnx": "5511d651b7840c0a93a6bbfd4afd070a2c7f39ca1ec3ff2ecd73191519bbb852",
        "new_heteronym.fst": "ca14b2127e27baa571664e4bb791e143e7425f56a6bc29db08d74f97e6aa4e29",
        "phone.fst": "1ac2b6fa56b1442320c4de7db08353bab8963a2b57f365eebcdd3a2d3562f8d7",
        "tokens.txt": "50b45a7b7de1752fd3c7b4755661c285f1547f59186eca2281089a81307ad953"
    }
}
DEMO = "水泵已经停了，管道里为什么还会响？我们把阀门打开看一看。"
DEMOS = voice.ROOT / "本机配置/声音样例"


def checked_dir(path):
    """Reject links and redirected subdirectories inside the installation."""
    if path.resolve() != path or not path.is_relative_to(voice.ROOT):
        raise ValueError(f"目标目录不能重定向到其他位置：{path}")
    path.mkdir(exist_ok=True, parents=True)
    return path


def regular(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise ValueError(f"非普通文件，已保留：{path}")
    return True


def verify(path, expected):
    if not regular(path):
        raise FileNotFoundError(path)
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"校验不一致，未覆盖已有文件：{path}")


def publish(src, dest):
    """Commit without replacing a pre-existing file, even on a concurrent run."""
    try:
        os.link(src, dest)
    except FileExistsError:
        raise
    except OSError:
        with src.open("rb") as source, dest.open("xb") as target:
            shutil.copyfileobj(source, target)


class GitHubRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlsplit(newurl)
        if parsed.scheme != "https" or parsed.netloc not in {
            "github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"
        }:
            raise ValueError("已拒绝非 GitHub 官方发布域名的跳转")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def package(family, cache, online):
    name = voice.VOICE_PACKS[family][0] + ".tar.bz2"
    size, digest = ARCHIVE[family]
    file = cache / name
    if not regular(file):
        if not online:
            raise FileNotFoundError(f"缺少本地缓存 {file}。允许联网时再加 --download")
        cache.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache) as work:
            tmp = Path(work) / "download"
            request = Request(RELEASE + name, headers={"User-Agent": "SPBZ-voice-restore/1"})
            print(f"下载官方压缩包 {name}", flush=True)
            with build_opener(GitHubRedirects()).open(request, timeout=90) as src, tmp.open("xb") as dst:
                while chunk := src.read(1024 * 1024):
                    if dst.tell() + len(chunk) > size:
                        raise ValueError("下载文件超过指定版本的字节数")
                    dst.write(chunk)
            verify(tmp, digest)
            publish(tmp, file)
    if file.stat().st_size != size:
        raise ValueError(f"压缩包大小不符，请检查 {file}")
    verify(file, digest)
    return file


def restore(family, cache, online):
    folder = voice.VOICE_PACKS[family][0]
    destination = voice.MODEL_DIR / folder
    if destination.resolve() != destination or not destination.is_relative_to(voice.ROOT):
        raise ValueError(f"模型路径有重定向：{destination}")
    expected = FILES[family]
    missing = set()
    for name, digest in expected.items():
        target = destination / name
        if regular(target):
            verify(target, digest)
        else:
            missing.add(name)
    if not missing:
        print(f"{family} 模型文件完整，已校验并保留。")
        return
    archive = package(family, cache, online)
    checked_dir(destination)
    with tempfile.TemporaryDirectory(dir=destination) as work:
        matched = set()
        total = 0
        with tarfile.open(archive, "r|bz2") as tar:
            for member in tar:
                parts = member.name.split("/")
                if parts[0] != folder or ".." in parts or "\\" in member.name or ":" in member.name:
                    raise ValueError("压缩包包含异常路径")
                if member.isdir():
                    continue
                if not member.isfile():
                    raise ValueError("不允许压缩包中的链接或特殊文件")
                total += member.size
                if total > 512 * 1024**2:
                    raise ValueError("压缩包展开体积超过限制")
                if len(parts) != 2 or parts[1] not in expected:
                    continue
                name = parts[1]
                if name in matched:
                    raise ValueError(f"重复条目：{name}")
                matched.add(name)
                if name not in missing:
                    continue
                # Use only the exact allowlisted name, never a path from the tar.
                output = Path(work) / name
                with tar.extractfile(member) as source, output.open("xb") as target:
                    shutil.copyfileobj(source, target)
                verify(output, expected[name])
        if matched != set(expected):
            raise ValueError("安装包缺少指定版本的必要数据")
        for name in sorted(missing):
            publish(Path(work) / name, destination / name)
    print(f"{family} 模型已补齐 {len(missing)} 个文件，其余文件保持不变。")


def previews(family, keys, threads):
    import numpy as np
    import soundfile as sf
    checked_dir(DEMOS)
    todo = [key for key in keys if not regular(DEMOS / (key + ".mp3"))]
    if not todo:
        print(f"{family} 指定试听已存在，跳过。")
        return
    engine = voice.load_engine(family, threads)
    with tempfile.TemporaryDirectory(dir=DEMOS) as work:
        for key in todo:
            _, sid = voice.parse_key(key)
            data, rate = voice.synth(engine, sid, DEMO)
            tmp = Path(work) / (key + ".mp3")
            voice.write_audio(tmp, data, rate)
            result, sr = sf.read(tmp)
            if (sr != rate or result.ndim != 1 or not rate * 2 < len(result) < rate * 20
                    or not np.isfinite(result).all() or np.max(np.abs(result)) < .01):
                raise ValueError(f"{key} 试听校验失败，没有写入正式文件")
            publish(tmp, DEMOS / tmp.name)
            print(f"{key} 已生成并回读 {len(result) / sr:.2f} 秒", flush=True)


def main():
    parser = argparse.ArgumentParser(description="SPBZ 离线音色恢复与试听生成")
    parser.add_argument("--cache", type=Path, default=voice.MODEL_DIR.parent / "cache",
                        help="包含官方 tar.bz2 文件的本地目录")
    parser.add_argument("--download", action="store_true", help="允许联网获取缺失的官方压缩包")
    parser.add_argument("--pack", choices=["A", "K", "all"], default="all", help="仅恢复指定系列")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--sample", nargs="+", type=str.upper, help="只生成指定试听，例如 K003 A042")
    selection.add_argument("--samples", action="store_true", help="生成所选系列缺少的全部试听")
    parser.add_argument("--threads", type=int, default=2, help="音频推理的 CPU 线程数")
    args = parser.parse_args()
    if args.threads < 1:
        parser.error("--threads 必须大于零")
    families = list(voice.VOICE_PACKS) if args.pack == "all" else [args.pack]
    chosen = list(dict.fromkeys(args.sample or []))
    for key in chosen:
        family, _ = voice.parse_key(key)
        if family not in families:
            parser.error(f"{key} 与 --pack 冲突")
    if chosen:
        families = [f for f in families if any(k.startswith(f) for k in chosen)]
    for family in families:
        restore(family, args.cache.expanduser().resolve(), args.download)
    for family in families:
        _, _, lo, hi = voice.VOICE_PACKS[family]
        keys = [k for k in chosen if k.startswith(family)]
        if args.samples:
            keys = [f"{family}{i:03d}" for i in range(lo, hi+1)]
        if keys:
            previews(family, keys, args.threads)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, tarfile.TarError, ImportError, RuntimeError) as exc:
        raise SystemExit(f"恢复未完成：{exc}") from exc
