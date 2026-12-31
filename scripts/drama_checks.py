"""Scene-level checks for a finished episode or short, independent of shot plans."""
import math
import re


def _text(value):
    return isinstance(value, str) and value.strip().lower() not in {
        "", "-", "—", "略", "同上", "待补", "待定", "待填", "todo", "tbd"
    }


def _seconds(data, key, report, default=0.0, positive=False):
    value = data.get(key, default)
    if (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and (value > 0 if positive else value >= 0)):
        return float(value)
    report(key + (" 须为正数" if positive else " 须为非负数"))
    return default


def _spoken_seconds(lines, rate):
    return sum(len(re.findall(r"[\u3400-\u9fffA-Za-z0-9]", line)) for line in lines) / rate


def _lines(scene, strict, report):
    """Heartfelt silence can answer a question. An unheard thought cannot."""
    mode = scene.get("dialogue_mode")
    turns = scene.get("dialogue_turns", [])
    if not isinstance(turns, list):
        report("dialogue_turns 应为数组")
        turns = []
    if not strict and not turns and _text(scene.get("key_dialogue")):
        turns = [scene["key_dialogue"]]
    if mode in ("visual", "silent"):
        if not _text(scene.get("silent_reason")):
            report("无口述场次缺 silent_reason，请写清动作或声音承担的变化")
        if turns or _text(scene.get("key_dialogue")) and scene["key_dialogue"].strip() not in ("无", "无对白"):
            report("无口述场出现台词，请核对模式并把口述纳入计时")
        return []
    if not strict and not mode:
        mode = "dialogue" if turns else "silent"
        if mode == "silent":
            return []
    if mode not in ("dialogue", "mixed", "monologue"):
        report("dialogue_mode 请选 dialogue / mixed / monologue / visual / silent")
        return []
    spoken, speakers = [], set()
    for i, turn in enumerate(turns, 1):
        if not strict and _text(turn):
            spoken.append(turn)
            # Older lists held only the lines, so speaker identity is not known.
            speakers.add(i)
            continue
        if not isinstance(turn, dict) or not _text(turn.get("speaker")) or not _text(turn.get("text")):
            report(f"dialogue_turns 第 {i} 条须含 speaker 与实际台词 text")
            continue
        channel = turn.get("channel", "speech")
        if channel not in ("speech", "inner", "narration"):
            report(f"第 {i} 条 channel 应为 speech / inner / narration")
        if channel == "speech":
            speakers.add(turn["speaker"].strip())
        spoken.append(turn["text"])
    if not spoken:
        report("缺完整 dialogue_turns，不能只留台词摘要")
    people = scene.get("participants")
    if strict and isinstance(people, list) and people:
        unlisted = speakers - {name.strip() for name in people if _text(name)}
        if unlisted:
            report("参与名单未登记说话人 " + "、".join(sorted(unlisted)) + "，画外交流也要记名")
    exchange = strict or (isinstance(people, list) and len(people) > 1)
    if mode in ("dialogue", "mixed") and exchange:
        if not speakers:
            report("交流场没有说出口的台词，核对独白和对白的区别")
        elif len(speakers) == 1 and not any(
                _text(scene.get(k)) and scene[k].strip() != "无"
                for k in ("response_action", "deferred_response")):
            report("只听见一方，缺少对方回应。补实际接话、动作回应或注明中断及承接处")
    return spoken


def check_drama(payload, errors):
    """Append problems; generic scene checks are done by the calling validator."""
    if payload.get("mode") not in ("E", "short_drama"):
        return
    scenes = payload.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        return
    version = re.fullmatch(r"[vV]?(\d+)\.(\d+)(?:\.\d+)?", str(payload.get("schema_version", "")).strip())
    strict = not version or tuple(map(int, version.groups())) >= (5, 1)
    target = 0.0
    if "target_duration_seconds" in payload:
        target = _seconds(payload, "target_duration_seconds", errors.append, positive=True)
    total, timed = 0.0, 0
    for n, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            continue
        def report(message):
            errors.append(f"第 {n} 场{message}")
        if strict and (not _text(scene.get("action")) or scene["action"].strip() == "无"):
            report("缺 action，写出实际发生的动作或可感知的变化")
        spoken = _lines(scene, strict, report)
        if "duration_seconds" not in scene:
            if target:
                report("缺 duration_seconds，无法核对本集时长")
            continue
        duration = _seconds(scene, "duration_seconds", report, positive=True)
        if not duration:
            continue
        timed += 1
        total += duration
        cps = _seconds(scene, "dialogue_speed_cps", report, 4.0, positive=True)
        audio = _seconds(scene, "audio_min_seconds", report)
        if not audio:
            audio = _spoken_seconds(spoken, cps)
        visual = _seconds(scene, "visual_min_seconds", report)
        used = max(audio, visual) + sum(_seconds(scene, k, report) for k in ("pause_seconds", "reaction_seconds"))
        if used > duration + 1e-6:
            report(f"安排 {duration:g} 秒，声画与额外反应约需 {used:.2f} 秒，需复读或调整")
        # A review trigger for substantial unexplained time, never a dialogue quota.
        elif (scene.get("dialogue_mode") in ("dialogue", "mixed")
              and duration - used > max(8, duration / 2) and not _text(scene.get("timing_note"))):
            report(f"约 {duration-used:.2f} 秒未说明。核对动作、停顿与回应，保留长留白可写 timing_note")
    if target and timed == len(scenes):
        tolerance = target * 0.05
        if payload.get("exact_duration") is True:
            fps = _seconds(payload, "fps", errors.append)
            tolerance = 0.5 / fps if fps >= 1 else 0.0
        if abs(total - target) > tolerance + 1e-6:
            errors.append(f"逐场合计 {total:.2f} 秒与目标 {target:g} 秒不符，请按实际表演调整")


# Only punctuation belonging to a number survives dialogue cleanup. Keep its
# source index: a minus sign in a sound cue must remain inside the same quote.
_MARK = re.compile(
    r"(?<=\d)[ \t　]*([.,，．:：/／~～〜–—])(?=[ \t　]*[+\-−＋－]?\d)"
    r"|([.．])(?=\d)"
    r"|([+\-−＋－﹣±])(?=[ \t　]*[.．]?\d)"
    r"|(?<=\d)[ \t　]*([%％‰+＋])")
_MARK_MAP = str.maketrans("，．：／～〜–—−＋－﹣％", ",.:/~~---+--%")
_DIGITS = str.maketrans("０１２３４５６７８９", "0123456789")


def number_marks(text):
    return {m.start(m.lastindex): m[m.lastindex].translate(_MARK_MAP)
            for m in _MARK.finditer(text)}


def compact_text(text, ignored):
    marks = number_marks(text)
    return "".join(marks.get(i, ch) for i, ch in enumerate(text)
                   if i in marks or (not ch.isspace() and ch not in ignored)).translate(_DIGITS)


def partial_number(text, start, end):
    """Reject a numeric substring even if punctuation is on the other side."""
    return (start < end and (
        (start and text[start].isdigit() and
         (text[start-1].isdigit() or text[start-1] in "+-±.,:/~"))
        or (end < len(text) and text[end-1].isdigit() and
            (text[end].isdigit() or text[end] in "+-±.,:/~%‰"))))


def _literal(txt):
    return compact_text(str(txt), "*#_~|-—。，、；：,.!?！？…‘’“”\"'（）()【】「」:").casefold()


def _planned(scene):
    """Keep the identity and the words together, including repeated lines."""
    turns = scene.get("dialogue_turns", []) if isinstance(scene, dict) else []
    for item in turns if isinstance(turns, list) else []:
        who, line = (item.get("speaker"), item.get("text")) if isinstance(item, dict) else ("", item)
        if _text(line):
            yield who.strip() if _text(who) else "", _literal(line)


# The internal reading copy may use numbered scene slugs or plain text.
_NUM = r"[0-9零〇一二三四五六七八九十百两]+"
_SLUG = re.compile(
    rf"^[【\[]?\s*((?:第\s*{_NUM}\s*场|(?:场景?|SCENE)\s*{_NUM}|S\d+)"
    rf"|(?:\d+\s*[-－—]\s*\d+)|\d+(?=$|[\s.、]))(?=$|[\s.、:：·｜|/【】\]（(])", re.I)
_NON_SPEAKERS = set(("片名 剧名 标题 短片剧本 集数 时长 预计时长 总时长 时间 时段 编剧 人物 在场人物 角色 出场人物 地点 场景 场次 内景 外景 "
                     "动作 画面 环境 环境音 画面字 字幕 音效 声音 音乐 同期声 屏显 屏幕字 屏幕文字 字卡 片尾 片头 转场 切至 "
                     "提示 备注 说明 估时 SFX BGM INT EXT").split())
_EXTRA_NAME = re.compile(
    r"^([\w·]{1,20})(?=\s*[:：（(]|\s*[“「\"]|[\u3000\t]| {2,}|(?<=[\u3400-\u9fff]) (?=[\u3400-\u9fff]))")
_CUES = re.compile(r"^(?:[\s:：]|（[^）]*）|\([^)]*\))+")


def _scan(scenes, text):
    """Keep unmarked prose separate. A heading is not evidence of an action."""
    names = {name for s in scenes for name, _ in _planned(s) if name}
    labels = "|".join(map(re.escape, sorted(names, key=len, reverse=True)))
    known = re.compile(r"^(" + labels + r")(?=[\s:：（(「“\"])") if labels else None
    blocks = [{"id": "", "rows": [], "speech": []}]
    for raw in text.splitlines():
        row = re.sub(r"[*_]", "", raw).strip().lstrip("> ").strip().strip("~").strip()
        if not row:
            continue
        heading = _SLUG.match(row.lstrip("# ").strip())
        if heading:
            slug = re.sub(r"[-－—]", "/", heading[1])
            blocks.append({"id": _literal(slug), "rows": [], "speech": []})
            continue
        if row.startswith("#"):
            continue
        block = blocks[-1]
        if block["id"] and not block["rows"] and re.match(r"^[^，。！？：:]{1,30}\s+(内|外|内外|内景|外景)\s", row):
            continue  # Location, INT/EXT, time and cast on the line below a scene number.
        block["rows"].append(row)
        if row.startswith(("▲", "△", "◆", "●", "【", "（", "(")):
            continue
        match = known.match(row) if known else None
        if not match:
            match = _EXTRA_NAME.match(row)
            if match and (match[1].upper() in _NON_SPEAKERS or match[1].isdigit()):
                continue
        if match:
            body = _literal(_CUES.sub("", row[match.end():]))
            if body:
                block["speech"].append((match[1], body))
        elif re.fullmatch(r'[“「"].+[”」"]', row):
            block["speech"].append(("", _literal(row)))
    return blocks


def _estimate_change(scene, actual, label, errors):
    """A new script invalidates the old read time. Estimate only to guide revision."""
    def seconds(key, fallback=0.0):
        return _seconds(scene, key, lambda _: None, fallback, positive=fallback > 0)
    budget = seconds("duration_seconds")
    if not budget:
        return
    speech = _spoken_seconds((line for _, line in actual), seconds("dialogue_speed_cps", 4.0))
    used = max(speech, seconds("visual_min_seconds")) + seconds("pause_seconds") + seconds("reaction_seconds")
    if used > budget + 1e-6:
        errors.append(f"{label}预算 {budget:g} 秒，改稿后口述约 {speech:.2f} 秒，"
                      f"含声画及额外停顿约需 {used:.2f} 秒，请重读并更新计时")


def _match_turns(scenes, block, label, errors, complete):
    expected = [turn for sc in scenes for turn in _planned(sc)]
    actual = block["speech"]
    if not actual:
        # A prose-only clean draft may have no speaker labels.
        text = _literal("\n".join(row for row in block["rows"] if not row.startswith(("▲", "△", "◆", "●"))))
        pos = 0
        for i, (_, line) in enumerate(expected, 1):
            found = text.find(line, pos)
            while found >= 0 and partial_number(text, found, found + len(line)):
                found = text.find(line, found + 1)
            if found < 0:
                errors.append(f"{label}第 {i} 句在定稿中缺失、次序或措辞有变，请按净台词重新核时")
                return
            pos = found + len(line)
        return
    if complete and len(actual) != len(expected):
        if len(scenes) == 1 and scenes[0].get("dialogue_mode") in ("silent", "visual"):
            errors.append(f"{label}计划无口述，正文却有台词，请改正场次或补录并重新核时")
        else:
            errors.append(f"{label}计划 {len(expected)} 句，正文 {len(actual)} 句，请核对增删并重新核时")
    if complete:
        extra = sorted({name for name, _ in actual if name} - {name for name, _ in expected})
        if extra and (not expected or any(name for name, _ in expected)):
            errors.append(f"{label}定稿出现未登记的说话人 {'、'.join(extra)}，请核对角色名与台词")
        if len(scenes) == 1 and [v for _, v in expected] != [v for _, v in actual]:
            _estimate_change(scenes[0], actual, label, errors)
    for i, (who, line) in enumerate(expected, 1):
        if i > len(actual):
            break
        other, words = actual[i-1]
        if words != line:
            errors.append(f"{label}第 {i} 句在定稿中缺失、次序或措辞有变，请按净台词重新核时")
            break
        if who and other and who != other:
            errors.append(f"{label}第 {i} 句说话人应为{who}，定稿写成{other}，请核对角色和台词")
            break


def _match_script(scenes, text, errors, complete):
    blocks = _scan(scenes, text)
    if len(blocks) == 1:
        # Without boundaries, compare the whole episode but do not infer scene timing.
        _match_turns(scenes, blocks[0], "第 1 场" if len(scenes) == 1 else "全稿", errors, complete)
        return []
    preamble, parts = blocks[0], blocks[1:]
    if len(parts) != len(scenes):
        errors.append(f"定稿识别到 {len(parts)} 场，计划 {len(scenes)} 场，请核对漏场和场标")
    if len({b["id"] for b in parts}) != len(parts):
        errors.append("定稿场号重复，请核对场次和顺序")
    if any(who for who, _ in preamble["speech"]):
        errors.append("场标前出现发言，请将开场台词放进相应场次再核时")
    for n, (scene, part) in enumerate(zip(scenes, parts), 1):
        if not _literal("".join(part["rows"])):
            errors.append(f"第 {n} 场只有场标，缺正文")
        _match_turns([scene], part, f"第 {n} 场", errors, complete)
    return [_literal("\n".join(part["rows"])) for part in parts]


def check_performance(payload, final_text, errors):
    """Check supplied excerpts against performance, never against a synopsis."""
    scenes = payload.get("scenes")
    if not isinstance(scenes, list):
        return
    script = _literal(final_text) if final_text is not None else None
    history, bodies = [], []
    if script is not None:
        if not script:
            errors.append("定稿正文为空")
            return
        if all(isinstance(sc, dict) for sc in scenes):
            bodies = _match_script(scenes, final_text, errors, payload.get("mode") in ("E", "short_drama"))
    for n, sc in enumerate(scenes, 1):
        if not isinstance(sc, dict):
            continue
        spoken = [line for _, line in _planned(sc)]

        visible = [_literal(sc.get("action", "")), *spoken]
        history.extend(visible)
        if "turn_evidence" not in sc:
            continue
        evidence = sc["turn_evidence"]
        if (not isinstance(evidence, list) or len(evidence) != 2
                or not all(_text(s) and len(_literal(s)) >= 2 for s in evidence)):
            errors.append(f"第 {n} 场 turn_evidence 需摘录两段可辨认的原文，先触发、后选择")
            continue
        trigger, decision = map(_literal, evidence)
        if trigger == decision:
            errors.append(f"第 {n} 场不能用同一段文字同时证明动因与选择")
        if not any(trigger in v for v in history):
            errors.append(f"第 {n} 场的转折依据未出现在本场或前场的动作、台词中")
        if not any(decision in v for v in visible):
            errors.append(f"第 {n} 场的选择在本场动作、台词中找不到")
        if script is not None:
            prior = "".join(bodies[:n-1]) if bodies else ""
            current = prior + bodies[n-1] if n <= len(bodies) else script
            first = current.find(trigger)
            if first < 0 or current.find(decision, max(len(prior), first + len(trigger))) < 0:
                errors.append(f"第 {n} 场定稿中找不到先出现的依据和随后的选择，核对两段原文与次序")


_CLOCK = re.compile(
    r"(?<!\d)(?:[01]?\d|2[0-3])[:：][0-5]\d(?!\d)|"
    r"(?:早上|上午|中午|下午|今晚|晚上|凌晨|深夜)?[零一二两三四五六七八九十\d]{1,3}点"
    r"(?:半|[零一二三四五六七八九十\d]{1,3}分?)?"
)


def _clock_mentions(text):
    """Collect possible times for review, ignoring common quantity uses of 一点."""
    found = {}
    for match in _CLOCK.finditer(text):
        value = match.group()
        if value == "一点":
            before = text[max(0, match.start() - 4):match.start()]
            after = text[match.end():match.end() + 4]
            # Keep explicit clock contexts, including 一点整 and 一点钟.
            if not re.match(r"钟|整|一刻|三刻|左右|准时|以前|以后|之前|之后", after):
                if re.search(r"(?:[剩沾蘸洒撒留加带抹倒挤捏拿吃喝快慢远近少多差]|[留带沾][了着]|[有洒撒加差晚早]了|透出)$", before):
                    continue
                if re.match(r"儿|点|都不|也不|水|血|墨|亮光|痕迹|力气|动静|消息", after):
                    continue
        found[value] = None
    return list(found)


def drama_notes(payload, final_text=None):
    # Direct the reread to candidate lines. These are never forbidden phrases.
    scenes = payload.get("scenes", [])
    if final_text and isinstance(scenes, list):
        blocks = _scan(scenes, final_text)
        parsed = [t for b in blocks for t in b["speech"]]
        if len(blocks) == 1 and len(scenes) > 1:
            yield "未辨认出分场标记，只核对全稿的发言顺序。逐场检查停顿、无对白段与时长。"
        if any(not name for name, _ in parsed):
            yield "引号中的原话缺说话人，请人工核对角色、画面字和台词。"
        if parsed and any(not b["speech"] and any(_planned(sc)) for b, sc in zip(blocks[1:], scenes)):
            yield "有场次未辨认出逐行发言，只查全文摘句。请按场核对说话人、台词与时长。"
        count = sum(len(s["dialogue_turns"]) for s in scenes
                    if isinstance(s, dict) and isinstance(s.get("dialogue_turns"), list))
        if len(parsed) > count:
            yield f"正文认出了 {len(parsed)} 条发言、计划只计了 {count} 条。核对新增台词和引号中的画面字，必要时重新计时。"
        elif count and not parsed:
            yield "未辨认出逐行发言，仅按全文摘句核对。另查否定词和数字，建议每次发言用角色名和空格起行。"
    for n, sc in enumerate(scenes if isinstance(scenes, list) else [], 1):
        if not isinstance(sc, dict):
            continue
        lines = sc.get("dialogue_turns", [])
        spoken = []
        for i, item in enumerate(lines if isinstance(lines, list) else [], 1):
            line = item.get("text") if isinstance(item, dict) else item
            if not _text(line):
                continue
            spoken.append(line)
            if re.search(r"(?:你|我们|人)(?:应该|一定要|必须)(?:学会|懂得|明白|珍惜)|"
                         r"我(?:现在|这才|终于|总算){1,3}(?:懂|明白|理解)|良苦用心|我们一起努力", line):
                yield f"第 {n} 场第 {i} 句“{line[:24]}”可能在替人物点题。试去掉这句话，看行动是否已经表达，若是角色本人的说话习惯可保留。"
        text = " ".join([str(sc.get("action","")), *spoken])
        times = _clock_mentions(text)
        if len(times) > 1:
            yield f"第 {n} 场出现{'、'.join(times[:6])}。按实际日期核对先后，分开事发时间和人物说法。若都能成立，不能仅靠时间差下结论。"
