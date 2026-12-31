"""Track spoken lines through the scene outline, timing and written sound cues."""
from bisect import bisect_right
import re
import unicodedata
if __package__:
    from .prompt_checks import usable
    from .drama_checks import number_marks, partial_number
else:
    from prompt_checks import usable
    from drama_checks import number_marks, partial_number


def _norm(value):
    return unicodedata.normalize("NFKC",value).casefold() if isinstance(value,str) else ""


def _indexed_words(text):
    marks = number_marks(text)
    pos = [i for i, c in enumerate(text) if c.isalnum() or i in marks]
    return pos, "".join(marks.get(i, text[i]) for i in pos)


def _words(value):
    return _indexed_words(_norm(value))[1]


def _turn(row):
    if isinstance(row,dict):
        return _words(row.get("speaker")), _words(row.get("text"))
    return "",_words(row)


def _scene_lines(plan, groups, requests, errors):
    """Align full turns, keeping speakers and repeated lines in order."""
    locked="locked_dialogue" in plan
    outline=[]
    names=set()
    for i,(scene,indices) in enumerate(zip(plan.get("scenes",[]),groups),1):
        if not indices:
            errors.append(f"第 {i} 场没有分配镜头，请核实剧情和结局是否遗漏")
        if not isinstance(scene,dict):
            errors.append(f"第 {i} 场应为对象")
            continue
        people=scene.get("participants")
        if isinstance(people,list):
            names.update(_words(p) for p in people if _words(p))
        turns=scene.get("dialogue_turns",[])
        if not isinstance(turns,list):
            errors.append(f"第 {i} 场 dialogue_turns 须为数组")
            continue
        silent=scene.get("dialogue_mode") in ("visual","silent")
        key=scene.get("key_dialogue")
        if not turns and usable(key) and _words(key) not in ("无","无对白","无台词","静默","无声"):
            turns=[key]
        lines=[row for n in indices for row in requests[n]]
        if silent and (turns or lines):
            errors.append(f"第 {i} 场标为无对白，但有台词，请检查 dialogue_mode")
        for j,turn in enumerate(turns,1):
            who,words=_turn(turn)
            outline.append((who,words))
            if who:
                names.add(who)
            elif locked or isinstance(turn,dict):
                errors.append(f"第 {i} 场第 {j} 句缺少说话人 speaker")
            if not words:
                errors.append(f"第 {i} 场第 {j} 句缺少实际对白 text，动作回应请写在 response_action")
            if j>len(lines) or words!=lines[j-1]["words"]:
                errors.append(f"第 {i} 场第 {j} 句「{words[:40]}」未按顺序落到本场 dialogue_text，请逐句核对原话，一镜多句用｜分隔")
            else:
                lines[j-1]["who"]=who
        if len(lines)>len(turns) and (turns or silent or locked or "dialogue_turns" in scene):
            errors.append(f"第 {i} 场 dialogue_text 多出对白，请核对 dialogue_turns 和镜号")
    if locked:
        saved=plan["locked_dialogue"]
        if not isinstance(saved,list) or not groups:
            errors.append("locked_dialogue 须为按原剧本顺序保存的台词数组，并提供场次 scenes")
        elif len(saved)!=len(outline):
            errors.append(f"locked_dialogue 有 {len(saved)} 句，逐场台词有 {len(outline)} 句，检查增删")
        else:
            for j,(row,pair) in enumerate(zip(saved,outline),1):
                if not all(_turn(row)) or _turn(row)!=pair:
                    errors.append(f"第 {j} 句与 locked_dialogue 的说话人或原话不符")
                    break
    return names


# Recognize explicit sound cues. A foley effect in quotation marks is not a line.
_QUOTED=re.compile(r'“([^”]*)”|「([^」]*)」|‘([^’]*)’|『([^』]*)』|"([^"]*)"')
_CHANNEL=re.compile(r"(?:的)?(?:手机语音|电话(?:里|那头)?|语音|旁白|口白|画外音?|同期声|内心(?:独白)?|独白|对白|台词|声音|vo|os|o\.s\.|v\.o\.)")
_VERB=re.compile(r"(?:接上|回答|回应|反问|追问|接话|低声|轻声|小声|笑着|喊道|说道|说|问|答|喊|念|道|回)+$")
_EFFECT=re.compile(r"音效|拟音|字幕|字卡|屏显|环境音?|音乐|拟声|消音|提示音|一声|声响|[响声]$|sfx|bgm")
_FOLEY=re.compile(r"(?:咔哒|嘎吱|吱呀|咣当|哐当|扑通|哗啦|叮咚|滴答|咔嚓|嗒|啪|砰|咚|哐|嘭|嘶|咣|哗|嗖|叮|铛|滴|嘀|吱|咔|轰|噔|噼啪|咕噜|嗡)+")
_NOTE=re.compile(r"\([^()]*\)\s*$|,\s*(?:稍停|停顿|留白|延续|接上|停半拍|[^,]{1,6}(?:响起|声$)).*$")
_GENERIC={"她","他","我","她们","他们","两人","众人","对方","电话里","通话中","录音","声音","人声"}


def _cue(prefix,names):
    """Read an explicit speaker near a quote. Never infer a name from a pronoun."""
    cue=re.split(r'[。！？!?，,;；\n”」』’"｜|]',prefix.rstrip(" \t:"))[-1]
    cue=re.sub(r"\([^)]*\)|\s","",cue).strip("【】[]")
    base=_VERB.sub("",cue)
    if base in names: # A named narrator can be the actual character "旁白".
        return base,True
    if cue in ("声音","同期声","现场声","现场录音","音轨","配乐","静默","背景","留白"):
        return "",False
    label=_CHANNEL.sub("",base).strip("【】[]:·")
    if cue!=base:
        for name in names:
            if label.startswith(name):
                return name,True
    for name in names:
        if label.endswith(name):
            return name,True
    if _EFFECT.search(cue) and not _CHANNEL.search(cue):
        return "",False
    speech=bool(cue and (cue!=label or prefix.rstrip().endswith(":")))
    if label in _GENERIC or label.endswith(("中她","中他","里她","里他")):
        return "",True
    # Use short direct labels; avoid interpreting longer stage directions as names.
    if re.fullmatch(r"[\w·]{1,5}",label) and not label.endswith(("中","后","前","里","处","外","时")):
        return label, True
    return "",speech


def _sound_spans(raw,names):
    """Map quoted lines and explicitly labeled unquoted speech to source offsets."""
    spans=[]
    for q in _QUOTED.finditer(raw):
        prefix=raw[max(0,q.start()-60):q.start()]
        who,spoken=_cue(prefix,names)
        a,b=q.span(q.lastindex)
        if not re.split(r'[。！？!?;；\n”」』’"]',prefix)[-1].strip():
            spoken=True
        if who not in names and (_FOLEY.fullmatch(_words(raw[a:b]))
                or re.match(r"(?:的)?(?:一声|声响|声$)",raw[q.end():])):
            who,spoken="",False
        spans.append((a,b,who,spoken))
    for m in re.finditer(r':[ \t]*(?![\s“‘「『"])([^。!?;|\n“‘「『"]+)',raw):
        if any(a<=m.start()<b for a,b,_,_ in spans):
            continue
        who,spoken=_cue(raw[max(0,m.start()-60):m.start()+1],names)
        if spoken:
            a,b=m.span(1)
            note=_NOTE.search(raw[a:b])
            spans.append((a,a+note.start() if note else b,who,True))
    return sorted(spans)


def _check_sound(shots,requests,names,outline,locked,errors):
    parts=[_norm(s.get("sound_text")) if isinstance(s,dict) else "" for s in shots]
    raw="\n".join(parts)
    offsets=[0]
    for part in parts:
        offsets.append(offsets[-1]+len(part)+1)
    # Ignore punctuation for matching, but retain positions to inspect whole quotes.
    pos,track=_indexed_words(raw)
    spans=_sound_spans(raw,names)
    used=set()
    cursor=0
    for n,lines in enumerate(requests[1:],1):
        for row in lines:
            words,end,who=row["words"],row["end"],row["who"]
            start=max(cursor,bisect_right(pos,offsets[n-1]-1))
            limit=bisect_right(pos,offsets[end]-1)
            label=str(n) if end==n else f"{n}–{end}"
            while True:
                p=track.find(words,start,limit)
                if p<0:
                    errors.append(f"第 {label} 镜的 sound_text 找不到顺序一致的对白「{words[:40]}」，请补上原句并复核时长")
                    break
                a,b=pos[p],pos[p+len(words)-1]+1
                start=p+1
                hits=[span for span in spans if span[0]<b and span[1]>a]
                if hits:
                    # A quoted “不走” must never serve as evidence for “走”.
                    # Re-normalizing a sliced "-" loses the following digit.
                    if any(bisect_right(pos,u-1)<p or bisect_right(pos,v-1)>p+len(words)
                           for u,v,_,_ in hits):
                        continue
                    actual=hits[0][2]
                    used.update(hits)
                else:
                    if (a and raw[a-1] in "不没未无别非莫勿"
                            or b<len(raw) and raw[b] in "不没未"
                            or partial_number(track,p,p+len(words))):
                        continue
                    # A name can itself occur in the line ("妈妈：妈妈，……").
                    if any(u>=b and v<=offsets[end] and _words(raw[u:v])==words
                           for u,v,_,spoken in spans if spoken):
                        continue
                    prefix=raw[max(offsets[n-1],a-60):a]
                    actual=_cue(prefix,names)[0] if _VERB.search(prefix) or _CHANNEL.search(prefix) else ""
                if locked and who and not actual:
                    errors.append(f"第 {label} 镜 sound_text 缺少可核对的说话人，请明确写【{who}】“原话”")
                elif who and actual and actual!=who and not (
                        len(actual)>=2 and actual not in names and who.endswith(actual)
                        and sum(x.endswith(actual) for x in names)==1):
                    errors.append(f"第 {label} 镜 sound_text 说话人「{actual}」与本句不符，请核实后写【{who}】“原话”")
                cursor=p+len(words)
                break
    if outline:
        for span in spans:
            a,b,_,spoken=span
            if spoken and span not in used and _words(raw[a:b]):
                errors.append(f"第 {bisect_right(offsets,a)} 镜 sound_text 有未登记或改写的对白「{raw[a:b][:40]}」，请核对 dialogue_text")


def check_dialogue(plan,groups,errors):
    shots=plan["shots"]
    requests=[[] for _ in range(len(shots)+1)]
    for n,s in enumerate(shots,1):
        if not isinstance(s,dict):
            continue
        text=s.get("dialogue_text","")
        if not isinstance(text,str):
            errors.append(f"第 {n} 镜 dialogue_text 须为净台词文字")
            continue
        end=s.get("dialogue_end_shot",n)
        if type(end)!=int or end<n or end>len(shots):
            errors.append(f"第 {n} 镜跨镜台词结束镜号无效")
            continue
        for line in re.split(r"[｜|\n]+",text):
            if _words(line):
                requests[n].append({"words":_words(line),"who":"","end":end})
    names=_scene_lines(plan,groups,requests,errors)
    _check_sound(shots,requests,sorted(names,key=lambda s:(-len(s),s)),bool(groups),
                 bool(plan.get("locked_dialogue")),errors)
