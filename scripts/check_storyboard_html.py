#!/usr/bin/env python3
"""Read back the offline B/C artifact without running any JavaScript."""
from __future__ import annotations
import argparse
import base64
import io
import json
import zipfile
from pathlib import Path

if __package__:
    from .visual_checks import review_visual
    from .production_checks import check_design,check_lock,review_issues,validate_plan
    from . import build_storyboard_html as build
    from .storyboard_checks import compare_plan, require, review_check
else:
    from visual_checks import review_visual
    from production_checks import check_design,check_lock,review_issues,validate_plan
    import build_storyboard_html as build
    from storyboard_checks import compare_plan, require, review_check

START = '<script type="application/json" id="qiushi-project">'

def un64(txt):
    return base64.b64decode(txt,validate=True)

def read_html(path,plan=None,project=None,*,with_bundle=False):
    path=Path(path)
    require(path.suffix.lower()==".html","请使用 B/C 的 .html 分镜文件")
    page=path.read_text(encoding="utf-8-sig")
    require(page.count(START)==1, "未找到唯一的秋拾 HTML 分镜数据")
    obj=json.loads(page.split(START,1)[1].split("</script>",1)[0])
    require(obj.get("revision")=="5.1-r3","旧模板可直接打开或作 --prior，比对时请用生成该文件的版本。新版项目请重新生成预览")
    require(obj.get("version")=="5.1" and build.render(obj)==page,"模板、脚本或离线数据已改变，请用当前模板重新生成")
    p=obj["project"]
    assets=build.check(p,plan)
    if plan is not None:
        compare_plan(p,plan,assets)
    require(len(obj["packages"])==len(p["scenes"]), "场次与整场下载数不符")
    frames=[]
    ends={}
    for k,pkg in enumerate(obj["packages"],1):
        parts=pkg["parts"]
        require(parts,"第%d场下载内容为空"%k)
        result=io.BytesIO()
        for file in parts:
            result.write(un64(file["header"]))
            result.write(un64(file["img"]))
        result.write(un64(pkg["tail"]))
        result.seek(0)
        with zipfile.ZipFile(result,"r") as archive:
            require(archive.namelist()==[f["name"] for f in parts],f"第{k}场文件名或顺序不符")
            expected=[(i,tail) for i,s in enumerate(p["shots"],1) if s["scene"]==k
                      for tail in ([False,True] if s.get("hasEnd") else [False])]
            require(len(expected)==len(parts),f"第{k}场原图数与镜头、尾图不符")
            for (n,tail),file,entry in zip(expected,parts,archive.infolist()):
                index=n-1
                require(index<len(p["shots"]) and p["shots"][index]["scene"]==k, f"第{index+1}镜分场错误")
                raw=un64(file["img"])
                require(entry.compress_type==zipfile.ZIP_STORED and entry.file_size==len(raw)
                        and entry.compress_size==len(raw) and archive.read(entry)==raw and build.digest(raw)==file["sha"],
                        f"第{index+1}镜单图与 ZIP 内容不同")
                if tail:
                    ends[n]=raw
                else:
                    frames.append(raw)
    receipt=obj.pop("reviewReceipt",None)
    refs=[un64(a["img"]) if a else None for a in obj.get("assetImages",[])] if "assetImages" in obj else None
    require(build.assemble(p,frames,refs,ends)==obj,"文件名、内容或镜号变化，请从同一版数据重新导出")
    if project:
        require(build.source(Path(project))==obj,"导出后内容与源数据或原图不一致")
    if receipt is not None:
        require(receipt==build.digest(build.render(obj).encode()),"正式文件与审图底稿不符，请重新复核")
        issues=check_design(p,plan,strict=bool(plan and plan.get("scenes")))
        require(not issues," / ".join(issues))
        if p["mode"]=="B":
            require(all(obj.get("assetImages") or [None]),"正式文件缺独立资产图")
    items=[(i,s["sec"],frames[i-1],s["action"],s["sound"]+(" "+s["fx"] if p["mode"]=="C" else ""))
               for i,s in enumerate(p["shots"],1)]

    if with_bundle:
        return p,items,obj,receipt
    return p,items

def inspect_html(path,plan=None):
    return read_html(path,plan)[1]

def main():
    ap=argparse.ArgumentParser(description="验证秋拾 B/C HTML 的实际嵌图、时长、交付字段与分场压缩包")
    ap.add_argument("file",type=Path)
    ap.add_argument("--project",type=Path,help="与输入 JSON、逐镜原图逐项比对")
    ap.add_argument("--plan",type=Path,help="与已经校验的计划核对声画、推荐位置及引用")
    ap.add_argument("--review",type=Path,help="review_frames.py 生成并手工填写的审图记录")
    ap.add_argument("--final",type=Path,help="对照完整计划、源文件与审图记录，另存为正式 HTML")
    args=ap.parse_args()
    try:
        plan=build.load(args.plan) if args.plan else None
        p,items,obj,receipt=read_html(args.file,plan,args.project,with_bundle=True)
        if args.review:
            review=build.load(args.review)
            review_check(args.file,items,review,plan,receipt if receipt and review.get("html_sha256")==receipt else None,complete=bool(args.final or receipt))
        if args.final:
            require(plan and plan.get("scenes") and args.project and args.review,"正式导出须给 --project、--plan、--review 和已审的预览文件")
            require(args.final.suffix.lower()==".html" and args.final.resolve()!=args.file.resolve(),"请另存正式 .html，不覆盖审图底稿")
            require(receipt is None,"请从经过审图的预览稿另存")
            require(review["html_sha256"]==build.digest(build.render(obj).encode()),"读取时预览内容发生了变化，请重新核对")
            validate_plan(args.plan,plan)
            plates=obj.get("assetImages",[])
            if p["mode"]=="B":
                check_lock(args.project,p,plates,obj)
            issues=check_design(p,plan)+review_issues(p,review,plates)+review_visual(obj,review,plan)
            require(not issues," / ".join(issues))
            obj["reviewReceipt"]=review["html_sha256"]
            build.write_text(args.final,build.render(obj))
            print(f"已另存正式分镜 · {args.final}。程序核对记录和原图，画面内容以实际审图为准。")
        elif receipt and args.review:
            issues=review_issues(p,review,obj.get("assetImages",[]))+review_visual(obj,review,plan)
            require(not issues," / ".join(issues))
        elif not receipt:
            print("当前为内部预览，尚未完成正式导出。")
    except build.ERRORS as exc:
        ap.exit(1,f"HTML 未通过 · {exc}\n")
    print(f"交付 {p['mode']} · {len(items)} 镜 / {sum(s[1] for s in items):g} 秒 / {len(p['scenes'])} 场 ZIP 与单图一致。"
          +build.decode_note()
          +("已对照原图。" if args.project else "")
          +("已核对创意和声画计划。" if plan and plan.get("scenes") else ("已核逐镜摘录，缺分场计划，未检查是否漏场。" if plan else "未对照计划。"))
          +("已核审图记录覆盖，仍请复读。" if args.review else "未核审图记录，请逐张查看图意及接点。"))

if __name__=="__main__":
    main()
