"""Compare explicit, same-shot declarations only. No inference from pixels or eyelines."""
import re

if __package__:
    from .prompt_checks import clean
else:
    from prompt_checks import clean


def _mapping(value):
    return value if isinstance(value, dict) else {}


def _clauses(text):
    return re.split(r"[。！？；，、,;!?:：\n]", clean(text))


def _roles(names):
    # A short costume name is usable only if it identifies a single subject in this shot.
    aliases = {}
    for name in names:
        base = re.split(r"[·（(【/|｜]", clean(name), 1)[0]
        bare = re.sub(r"^(?:[红白黑黄绿蓝紫灰青]衣|蒙面|戴帽)", "", base)
        for word in {clean(name), base, bare}:
            if len(word) >= 2 or word and word == clean(name):
                aliases.setdefault(word, set()).add(name)
    unique = {k: next(iter(v)) for k, v in aliases.items() if len(v) == 1}
    return unique, re.compile("|".join(map(re.escape, sorted(aliases, key=len, reverse=True))))


_BODY = r"(?!手|掌|脚|袖|眼|腿|肩|肘|腕|拳|臂|膝|靴|颊|耳|脸|眉|指|侧脸)"
_AFTER = re.compile(r"^(?:居|站在|站|坐在|位于|处于|在|靠)(?:(?:画面?|屏幕)的?)?([左右])" + _BODY)
_BEFORE = re.compile(r"(?:(?:画面?|屏幕)的?([左右])" + _BODY + r"|^([左右])(?:侧|边|方))")
_OTHER = re.compile(r"向|看|望|瞧|盯|朝|注视|移到|走到|伸|指|面对|背对|身后|旁边|身旁|来自|从|镜中|倒影|反射|前方|后方|光源|灯光|照亮|照着|映出|墙|门框|边缘|空位|留白")


def _positions(text, roles):
    """Only absolute placements, never 'A to the left of B', left hand, or a look left."""
    names, regex = roles
    sides = {}
    for part in _clauses(text):
        if not part or re.search(r"倒影|镜中|镜里|投影|反射|映像|分屏|分格|镜子里|照片[里中]", part):
            continue
        last = 0
        for m in regex.finditer(part):
            name = names.get(m.group())
            before, after = part[last:m.start()], part[m.end():]
            last = m.end()
            if not name:
                continue
            matches = _AFTER.match(after)
            left = _BEFORE.search(before)
            if matches and not re.search(r"(?:手|肩|镜头|视线|身|眼)$", before):
                side = matches[1]
            elif left and len(before)-left.end() <= 21 and not _OTHER.search(before):
                # The next noun may refer to a limb or a reflection, not the person's body.
                if re.match(r"的?(?:[左右]?(?:手|肩|脚|袖|臂|拳|腕|肘|膝|脸|眼)|背后|身后|旁边)", after):
                    continue
                side = left[1] or left[2]
            else:
                continue
            sides.setdefault(name, set()).add(side)
    return {k: next(iter(v)) for k,v in sides.items() if len(v)==1}


def _state_side(state, name):
    raw = clean(state.get(name+".画侧"))
    if raw:
        m = re.fullmatch(r"(?:画面?|屏幕|居)?([左右])(?:边|侧|半幅)?", raw)
        return m[1] if m else None
    for key in ("站位","位置","状态","画面位置"):
        sides = set()
        for clause in _clauses(state.get(name+"."+key)):
            if re.search(r"走向|转向|移向|到画|从画|看向|面对|朝向|盯着|换边|倒影|视线|目光",clause):
                continue
            m = re.search(r"(?<![向朝往看望从至到])画面?([左右])" + _BODY, clause)
            if not m:
                m = re.match(r"^([左右])(?:侧|边|$)" + _BODY, clause)
            if m:
                sides.add(m[1])
        if sides:
            return next(iter(sides)) if len(sides)==1 else None
    return None


def _side_issues(s):
    names = s.get("character_names")
    if not isinstance(names,(tuple,list)) or not names or not all(clean(n) for n in names):
        return
    roles = _roles(names)
    start, changes = _mapping(s.get("state_in")), _mapping(s.get("state_change"))
    at = s.get("image_at","start")
    # An end frame has its own positions. A chosen mid-frame has no defined reference.
    state = {**start, **changes} if at=="end" else start
    sources = {}
    if at != "key":
        sources["图片提示词"] = _positions(s.get("image_prompt"), roles)
    if at=="start":
        for field,label in (("shot_text","画面动作"), ("prompt","视频提示词")):
            text = clean(s.get(field))
            if not re.search(r"移动到|走到|到画|换边|换位|切到|越轴|反打|绕到|穿过|出画|入画|绕至|尾帧|落幅|结束时",text):
                sources[label] = _positions(text, roles)
    for name in names:
        side = _state_side(state,name)
        origin = "场记"
        for label,positions in sources.items():
            if label!="图片提示词" and any(k.startswith(name+".") for k in changes if isinstance(k,str)):
                continue  # video may describe the new state after a movement
            found = positions.get(name)
            if not found:
                continue
            if side and found != side:
                yield f"{label} {name}画面方位与{origin}冲突（画{found} / 画{side}），检查该时刻的站位和机位"
                break
            side,origin = found,label


# Keep directions adjacent to a camera verb. Eyelines, props, blocking and focus shifts
# can all move independently of the camera in the same sentence.
_STATIC = re.compile(r"固定机位|机位(?:固定|不动)|摄影机(?:固定|不动)|镜头(?:固定|不动)|锁机|^固定(?!焦|光)|^静帧|^定格")
_CAMERA = r"(?:摄影机|摄像机|运镜|镜头|机位|相机)"
_SPEED = r"(?:缓缓|缓慢|轻轻|快速|迅速|慢速|小幅|轻微|平稳|短促|匀速|急速|短|轻|快|慢|急|微|缓)?"
_DIR = r"[左右][上下]?|[上下前后]"
_MOVE = r"(?:横移|平移|侧移|跟拍|跟移|摇镜|摇摄|推近|推进|拉远|环绕|移动|跟(?!着)|移(?!焦)|摇(?!晃|头|手|动)|推(?!开|门|窗|手|动)|拉(?!门|开|上|动|手))"
_SCAN = re.compile(
    r"(?:从|自|由)?(?:画面?)?(?:[左右上下](?:侧|边)?(?:往|至|到|向)|[往朝向])?(?:画面?)?(" + _DIR + r")(?:侧|边|方)?"
    + _SPEED + _MOVE + r"|" + _MOVE + r"(?:往|向|至|到)(?:画面?)?(" + _DIR + r")" + _BODY + r"|推近|拉远|横移|环绕|跟拍"
)
_NEG = re.compile(r"不(?:要|做|用|再|可|宜|能|许|会)?|勿|禁止|避免|无须|无需|取消|后期|数码|裁切|虚拟|模拟|变焦|移焦|焦点|对焦")
_AXIS = ("左右","上下","前后")
_FRAMING = re.compile(
    r"(?:.{0,8}(?:景|特写|拍))?(?:先|再|后|随后|接着|然后|开始)?"
    r"(?:(?:随(?!后|风|着风)|沿|顺(?!势)|跟着|跟人|跟住|跟上)[^把将令让]{0,15})?" + _SPEED
)


# A stated camera starting location can precede a movement without an explicit
# subject. Restrict the expansion to camera instructions, never free action prose.
_ORIGIN = re.compile(
    r"(?:(?:中近景|特写|近景|中景|全景|远景|低机位|高机位|平视|侧面))?(?:从|由|自)"
    r"[^把将让随跟]{1,14}(?:旁|侧|后|前|边|外|内|门口|处|方|沿|顶|底|机位|近景|低位|高位)"
    r"(?:起|出发|开始)?" + _SPEED
)


def _moves(text, path=False, camera=False):
    previous = ""
    for clause in _clauses(text):
        crop = re.search(r"(?:后期|数码|模拟|裁切|裁剪)$",previous)
        previous = clause
        # A second move can be in the same clause as the first one.
        last = 0
        for m in _SCAN.finditer(clause):
            before=clause[last:m.start()]
            if _NEG.search(before[-12:]):
                continue
            # Avoid reading a performer, moving object or body part as camera movement.
            explicit = path or re.search(
                _CAMERA + r"(?!内|里|中|前面|前方|前(?!移|推|进|摇)|下的|外|对准|拍到|里的|中的|捕捉)"
                + r"[^固定]{0,14}$", before)
            trigger = (re.fullmatch(r".{1,16}(?:时|一刻|瞬间)"+_SPEED,before) and
                       re.search(r"横移|跟拍|推近|拉远|摇镜|摇摄",m[0]) and not crop)
            from_place = (camera and _ORIGIN.fullmatch(before) and
                          re.search(r"横移|平移|侧移|跟拍|跟移|推近|拉远|环绕|摇镜|摇摄|[上下左右]摇",m[0]))
            if not explicit and not trigger and (crop or not (from_place or _FRAMING.fullmatch(before))):
                continue
            if not explicit and m[0].endswith("移") and re.match(r"开|走|除|杯|手|箱|物|钱|桌",clause[m.end():]):
                continue
            last = m.end()
            yield m[1] or m[2] or {"推近":"前","拉远":"后"}.get(m[0],"")
        if path and not _SCAN.search(clause):
            for m in re.finditer(r"(?:^|向|往|朝|至|到)(?:画面?)?("+_DIR+r")"+_BODY,clause):
                yield m[1]


def _camera_issue(s):
    plan = _mapping(s.get("camera_plan"))
    a,b = clean(s.get("camera")),clean(s.get("prompt"))
    sources = {"分镜运镜":list(_moves(a,camera=True)), "视频提示词":list(_moves(b))}
    if plan.get("move") in ("固定","锁机","定格","静帧","固定机位") or (
        not plan and not sources["分镜运镜"] and any(_STATIC.search(c) for c in _clauses(a))
    ):
        if any(sources.values()):
            return "标为固定，分镜运镜 或 视频提示词 却要求机位移动，请统一动静选择"
    if sources["分镜运镜"] and not sources["视频提示词"] and re.search(
        r"(?:全程|^|[，。；])(?:机位不动|全程固定|全程锁机|摄影机固定|镜头固定|锁机不动)", b
    ) and not re.search(r"先|后期|起幅|尾帧|裁切|转为|变焦",b):
        return "分镜运镜 写了机位移动，视频提示词 却要求固定，请统一动静选择"
    if plan.get("path") and not re.search(r"焦|后期|裁切",clean(plan.get("move"))):
        sources["运镜路径"] = list(_moves(plan["path"],path=True))
    for axis in _AXIS:
        first = None
        for label,seq in sources.items():
            values = [d for token in seq for d in token if d in axis]
            if not values:
                continue
            if first is None:
                first = (label,values)
                continue
            original,prior = first
            # Don't align a partial description with a multi-stage pan.
            if ((len(values)==len(prior) and values!=prior) or set(values).isdisjoint(prior)):
                return f"运镜方向冲突，{original}「{'→'.join(prior)}」与 {label}「{'→'.join(values)}」不符，请对照起幅和落点"


def direction_issues(shot):
    """Return same-shot contradictions for a plan or a rendered storyboard shot."""
    issue = _camera_issue(shot)
    return ([issue] if issue else []) + list(_side_issues(shot))
