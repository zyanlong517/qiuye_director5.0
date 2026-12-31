"""Validate visual review records, not the content of pixels."""
from __future__ import annotations
import re
import unicodedata

if __package__:
    from .prompt_checks import usable
    from .source_checks import cited_shots
else:
    from prompt_checks import usable
    from source_checks import cited_shots

_ROLES = {"首帧": "start", "尾帧": "end", "关键姿态": "key"}
_PENDING = re.compile(
    r"(?:^|[，。；：、！？,;:!?\n])(?:第\d+(?:镜|张|项))?(?:本镜|该镜|原图|图片|资产图|分镜图|此图|画面|状态)?"
    r"(?:仍|尚|还|暂)?(?:待(?:视觉)?(?:复核|核查|核对|确认|补图)|未(?:完成)?(?:审图|看片|看图|核图|复核)|"
    r"(?:未能|无法|未|不能|没有)(?:打开|读取|加载|查看|看到|看见)(?:该|本|此)?(?:图片|原图|资产图|分镜图|图像|嵌图|画面)|"
    r"(?:图片|原图|资产图|分镜图|图像|嵌图)(?:(?:打开|读取|加载|解码)失败|打不开|(?:无法|未能|未|不能)(?:打开|加载|读取|解码))|"
    r"(?:仅|只)(?:看了|参考|依据|根据|凭)(?:文字|提示词|剧本|文案))")
_GENERIC = re.compile(
    r"(?:已|均|全部|逐张|逐镜|逐一|图中|该|本|当前|本次|第|张|幅|项|资产图?|分镜图?|图片|画面|镜头?|"
    r"实际|内容|观察|记录|结果|检查|复核|审核|核对|确认|看过|看完|连看|查看|浏览|审图|看|完成|通过|完毕|"
    r"对照|接点|衔接|连贯|一致|正确|正常|相同|无误|无变化|无问题|无异常|未发现问题|未发现异常|"
    r"符合预期|符合要求|符合计划|符合设定|没问题|同上|无需|合格|ok|一遍|两遍|(?:承接|接)上(?:一)?镜|接下(?:一)?镜)+")
_ORDINAL = re.compile(r"第?[0-9零〇一二三四五六七八九十百两n]+(?:号)?(?:张|幅|镜头?|项|图|次|遍)")

def _norm(text):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFKC", text).casefold())

def proof_ok(text):
    if not usable(text):
        return False
    plain = re.sub(r"[ \t]+", "", unicodedata.normalize("NFKC", text))
    if re.search(r"(?:还|尚|暂|我|本次|未能|仍)?(?:没(?:有)?|未能|无法|尚未|不能|未|不具备)(?:实际|逐张|直接|亲自|完整|打开|查看|读取|看到|成功|能|进行|实际查看){0,4}(?:审图|看图|读图|查看原图|图像识别|看过图|核图|打开图片|看见图片|查看图片|看清|逐图复核|原图|本图|图像|图片)",plain):
        return False
    if _PENDING.search(plain) or _GENERIC.fullmatch(_norm(plain)):
        return False
    body = _ORDINAL.sub("", _norm(plain))
    # Counter suffixes must not make stock acknowledgements into observations.
    body = re.sub(r"[0-9_]+", "", body)
    return bool(body and not _GENERIC.fullmatch(body))

def review_issues(p, log, asset_images):
    issues = []
    if not isinstance(log, dict):
        return ["请提供逐图审图记录"]
    if p["mode"] == "B":
        old = log.get("assets")
        if (not isinstance(old, list) or len(old) != len(p["assets"])
                or not asset_images or len(asset_images) != len(old)):
            issues.append("未逐项核对独立资产图")
        else:
            seen = set()
            for asset, img, row in zip(p["assets"], asset_images, old):
                name = asset["name"]
                if (not isinstance(row, dict) or not img or row.get("name") != name
                        or row.get("sha256") != img["sha"] or row.get("status") != "通过"
                        or not proof_ok(row.get("observed"))):
                    issues.append(f"{name} 资产图有变化、待核实或缺少实际观察")
                    continue
                fact = _norm(row["observed"])
                if fact in seen:
                    issues.append(f"{name} 和其他资产复用同一观察，请分别看图")
                seen.add(fact)
    frames = log.get("frames")
    if not isinstance(frames, list) or len(frames) != len(p["shots"]):
        return issues + ["审图记录未覆盖每一镜"]
    seen, echoes = set(), {}
    # A pair's write-up may coincide with its own shot notes, but copying a
    # different group's description can otherwise go unnoticed after a swap.
    for n, shot in enumerate(p["shots"], 1):
        other = shot.get("compare")
        reason = shot.get("compareReason")
        if type(other) is int and isinstance(reason, str) and reason:
            echoes[_norm(reason)] = tuple(sorted((n, other)))
    for n, (shot, row) in enumerate(zip(p["shots"], frames), 1):
        if (not isinstance(row, dict) or type(row.get("shot")) is not int
                or row["shot"] != n or row.get("status") != "通过"):
            issues.append(f"第 {n} 镜审图记录错位或未通过")
            continue
        if p["mode"] == "B" and (row.get("moment") != _ROLES.get(shot.get("frameRole"))
                                  or row.get("expected", shot.get("frameRole")) != shot.get("frameRole")):
            issues.append(f"第 {n} 镜实际画面时刻与设定用途不符")
        if not all(proof_ok(row.get(k)) for k in ("observed", "cut")):
            issues.append(f"第 {n} 镜缺实际图中事实或接点，请复看原图和邻镜")
        else:
            facts = (_norm(row["observed"]), _norm(row["cut"]))
            if facts in seen:
                issues.append(f"第 {n} 镜与其他镜复用同一观察和接点")
            seen.add(facts)
        # review_frames writes compare and echo on the earlier half of each pair.
        other = shot.get("compare", 0)
        if other and (type(other) is not int or other == n or not 1 <= other <= len(frames)):
            issues.append(f"第 {n} 镜分镜对照镜号无效，请先纠正分镜")
            continue
        if not other:
            if row.get("compare") is not None or row.get("echo"):
                issues.append(f"第 {n} 镜没有对照，审图记录仍保留旧对照")
            continue
        if (other > n or "compare" in row) and (type(row.get("compare")) is not int or row["compare"] != other):
            issues.append(f"第 {n} 镜的审图对照镜号应为 {other}，请重新核对两张图")
        if other < n and not row.get("echo"):
            continue
        echo = row.get("echo")
        pair = tuple(sorted((n, other)))
        if not proof_ok(echo):
            issues.append(f"请将第 {n} 镜与第 {other} 镜一起看，填写 echo 记录实际变化")
        elif (not cited_shots(echo).issubset(pair)
                or echoes.setdefault(_norm(echo), pair) != pair):
            issues.append(f"第 {n} 镜的 echo 与其他对照组混用，请只记录本组 {pair[0]}、{pair[1]} 的差别")
    if not proof_ok(log.get("sequence")):
        issues.append("请按成片顺序连看，填写 sequence 说明关键动作如何导致结果")
    return issues
