#!/usr/bin/env python3
"""Resolve B/C method citations against installed evidence, and audit paired shots."""
from __future__ import annotations
import argparse
import functools
import json
import re
import unicodedata
from pathlib import Path

REF = Path(__file__).resolve().parents[1] / "references"
CARD = re.compile(r"(?<![A-Za-z0-9])QS-[A-Z]\d{2}(?![A-Za-z0-9])")
CASE = re.compile(r"(?<![A-Za-z0-9])QS-\d{3}(?![A-Za-z0-9])")
QS = re.compile(r"(?<![A-Za-z0-9])QS-[A-Za-z0-9]+", re.I)
LOC = re.compile(r"(.+?)\s*第\s*([0-9]+(?:\s*[、,，]\s*[0-9]+)*)\s*行")
CITATION = ("案例与原表位置", "参考案例", "原表位置", "原文摘录及对应关系", "原文摘录")
METHOD = ("秋拾方法依据", "方法", "方法编号", "方法名称")
ORIGINAL = re.compile(r"原创(?:补充)?设计|未引用(?:具体)?案例|只用方法卡")


def compact(value):
    return "".join(unicodedata.normalize("NFKC", value).split())


@functools.lru_cache(maxsize=2)
def _load(path, modified_ns, size):
    if path.suffix == ".md":
        data = re.findall(r"^### (QS-[A-Z]\d{2})｜(.+)$", path.read_text(encoding="utf-8"), re.M)
        if not data or len(data) != len(dict(data)):
            raise ValueError("方法库标题缺失或编号重复")
        return dict(data)
    index = {}
    with path.open(encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            row = json.loads(line)
            key = (row["case_id"], row["sheet"], row["row"])
            if key in index:
                raise ValueError(f"同一案例位置有多行证据 {key}")
            index[key] = (row["source_file"], row["text"])
    return index


def _index(name):
    path = REF / name
    info = path.stat()
    return _load(path, info.st_mtime_ns, info.st_size)


def cards():
    return _index("qiushi-method-library.md")


def evidence():
    return _index("method-card-evidence.jsonl")


def _name_ok(name, source):
    # A book-title wrapper may surround a basename which already contains 《…》.
    allowed = [source, Path(source).stem]
    return compact(name) in {compact(v) for x in allowed for v in (x, f"《{x}》")}


def _verify(row):
    """Accept the two viewer layouts, never substitute a hit from another row."""
    if "案例与原表位置" in row:
        if "原表位置" in row or "参考案例" in row:
            return "两套案例位置请保留一套"
        fields = re.split(r"[\n｜|]", row["案例与原表位置"].strip(), maxsplit=1)
        if len(fields) != 2:
            return "案例与原表位置请分两行写，第一行写案例号及文件名，第二行写工作表及行号"
        ref, place = fields
    else:
        ref, place = row.get("参考案例", ""), row.get("原表位置", "")
    ref = ref.strip()
    match = CASE.match(ref)
    if not match:
        return "引用须用案例编号 QS-三位数字，方法号不能作案例号。无出处则移除摘录与表格位置，注明原创补充设计"
    case = match.group()
    source = ref[match.end():].lstrip(" ·:：｜|\t")
    loc = LOC.fullmatch(place.strip())
    if not loc:
        return f"{case} 原表位置须含真实工作表及行号，如 Sheet1 第 10 行"
    sheet = loc[1].strip()
    nums = [int(x) for x in re.split(r"[、,，]", loc[2])]
    if len(set(nums)) != len(nums):
        return "每个来源行号只列一次"
    if "原文摘录及对应关系" in row and "原文摘录" in row:
        return "原文摘录只保留一个栏目"
    # B uses line 1 for quotes and following lines for the author's application.
    quote = row.get("原文摘录", row.get("原文摘录及对应关系", "").strip().partition("\n")[0])
    parts = re.split(r'(?<=[”」"])\s*[/／、]\s*(?=[“「"])', quote.strip())
    if len(parts) != len(nums):
        return "原文与行号应逐一对应，多段写成“第一段” / “第二段”"
    table = evidence()
    for number, value in zip(nums, parts):
        key = (case, sheet, number)
        label = f"{case} {sheet} 第 {number} 行"
        if key not in table:
            return f"{label} 在内置证据库中不存在"
        actual, text = table[key]
        if not _name_ok(source, actual):
            return f"{label} 原文件应为《{actual}》"
        if (value[:1], value[-1:]) in {("“","”"), ("「","」"), ('"','"')}:
            value = value[1:-1]
        if not compact(value) or compact(value) not in compact(text):
            return f"{label} 找不到这段原文，请回查该行原句，改写另列"
    return None


def _method(row, strict):
    errors = []
    heading = " ".join(str(row.get(k, "")) for k in METHOD).strip()
    text = "\n".join(row.values())
    codes = set(QS.findall(text))
    ids = CARD.findall(heading)
    for code in sorted(codes):
        if not CASE.fullmatch(code) and code not in cards():
            errors.append(f"方法库中找不到 {code}，请核对正式编号")
    if strict:
        if len(ids) == 1:
            code = ids[0]
            title = CARD.sub("", heading).strip(" \r\n\t｜|·:：")
            if code in cards() and compact(title) != compact(cards()[code]):
                errors.append(f"方法名须与 {code} 对应，正式标题为「{cards()[code]}」，本片短名请另列")
        elif ids or "原创" not in heading or any(CARD.fullmatch(c) for c in codes):
            errors.append("请在「方法」栏填一条正式方法号与原名，或写「原创补充设计」")
    # A source cell or explicit case number takes precedence over an original-work label.
    if (any(k in row for k in CITATION) or CASE.search(text)
            or re.search(r"第\s*\d+\s*行", row.get("案例证据", ""))
            or any("原文" in key or "摘录" in key or "行号" in key for key in row)):
        problem = _verify(row)
        if problem:
            errors.append(problem)
        elif strict and len(CASE.findall(text)) > 1:
            errors.append("一项只写一个案例，其他来源分项列出")
    elif strict and not ORIGINAL.search(text):
        errors.append("无核实案例时，请在来源说明中写「原创补充设计」，不要编造原表或引文")
    return errors


# Only explicit shot references count. A four-digit year, a source row or a
# method's range of application is not itself a cross-cut comparison.
_NUMBER = r"(?:\d+|[一二三四五六七八九十]{1,3})"
_CITED = re.compile(
    r"第\s*("+_NUMBER+r")\s*(?:[、,，与和及↔→]\s*第?\s*("+_NUMBER+r")\s*)?镜"
    r"|(?:镜号|镜头)\s*([0-9]{1,3})(?!\d|\s*(?:[.:：分秒帧年倍次组个]|mm|fps))"
    r"|(?<=[、与和及↔→])\s*([0-9]{1,3})\s*镜")
_APPLICATION = ("本片怎么用", "本片用法", "本片拍法", "本片改写", "具体做法", "对照说明", "前后对照", "前后呼应")
_OPPOSITES = (("插进|插入|插上|插回|塞进|塞入", "抽出|抽走|抽回|拔出|拔掉|拔走|取出"),
              ("放下|放回|放入", "拿起|拿走|取出|取走"),
              ("戴上|戴好|系上", "摘下|取下|解开"),
              ("推开|打开|拉开", "关上|合上|关紧|关闭"))


def _number(raw):
    if raw.isdigit():
        return int(raw)
    digits = "零一二三四五六七八九"
    a, sep, b = raw.partition("十")
    if sep and a in digits and b in digits:
        return (digits.index(a) if a else 1) * 10 + digits.index(b)
    return digits.index(raw) if raw in digits else 0


def cited_shots(text):
    return {_number(n) for m in _CITED.finditer(text) for n in m.groups() if n}


def _object(part, verb):
    # Match both “抽走筷子” and “把同一双筷子抽走”. Avoid inferring a pair
    # from unlike objects or the mere occurrence of two opposite verbs.
    before, after = part[:verb.start()], part[verb.end():]
    noun = re.split(r"[把将]", before)[-1] if re.search("[把将]",before) else after
    noun = re.sub(r"^(?:(?:同一|那一|这|那|一)[只根双件扇个条把块支张枚]*|了)+","",noun)
    return re.split(r"[，,。；;、]|然后|接着|再",noun)[0]


def _declared_pair(row):
    for key in (*_APPLICATION, "原文摘录及对应关系"):
        text = row.get(key,"")
        if key == "原文摘录及对应关系":
            # This format puts the source quotation first. Its own shot
            # numbers must not be treated as references to the finished cut.
            text = text.strip().partition("\n")[2]
        text = compact(text)
        ids = cited_shots(text)
        if len(ids)!=2:
            continue
        if re.search(r"(?:不作|不要|无需|没有|取消|并非|不做|不设|不构成|不形成|不用)(?:前后|双向)?(?:对照|呼应|对比)",text):
            continue
        if key in ("对照说明","前后对照","前后呼应") or re.search(r"呼应|对照|前后对比|形成反差", text):
            return tuple(sorted(ids))
        labels = list(_CITED.finditer(text))
        if len(labels)!=2:
            continue
        first, second = text[labels[0].end():labels[1].start()], text[labels[1].end():]
        for a,b in _OPPOSITES:
            for left,right in ((a,b),(b,a)):
                x,y = re.search(left,first),re.search(right,second)
                if x and y:
                    one,two = _object(first,x),_object(second,y)
                    if one and one==two:
                        return tuple(sorted(ids))
    return None


def _pairs(shots, methods, strict):
    errors = []
    valid = set()
    reasons = {}
    for no, shot in enumerate(shots, 1):
        other = shot.get("compare")
        reason = shot.get("compareReason")
        if "compare" not in shot:
            if strict and reason is not None:
                errors.append(f"第 {no} 镜只有对照说明，无对照镜号")
            continue
        if (type(other) is not int or other == no or not 1 <= other <= len(shots)
                or shots[other - 1].get("compare") != no):
            errors.append(f"第 {no} 镜前后对照须指向另一镜，且能原路返回")
            continue
        valid.add(tuple(sorted((no,other))))
        if not strict and reason is None:
            continue
        if (not isinstance(reason, str) or not reason.strip() or
                re.fullmatch(r"(?:前后|两镜|镜头|首尾)?(?:对照|呼应|对比)|同上|待填|占位|TODO", compact(reason).strip("。.!！"))):
            errors.append(f"第 {no} 镜与第 {other} 镜缺具体 compareReason，请说明什么再次出现、有何变化")
            continue
        pair = tuple(sorted((no, other)))
        if strict and reasons.setdefault(compact(reason), pair) != pair:
            errors.append(f"第 {no} 镜沿用了其他组的对照说明，请写出本组变化")
        if not cited_shots(reason).issubset(pair):
            errors.append(f"第 {no} 镜 compareReason 引用了这组对照以外的镜号，重排后请更新")
    for i,row in enumerate(methods, 1):
        declared = _declared_pair(row) if strict else None
        if "对照镜号" not in row:
            if declared:
                errors.append(f"方法依据第 {i} 项明确对照第 {declared[0]}、{declared[1]} 镜，请另填对照镜号，并核对页面双向对照")
            continue
        match = re.fullmatch(r"([0-9]+)\s*(?:、|与|和|,|，|↔|→)\s*([0-9]+)",row["对照镜号"].strip())
        actual = tuple(sorted(map(int, match.groups()))) if match else None
        if actual not in valid:
            errors.append(f"方法依据第 {i} 项的对照镜号与页面双向对照不一致，按最终镜号核对或删去无关对照")
        elif declared and actual!=declared:
            errors.append(f"方法依据第 {i} 项的文字在对照第 {declared[0]}、{declared[1]} 镜，与填写的对照镜号不一致")
    return errors


def check_sources(project, strict=True):
    """Return blocking messages. Semantic suitability still needs human review."""
    errors = []
    try:
        methods, shots = project["methods"], project["shots"]
        if not isinstance(methods, list) or not methods or not isinstance(shots, list):
            return ["缺 methods 或 shots 数组"]
        for i, row in enumerate(methods, 1):
            if not isinstance(row, dict) or not all(isinstance(x, str) for x in row.values()):
                return [f"方法依据第 {i} 项需为栏目与文字"]
            errors.extend(f"方法依据第 {i} 项 · {msg}" for msg in _method(row, strict))
        errors.extend(_pairs(shots, methods, strict))
    except (OSError, KeyError, ValueError, AttributeError, TypeError) as exc:
        errors.append(f"方法或对照核查未完成，请检查项目字段与资料库文件（{exc}）")
    return errors


def main():
    cli = argparse.ArgumentParser(description="核对分镜依据，或从内置库生成一条可复用的出处。")
    use = cli.add_mutually_exclusive_group(required=True)
    use.add_argument("--project", type=Path, help="项目 JSON")
    use.add_argument("--card", help="方法号")
    cli.add_argument("--case", help="案例号")
    cli.add_argument("--sheet", default="Sheet1")
    cli.add_argument("--row", type=int)
    cli.add_argument("--quote", help="须逐字出现在选定的来源行")
    args = cli.parse_args()
    if args.project:
        errors = check_sources(json.loads(args.project.read_text(encoding="utf-8-sig")))
        if errors:
            raise SystemExit("\n".join(errors))
        print("已核对方法出处与双向对照，仍需复看画面与适用条件。")
        return
    if args.card not in cards():
        cli.error("请使用方法库里的正式方法编号")
    entry = {"方法": f"{args.card}｜{cards()[args.card]}"}
    if args.case or args.row is not None or args.quote is not None:
        key = (args.case, args.sheet, args.row)
        if key not in evidence():
            cli.error("需要匹配的 --case、--sheet、--row")
        filename, raw = evidence()[key]
        if not args.quote:
            print(f"{filename}  {args.sheet}  第 {args.row} 行\n{raw}")
            return
        entry.update(参考案例=f"{args.case} · {filename}", 原表位置=f"{args.sheet} 第 {args.row} 行",
                     原文摘录=f"“{args.quote}”")
        issue = _verify(entry)
        if issue:
            cli.error(issue)
    print(json.dumps(entry, ensure_ascii=False))


if __name__ == "__main__":
    main()
