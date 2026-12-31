#!/usr/bin/env python3
"""Check A/B/C alternative shot samples and locate quoted evidence in the actual work.
No API, scoring, pixel inference or write operations. Python standard library only.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from zipfile import BadZipFile
if __package__:
    from .story_proof import pick_matches, story_issues
    from .prompt_checks import usable, clean
else:
    from story_proof import pick_matches, story_issues
    from prompt_checks import usable, clean

NAMES = ("常规", "导演", "大胆")
ALIASES = {"A":"A","storyboard":"A","B":"B","ai_storyboard":"B","C":"C","live_storyboard":"C"}
TAG = "★导演推荐"
BLANK = {"创意","通过","常规","导演","大胆","有创意","有记忆点","好看","高级感","电影感","镜头语言","更有感染力","符合要求","新鲜","暂无","默认","可拍","可用","无问题","原创","待完善","不详","无须","无","保持原样","略","原文","见上","同上","待确认","ok","pass","tbd","todo","null","none","na","xxx","待填","待定","待补"}
def words(s):
    return "".join(v for v in unicodedata.normalize("NFKC", clean(s)) if v.isalnum())

def content(s):
    return usable(s) and len(words(s))>=2 and words(s) not in BLANK

def shape(s):
    s = re.sub(r"^(?:方案)?(?:常规|导演|大胆)(?:版|方案|角度|拍法)?[：:、.\s—-]*", "", str(s).strip())
    return words(s)

def action_shape(text):
    # Preserve changed subjects, actions, sequence and negation. Normalize only
    # superficial directions such as a different framing or an intensity adverb.
    text=shape(text)
    text=re.sub(r"^(?:(?:固定|锁定)?机位|镜头|正面|侧面|背面|俯拍|仰拍|远景|全景|中景|近景|特写|拍摄|拍)+","",text)
    text=re.sub(r"(?:轻轻|微微|稍稍|缓缓|慢慢|快速|略微|迅速|悄悄)地?|忽然|突然","",text)
    text=re.sub(r"(?:露出(?:一个|一丝|一抹)?(?:微笑|笑容)|微笑|轻笑|笑(?:了)?一下|笑一笑|笑了笑|笑起来)","笑",text)
    return re.sub(r"(抬头|点头|摇头|转身|回头|挥手|眨眼|招手|笑)(?:了一下|一下|了)$",r"\1",text)

def ss(d, key):
    return d.get(key) if isinstance(d, dict) else None

def method_ids():
    f=Path(__file__).resolve().parents[1]/"references"/"qiushi-method-library.md"
    if not f.is_file():
        return set()
    return set(re.findall(r"^### (QS-[A-Z]\d{2})",f.read_text(encoding="utf-8-sig"),re.M))

def check_creative(plan, *, full=False, output=None):
    """output may be a list of (actual screen/sound strings, annotation) in final order."""
    mode=ALIASES.get(ss(plan,"mode")) if isinstance(ss(plan,"mode"),str) else None
    if not mode:
        return ["创意检查只接受 A、B、C 分镜"]
    rec=plan.get("creative")
    if not isinstance(rec,dict):
        return ["A/B/C 缺 creative，请按 references/creative/plan.md 先完成三种拍法和成稿核对"]
    errors=[]
    shots=plan.get("shots")
    if not isinstance(shots,list) or not shots or not all(isinstance(x,dict) for x in shots):
        return ["创意检查需要按交付次序排列的 shots"]
    if full and plan.get("scope")=="局部":
        errors.append("局部片段不能当作整片计划")
    if mode=="A" and (full or plan.get("scope")!="局部") and len(shots) not in (6,9):
        errors.append("A 完整故事板应为六格或九格")
    if mode=="A" and "grid_size" in plan and (type(plan["grid_size"])!=int or plan["grid_size"]!=len(shots)):
        errors.append("A 与指定格数 grid_size 不一致")
    if rec.get("source") not in ("一句话","初稿","锁稿"):
        errors.append("source 须区分一句话、初稿、锁稿")
    for f in ("keep","cliche","fallback"):
        if not content(rec.get(f)):
            errors.append("creative."+f+" 缺少本题的具体内容")
    takes=rec.get("takes")
    if not isinstance(takes,dict) or set(takes)!=set(NAMES):
        errors.append("takes 应有常规、导演、大胆三份短样")
    else:
        candidates=[shape(takes[k]) for k in NAMES]
        if not all(content(takes[k]) and content(shape(takes[k])) for k in NAMES):
            errors.append("三种拍法要写出实际画面或声音，不能用标签或空话代替")
        if len(set(candidates))!=3 or len({action_shape(takes[k]) for k in NAMES})!=3:
            errors.append("拍法重复，请改变观众先听到或看到什么、人物做什么决定或由谁发现。仅换角度和形容词不够")
    if rec.get("pick") not in NAMES:
        errors.append("pick 须指向入选的短样")
    if not isinstance(rec.get("method"),str) or rec["method"] not in (method_ids()|{"原创"}):
        errors.append("method 须用实际方法编号或原创")
    if rec.get("status")!="通过":
        errors.append("创意复读未完成或仍需返工，先修改再复查")
    if "omit" in rec and not content(rec["omit"]):
        errors.append("omit 应写出用户限制，不可无故省略标记")
    for n,sh in enumerate(shots,1):
        if "shot_no" in sh and (type(sh["shot_no"])!=int or sh["shot_no"]!=n):
            errors.append(f"第 {n} 项 shot_no 与最终顺序不符")
        if not usable(sh.get("shot_text")):
            errors.append(f"第 {n} 项缺实际画面 shot_text")
        if "sound_text" in sh and not isinstance(sh["sound_text"],str):
            errors.append(f"第 {n} 项 sound_text 须为文字")
    extra=rec.get("extras",[])
    if not isinstance(extra,list):
        errors.append("extras 须用数组")
        extra=[]
    expected={}
    for idx, item in enumerate([rec]+extra,1):
        if not isinstance(item,dict):
            errors.append("推荐项须含 focus、note 和 proof")
            continue
        focus=item.get("focus")
        if type(focus)!=int or not 1<=focus<=len(shots):
            errors.append(f"第 {idx} 个 focus 必须指向实际镜号或格号")
            continue
        if focus in expected:
            errors.append(f"重复推荐第 {focus} 项")
        note=item.get("note")
        if not content(note) or TAG in clean(note):
            errors.append(f"第 {focus} 项 note 只写具体拍法与作用")
        expected[focus]=clean(note)
        proof=item.get("proof")
        if not isinstance(proof,list) or not proof:
            errors.append("proof 缺少实际声画摘句")
            continue
        ids=[]
        for pair in proof:
            if not isinstance(pair,list) or len(pair)!=2 or type(pair[0])!=int or not 1<=pair[0]<=len(shots) or not usable(pair[1]) or len(words(pair[1]))<2:
                errors.append("proof 每条为 [有效镜号或格号, 至少两个有效字的原词]")
                continue
            n,q=pair
            ids.append(n)
            row=shots[n-1]
            if not any(clean(q) in clean(row.get(k)) for k in ("shot_text","sound_text")):
                errors.append(f"第 {n} 项的动作或声音找不到摘句「{q}」")
            if output is not None and n<=len(output) and not any(clean(q) in clean(v) for v in output[n-1][0]):
                errors.append(f"成品第 {n} 项缺少「{q}」，检查改稿、错位或仅写在说明里")
        if focus not in ids:
            errors.append("proof 未指向推荐位置 focus")
        if ids!=sorted(ids):
            errors.append("proof 需按成片顺序排列")
    if output is not None:
        if len(output)!=len(shots):
            errors.append("成品与计划的格数或镜数不一致")
        for n,(_,value) in enumerate(output,1):
            col=clean(value)
            must=n in expected and "omit" not in rec
            if col.count(TAG)!=int(must) or (must and expected[n] not in col.split(TAG,1)[-1]):
                errors.append(f"成品第 {n} 项的★ 导演推荐位置或说明不一致")
    return errors

def draft_matches(plan):
    """Legacy sketches may paraphrase a beat. Full plans need exact proof."""
    rec=plan["creative"]
    if pick_matches(rec):
        return True
    if plan.get("story_anchors"):
        return False
    def pairs(value):
        body=words(value)
        return set(zip(body,body[1:]))
    # For a short draft only, flag wholly ungrounded choices without
    # requiring the pitch to contain a literal sentence from the board.
    pitch=pairs(rec["takes"][rec["pick"]])
    actual=set()
    for n,_ in rec["proof"]:
        row=plan["shots"][n-1]
        actual.update(pairs(row["shot_text"]))
        actual.update(pairs(row.get("sound_text","")))
    return len(pitch & actual)>=2


def board_A(path):
    """Read an optional numbered draft of any mode. No automatic image review."""
    out=[]
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line=re.sub(r"[*_`]", "", line).strip()
        if not line:continue
        if line.startswith("★"):
            if out:out[-1][1]+=" "+line
            else:raise ValueError("推荐语请跟在对应格或镜的内容之后")
            continue
        m=re.match(r"^(?:\|\s*)?(?:第\s*|镜头\s*|镜\s*)?(\d+)(?:\s*[格镜]|(?=[\s｜|、：:.]))(.*)$",line)
        if not m:continue
        if int(m[1])!=len(out)+1:raise ValueError("逐项说明应从第1格或第1镜开始连续排列")
        body=re.split(r"★\s*导演推荐",m[2],maxsplit=1)[0]
        # A task, rationale or prompt can describe something the viewer never sees.
        note=r"(?:镜头任务|任务|用意|目的|作用|提示词|设计意图|导演说明|镜头作用|备选|备注)"
        body=re.sub(r"[（(]\s*"+note+r"\s*[:：][^）)]*[）)]","",body)
        parts=[x for x in re.split(r"[|｜]",body) if not re.match(r"\s*"+note+r"\s*[:：]",x)]
        parts=[re.split(r"(?:^|[。；;\s])"+note+r"\s*[:：]",x,1)[0] for x in parts]
        out.append([parts,m[2]])
    if not out:raise ValueError("未识别编号，请用第1格、第1镜或 01 开头，一项一行")
    return out

def main():
    p=argparse.ArgumentParser(description="秋拾 V5.1 分镜创意核对")
    p.add_argument("plan",type=Path)
    p.add_argument("--work",type=Path,help="A/B/C 的 UTF-8 编号文字稿、B/C 交互 HTML")
    args=p.parse_args()
    try:
        plan=json.loads(args.plan.read_text(encoding="utf-8-sig"))
        errors=check_creative(plan)
        if not errors and args.work:
            mode=ALIASES[plan["mode"]]
            ext=args.work.suffix.lower()
            if ext in (".md",".txt"):
                work=board_A(args.work)
                errors=check_creative(plan, output=work)
                if not errors and not draft_matches(plan):
                    errors.append("入选短样与推荐格的实际动作或声音不符")
                if not errors and plan.get("story_anchors"):
                    errors.extend(story_issues(plan,strict=True))
                    if not errors:
                        for beat in plan["story_anchors"]:
                            for n,k in zip(beat["at"]+[beat["at"][-1]],("setup","payoff","visual_evidence")):
                                if not any(words(beat[k]) in words(v) for v in work[n-1][0]):
                                    errors.append(f"成品第 {n} 项正文缺 {k} 对应的动作或声音")
            elif mode in ("B","C") and ext==".html":
                # Loaded lazily: the HTML validator also calls check_creative.
                if __package__:
                    from .check_storyboard_html import inspect_html
                else:
                    from check_storyboard_html import inspect_html
                inspect_html(args.work, plan=plan)
            else:
                raise ValueError("请用带编号的文字稿或 B/C 交互 HTML。")
    except (OSError,ValueError,TypeError,IndexError,KeyError,BadZipFile,OverflowError,RuntimeError,AttributeError) as e:
        print("读取失败",e,file=sys.stderr)
        return 2
    if errors:
        for e in dict.fromkeys(errors): print("请复查",e)
        return 1
    print(("成品标记和摘句已核" if args.work.suffix.lower() ==".html" else "成品标记和摘句已核（仅限所给文字）") if args.work else "三案及计划摘句已核，未查成品","· 请复读并看图，此项不评审创意好坏。")
    return 0

if __name__=="__main__":
    sys.exit(main())
