"""Restore exact upstream Chinese subtitle fonts locally. Never installs system-wide."""
from __future__ import annotations

import argparse
import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import urllib.request
from urllib.parse import urlsplit
import zipfile

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / "本机配置" / "字幕字体"
HOSTS = {"github.com", "raw.githubusercontent.com", "objects.githubusercontent.com",
         "release-assets.githubusercontent.com"}
# key, filename, origin, original asset digest, member or "", TTF digest, license, license digest
SOURCES = [
    ("T01", "LXGW975HeiSC-700W.ttf",
     "https://github.com/lxgw/975Hei/releases/download/26.06.20/LXGW975HeiSC-700W.ttf",
     "2fc11d97c7ccf071605a89019f3bd66b4a64d47ed94a09c66c0af7ffd01c9861", "",
     "2fc11d97c7ccf071605a89019f3bd66b4a64d47ed94a09c66c0af7ffd01c9861",
     "https://raw.githubusercontent.com/lxgw/975Hei/26.06.20/OFL.txt",
     "861e43814f643acee8803b0dda340b0288c6ae125e89c25e08eaa5b236bef435"),
    ("T02", "LXGW975YuanSC-500W.ttf",
     "https://github.com/lxgw/975Yuan/releases/download/26.07.26/LXGW975YuanSC-500W.ttf",
     "f2ab724d799497b9eafed501528fbc15ba6987769b767ab450ee28f7b81bb4d8", "",
     "f2ab724d799497b9eafed501528fbc15ba6987769b767ab450ee28f7b81bb4d8",
     "https://raw.githubusercontent.com/lxgw/975Yuan/26.07.26/OFL.txt",
     "e9c4c62582807c250061e07ede99f4c0c7e1a7d536e621ec68d049f1f7ee0d81"),
    ("T03", "SarasaMonoSC-SemiBold.ttf",
     "https://github.com/be5invis/Sarasa-Gothic/releases/download/v1.0.44/SarasaMonoSC-TTF-1.0.44.7z",
     "202e7dc6edf6edc8b289be28784e2b92e4fcff6e77d3df5ffe780073d9abd2d7", "SarasaMonoSC-SemiBold.ttf",
     "040632cade46a7fef4223fc61dab51d4873b29dae3d2016d0d82b669f3c5518d",
     "https://raw.githubusercontent.com/be5invis/Sarasa-Gothic/v1.0.44/LICENSE",
     "32c932e0dbae4f6e6386964bbc2d04178707665a05ca65cf636241af13d50a53"),
    ("T04", "MaokenYingBiKaiShuJ_0.20.ttf",
     "https://raw.githubusercontent.com/maoken-fonts/MaokenYingBiKaiShuJ/862082834f1f8686db122f20bebc69d2bd787467/MaokenYingBiKaiShuJ_0.20.ttf",
     "68fb84b7a7eb2c1ffab59e7b75c90176c95bc1a078c4a1f66bd516c60ac75e1a", "",
     "68fb84b7a7eb2c1ffab59e7b75c90176c95bc1a078c4a1f66bd516c60ac75e1a",
     "https://raw.githubusercontent.com/maoken-fonts/MaokenYingBiKaiShuJ/862082834f1f8686db122f20bebc69d2bd787467/OFL.txt",
     "dd5a763b1c507d4bb17d8f1de8ee5f161c05a6f115cfe4f074b458a684a66cc0"),
    ("T05", "LXGWWenKaiGBScreen.ttf",
     "https://github.com/lxgw/LxgwWenKai-Screen/releases/download/v1.530/LXGWWenKaiGBScreen.ttf",
     "0df4009ac9dce6eb3b8cb4c4e90de67bb9745e8992a255c03a58dd5fe3f1e503", "",
     "0df4009ac9dce6eb3b8cb4c4e90de67bb9745e8992a255c03a58dd5fe3f1e503",
     "https://raw.githubusercontent.com/lxgw/LxgwWenKai-Screen/v1.530/OFL.txt",
     "ba38832f9d7e0ad601a1ab90d58f251ba957532885ef80dca050a611962fd8b6"),
    ("T06", "SmileySans-Oblique.ttf",
     "https://github.com/atelier-anchor/smiley-sans/releases/download/v2.0.1/smiley-sans-v2.0.1.zip",
     "299c0be6c960ae37361762eca76f7d0cd516615435bb96c0d4b98a1e70178a07", "SmileySans-Oblique.ttf",
     "b447d7e781f08bc95c4c9f23ba71ed2b8ebb639aa7184485c71c4ca5afcd25c4",
     "https://raw.githubusercontent.com/atelier-anchor/smiley-sans/v2.0.1/LICENSE",
     "9401f4050f1b66c26b6ccdc8b0e14a3c1cc37aac122eda84386f25854a9bec72"),
    ("T07", "ZCOOLQingKeHuangYou-Regular.ttf",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolqingkehuangyou/ZCOOLQingKeHuangYou-Regular.ttf",
     "54f0c0df4308cd74cd0f2fd3494ae054dbc4a1fd6fa7d71f4807eb4cdd8b4136", "",
     "54f0c0df4308cd74cd0f2fd3494ae054dbc4a1fd6fa7d71f4807eb4cdd8b4136",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolqingkehuangyou/OFL.txt",
     "f1bce31b817dee01c1e4ef8bc45d8ecb95f01f4abbf0a985007cb3cd0fd8123d"),
    ("T08", "WDXLLubrifontSC-Regular.ttf",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/wdxllubrifontsc/WDXLLubrifontSC-Regular.ttf",
     "0134ed261d56aab8fa1860df677858c5d0d3ca899b2aa5430581c458a752e914", "",
     "0134ed261d56aab8fa1860df677858c5d0d3ca899b2aa5430581c458a752e914",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/wdxllubrifontsc/OFL.txt",
     "048eba87d28b5d74c432cfa38ca44737e86a5508cf912c1b2cc211c45944e1d9"),
    ("T09", "ZCOOLXiaoWei-Regular.ttf",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolxiaowei/ZCOOLXiaoWei-Regular.ttf",
     "a42b620140f493db42f741351dfbf343c0936d58588ee8004b8b2a218d997ff1", "",
     "a42b620140f493db42f741351dfbf343c0936d58588ee8004b8b2a218d997ff1",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolxiaowei/OFL.txt",
     "a094514ca57cf8f9c5e8d8d1adab5d8cd3a377297ff016f9df2c05b3ecd77f0a"),
    ("T10", "ZCOOLKuaiLe-Regular.ttf",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolkuaile/ZCOOLKuaiLe-Regular.ttf",
     "812a6fc1fe54b6d73a419245c32dfeba8aa33104d5be90d1cf6af082007cb71d", "",
     "812a6fc1fe54b6d73a419245c32dfeba8aa33104d5be90d1cf6af082007cb71d",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zcoolkuaile/OFL.txt",
     "538078469839b4a2e7ad22bef4ebe41681a4e53749bb2a072144024f1d6d703d"),
    ("T11", "MaShanZheng-Regular.ttf",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/mashanzheng/MaShanZheng-Regular.ttf",
     "6d2546bb189c732a8ca29af9e22457b152387d158aa459e4ac2ce1e51788b7fb", "",
     "6d2546bb189c732a8ca29af9e22457b152387d158aa459e4ac2ce1e51788b7fb",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/mashanzheng/OFL.txt",
     "d7bdb1cee215b689e23c2f95672a6084c790542170648267a55114103d756a08"),
    ("T12", "LongCang-Regular.ttf",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/longcang/LongCang-Regular.ttf",
     "e5bf2c3f24ef2327c6f136d8f73e2f9dfdf44896fdbeb35a9515f44777bb91bc", "",
     "e5bf2c3f24ef2327c6f136d8f73e2f9dfdf44896fdbeb35a9515f44777bb91bc",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/longcang/OFL.txt",
     "603546b7219a94bb59bf8294458194a5010119486354092b66a09a3fd61aeacc"),
    ("T13", "ZhiMangXing-Regular.ttf",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zhimangxing/ZhiMangXing-Regular.ttf",
     "644e0cae9b40f0b10ab729a01bd32032e3973bac22be3dccae01bf6ae7fde969", "",
     "644e0cae9b40f0b10ab729a01bd32032e3973bac22be3dccae01bf6ae7fde969",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/zhimangxing/OFL.txt",
     "10947328199e369a3e6b4a67e8e5507ed99d5bbb264a1f156415aa9b665e4d15"),
    ("T14", "LiuJianMaoCao-Regular.ttf",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/liujianmaocao/LiuJianMaoCao-Regular.ttf",
     "cab396b91a5b7c0b4005a35891180d06e6751f5ac261fe680aec65c1ae209033", "",
     "cab396b91a5b7c0b4005a35891180d06e6751f5ac261fe680aec65c1ae209033",
     "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/liujianmaocao/OFL.txt",
     "ff56684b0212481e7c3886c26d5a655de9b211c8119e5ccc756138a97b066acc"),
]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def valid_url(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in HOSTS:
        raise ValueError("Unexpected download location")


class GitHubRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        valid_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def receive(url, checksum, limit, cache=None):
    valid_url(url)
    if cache is not None:
        b = (cache / url.rsplit("/", 1)[1]).read_bytes()
    else:
        fetch = urllib.request.build_opener(GitHubRedirect())
        req = urllib.request.Request(url, headers={"User-Agent": "SPBZ-subtitle-fonts"})
        for attempt in range(3):
            try:
                with fetch.open(req, timeout=100) as r:
                    valid_url(r.geturl())
                    b = r.read(limit + 1)
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    if len(b) > limit or digest(b) != checksum:
        raise ValueError(f"Unexpected size or SHA-256: {url}")
    return b


def font_file(url, data, member, out, seven):
    if not member:
        return data
    if url.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if z.getinfo(member).file_size > 36_000_000:
                raise ValueError("Unexpected font size")
            return z.read(member)
    if not url.endswith(".7z"):
        raise ValueError("Unexpected archive type")
    if not seven:
        raise RuntimeError("T03 needs 7-Zip. Specify --sevenzip or make 7z/7zz available.")
    with tempfile.TemporaryDirectory(dir=out) as t:
        src = Path(t) / "source.7z"
        src.write_bytes(data)
        return subprocess.check_output([str(seven), "x", "-so", str(src), member],
                                       stderr=subprocess.PIPE)


def safe_write(path, data):
    if path.is_symlink():
        raise ValueError(f"Unexpected symbolic link: {path.name}")
    if path.exists():
        if digest(path.read_bytes()) != digest(data):
            raise ValueError(f"Different file already present: {path.name}")
        return
    with path.open("xb") as f:
        f.write(data)


def install(config, cache, seven, check):
    key, filename, url, archive_sum, member, font_sum, ofl, ofl_sum = config
    dest = ROOT / key
    if not dest.resolve().is_relative_to(BASE.resolve()):
        raise ValueError("Folder outside library")
    font = dest / filename
    license_file = dest / "OFL.txt"
    if font.is_file() and license_file.is_file():
        if digest(font.read_bytes()) == font_sum and digest(license_file.read_bytes()) == ofl_sum:
            print(key, "OK", filename)
            return
        raise ValueError("File differs from pinned copy. Preserving the local file.")
    if check:
        raise FileNotFoundError("Missing font or OFL.txt")
    src = cache / key if cache else None
    terms = receive(ofl, ofl_sum, 200_000, src)
    data = receive(url, archive_sum, 80_000_000, src)
    dest.mkdir(parents=True, exist_ok=True)
    result = font_file(url, data, member, dest, seven)
    if digest(result) != font_sum or not result.startswith((b"\x00\x01\x00\x00", b"OTTO")):
        raise ValueError("Font signature or SHA-256 mismatch")
    safe_write(license_file, terms)
    safe_write(font, result)
    print(key, "OK", filename)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keys", nargs="*", help="T01 T03 ... (default all)")
    parser.add_argument("--check", action="store_true", help="Verify local files with no downloads")
    parser.add_argument("--sevenzip", type=Path, help="Local 7z or 7zz executable for T03")
    parser.add_argument("--cache", type=Path, help="Read original archives/licenses from KEY subfolders instead")
    args = parser.parse_args()
    keys = {k.upper() for k in args.keys}
    if keys - {s[0] for s in SOURCES}:
        parser.error("Specify known font IDs T01 through T14")
    bundled = BASE / "运行环境" / "ocr" / "7zip" / "7z.exe"
    seven = args.sevenzip or (bundled if bundled.is_file() else shutil.which("7zz") or shutil.which("7z"))
    failures = []
    for rec in SOURCES:
        if keys and rec[0] not in keys:
            continue
        try:
            install(rec, args.cache, seven, args.check)
        except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
            print(rec[0], "ERROR", exc)
            failures.append(rec[0])
    if failures:
        raise SystemExit("Failed: " + ", ".join(failures))


if __name__ == "__main__":
    main()
