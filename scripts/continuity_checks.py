"""Cross-shot checks for the internal plan. No image recognition, no dependencies."""
from itertools import groupby
import re
if __package__:
    from .action_guard import affirmative
    from .dialogue_checks import check_dialogue
    from .direction_checks import direction_issues
    from .prompt_checks import usable, clean, asset_issue
else:
    from action_guard import affirmative
    from dialogue_checks import check_dialogue
    from direction_checks import direction_issues
    from prompt_checks import usable, clean, asset_issue


def clean_strings(items):
    return isinstance(items, list) and all(usable(s) for s in items) and len(items) == len(set(items))


def still(move):
    return move in ("固定", "锁机", "定格", "静帧", "固定机位")


def movement_notes(shots):
    modes=[]
    for s in shots:
        row=s if isinstance(s,dict) else {}
        cam=row.get("camera_plan")
        move=cam.get("move") if isinstance(cam,dict) else None
        if not move and re.search(r"固定机位|机位固定|锁机|定格|(?:^|[，。])固定",clean(row.get("camera"))):
            move="固定"
        modes.append(move)
    first = 1
    for move, group in groupby(modes):
        count = sum(1 for _ in group)
        if isinstance(move,str) and count >= 3:
            yield f"第 {first}–{first+count-1} 镜连续使用{move}。核对是否需要跟随、揭示或停顿，保留有依据的选择。"
        first += count


def legacy_notes(shots):
    """Locate potential cuts for review in older free-text plans. Advisory only."""
    prev = {}
    for n, s in enumerate(shots, 1):
        if not isinstance(s,dict):
            continue
        scene = str(s.get("scene_no", ""))
        text = str(s.get("continuity_anchor",""))
        cues = re.findall(r"画面(?:的)?([左右])(?:边|方|侧|前|后|[）），,；。]|$)", text)
        names = s.get("character_names",[])
        matches = [name for name in names if isinstance(name,str) and name and name in text] if isinstance(names,list) else []
        # Single named subject, one labeled side. Ignore gazes and direction-of-travel.
        if len(matches)==1 and len(cues)==1 and not re.search(r"看向画面|朝画面|向画面",text):
            key = (scene,matches[0])
            if key in prev and prev[key][1]!=cues[0]:
                yield f"第 {prev[key][0]}→{n} 镜 {key[1]}画面方位变化，查调度和机位。"
            prev[key]=(n,cues[0])
        if re.search(r"固定[^。]{0,8}(?:推近|拉远|横移|环绕)",str(s.get("camera",""))):
            yield f"第 {n} 镜固定与机位移动并列，确认分段、变焦或后期裁切。"


def check_legacy_cuts(shots):
    """Check explicit relative positions in older image prompts, without guessing camera side."""
    prev = {}
    for n,s in enumerate(shots,1):
        if not isinstance(s,dict) or not isinstance(s.get("character_names"),list):
            continue
        scene = str(s.get("scene_no",""))
        for clause in re.split(r"[，。、；。]",str(s.get("image_prompt",""))):
            match = re.search(r"^画面([左右])(?:侧|边)?[^，。]{0,18}",clause.strip())
            if not match: continue
            names = [x for x in s['character_names'] if isinstance(x,str) and x and x in match.group()]
            if len(names)!=1:continue
            key=(scene,names[0])
            side=match.group(1)
            if key in prev and prev[key][1]!=side:
                yield f"第 {prev[key][0]}→{n} 镜 {key[1]}画面方位变化，查调度和机位。"
            prev[key]=(n,side)


def values(data):
    return (isinstance(data,dict) and all(usable(k) and usable(v) for k,v in data.items()))


def check_story_coverage(plan, errors):
    """Each scene must reach the edit. Follow spoken lines from scene to shot to sound."""
    shots=plan.get("shots")
    if not isinstance(shots,list):
        errors.append("请提供逐镜计划 shots")
        return
    # The viewer may also compare a partial, shot-only transcript with no scene outline.
    outline="scenes" in plan
    scenes=plan.get("scenes",[])
    if not isinstance(scenes,list) or (outline and not scenes):
        errors.append("计划缺少有效场次 scenes")
        return
    groups=[[] for _ in scenes]
    previous=0
    for n,s in enumerate(shots,1):
        if not isinstance(s,dict):
            errors.append(f"第 {n} 镜需为对象")
            continue
        if not outline:
            continue
        if type(s.get("shot_no"))!=int or s["shot_no"]!=n:
            errors.append(f"请在第 {n} 镜记录成片镜号 shot_no")
        for field in ("shot_text","sound_text","camera"):
            if not usable(s.get(field)):
                tip="，无声镜头也要标明静默" if field=="sound_text" else ""
                errors.append(f"第 {n} 镜缺少 {field}{tip}")
        scene=s.get("scene_no")
        if type(scene)!=int or not 1<=scene<=len(scenes):
            errors.append(f"第 {n} 镜的 scene_no 必须对应 scenes 中从 1 起的场次")
            continue
        if scene not in (previous,previous+1):
            errors.append(f"第 {n} 镜场次应按成片顺序排列，复核 scene_no 和缺少的场次")
        previous=scene
        groups[scene-1].append(n)
    check_dialogue(plan,groups,errors)


def check_camera(s, n, errors, ai):
    cam=s.get("camera_plan")
    if not isinstance(cam,dict) or not usable(cam.get("move")):
        errors.append(f"第 {n} 镜缺少 camera_plan.move，请先比较动静取舍")
        return
    must=["reason"] if still(cam["move"]) else ["reason","trigger","path","pace","land"]
    for key in must:
        if not usable(cam.get(key)):
            errors.append(f"第 {n} 镜运镜缺 {key}")
    if not usable(s.get("camera")):
        errors.append(f"第 {n} 镜缺少 camera 景别与具体运镜")
    if not still(cam["move"]):
        fields=["camera","prompt"] if ai else ["camera"]
        if any(clean(cam["move"]) not in clean(s.get(k)) for k in fields):
            where="分镜运镜和视频提示词" if ai else "分镜运镜"
            errors.append(f"第 {n} 镜运镜“{cam['move']}”需在{where}同名落地")


def _assets(payload,errors):
    roles={r["name"] for r in payload.get("characters",[]) if isinstance(r,dict) and usable(r.get("name"))} if isinstance(payload.get("characters"),list) else set()
    assets=payload.get("assets")
    items={}
    uses={}
    if not isinstance(assets,list):
        errors.append("资产图 缺少 assets 数组，请按实际环境登记场景、关键道具和产品")
        assets=[]
    for item in assets:
        if not isinstance(item,dict) or not usable(item.get("name")):
            errors.append("资产图 需要资产固定名称 name")
            continue
        name=item["name"]
        if name in items or name in roles:errors.append(f"资产图 重复固定名 {name}")
        items[name]=item
        kind=item.get("kind")
        issue=asset_issue(kind if isinstance(kind,str) else "",item.get("image_prompt"))
        if issue:errors.append(f"资产图 {name} {issue}")
        uses[name]=[]
    if not any(x.get("kind")=="场景" for x in items.values()):
        errors.append("资产图 缺场景基准。棚拍或纯色背景同样要写实际空间")
    return items,uses


def check_plan(payload,errors,legacy=False):
    shots=payload.get("shots")
    if not isinstance(shots,list):return
    mode=payload.get("mode")
    ai=mode in ("B","ai_storyboard")
    board=mode in ("A","storyboard")
    items,uses=_assets(payload,errors) if ai else ({},{})
    if not board and not legacy:
        check_story_coverage(payload,errors)
    if board and isinstance(payload.get("scenes"),list) and len(payload["scenes"])!=1:
        errors.append("A 仅对应一个场景，请核实各格所处的空间和时间")
    history={}
    scenes=payload.get("scenes")
    active=set()
    if isinstance(scenes,list):
        for i,sc in enumerate(scenes,1):
            if not isinstance(sc,dict):continue
            if sc.get("action_scene") is True or "action_plan" in sc:
                active.add(i)
                plan=sc.get("action_plan")
                if not values(plan) or not all(usable(plan.get(k)) for k in ("goal","layout","turn","result")):
                    errors.append(f"第 {i} 场缺交锋目标、空间、转折或结果 action_plan")
    if not legacy:
        for s in shots:
            if not isinstance(s,dict) or not usable(s.get("action_beat")):
                continue
            k=s.get("scene_no",1 if board else None)
            if type(k)==int and isinstance(scenes,list) and 1<=k<=len(scenes) and k not in active:
                errors.append(f"第 {k} 场写了逐镜攻防 action_beat，却缺少整场交锋设计 action_plan")
                active.add(k)
    for n,s in enumerate(shots,1):
        if not isinstance(s,dict):continue
        if ai or "camera_plan" in s:
            check_camera(s,n,errors,ai)
        if board and "camera" in s and not usable(s.get("camera")):
            errors.append(f"第 {n} 镜请写清 camera 景别与机位")
        view=s if ai else {k:v for k,v in s.items() if k not in ("prompt","image_prompt")}
        errors.extend(f"第 {n} 镜{issue}" for issue in direction_issues(view))
        refs=[]
        if ai:
            refs=s.get("asset_names")
            if not clean_strings(refs):
                errors.append(f"第 {n} 镜需写不重复的 asset_names 数组")
                refs=[]
            for name in refs:
                if name not in items:errors.append(f"第 {n} 镜使用未登记资产 {name}")
                else:uses[name].append(n)
            if not refs and not s.get("character_names"):
                errors.append(f"第 {n} 镜未引用任何对象，空镜请写明场景")
        scene=s.get("scene_no",1 if board else None)
        if type(scene)!=int or not isinstance(scenes,list) or not 1<=scene<=len(scenes):
            if board or legacy:
                errors.append(f"第 {n} 镜的 scene_no 必须对应 scenes 中从 1 起的场次")
            continue
        if scene in active and not usable(s.get("action_beat")):
            errors.append(f"第 {n} 镜请写具体攻守、追逃、落点或反应 action_beat")
        # Pure storyboard panels and empty live-action shots need no invented cast.
        if not ai and not s.get("character_names") and scene not in active and not any(
                key in s for key in ("state_in","state_change","bridges")):
            if "character_names" in s and not clean_strings(s["character_names"]):
                errors.append(f"第 {n} 镜 character_names 须为有效姓名数组")
            continue
        old=history.setdefault(scene,{})
        start=s.get("state_in")
        changes=s.get("state_change",{})
        bridges=s.get("bridges",{})
        if not values(start) or not start or not values(changes) or not values(bridges):
            errors.append(f"第 {n} 镜需要实际状态 state_in 与有效的 state_change、bridges 键值")
            continue
        for k in changes.keys()-start.keys():
            errors.append(f"第 {n} 镜 {k} 有变化却没有起始状态")
        for key,reason in bridges.items():
            if clean(reason).strip("。！") in ("合理","已确认","已核实","通过","正常","无误","无需","无问题","允许","ok"):
                errors.append(f"第 {n} 镜 {key} 请具体说明换机位、换位或时间省略的依据")
        for k in bridges.keys()-start.keys():
            errors.append(f"第 {n} 镜 {k} 的过渡未对应本镜起始状态")
        for key,value in start.items():
            if key in old and value != old[key][1] and key not in bridges:
                pre,prior=old[key]
                errors.append(f"第 {pre}→{n} 镜 {key} 从「{prior}」变为「{value}」，请修正或说明可见过渡")
            old[key]=(n,changes.get(key,value))
        names=s.get("character_names",None if ai else [])
        if s.get("image_at","start") not in ("start","key","end"):
            errors.append(f"第 {n} 镜 image_at 应为 start、key 或 end")
        if not clean_strings(names):
            errors.append(f"第 {n} 镜的 character_names 需要唯一有效的造型名")
        else:
            for name in names:
                if not any(k.startswith(name+".") for k in start):
                    errors.append(f"第 {n} 镜未跟踪 {name} 的站位或动作状态")
        for name in refs:
            if name in items and items[name].get("kind") in ("道具","产品") and not any(k.startswith(name+".") for k in start):
                errors.append(f"第 {n} 镜未跟踪 {name} 的归属或状态")
    if not legacy:
        check_story_rules(payload,errors)
    for name,nos in uses.items():
        if not nos:errors.append(f"资产图 {name} 未对应任何镜号")
        if "shots" in items[name] and items[name]["shots"]!=nos:
            errors.append(f"资产图 {name} 使用镜号应为 {nos}")


def rehearsal_notes(payload):
    """Suggest specific playback checks. Fast cutting, ellipsis and stillness can be intentional."""
    shots, scenes = payload.get("shots", []), payload.get("scenes", [])
    if not isinstance(shots,list) or not isinstance(scenes,list):
        return
    flagged, sparse, reasons, crowded = set(), [], [], []
    for n,sh in enumerate(shots,1):
        if not isinstance(sh,dict):
            continue
        camera = sh.get("camera_plan")
        if isinstance(camera,dict) and still(camera.get("move")):
            reasons.append(clean(camera.get("reason")))
        actors, start = sh.get("character_names"), sh.get("state_in")
        if clean_strings(actors) and len(actors)>1 and isinstance(start,dict):
            if any(name+".画侧" not in start for name in actors):
                sparse.append(str(n))
        scene = sh.get("scene_no",1 if payload.get("mode") in ("A","storyboard") else None)
        if type(scene)!=int or not 1<=scene<=len(scenes) or not isinstance(scenes[scene-1],dict):
            continue
        sc = scenes[scene-1]
        text = clean(sh.get("shot_text") or sh.get("primary_change")) + "。" + clean(sh.get("prompt"))
        if scene not in flagged and not sc.get("action_plan") and re.search(
                r"争夺|夺回|回夺|架住|反击|扭打|格挡|追击|交锋|压住.{0,5}腕|缠斗|出拳|踢向|夺走",text):
            yield f"第 {scene} 场第 {n} 镜可能有攻防却没有动作计划。若有对手，补双方空间、变招根据与可见后果。"
            flagged.add(scene)
        duration = sh.get("duration_seconds")
        if type(duration) in (float,int) and 0 < duration < 2.1:
            verbs=set(re.findall(r"看一眼|挪了|挪步|迈步|抬手|收臂|转回|抬头|回头|转身|转向|对视|对上眼|收回|点头|握住|松开|弯腰|起身|站起|换手|举起|接住|抓住|俯身|低头|捡起|递给|放下|抬起|捏开|取出|按下",text))
            if len(verbs)>=4:
                crowded.append(str(n))
    if len(shots)>=3 and len(reasons)==len(shots) and len(set(reasons))==1:
        yield "所有固定机位的理由完全相同。试排最难读的一处，比较跟随和静观。指定锁机时查画内信息变化。"
    if sparse:
        yield "第 "+"、".join(sparse)+" 镜多人同框或局部，未逐人单列画侧。检查画外、遮挡和机位，不能仅凭文字认定站位正确。"
    if crowded:
        yield "第 "+"、".join(crowded)+" 镜短时间内有多个动作。按顺序试演，不能同时做的请减并、延长或拆开。"

def check_story_rules(payload,errors):
    """Track only user-defined facts, including objects that cross scene changes."""
    rules=payload.get('story_rules',[])
    if not isinstance(rules,list):
        errors.append("story_rules 应为数组")
        return
    tracked=set()
    for r in rules:
        if not isinstance(r,dict) or not usable(r.get("key")) or not usable(r.get("initial")):
            errors.append("每条 story_rules 需要 key、initial")
            continue
        key=r["key"]
        if key in tracked:
            errors.append(f"重复的故事状态 {key}")
        tracked.add(key)
        prev=r["initial"]
        ban=r.get("avoid",[])
        if not isinstance(ban,list) or not all(usable(x) for x in ban):
            errors.append(f"{key} 的 avoid 须逐项写不能发生的动作短语")
            continue
        cited=False
        for n,row in enumerate(payload.get("shots",[]),1):
            if not isinstance(row,dict):
                continue
            parts=[str(row.get(k,'')) for k in ('shot_text','image_prompt','prompt','sound_text','start_state','end_state')]
            for phrase in ban:
                if any(affirmative(v,phrase) for v in parts):
                    errors.append(f"第 {n} 镜与 {key} 约定冲突「{phrase}」。核对原剧本，禁写短语只用于肯定动作")
            before=row.get("state_in",{})
            if not isinstance(before,dict) or key not in before:
                continue
            cited=True
            bridges=row.get("bridges",{})
            change=row.get("state_change",{})
            if not isinstance(bridges,dict) or not isinstance(change,dict):
                continue
            if before[key]!=prev and not usable(bridges.get(key)):
                errors.append(f"第 {n} 镜 {key} 跨场失接，先前为「{prev}」，现为「{before[key]}」，请补过渡依据")
            after=change.get(key,before[key])
            if r.get("fixed") is True and (before[key]!=r['initial'] or after!=r['initial']):
                errors.append(f"第 {n} 镜不可变设定 {key} 被改变")
            prev=after
        if not cited:
            errors.append(f"{key} 未在任何镜头的 state_in 中登记")
