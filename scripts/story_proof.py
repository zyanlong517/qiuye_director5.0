"""Ground critical story beats in the actual shot list. No semantic scoring."""
import re
import unicodedata
if __package__:
    from .drama_checks import _scan, _literal, compact_text, partial_number
else:
    from drama_checks import _scan, _literal, compact_text, partial_number


def _quote(value):
    value=unicodedata.normalize("NFC",value) if isinstance(value,str) else ""
    return compact_text(value, "，。！？、：；…“”「」‘’.,!?;:\"'")


def _matches(phrase,source):
    # A fragment must not trim an immediately adjacent negation or change a number.
    # Split at sentence boundaries so the previous utterance does not negate it.
    for chunk in re.split(r"[。！？!?；;]",source if isinstance(source,str) else "")+[source]:
        body=_quote(chunk)
        for match in re.finditer(re.escape(phrase),body):
            left,right=body[:match.start()],body[match.end():]
            if left.endswith(("没","没有","尚未","未曾","未","并非","不是","不","别","禁止")):
                continue
            if partial_number(body, match.start(), match.end()):
                continue
            return True
    return False


def check_locked_script(plan,script,errors):
    """Source may span different scene boundaries. Never infer a cast from prose."""
    turns=plan.get("locked_dialogue")
    if not isinstance(turns,list):
        errors.append("请先从原剧本保存 locked_dialogue，再核对原稿")
        return
    if not isinstance(script,str) or not script.strip():
        errors.append("没有可核的剧本正文")
        return
    rows=[item for part in _scan(plan["scenes"],script) for item in part["speech"]]
    if not rows and turns:
        errors.append("未读到带说话人的台词，请用带角色标记的剧本原文，逐句核对后再交付")
        return
    if len(turns)!=len(rows):
        errors.append(f"锁定记录有 {len(turns)} 句，剧本识别出 {len(rows)} 句。核对漏句、增词和角色标记")
    for i,(a,b) in enumerate(zip(turns,rows),1):
        if not isinstance(a,dict) or not b[0] or (a.get("speaker"),_literal(a.get("text")))!=b:
            errors.append(f"锁定记录第 {i} 句与原剧本说话人或原话不符，请复读")
            break


def story_issues(plan,strict=False):
    """Validate both ends against quoted action/sound, never commentary or intent."""
    rec=plan.get("creative",{})
    anchors=plan.get("story_anchors")
    shots=plan.get("shots")
    if not isinstance(rec,dict) or not isinstance(shots,list) or not shots:
        yield "缺选定拍法或镜头"
        return
    locked=rec.get("source")=="锁稿"
    if strict and locked and plan.get("mode") not in ("A","storyboard") and not isinstance(plan.get("locked_dialogue"),list):
        yield "锁稿须从原剧本登记 locked_dialogue，无对白填 []。不可照着分镜反推"
    if not isinstance(anchors,list) or not anchors:
        if strict: yield "缺剧情锚点，请标明铺垫与结果所在镜号"
        return
    bound=False
    for i,a in enumerate(anchors,1):
        if not isinstance(a,dict):
            yield f"第 {i} 个剧情锚点格式错误"
            continue
        if not strict and "at" not in a:
            continue
        bound=True
        loc=a.get("at")
        if not (isinstance(loc,list) and len(loc)==2 and all(type(n) is int and 1<=n<=len(shots) for n in loc) and loc[0]<=loc[1]):
            yield f"第 {i} 个剧情锚点须有 at 数组，按先后标出铺垫和结果的实际镜号，可同镜"
            continue
        for field,n in zip(("setup","payoff","visual_evidence"),(loc[0],loc[1],loc[1])):
            row=shots[n-1]
            q=_quote(a.get(field))
            # Exact words must come from a single visible or audible field.
            fields=("shot_text",) if field=="visual_evidence" else ("shot_text","sound_text")
            if not isinstance(row,dict) or not q or not any(_matches(q,row.get(k)) for k in fields):
                hint="结果镜的可见画面" if field=="visual_evidence" else "实际动作或声音"
                yield f"剧情锚点 {i} 的 {field} 未对应第 {n} 镜{hint}原句，核对剧情、结局与重排镜号"
        if _quote(a.get("setup"))==_quote(a.get("payoff")) and loc[0]==loc[1]:
            yield f"剧情锚点 {i} 同一镜的铺垫与结果相同，分别标出变化前后"
    for i,scene in enumerate(plan.get("scenes",[]),1):
        action=scene.get("action_plan") if isinstance(scene,dict) else None
        if not isinstance(action,dict) or not (strict or bound or "at" in action):
            continue
        loc=action.get("at")
        if not (isinstance(loc,list) and len(loc)==2 and all(type(n) is int and 1<=n<=len(shots) for n in loc) and loc[0]<=loc[1]):
            yield f"第 {i} 场 action_plan.at 应为转折镜号、结果镜号组成的数组"
            continue
        for k,n in zip(("turn","result"),loc):
            phrase=_quote(action.get(k))
            row=shots[n-1]
            if not isinstance(row,dict) or row.get("scene_no",1)!=i or not phrase or not any(_matches(phrase,row.get(f)) for f in ("shot_text","sound_text")):
                yield f"第 {i} 场攻防 {k} 与第 {n} 镜声画不符。核实攻守转折和结果，不能只写在场级说明里"
    if not rec:
        yield "缺 creative，请先将选定的拍法登记到对应镜头"
        return
    if strict or bound:
        if not pick_matches(rec):
            yield "入选拍法须包含推荐镜头 proof 中的一个具体动作或声音原词，复查它是否真正出现在成品"


def pick_matches(rec):
    takes=rec.get("takes")
    pick=rec.get("pick")
    proof=rec.get("proof")
    if not (isinstance(takes,dict) and isinstance(pick,str) and isinstance(proof,list)):
        return False
    selected=_quote(takes.get(pick))
    return any(isinstance(q,list) and len(q)==2 and q[0]==rec.get("focus")
               and len(_quote(q[1]))>=2 and _quote(q[1]) in selected for q in proof)
