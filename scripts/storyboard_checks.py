"""Native B/C storyboard checks for assembly, readback and shot review."""
from __future__ import annotations
import hashlib
import math
import re
import zipfile

if __package__:
    from .story_proof import story_issues
    from .action_guard import check_action
    from .source_checks import check_sources
    from .creative_checks import ALIASES, check_creative
    from .continuity_checks import check_story_coverage
    from .direction_checks import _state_side, direction_issues
    from .prompt_checks import asset_issue, clean, shot_issue, turnaround_issue, usable
else:
    from story_proof import story_issues
    from action_guard import check_action
    from source_checks import check_sources
    from creative_checks import ALIASES, check_creative
    from continuity_checks import check_story_coverage
    from direction_checks import _state_side, direction_issues
    from prompt_checks import asset_issue, clean, shot_issue, turnaround_issue, usable

ERRORS = (OSError, ValueError, TypeError, KeyError, IndexError, zipfile.BadZipFile,
          OverflowError, RuntimeError, AttributeError, zipfile.LargeZipFile)
B_FIELDS = "image video approach refs edge difficulty risk"
C_FIELDS = "task composition fx method prep"
BAD_FIELD = {"待填", "待补", "占位", "同上", "待生成", "TODO", "TBD"}
ASSET_FIELDS = "kind name prompt info change reference"

def require(test, msg):
    if not test:
        raise ValueError(msg)

def nonempty(t):
    return isinstance(t, str) and t.strip() and t.strip() not in BAD_FIELD

def fields(obj, keys, label):
    require(isinstance(obj, dict), f"{label} 应为对象")
    for k in keys.split():
        require(nonempty(obj.get(k)), f"{label} 缺 {k} 文字")

def number(x):
    return type(x) in (int, float) and math.isfinite(x) and x > 0

def rows(p, key):
    v = p.get(key)
    require(isinstance(v, list) and v, f"缺 {key} 数组")
    return v

def block(row, name):
    require(isinstance(row, dict) and row and all(nonempty(k) and nonempty(v)
            for k,v in row.items()), f"{name} 请用「栏目名: 具体文字」的非空对象")

# Parse shot numbers only in their own columns or beside an explicit marker.
# QS identifiers, row numbers, dates and excerpts describe sources, not the film.
_COLUMNS = re.compile(
    r"(?:成片|最终|使用|本片|本集|对应|适用|覆盖|相关|关联|拍摄|制作|涉及|引用|目标|全片|本场)*"
    r"(?:镜号|镜头号|镜头编号|分镜号|镜头序号|shot_?nos?|shot_?ids?)(?:范围|列表|区间)?", re.I)
_FOREIGN = re.compile(r"往集|上集|前集|上一集|上回|原片|原文|原稿|原表|案例|来源|摘录|引用原句|参考片|样片|素材原")
_NUM = r"\d+"
_CHAIN = _NUM + r"(?:\s*(?:[～~—–－\-、,，/／+＋&→]|至|到|和|与|及)\s*" + _NUM + r")*"
_MARKED = re.compile(
    r"第\s*(" + _CHAIN + r")\s*镜|"
    r"(?<![眼透滤反长广微定变焦空面])镜(?:头号|号)?[：:\s]*(" + _CHAIN + r")"
    r"(?![\d.:：]|\s*(?:[a-zA-Z%％°年月日秒帧分度毫米厘倍次张个]|小时))")


def check_links(row, label, limit, archive=False):
    for key, text in row.items():
        column = re.sub(r"\s+", "", key)
        if _FOREIGN.search(column):
            continue
        explicit = _COLUMNS.fullmatch(column)
        if not explicit and re.fullmatch(r"(?:对应|成片|使用|适用|本集|涉及|关联)?(?:镜头|分镜|镜)",column):
            explicit = re.fullmatch(r"[第镜头号Ss\d\s～~—–－\-、,，/／+＋&→至到和与及]+",text)
        if archive and (not explicit or "本集" not in column):
            continue  # Cross-episode citations do not share the current timeline.
        if explicit:
            # These columns are dedicated to final shot IDs. Keep other data separate.
            plain = re.sub(r"第|镜头|镜号|镜|[Ss](?=\d)", "", text).strip()
            plain = re.sub(r"(?<=\d)\s+(?=\d)", "、", plain)
            if re.fullmatch(r"(?:本片|全片|本集|全集|全部|所有|全|首|末|开场|片尾|结尾)",plain):
                continue
            require(re.fullmatch(_CHAIN,plain),f"{label}「{key}」请填镜号或范围，如 01、03–05，其他说明另列")
            refs = [plain]
        else:
            refs = [x or y for x,y in _MARKED.findall(text)]
        for chain in refs:
            for value in re.findall(_NUM,chain):
                require(1<=int(value)<=limit, f"{label}「{key}」引用第 {value} 镜，全片仅 {limit} 镜，请核对成片镜号")


_ASSET_LABEL = re.compile(r"(?:参考素材|参考图|角色|人物|造型|空间|场景|物件|道具|产品|素材|已备|拟备)(?:\s*[：:]\s*|\s+)")
_SEP = re.compile(r"(?:[、,，;；|/／+＋&·]|\s)+")

def asset_names(text, pattern, shot_no):
    """Read complete fixed names. Do not silently drop tokens unknown to the catalog."""
    actual=set()
    for raw in text.splitlines():
        line=raw.strip()
        if not line or re.match(r"^(?:备注|说明|取图时刻|取图瞬间|构图说明)\s*[:：]",line):
            continue
        # Earlier viewers sometimes included a standalone storyboard note.
        if re.match(r"^(?:按草图|草图只|草图仅|草图作)",line) and line.endswith("。"):
            continue
        pos=0
        while pos<len(line):
            found=pattern.match(line,pos)
            if not found:
                tag=_ASSET_LABEL.match(line,pos)
                if tag:
                    pos=tag.end()
                    found=pattern.match(line,pos)
            require(found, f"第 {shot_no} 镜参考素材未登记或名称不符「{line[pos:pos+28]}」，请按固定名填写，说明另起一行")
            actual.add(found[1] or found[2] or found[3])
            pos=found.end()
            if pos==len(line):
                break
            if line[pos] in "「“" and line[pos-1] in "」”":
                continue
            sep=_SEP.match(line,pos)
            require(sep, f"第 {shot_no} 镜参考素材名称不符「{line[:42]}」，请逐项填写完整固定名")
            pos=sep.end()
    return actual

def catalog(project):
    """Index each named asset and verify shot references in both directions."""
    shots = project["shots"]
    result = {}
    for n,a in enumerate(rows(project,"assets"),1):
        fields(a,ASSET_FIELDS,f"资产{n}")
        name,kind = a["name"].strip(),a["kind"].strip()
        require(usable(name) and name not in result,
                f"资产{n} 固定名缺失或重复，造型或场景变体需区分")
        role = re.fullmatch(r"人物|角色|主角|配角|动物|拟人角色|演员|主人公|[男女]主|人设",kind)
        issue = turnaround_issue(a["prompt"]) if role else asset_issue(kind,a["prompt"])
        require(not issue,f"{name} {issue}")
        nums = rows(a,"shots")
        require(all(type(i) is int and 1<=i<=len(shots) for i in nums) and nums==sorted(set(nums)),
                f"{name} 请给出不重复的升序镜号")
        result[name] = (kind,set(nums),a["prompt"])
    require(any(item[0]=="场景" for item in result.values()),"角色场景缺场景参考图提示词")
    # Match longer names first so a variant does not also imply its shorter base.
    fixed = "|".join(re.escape(name) for name in sorted(result,key=len,reverse=True))
    pattern = re.compile(f"({fixed})(?=$|{_SEP.pattern})|「({fixed})」|“({fixed})”")
    for n,shot in enumerate(shots,1):
        expected = {k for k,v in result.items() if n in v[1]}
        actual = asset_names(shot["refs"],pattern,n)
        require(expected and actual==expected,
                f"第 {n} 镜的参考素材与角色场景的使用镜号不一致，请核对 {sorted(expected^actual)}")
    return result


def check(project, plan=None):
    p=project
    fields(p,"mode title genre summary","项目")
    mode=p["mode"]
    require(mode in ("B","C"), "mode 只能为 B 或 C")
    require(number(p.get("target")), "target 须为正数秒")
    if "notice" in p:
        fields(p,"notice","项目")
    if "extras" in p:
        x=p['extras']
        require(isinstance(x,list) and all(type(n) is int and 1<=n<=len(p["shots"]) for n in x) and len(set(x))==len(x) and p.get("featured") not in x and p.get("featured"),"extras 应为不同的额外推荐镜号")
    if "episode" in p:
        require(isinstance(p["episode"],str),"episode 应为文字")
    shots=rows(p,"shots")
    block(p.get("overview"), "overview")
    check_links(p["overview"],"总览",len(shots))
    sections=["methods","tasks"]
    if "archive" in p:
        require(mode=="B","剧情档案仅适用于 B")
        sections.append("archive")
    for k in sections:
        for i,r in enumerate(rows(p,k),1):
            label={"methods":"方法依据","tasks":"清单","archive":"剧情档案"}[k]+f"第 {i} 项"
            block(r,label)
            check_links(r,label,len(shots),k=="archive")
    scenes=rows(p,"scenes")
    star=p.get("featured")
    require(type(star) is int and 0<=star<=len(shots), "featured 请填写推荐镜号。按用户要求不加标记时填 0")
    for i,c in enumerate(scenes,1):
        fields(c,"name when idea"+(" cut" if i<len(scenes) else ""),f"第{i}场")
        for k in ("short","cut","bridge","how"):
            if k in c:
                require(isinstance(c[k],str),f"第{i}场 {k} 应为文字")
    last=0
    for i,s in enumerate(shots,1):
        label=f"第{i}镜"
        fields(s,"title action camera sound cut tip "+(B_FIELDS if mode=="B" else C_FIELDS),label)
        c=s.get("scene")
        require(type(c) is int and 1<=c<=len(scenes) and c in (last,last+1),
                f"{label} 场号须从 1 连续递增，同地点再次出现可另开一场")
        last=c
        require(s.get("shot_no",i)==i and type(s.get("shot_no",i)) is int, f"{label} 镜号错位")
        require(number(s.get("sec")) and s["sec"]>=.001, f"{label} 秒数无效")
        for extra in ("frameRole","pose","compareReason"):
            if extra in s:
                fields(s,extra,label)
        if "compare" in s:
            j=s["compare"]
            require(type(j) is int and 1<=j<=len(shots) and j!=i, f"{label} 前后对照镜号无效")
            require(isinstance(shots[j-1],dict) and shots[j-1].get("compare")==i,
                    f"{label} 对照第 {j} 镜，须由第 {j} 镜回指第 {i} 镜，或取消这组对照")
        require("QS-" not in s["cut"], f"{label} 剪法要写真实切点")
        if mode=="B":
            issue=shot_issue(s.get("image"),s.get("video"))
            require(not issue, f"{label} {issue}")
        else:
            for code in re.findall(r"QS-[A-Z]+\d+",s["method"]):
                require(any(code in str(row.values()) for row in p["methods"]),f"{label} {code} 在方法依据中缺失")
    source_errors=check_sources(p,strict=False)
    require(not source_errors," / ".join(source_errors))
    require(last==len(scenes), "存在空场")
    total=math.fsum(s["sec"] for s in shots)
    tol=p.get("tolerance",p["target"]*.05)
    require(number(tol) or (type(tol) in (int,float) and tol==0), "tolerance 请填允许误差秒数")
    require(abs(total-p["target"])<=tol+1e-6,f"逐镜合计 {total:g} 秒，目标 {p['target']:g} 秒，允许误差 {tol:g} 秒，请复核时长")
    if mode=="C":
        require(not p.get("assets"),"实拍请将人物、场地和物资登记在拍摄清单中")
        return {}
    assets=catalog(p)
    if plan is not None:
        require(isinstance(plan,dict) and isinstance(plan.get("shots"),list) and len(plan["shots"])==len(shots),"计划镜数与成品不符")
    for i,s in enumerate(shots,1):
        roles=[k for k,v in assets.items() if i in v[1] and v[0] not in ("场景","道具","产品")]
        item=plan["shots"][i-1] if plan is not None else {}
        require(isinstance(item,dict),f"计划第 {i} 镜内容无效")
        shot=dict(item, character_names=roles,shot_text=s["action"],camera=s["camera"],
                  image_prompt=s["image"],prompt=s["video"])
        if "frameRole" in s and "image_at" not in item:
            shot["image_at"]={"尾帧":"end","关键姿态":"key"}.get(s["frameRole"],"start")
        issues=direction_issues(shot)
        require(not issues, f"第{i}镜 "+" / ".join(issues))
    return assets


def compare_catalog(plan, assets):
    seen=set()
    for key,field in (("characters","turnaround_prompt"),("assets","image_prompt")):
        require(isinstance(plan.get(key),list),f"计划缺 {key} 数组")
        for ref in plan[key]:
            require(isinstance(ref,dict) and usable(ref.get("name")),f"计划 {key} 缺固定名称")
            name=ref["name"]
            require(name not in seen, f"计划固定名重复 {name}")
            seen.add(name)
            require(name in assets and clean(ref.get(field))==clean(assets[name][2]),
                    f"{name} 的参考图提示词与计划不一致")
            if key=="assets":
                require(ref.get("kind")==assets[name][0], f"{name} 类别与计划不一致")
            else:
                require(assets[name][0] not in ("场景","道具","产品"), f"{name} 应为角色")
    require(set(assets)==seen,"角色场景中的资产与计划不一致")


def compare_plan(p,plan,assets):
    """Check the serialized viewer fields against the same plan used to draw the shots."""
    require(isinstance(plan,dict) and ALIASES.get(plan.get("mode"))==p["mode"],"计划与成品模式不同")
    require(re.fullmatch(r"[vV]?5[.]1(?:[.]\d+)?",str(plan.get("schema_version","5.1"))),
            "对照导出文件需要 5.1 计划")
    require(isinstance(plan.get("shots"),list) and len(plan["shots"])==len(p["shots"]),"计划与成品镜数不同")
    require(number(plan.get("target_duration_seconds")) and abs(plan["target_duration_seconds"]-p["target"])<1e-6,
            "目标秒数与计划不同")
    if "scenes" in plan:
        require(isinstance(plan["scenes"],list) and len(plan["scenes"])==len(p["scenes"]),
                "计划场数与成品不同，请逐场核对是否漏场或多场")
    issues=[]
    check_story_coverage(plan,issues)
    if plan.get("story_anchors"):
        issues.extend(story_issues(plan))
    check_action(plan,issues,project=p)
    require(not issues," / ".join(issues))
    ai=p["mode"]=="B"
    if ai:
        compare_catalog(plan,assets)
    required=(("camera","camera"),("shot_text","action"),("sound_text","sound"))
    if ai:
        required+=(("image_prompt","image"),("prompt","video"))
    actual=[]
    featured={p["featured"],*p.get("extras",[])}
    for n,(item,shot) in enumerate(zip(plan["shots"],p["shots"]),1):
        require(isinstance(item,dict),f"计划第 {n} 镜内容无效")
        num=item.get("shot_no")
        require(type(num) is int and num==n and number(item.get("duration_seconds"))
                and abs(item["duration_seconds"]-shot["sec"])<1e-6,f"第 {n} 镜镜号或时长与计划不符")
        if "scene_no" in item:
            require(type(item["scene_no"]) is int and item["scene_no"]==shot["scene"],f"第 {n} 镜场号与计划不同")
        for field,key in required:
            require(usable(shot[key]) and clean(item.get(field))==clean(shot[key]),f"第 {n} 镜 {field} 与计划不符")
        if ai:
            roles=item.get("character_names")
            objects=item.get("asset_names")
            require(isinstance(roles,list) and isinstance(objects,list),f"第 {n} 镜的角色和资产名须为数组")
            require(set(roles+objects)=={k for k,v in assets.items() if n in v[1]},
                    f"第 {n} 镜引用与计划不符")
        parts=[shot[key] for key in ("action","sound","composition","fx") if key in shot]
        actual.append((parts, ("★ 导演推荐 " if n in featured else "")+shot["tip"]))
    issues=check_creative(plan,full=True,output=actual)
    require(not issues," / ".join(issues))


def compare_observation(row, item, n, *, complete=False):
    """Compare a reader's observation at a declared instant, never infer pixels."""
    screen = row.get("screen", {})
    require(isinstance(screen,dict), f"第 {n} 镜 screen 应按固定名记画面左右")
    people=item.get("character_names",[])
    if complete and isinstance(people,list) and len(people)>1:
        require(set(people)==set(screen),f"第 {n} 镜须逐人填写 screen，可注明画外或不可见")
    if not screen:
        return
    moment = row.get("moment")
    require(moment in ("start","end","key"), f"第 {n} 镜请说明草图实际取用的时刻")
    state = item.get("state_in") or {}
    require(isinstance(state,dict) and isinstance(item.get("state_change",{}),dict),f"第 {n} 镜计划缺少有效场记")
    if moment=="end":
        state = {**state, **(item.get("state_change") or {})}
    for who,where in screen.items():
        require(who in item.get("character_names", []), f"第 {n} 镜复核发现计划未登记的人物 {who}，核对固定名和多出的人物")
        require(where in ("画左","画右","居中","画外","不可见"),f"第 {n} 镜 {who} 方位应填画左、画右、居中、画外或不可见")
        if where in ("画左","画右") and moment!="key":
            expected=_state_side(state,who)
            require(not expected or expected==where[-1],f"第 {n} 镜 {who} 实图记录为{where}，场记为画{expected}，检查机位和草图时刻")


def review_check(path, items, review, plan=None, draft_digest=None, *, complete=False):
    require(isinstance(review,dict) and review.get("html_sha256")== (draft_digest or hashlib.sha256(path.read_bytes()).hexdigest()),
            "审图记录与 HTML 不符，文件有变动后请重新复核")
    frames=review.get("frames")
    require(isinstance(frames,list) and len(frames)==len(items),"未覆盖每个镜号")
    waiting=[]
    for (n,_,picture,*_),row in zip(items,frames):
        require(isinstance(row,dict) and type(row.get("shot")) is int and row["shot"]==n and
                row.get("sha256")==hashlib.sha256(picture).hexdigest(),f"第 {n} 镜复核图不符")
        if plan is not None:
            compare_observation(row, plan["shots"][n-1], n, complete=complete)
        if row.get("status")!="通过" or not all(usable(row.get(f)) and row[f].strip() not in {"通过","正常","无误","待复核","OK","无问题"} for f in ("observed","cut")):
            waiting.append(n)
    require(not waiting,f"待视觉复核镜号 {waiting}，请看原图和前后接点后记录具体观察")
