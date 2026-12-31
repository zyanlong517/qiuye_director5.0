#!/usr/bin/env python3
"""Record B reference bytes before shot generation. No images are synthesized here."""
import argparse,json
from pathlib import Path
if __package__:
    from . import build_storyboard_html as b
    from .production_checks import lock_rows
    from .visual_checks import visual_issues,history_for
    from .prompt_checks import turnaround_issue,asset_issue
else:
    import build_storyboard_html as b
    from production_checks import lock_rows
    from visual_checks import visual_issues,history_for
    from prompt_checks import turnaround_issue,asset_issue

def prepare(path,replace=False,prior=(),isolated=False):
    p=b.load(path)
    b.require(p['mode']=='B' and p.get("assets"),"请提供 B 项目资产数组")
    b.fields(p,"title","项目")
    problems=visual_issues(p,assets_only=True)
    b.require(not problems," / ".join(problems))
    names=set()
    for a in p["assets"]:
        b.fields(a,b.ASSET_FIELDS+" frame","资产")
        name=a["name"].strip()
        b.require(name not in names,name+" 名称重复")
        names.add(name)
        issue=(asset_issue(a["kind"],a["prompt"]) if a["kind"] in ("场景","产品","道具") else turnaround_issue(a["prompt"]))
        b.require(not issue,name+" "+str(issue))
    b.require(any(a["kind"]=="场景" for a in p["assets"]),"请提供空间参考图")
    images=b.pack_assets(p,b.asset_bytes(path,p),{})
    out=path.with_suffix(".assets.json")
    prior_lock=b.load(out) if out.is_file() else {}
    keep=isinstance(prior_lock,dict) and prior_lock.get("title")==p["title"] and prior_lock.get("visual",{}).get("task")==p["visual"]["task"]
    inherited=keep and (prior_lock.get("history") or prior_lock.get("isolated"))
    history=history_for(path,p,prior,isolated or inherited)
    data=dict(assets=lock_rows(p,images),title=p["title"],visual=p["visual"],history=history,isolated=bool((isolated or inherited) and not history))
    b.require(out!=path,"请把输入文件命名为项目.json")
    if out.exists() and p['visual']['task']!="修改旧稿":
        previous=b.load(out)
        if isinstance(previous,dict):
            for old in previous.get("history",[]):
                if old not in history:
                    history.append(old)
            data["isolated"]=bool((isolated or inherited) and not history)
    if out.exists() and b.load(out)!=data:
        b.require(replace,"定版记录已有变化。请检查关联镜头后用 --replace 明确更新")
    b.write_text(out,json.dumps(data,ensure_ascii=False,indent=2))
    print(f"历史对照 {len(history)} 份。已登记 {len(images)} 张独立资产图 · {out}。文件相同不代表图意正确，仍需逐项看图。")

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project",type=Path)
    ap.add_argument("--replace",action="store_true")
    args=ap.add_mutually_exclusive_group()
    args.add_argument("--prior",action="append",type=Path,default=[],help="同项目旧交付 HTML，仅取指纹，可传多次")
    args.add_argument("--isolated",action="store_true",help="确无旧稿可供比较，使用独立目录")
    a=ap.parse_args()
    try:
        prepare(a.project,a.replace,a.prior,a.isolated)
    except b.ERRORS as exc:
        ap.exit(1,f"未定版 · {exc}\n")
