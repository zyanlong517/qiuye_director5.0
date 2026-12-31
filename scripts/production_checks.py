"""Same-cut B/C production checks. Never infer visual content from file hashes."""
from __future__ import annotations
import hashlib,subprocess,sys
import json
import re
from pathlib import Path
if __package__:
    from .review_guard import proof_ok,review_issues
    from .story_proof import story_issues
    from .action_guard import check_action,asset_action_issues
    from .visual_checks import visual_issues,compare_history,iter_photos
    from .shot_intent import extra_prompt_issues
    from .source_checks import check_sources
    from .prompt_checks import usable,clean
else:
    from review_guard import proof_ok,review_issues
    from story_proof import story_issues
    from action_guard import check_action,asset_action_issues
    from visual_checks import visual_issues,compare_history,iter_photos
    from shot_intent import extra_prompt_issues
    from source_checks import check_sources
    from prompt_checks import usable,clean

ROLES={"首帧":"start","尾帧":"end","关键姿态":"key"}

def norm(s):
    return re.sub(r"[^\w]","",clean(s))

def bounds(edge):
    hit=re.fullmatch(r"\s*起(?:幅|始|点)?[\s：:]+(.+?)(?:[\s。；;，,]|→)*止(?:幅|点)?[\s：:]+(.+?)\s*",edge,re.S)
    return [part.strip().strip("。；; ") for part in hit.groups()] if hit else ("","")

def prompt_issues(s):
    role=s.get("frameRole")
    start,end=bounds(s["edge"])
    if not usable(start) or not usable(end):
        yield "请按「起：具体状态。止：具体状态」写 edge"
        return
    if role not in ROLES:
        yield "缺 frameRole，请选首帧、尾帧或关键姿态"
        return
    anchor={"首帧":start,"尾帧":end,"关键姿态":s.get("pose")}[role]
    im,vid=norm(s["image"]),norm(s["video"])
    if not usable(anchor) or not norm(anchor) or norm(anchor) not in im:
        yield f"图片词须含本镜{role}的准确状态短句，关键姿态另填 pose"
    if not norm(start) or not norm(end) or norm(start) not in vid or vid.find(norm(end),vid.find(norm(start)))<0:
        yield "视频词须按先后保留起、止状态短句"
    if role!="首帧" and role not in s["approach"]:
        yield f"在 approach 说明{role}怎样使用及首帧从哪里来"
    if role=="首帧" and norm(start)!=norm(end) and norm(end) not in norm(start) and len(norm(end))>=5 and norm(end) in im:
        yield "首帧同时描述了落幅结果，请只画开始时刻"
    if not re.search(r"景|特写|俯|仰|对称|构图|前景|平视|正面|背面|侧面|视角|镜头|机位|视野|画[面幅]|close.up|shot|view",s["image"],re.I):
        yield "图片提示词缺取景或构图"
    if not re.search(r"光|灯|亮|暗|色|阴影|明暗|黑白|照明|逆光|阴天|light|shadow|colou?r",s["image"],re.I):
        yield "图片提示词缺主光、明暗或色彩依据"
    if not re.search(r"机位|镜头|摄影机|定格|固定|静帧|动效|后期|推|拉远|摇|平移|横移|跟|环绕|锁机|不动|camera|pan|track|dolly|static",s["video"],re.I):
        yield "视频提示词缺摄影机如何动或保持不动"
    if not re.search(r"秒|[0-9]\s*s|帧|拍|停顿|停留|缓缓|渐|慢|快|骤|瞬|匀速|随后|先.*再|持续",s["video"],re.I):
        yield "视频提示词缺节奏、时间或停顿安排"

    yield from extra_prompt_issues(s,start,end)

def check_design(project,plan=None,*,strict=True):
    problems=check_sources(project,strict=True)
    if plan is not None:
        problems.extend(story_issues(plan,strict=strict))
        check_action(plan,problems,project)
    if project['mode']!='B':
        return problems
    problems.extend(visual_issues(project,plan))
    problems.extend(asset_action_issues(project))
    for n,s in enumerate(project['shots'],1):
        for msg in prompt_issues(s):
            problems.append(f"第 {n} 镜 · {msg}")
        if s.get("endImage"):
            end=dict(s,frameRole="尾帧",image=s["endImage"],approach="尾帧")
            for msg in prompt_issues(end):
                problems.append(f"第 {n} 镜尾图 · {msg}")
        if plan is not None:
            item=plan['shots'][n-1]
            first,last=bounds(s["edge"])
            for field,instant in [("start_state",first),("end_state",last)]:
                if norm(item.get(field))!=norm(instant):
                    problems.append(f"第 {n} 镜 {field} 与起止状态不一致")
            if ROLES.get(s.get('frameRole'))!=item.get("image_at","start"):
                problems.append(f"第 {n} 镜图的用途与计划 image_at 不符")
            if len(item.get("character_names",[]))>1:
                for who in item["character_names"]:
                    if not any(str(k).startswith(who+'.') for k in (item.get('state_in') or {})):
                        problems.append(f"第 {n} 镜未交代 {who} 的站位、视线或画外状态")
    return problems

def lock_rows(project,images):
    data=[]
    for a,x in zip(project["assets"],images):
        if not x:
            raise ValueError(a["name"]+" 缺独立资产图，不能以分镜或文字代替")
        body={k:a[k] for k in ("kind","name","prompt","info","change")}
        key=hashlib.sha256(json.dumps(body,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
        data.append(dict(name=a['name'],sha256=x["sha"],design=key))
    if not data or len(data)!=len(project["assets"]):
        raise ValueError("缺独立资产图")
    return data

def check_lock(file,p,images,obj=None):
    path=Path(file).with_suffix(".assets.json")
    if not path.is_file():
        raise ValueError("未找到资产定版记录。请在画分镜前对照原图运行 prepare_assets.py")
    saved=json.loads(path.read_text(encoding="utf-8-sig"))
    if (not isinstance(saved,dict) or saved.get("visual")!=p.get("visual") or
        saved.get("assets")!=lock_rows(p,images) or saved.get("title")!=p.get("title")):
        raise ValueError("资产图或固定设定与定版记录不符。重看变更资产和关联镜头，再定版、重建并复核")

    old=saved.get('history')
    if not isinstance(old,list) or (p.get('visual',{}).get("task")=="新版测试" and not old and not saved.get("isolated")):
        raise ValueError("定版缺历史对照记录，请重新登记基线")
    if not old and saved.get("isolated"):
        print("本次为独立测试，未提供旧稿，无法进行跨项目重复比对。")
    photos=[(n,f["sha"]) for n,f in iter_photos(obj)] if obj else []
    errors=compare_history(p,old,photos)
    if errors:
        raise ValueError(" / ".join(errors))

def validate_plan(plan_path,plan):
    validator=Path(__file__).with_name("validate_delivery_consistency.py")
    proc=subprocess.run([sys.executable,"-X","utf8","-B",str(validator),str(plan_path)],capture_output=True,encoding="utf-8")
    if proc.returncode:
        raise ValueError(proc.stdout+proc.stderr)
    for line in proc.stdout.splitlines():
        if line.startswith(("试读提醒","请复看","运镜复看","动作复看","排演提醒")):
            print(line)
    if json.loads(Path(plan_path).read_text(encoding="utf-8-sig"))!=plan:
        raise ValueError("计划有变动，请重新核对")

def preflight(project_file,plan_file,inputs=None):
    if __package__:
        from . import build_storyboard_html as b
        from .storyboard_checks import compare_plan
    else:
        import build_storyboard_html as b
        from storyboard_checks import compare_plan
    p=b.load(project_file)
    plan=b.load(plan_file)
    validate_plan(plan_file,plan)
    catalog=b.check(p,plan)
    compare_plan(p,plan,catalog)
    if p["mode"]=="B":
        check_lock(project_file,p,b.pack_assets(p,b.asset_bytes(project_file,p),{}))
        for i,s in enumerate(p["shots"],1):
            if any(k in s for k in ("endFrame","endImage","hasEnd")):
                b.fields(s,"endFrame endImage",f"第 {i} 镜双图")
    issues=check_design(p,plan)
    b.require(not issues," / ".join(issues))
    if inputs:
        b.require(p["mode"]=="B" and not inputs.exists(),"逐镜素材清单只供 B 使用，请用新文件名")
        jobs=[]
        for n,s in enumerate(p["shots"],1):
            refs=[dict(name=a["name"],file=str((project_file.parent/a["frame"]).resolve()),
                       change=a["change"],info=a["info"]) for a in p["assets"] if n in a["shots"]]
            jobs.append(dict(shot=n,refs=refs,frameRole=s["frameRole"],image=s["image"],
                             endImage=s.get("endImage"),video=s["video"],edge=s["edge"]))
        b.write_text(inputs,json.dumps(dict(visual=p["visual"],shots=jobs),ensure_ascii=False,indent=2))
    print("出图前已核对计划、依据、镜号与制作设计。仍需逐图核对实际内容。")

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description="先查定稿和交付设计，无需分镜图片")
    parser.add_argument("project",type=Path)
    parser.add_argument("plan",type=Path)
    parser.add_argument("--shot-inputs",type=Path,help="内部 B 逐镜素材清单，每镜需传入的原图，勿随网页分发")
    args=parser.parse_args()
    try:
        preflight(args.project,args.plan,args.shot_inputs)
    except (ValueError,KeyError,AttributeError,TypeError,IndexError,OverflowError,OSError,RuntimeError) as exc:
        parser.exit(1,f"出图前未通过 · {exc}\n")
