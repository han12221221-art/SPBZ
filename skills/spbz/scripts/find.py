"""Read the SPBZ video catalog. This reader never executes downloaded project code."""
from pathlib import Path
import sys,os,re,json,argparse
def locate():
    paths=[os.environ.get('SPBZ_HOME'),Path(__file__).resolve().parents[3],Path.home()/'Desktop/SPBZ']
    for p in paths:
        if p and (Path(p)/'清单/cards.json').is_file():return Path(p)
    raise SystemExit('未找到新版清单。请把 SPBZ_HOME 指向含 清单/cards.json 的目录。')


ALIASES = {
    '牛角上的问号': 'N010 N011 N001 N002 N003 N004 N005 N006 N007 N008 N020 N310 N307 N030',
    '亲子科普': 'N001 N002 N010 N003 N007 N004 N005 N006 N008',
    '剖切': 'L01 S001 S129 P13 P21',
    '计数': 'S029 S031 L01',
    '算量': 'S029 S103 P15 S001',
    '配音': 'V02 K058 K003 V09 V01 K025 V10 V11 V12 A043',
    '三维': 'S001 P13 S127 S129 S131',
    '包装': 'L04 S029 S034 S153 S020',
    '字幕': 'C01 C02 C05 C03 C04 C06 C07 C08 C09 C10 C11 C12 V04 F005 O01 O27 R02 R03',
    '分镜': 'S028 S027 S055',
    '运镜': 'S055 S127 S011',
    '管沟': 'L01 S001 S129 S029',
    '图表': 'S031 P37 P38 P39',
    '剪辑': 'P63 P42 P43 P151 P46 L03',
    '转场': 'S007 S048 S004',
    '导出': 'P42 S076 S261',
    '封面': 'S001 S040 S041',
    '口播': 'S159 S160 V02 V04 P49 L02',
    '片头': 'S153 S008 S012',
    '声音': 'V02 V01 V05 V07 V06 V08 S121 L05 P138',
    '拆片': 'P63 S054 S027 S023',
    '流程图': 'P36 S064 P40',
    '蓝图': 'L01 S001 S014',
    '核对': 'P48 P42',
    '台词': 'S028 P49',
    '转换': 'P42 P46',
    '标注': 'L01 S034 P41',
    '旁白': 'V02 V01 V04 V03 V07',
    '云希': 'V02 P17 L02',
    '混音': 'V07 V05 V06 P42 P138',
    '拟音': 'L05 S121 P132 P133',
    '工程': 'L01 L05 S001 S129',
    '动效': 'L04 O01 O06 O12 O15 O16 O22',
    '配乐': 'V07 V08 P129 P133 P130 S109',
    '音效': 'L05 P132 S121 P133',
    '转写': 'V04 P49 P148 V03 P141',
    '离线配音': 'K058 K003 K061 K025 V01 A043 P150',
    '模板': 'L04 O01 O12 O27',
    'overlay': 'L04 O01 O06 O12 O15 O16 O22 O27',
    '音色': 'V02 K058 K003 K061 K025 V01 V09 V10 V11 V12 A043',
    '字体': 'T01 T02 T03 T06 T05 T07 T08 T04 T09 T10 T11 T12 T13 T14',
    '字幕字体': 'T01 T02 T03 T05 T06 T07 T04',
    '逐字': 'C02 C12 F005 F002',
    '工程字幕': 'C01 C02 C05 T01 T03 V04',
    '字幕动效': 'C02 C03 C04 C05 C08 C09 C11 C12 F005 F018 F019 O01 O27',
}

CARD_ID = re.compile(r"[pslovfkatcrn][0-9]{2,4}", re.I)
SCENE_ID = re.compile(r"M[0-9]+", re.I)
HOT = "L01 L02 L04 L05 S027 S028 S001 S055 S029 V02 V01 V04 P49 S020 P42".split()
DETAILS = (
    "use", "input", "output", "how", "avoid", "tags", "parent", "template",
    "params", "command", "url", "detail", "origin", "project", "model", "gender",
    "sid", "family", "weight", "pitch", "pace", "variation", "pitchHz", "duration",
    "sampleRate", "related", "version", "license", "font_missing", "script", "engine",
)


def read(p):
    return json.loads(p.read_text("utf-8-sig"))


def scene_terms(kits, selectors, parser):
    """Expand workbench IDs into ordered card IDs. A scheme is not a card."""
    lookup = {s["key"].casefold(): s for s in kits}
    lookup.update({s["name"].casefold(): s for s in kits})
    result = []
    for value, required in selectors:
        word = value.strip().casefold()
        if required or SCENE_ID.fullmatch(word):
            scene = lookup.get(word)
            if scene is None:
                parser.error(f"没有方案 {value}，请用 --scenes 查看名称与编号。")
            result.extend(k.casefold() for k in scene["keys"])
        elif word:
            result.append(word)
    return list(dict.fromkeys(result))


def make_aliases(kits):
    # Keep curated recommendations ahead of scene members for free-text searches.
    result = {name: ids.split() for name, ids in ALIASES.items()}
    for scene in kits:
        name = scene["name"].casefold()
        result[name] = list(dict.fromkeys(result.get(name, []) + scene["keys"]))
    return result


def score(item, terms, exact_order, aliases, list_all):
    k = item["key"]
    kid = k.casefold()
    if exact_order:
        return exact_order.get(kid, 0)
    if not terms:
        return 100 - HOT.index(k) if k in HOT else int(list_all)
    fields = [str(item.get(t, "")).casefold() for t in (
        "zh", "name", "tags", "use", "repo", "group", "input", "output", "how",
        "template", "detail", "state", "family", "gender", "pitch", "pace", "model",
    )]
    total = 0
    for i, word in enumerate(terms):
        extra = aliases.get(word, [])
        if word == kid:
            total += 10000 - i
        elif CARD_ID.fullmatch(word):
            continue
        elif word == fields[1]:
            total += 700
        elif k in extra:
            total += 550 - extra.index(k)
        else:
            total += max((180 - 10*j for j, text in enumerate(fields) if word in text), default=0)
    if not total:
        return 0
    return total + int(item.get("level") == "tested") * 18 + int(not k.startswith("F")) * 5


def resolve_card(base, item, local):
    k = item["key"]
    entry = local.get("where") or item.get("where") or item.get("file")
    path = base / entry if entry else None
    if path and not path.exists() and k.startswith("S") and item.get("file"):
        source = Path(item["file"])
        if source.is_relative_to("源码"):
            path = base / "技能" / source.relative_to("源码")
    if path and k.startswith("N"):path = path.resolve()
    ready = bool(path and path.exists())
    state = item.get("state", "本机模板") if ready else ("需本机配置" if k[0] in "LOVF" else "需还原")
    rec = dict(key=k, title=item["zh"], name=item["name"], source=item.get("repo", "本机"),
               state=state, path=str(path or ""), group=item["group"])
    rec.update((field, item[field]) for field in DETAILS if item.get(field) or field == "sid" and field in item)
    for field, missing in (("runtime", "需配置运行环境"), ("script", "需恢复脚本"), ("engine", "需配置语音环境")):
        if not item.get(field):
            continue
        target = base / item[field]
        if field == "runtime":
            rec[field] = str(target)
        if not (target.exists() if field == "runtime" else target.is_file()):
            ready = False
            rec["state"] = missing
    if item.get("demo"):
        sample = base / item["demo"]
        if k.startswith("N"):sample=sample.resolve()
        rec.update(demo=str(sample), has_demo=sample.is_file())
        if not rec["has_demo"]:
            if ready:
                rec["state"] = "需恢复样例"
            ready = False
    if k.startswith("N"):
        for name in ("packet","guide","audition","empty","still"):
            if item.get(name):rec[name]=str((base / item[name]).resolve())
    return rec, ready


def main():
    parser = argparse.ArgumentParser(description="检索 SPBZ。可混查方案和单卡编号，例如 M01 K058 T01 C05。")
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--all", action="store_true", help="含开发与维护")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--limit", type=int, help="默认显示前 15 个搜索结果，精确编号默认全部显示。0 表示不限。")
    parser.add_argument("--scene", action="append", default=[], help="指定方案编号或名称，例如 M01 或 工程剖切。可重复。")
    parser.add_argument("--scenes", action="store_true", help="按工作台顺序列出方案编号与所含单卡。")
    parser.add_argument("--tested", action="store_true", help="仅列出已实测且本机所列资源齐备的卡片。")
    parser.add_argument("--horn", action="store_true",help="仅检索牛角上的问号专区")
    parser.add_argument("--episode", type=int, choices=range(1,31), help="查找栏目期号")
    args = parser.parse_intermixed_args()
    if args.episode is not None:
        args.horn=True
        args.keys.insert(0,f"N{100+args.episode}")
    for word in list(args.keys):
        part=re.fullmatch(r"(?:《?牛角上的问号》?\s*)?第\s*0*([1-9]|[12]\d|30)\s*期",word)
        if part and (args.horn or any("牛角上的问号" in q for q in args.keys)):
            args.keys[args.keys.index(word)]=f"N{100+int(part.group(1))}"
    if args.limit is not None and args.limit < 0:
        parser.error("--limit 不能为负数。")
    base = locate()
    kits = [dict(s, key=f"M{i:02}") for i, s in enumerate(read(base / "清单/scenes.json"), 1)]
    if args.scenes:
        if args.json:
            print(json.dumps(kits, ensure_ascii=False, indent=1))
        else:
            for m in kits:
                print(m["key"], m["group"], m["name"], " ".join(m["keys"]), m["how"])
        return
    terms = scene_terms(kits, [(x, True) for x in args.scene] + [(x, False) for x in args.keys], parser)
    exact = bool(terms) and all(CARD_ID.fullmatch(word) for word in terms)
    order = {key: len(terms) - i for i, key in enumerate(terms)} if exact else {}
    aliases = make_aliases(kits)
    config = base / "本机配置/local.json"
    personal = {p["key"]: p for p in read(config)} if config.exists() else {}
    cards = read(base / "清单/cards.json")
    for source in (base / "清单/studio.json", base / "本机配置/Overlay助手/catalog.json",
                   base / "清单/horn.json", base / "本机配置/问号专区/catalog.json"):
        if source.exists():
            cards.extend(read(source))
    matches = []
    for item in cards:
        k = item["key"]
        if args.horn and not k.startswith("N"):continue
        if item.get("type") == "开发维护" and not args.all and k.casefold() not in terms:
            continue
        if args.tested and item.get("level") != "tested":
            continue
        rank = score(item, terms, order, aliases, args.all or args.tested or args.horn)
        if rank:
            rec, ready = resolve_card(base, item, personal.get(k, {}))
            if ready or not args.tested:
                matches.append((rank, rec))
    matches.sort(key=lambda p: -p[0])
    limit = args.limit if args.limit is not None else (0 if exact else 15)
    out = [r for _, r in matches[:limit or None]]
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        for v in out:
            print("{key}  {title}  ·  {name}  ·  {state}\n    {use}。输入 {input} → 输出 {output}\n    {how}\n    {path}".format(**v))
        print(f"显示 {len(out)} / {len(matches)} 条，根目录 {base}")
    if not out:
        sys.exit(1)


if __name__ == "__main__":
    main()
