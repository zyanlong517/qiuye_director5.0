"""Check declared restrictions in both the plan and the actual sound/visual directions.
Only explicit contradictions block release. Creative and timing questions stay advisory.
"""
import re

if __package__:
    from .prompt_checks import clean, usable
else:
    from prompt_checks import clean, usable


# Restrict negation to the same phrase. A later affirmative action still counts.
_NEG = re.compile(
    r"(?:禁止|避免|不允许|听不到|看不到|听不见|看不见|不需要|并未|没有|没|未|无须|无需|勿|别|排除|去掉|取消|拒绝|"
    r"不(?:再|能|必|可|得|要|许|准|应|会)?|无|否定词[:：]?|负面提示词?[:：]?)"
    r"(?:让|使|观众|画出|出现|看见|看到|听到|听见|发出|加上|加入|添加|描写|描绘|再|有|任何|真的|直接|提前|实际|拍到|表现|刻画|显示|呈现|再现|传来|做出|把|写入|拍出|出现过|需要|看到过|使用|发生|进行|一丝|一点|一声|这个|这种|类似|像|他|她|父亲|女儿|人物|演员|角色|[“「『‘\"《]){0,5}$"
)


def affirmative(text, phrase):
    """True for an unnegated occurrence, including after a negated occurrence."""
    text, phrase = clean(text), clean(phrase)
    if not phrase:
        return False
    start = 0
    while True:
        pos = text.find(phrase, start)
        if pos < 0:
            return False
        if not _NEG.search(text[max(0,pos-20):pos]):
            return True
        start = pos + len(phrase)


# Only engage for a locked, sheathed prop. Do not outlaw unrelated swords or
# mistake the sound of the scabbard hitting something for the sound of drawing.
_BLADE = re.compile(
    r"(?:拔出|抽出|亮出|露出|拔开|抽离|拔|抽|亮)(?:了|那把|这把|一把|一柄|腰间的?|手中的?|一截|半截|半寸|雪亮的?|明晃晃的?|[长短佩宝钢单弯直]){0,5}[刀剑](?!鞘|柄|穗|带|环)(?:出鞘)?"
    r"|[刀剑](?:刃|身|锋)?(?:已|再|滑|弹|半|缓缓|猛然|完全|一下|猛地|突然|随后){0,3}(?:出鞘|归鞘|回鞘|入鞘|脱鞘|裸露|外露)"
    r"|(?:还|收|回|将)[刀剑](?:归|回|入|送回|插回|推回|插入)[刀剑]?鞘"
    r"|[刀剑](?:身|刃)?(?:已|再|缓缓|重新|慢慢|轻轻|完全){0,2}(?:收回|收进|收归|插回|送回|推回|插入|归入|送入)(?:了)?[刀剑]?鞘"
    r"|(?:插回|送回|推回|插入)[刀剑]鞘|(?:出鞘|收鞘|回鞘|入鞘|归鞘)(?:的)?(?:金属|摩擦|响|声)"
)
_SHEATH = re.compile(r"(?<![不未])(?:连鞘|带鞘|在鞘)|(?:没(?:有)?|未曾?)出鞘|不(?:可|得|能)?出鞘|不(?:拔|抽)[刀剑]|不开刃不出鞘|鞘内|鞘中")
_FIELDS = {
    "shot_text":"画面", "action":"画面", "image_prompt":"图片词", "image":"图片词", "endImage":"尾帧图片词",
    "prompt":"视频词", "video":"视频词", "sound_text":"声音", "sound":"声音",
    "fx":"音乐音效", "composition":"构图", "camera":"机位", "action_beat":"攻防",
    "start_state":"起幅", "end_state":"落幅", "pose":"关键姿态", "edge":"起止", "cut":"剪辑点"
}


def _blade_issue(text, key):
    obj = key.split(".",1)[0]
    kind = set(obj) & set("刀剑")
    for m in _BLADE.finditer(text):
        phrase = m.group()
        if kind and not kind.intersection(phrase) and ("刀" in phrase or "剑" in phrase):
            continue
        if _NEG.search(text[max(0,m.start()-20):m.start()]):
            continue
        if re.match(r"(?:的)?(?:动作|声响|声音|音效)?(?:被取消|没有出现|并未发生|未响|不能有)",text[m.end():]):
            continue
        # Lifting a still-sheathed weapon or using its sheath as a striking surface.
        if re.match(r"(?:连着鞘|连鞘|和鞘一起|仍在鞘|仍未出鞘|带鞘)",text[m.end():]):
            continue
        return phrase


def check_action(plan, errors, project=None):
    """Apply the same declared hard limits to rendered fields such as C.fx."""
    rules = plan.get("story_rules")
    rows = (project if project is not None else plan).get("shots")
    if not isinstance(rules,list) or not isinstance(rows,list):
        return
    for rule in rules:
        if not isinstance(rule,dict) or not usable(rule.get("key")):
            continue
        key = rule["key"]
        avoid = rule.get("avoid",[])
        if not isinstance(avoid,list):
            continue
        locked = (rule.get("fixed") is True and re.search(r"刀|剑|鞘",key)
                  and _SHEATH.search(clean(rule.get("initial"))))
        if not avoid and not locked:
            continue
        for n,row in enumerate(rows,1):
            if not isinstance(row,dict):
                continue
            for field,label in _FIELDS.items():
                text = clean(row.get(field))
                if not text:
                    continue
                bad = next((v for v in avoid if affirmative(text,v)),None)
                if not bad and locked:
                    bad = _blade_issue(text,key)
                if bad:
                    prefix = f"第 {n} 镜与 {key} 约定冲突「{bad}」"
                    if not any(msg.startswith(prefix) for msg in errors):
                        errors.append(f"{prefix}。请对照原稿复查{label}，核对道具状态和实际声音")
                    break


# A standalone HTML has no plan. An explicit film-wide asset instruction still
# applies, but a reference picture of a sheathed blade alone is not such a lock.
_KEEP_SHEATHED = re.compile(
    r"(?:全[程片剧]|一直|始终|从头到尾|自始至终|任何时候|绝对|绝|从)(?:都|保持|须|必须|这把|连鞘|[刀剑]身?){0,4}"
    r"(?:(?:没(?:有)?|未曾?|不(?:可|得|能|许)?)(?:出鞘|拔[刀剑])|(?:连鞘|带鞘|在鞘))"
    r"|严禁(?:出鞘|拔[刀剑])"
)


def asset_action_issues(project):
    """Identify contradictions to unambiguous film-wide rules in prop records."""
    props = [a for a in project.get("assets") or [] if isinstance(a,dict)
             and a.get("kind") in ("道具","产品")]
    rules = []
    for kind in ("刀","剑"):
        items = [a for a in props if kind in clean(a.get("name"))]
        if len(items) != 1:  # More than one weapon could be responsible.
            continue
        asset = items[0]
        if any(_KEEP_SHEATHED.search(clean(asset.get(k))) for k in ("change","info","reference","prompt")):
            rules.append({"fixed":True, "initial":"全程连鞘", "key":asset["name"]})
    errors=[]
    if rules:
        check_action({"story_rules":rules},errors,project)
    return errors


def action_notes(plan):
    """Offer a practical still-versus-moving rehearsal, never a motion quota."""
    shots = plan.get("shots")
    if not isinstance(shots,list) or len(shots)<3 or not all(isinstance(s,dict) for s in shots):
        return []
    reasons = []
    for shot in shots:
        cam = shot.get("camera_plan")
        if isinstance(cam,dict) and cam.get("move"):
            if cam["move"] not in ("固定","锁机","固定机位","定格","静帧","固定镜头"):
                return []
            if cam["move"] != "固定镜头":
                reasons.append(clean(cam.get("reason")))
        elif not re.search(r"固定(?:机位|镜头|住|拍)?|机位不动|锁机|定格|静帧", clean(shot.get("camera"))):
            return []
    if len(reasons) == len(shots) and len(set(reasons)) == 1:
        return []  # rehearsal_notes already reports identical reasons.
    rec = plan.get("creative")
    focus = rec.get("focus") if isinstance(rec,dict) else None
    target = f"第 {focus} 镜" if type(focus)==int and 1<=focus<=len(shots) else "关键镜头"
    return [f"全片固定机位。试排{target}，比较静观和跟拍的效果。指定锁机时，检查画内调度。"]
