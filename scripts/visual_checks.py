"""Production design, per-shot stills, visual review and prior-run comparisons."""
from __future__ import annotations

import base64
from hashlib import sha256
import io
import json
from pathlib import Path
import re

if __package__:
    from .direction_checks import direction_issues
    from .prompt_checks import clean, usable
    from .review_guard import proof_ok
    from .storyboard_checks import compare_observation
else:
    from direction_checks import direction_issues
    from prompt_checks import clean, usable
    from review_guard import proof_ok
    from storyboard_checks import compare_observation

FIELDS = "medium genre style palette light ratio task referenceMode".split()
TASKS = ("重新创作","修改旧稿","新版测试")
MEDIA = ("AI 真人","AI 漫剧","卡通动画","自定画风")
_WRONG = {
    "AI 真人": r"(?:^|采用|绘成|使用|风格为|画成|改为|改成|整体为)(?:彩铅|铅笔稿|素描|手绘稿)$|(?:彩色?)?铅笔(?:手绘|分镜|画风|线稿|素描|排线|画)|彩铅(?:质感|分镜|风格|手绘|画|稿)|石墨(?:素描|铅笔)|二维线稿|动漫画风|卡通(?:风格|人物|画风)|纸上排线|pencil(?:sketch|drawing)",
    "AI 漫剧": r"真人实拍|真人电影剧照|真人摄影|照片级真人|真实摄影照片",
    "卡通动画": r"真人实拍|真人电影剧照|照片级真人|真人摄影照片",
}
# Explicit rendering instructions. A pencil can also be a prop or a clothing detail.
_DRAWING_STYLE = re.compile(
    r"^(?:整幅画面|整张图|全片|全图|本镜|分镜图?|画面|图像)?(?:整体|统一|全部)?"
    r"(?:画风|风格|画法|风格设定)?(?:[:为是]|采用|使用|以|用|绘成|改为|改成|画成|按)?"
    r"((?:彩色?|黑白|石墨)?铅笔(?:绘制|绘成|绘法|稿|素描)|手绘素描|彩铅绘制)"
    r"(?:的?(?:风格|画风|质感|效果|分镜图?|整幅画面|全图|画面))?$"
)

def norm(s):
    return clean(s).replace("：",":").replace("∶",":")

def conflict(medium, value):
    text=norm(value)
    for phrase in re.split(r"[，。；;,]",text):
        if re.match(r"(?:无|不要|不画|非|不能|不含|避免|不使用|不采用|不用|禁止|不得|排除|不转|去除|负面|negative)",phrase):
            continue
        if medium=="AI 真人":
            style=_DRAWING_STYLE.fullmatch(phrase)
            if style:
                return style.group(1)
        for m in re.finditer(_WRONG.get(medium,r"(?!)"), phrase):
            before,after=phrase[:m.start()],phrase[m.end():]
            if medium=="AI 真人" and (re.match(r"的?(?:图案|印花|纹样|贴纸|字样)",after) or
                    ((m.group().endswith("铅笔画") or m.group()=="石墨铅笔") and
                     re.search(r"拿着?|握着?|手持|手里|桌上|笔筒|[一两三四五六七八九十几0-9][支盒]|[他她]用",before))):
                continue
            if not re.search(r"不要|避免|禁止|不含|不能|不加|无|不用|不采用|不使用|不得|不转|不画|不$|不要转成",before):
                return m.group()
    return ""

def check_words(v, text, where, ratio=False):
    if not usable(text):
        return [where+"缺实际提示词"]
    problems=[]
    positive=[p for p in re.split(r"[，,；。;、]",norm(text))
              if not re.match(r"(?:无须|不要|避免|禁止|拒绝|排除|不用|非|不能|不采用|不使用|负面|negative)",p)]
    if not any(norm(v["style"]) in part for part in positive):
        problems.append(where+"须带入本片画风「"+v['style']+"」")
    bad=conflict(v['medium'],text)
    if bad:
        problems.append(where+f"含与{v['medium']}冲突的「{bad}」")
    if ratio:
        pairs=re.findall(r"(?<![\d:])(\d{1,3}:\d{1,3})(?![:\d])",norm(text))
        if pairs and norm(v["ratio"]) not in pairs and any(x in ("16:9","9:16","4:3","3:4","1:1","2:1","21:9") for x in pairs):
            problems.append(where+"与全片画幅不一致")
    return problems

def visual_issues(p,plan=None,assets_only=False):
    if p.get("mode")!="B":
        return []
    v=p.get("visual")
    if not isinstance(v,dict) or any(not usable(v.get(k)) for k in FIELDS):
        return ["交付 B 须先定 visual 的媒介、题材、画风、色彩、光线、画幅、任务及参考方式，见 visual-checks.md"]
    issues=[]
    if v["task"] not in TASKS or v["medium"] not in MEDIA:
        issues.append("visual.task 或 medium 无效。古风、玄幻填在 genre，另定制作媒介")
    if v["referenceMode"] not in ("图像参考","文字约束"):
        issues.append("按实际能力填 referenceMode，图像参考或文字约束")
    if set(v)-set(FIELDS)-{"basis"}:
        issues.append("visual 只保留规定字段及可选 basis，不应含其他内部资料")
    if any(not isinstance(x,str) or not x.strip() or len(x)>180 for x in v.values()):
        issues.append("visual 限简短非空文字，不记录本地路径或整段提示词")
    if not re.fullmatch(r"[1-9]\d*(?:\.\d+)?:[1-9]\d*(?:\.\d+)?",norm(v['ratio'])):
        issues.append("画幅请写成 16:9 等宽高比")
    if v["medium"]=="自定画风" and not proof_ok(v.get("basis")):
        issues.append("自定画风请说明用户指定的画法或项目依据，不自动套用铅笔样板")
    if v["medium"]=="AI 真人" and re.search(r"彩铅|铅笔|线稿|石墨|手绘|漫画|卡通|素描|pencil|二维|赛璐璐|插画",norm(v["style"])):
        issues.append("真人写实项目不能默认套用手绘样板。明确指定其他画法时选自定画风并说明依据")
    if v["medium"] in ("AI 漫剧","卡通动画") and re.search(r"写实摄影|真人实拍|真人写实|照片级真人|电影写实",norm(v["style"])):
        issues.append("绘制动画与真人摄影样式冲突")
    if v["medium"] in ("AI 漫剧","卡通动画") and re.fullmatch(r"(?:黑白|低饱和)?(?:铅笔|彩铅|石墨|素描|手绘分镜)(?:稿|画|草图)?",norm(v["style"])):
        issues.append("先定漫画或动画画法。用户特意要求单独的铅笔风格时选自定画风")
    if v["medium"]=="AI 真人" and not re.search(r"写实|真人|摄影|实拍|胶片|相机|照片|实景|photograph|photoreal|live.action|realis",v["style"],re.I):
        issues.append("AI 真人请在 style 明确写实画法，例如电影写实")
    if norm(v["style"]) in ("电影感","高清","精美","好看","默认","原画风","统一风格","按需","古风","玄幻","同一风格"):
        issues.append("visual.style 请写可复用的画法，不能只填题材或画质")
    if plan is not None and plan.get("visual")!=v:
        issues.append("计划与交付 B 的 visual 不一致，请同步画风及参考方式")
    assets=p.get("assets",[])
    for a in assets:
        issues.extend(check_words(v,a.get("prompt"),a["name"]+"资产图"))
        # Only require explicit wardrobe items named in the character brief.
        if a.get("kind") not in ("场景","道具","产品"):
            brief=" ".join(str(a.get(k,"")) for k in ("info","reference"))
            for part in assets:
                name=part.get("name","")
                if part.get('kind')=='道具' and name and name not in a.get("prompt","") and (
                    re.search(re.escape(name)+r"(?:必须|始终|一直)(?:佩?戴|带|穿|系|挂)",brief) or
                    re.search(r"(?:必须|始终|一直)(?:佩?戴|带|穿|系|挂)(?:着|上)?"+re.escape(name),brief)):
                    issues.append(f"{a['name']}三视图提示词缺少指定的穿戴物「{name}」")
    if assets_only:
        return issues
    for n,s in enumerate(p.get("shots",[]),1):
        for k,what in (("image","图片"),("video","视频"),("endImage","尾帧图片")):
            if k!="endImage" or k in s:
                issues.extend(check_words(v,s.get(k),f"第 {n} 镜{what}词",True))
        if ("胸前" in s.get("image","") and re.search(r"护心镜|胸甲|胸针|勋章|胸牌|吊坠|项链",s["image"]) and
            re.search(r"画面下方.{0,9}(?:睫毛|眉眼|眼睛|下颌)",s["image"]) and
            not re.search(r"倒置|反射|倒影|倒过来|倒挂|仰躺|躺在",s["image"])):
            issues.append(f"第 {n} 镜胸前佩饰与五官上下关系可疑，请核对取景和身体朝向")
        item=plan["shots"][n-1] if plan is not None else {}
        if "endImage" in s or "endFrame" in s or "hasEnd" in s:
            if s.get("frameRole")!="首帧" or not usable(s.get("endImage")) or norm(s.get("image"))==norm(s.get("endImage")):
                issues.append(f"第 {n} 镜双图需两个不同瞬间，主图为首帧，另写尾帧词")
            if plan is not None and norm(item.get("end_image_prompt"))!=norm(s.get("endImage")):
                issues.append(f"第 {n} 镜计划须同步 end_image_prompt")
            # A paired endpoint uses the state AFTER all declared changes in this shot.
            tail={k:item.get(k) for k in ("character_names","state_in","state_change")}
            tail.update(image_at="end",image_prompt=s.get("endImage"))
            issues.extend(f"第 {n} 镜尾图{msg}" for msg in direction_issues(tail))
        elif norm(item.get("end_image_prompt")):
            issues.append(f"第 {n} 镜计划要求尾图，项目缺少 endImage 和 endFrame，请补齐尾图或同步修订计划")
    return issues

def _digest(raw):
    return sha256(raw).hexdigest()

def fingerprint(row,k):
    # Ignore wrappers around an unchanged old still or video prompt.
    text=row.get(k,"")
    if k=="image":
        text=re.sub(r"^\s*(?:首帧|尾帧|关键姿态)(?:状态)?\s*[:：][^\n]*\n","",text)
    if k=="video":
        text=re.sub(r"^\s*起(?:幅)?\s*[:：][^\n]*\n","",text)
        text=re.sub(r"\n\s*止(?:幅)?\s*[:：][^\n]*$","",text)
    return _digest(re.sub(r"[^\w]","",norm(text)).encode())

def fingerprints(p):
    fields=("image","video","action","camera","cut")
    return {k:[fingerprint(s,k) for s in p["shots"]] for k in fields}

def prior_record(file):
    file=Path(file)
    marker='<script type="application/json" id="qiushi-project">'
    text=file.read_text(encoding="utf-8-sig")
    if text.count(marker)!=1:
        raise ValueError("旧稿缺分镜数据，仅支持交付 HTML，不能作为已比对依据")
    obj=json.loads(text.split(marker,1)[1].split("</script>",1)[0])
    p=obj['project']
    images={_digest(base64.b64decode(f["img"],validate=True)) for pkg in obj['packages'] for f in pkg['parts']}
    if not images or not p['shots']:
        raise ValueError("旧稿缺可比对的图或镜头")
    return dict(photos=sorted(images),texts=fingerprints(p))

def compare_history(p,history,photos=()):
    if p["visual"]["task"]=="修改旧稿" or not history:
        return []
    problems=[]
    curr=fingerprints(p)
    for old in history:
        prior=set(old["photos"])
        reused=[str(n) for n,digest in photos if digest in prior]
        if reused:
            problems.append("独立生成出现旧分镜图，镜号 "+ "、".join(reused))
        match={k:curr[k]==old["texts"][k] for k in curr}
        if (match["image"] and match["video"]) or (len(p['shots'])>=3 and
               all(match[k] for k in ("action","camera","cut")) and (match['image'] or match['video'])):
            problems.append("整组提示词或镜头设计沿用旧稿，请独立重做。只在前后加状态行无法消除重复")
    return problems

def history_for(path,p,prior,isolated):
    if p['visual']['task']=="修改旧稿":
        return []
    candidates={Path(x).resolve() for x in prior}
    # Only look next to the project, only matching deliverables. No cross-project crawl.
    stem=re.sub(r"[^\w]","",p['title'])
    if stem:
        for f in path.parent.iterdir():
            if f.suffix.lower()=='.html' and stem in re.sub(r"[^\w]","",f.stem) and "预览" not in f.stem:
                with f.open('rb') as fh:
                    if b'id="qiushi-project"' in fh.read(524288):
                        candidates.add(f.resolve())
    if not candidates and p['visual']['task']=="新版测试" and not isolated:
        raise ValueError("新版测试请用 --prior 旧版.html 登记可用基线。确无旧稿时在独立目录加 --isolated，仅能确认未提供基线")
    return [prior_record(f) for f in sorted(candidates)]

def iter_photos(obj):
    parts=iter(f for pkg in obj["packages"] for f in pkg["parts"])
    for n,s in enumerate(obj["project"]["shots"],1):
        yield str(n),next(parts)
        if s.get("hasEnd"):
            yield str(n)+"尾",next(parts)

def paper_alert(raw,v):
    # Bright, low-chroma photos also exist. Require an observation, not a style verdict.
    if v.get("medium")!="AI 真人":
        return False
    try:
        from PIL import Image
    except ImportError:
        return False
    with Image.open(io.BytesIO(raw)) as image:
        image.thumbnail((144,144))
        data=image.convert("RGB")
        samples=list(data.get_flattened_data() if hasattr(data,'get_flattened_data') else data.getdata())
    return (sum(min(c)>195 and max(c)-min(c)<42 for c in samples)>.50*len(samples) and
            sum(max(c)-min(c)>46 for c in samples)<.02*len(samples) and
            sum(max(c)<55 for c in samples)<.012*len(samples))

def review_visual(obj,log,plan=None):
    p=obj["project"]
    if p["mode"]!="B":
        return []
    v=p.get("visual",{})
    problems=[]
    if not proof_ok(log.get("visualEvidence")):
        problems.append("请对照实际资产和分镜，写 visualEvidence 说明画风、颜色和服化道是否一致")
    for row in log.get("assets",[]):
        if (norm(row.get("look"))!=norm(v.get("style")) or not usable(row.get("look"))
                or conflict(v.get("medium"), row.get("observed",""))):
            if not (v.get("task")=="修改旧稿" and v.get("medium")=="自定画风"
                    and usable(row.get("look")) and proof_ok(row.get("referenceLimit"))):
                problems.append(str(row.get('name',''))+" 资产图画法待核对，请记录实际 look 并统一画风")
    repeated=set()
    for i,f in iter_photos(obj):
        tail=i.endswith("尾")
        n=int(i.rstrip("尾"))
        record=log["frames"][n-1]
        if tail:
            record=record.get("end") or {}
            if (record.get("moment")!="end" or record.get("sha256")!=f["sha"]
                or record.get("status")!="通过" or not all(proof_ok(record.get(k)) for k in ("observed","cut"))
                or norm(record.get("observed"))==norm(log["frames"][n-1].get("observed"))):
                problems.append(f"第 {n} 镜尾图待单独看图并核对终点、动作和接点")
            if plan:
                compare_observation(record,plan['shots'][n-1],n,complete=True)
        if v.get("referenceMode")=="图像参考":
            intended={a["name"] for a in p["assets"] if n in a["shots"]}
            used=record.get("usedAssets")
            if (not isinstance(used,list) or not used or not all(isinstance(x,str) for x in used)
                or not set(used)<=intended or (set(used)!=intended and not proof_ok(record.get("referenceLimit")))):
                problems.append(f"第 {i} 镜需记录实际传入的 usedAssets 固定名。传图受限时说明缺少的部分和替代约束")
        if norm(record.get("look"))!=norm(v.get("style")) or not usable(record.get('look')) or conflict(v.get("medium"),record.get("observed","")):
            problems.append(f"第 {i} 镜所见画风与设定不一致或缺 look，请打开实际图复核")
        if paper_alert(base64.b64decode(f["img"],validate=True),v):
            evidence=record.get("lightEvidence")
            key=re.sub(r"[0-9\W]+","",norm(evidence))
            if not proof_ok(evidence) or key in repeated:
                problems.append(f"第 {i} 镜画面高亮低彩，请在 lightEvidence 单独描述真实光影材质，确认是否误用手绘底稿")
            repeated.add(key)
    return problems
