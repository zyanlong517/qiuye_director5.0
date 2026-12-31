#!/usr/bin/env python3
"""Build the offline 秋拾 B/C viewer, embedding each panel once. Python 3.9+."""
from __future__ import annotations
import argparse
import base64
import hashlib
import html
import io
import json
import os
import re
import tempfile
import zipfile
from pathlib import Path

if __package__:
    from .storyboard_checks import ASSET_FIELDS, B_FIELDS, C_FIELDS, ERRORS, check, fields, require
else:
    from storyboard_checks import ASSET_FIELDS, B_FIELDS, C_FIELDS, ERRORS, check, fields, require

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "storyboard" / "viewer.tpl"

def _jpeg(raw):
    # Walk segment lengths rather than accepting a header/thumbnail plus EOI.
    # A full decoder is still required for the entropy-coded scan.
    off=2
    size_ok=False
    while off<len(raw) and raw[off]==255:
        while off<len(raw) and raw[off]==255:
            off+=1
        if off+3>len(raw):
            return False
        marker=raw[off]
        off+=1
        length=int.from_bytes(raw[off:off+2],"big")
        if length<2 or off+length>len(raw):
            return False
        if 0xC0<=marker<=0xCF and marker not in (0xC4,0xC8,0xCC):
            size_ok=(length>=11 and raw[off+3:off+5]!=b"\0\0" and raw[off+5:off+7]!=b"\0\0")
        elif marker==0xDA:
            return size_ok and length>=8 and raw.rfind(b"\xff\xd9")>off+length
        off+=length
    return False


def _png(raw):
    import zlib
    off=8
    data=False
    while off+12<=len(raw):
        size=int.from_bytes(raw[off:off+4],"big")
        kind=raw[off+4:off+8]
        end=off+8+size
        if end+4>len(raw) or zlib.crc32(raw[off+4:end])!=int.from_bytes(raw[end:end+4],"big"):
            return False
        if off==8 and (kind!=b"IHDR" or size!=13 or 0 in (int.from_bytes(raw[16:20],"big"),int.from_bytes(raw[20:24],"big"))):
            return False
        if kind==b"acTL":
            return False
        if kind==b"IDAT" and size:
            data=True
        if kind==b"IEND":
            return data and not size
        off=end+4
    return False


def _webp(raw):
    end=int.from_bytes(raw[4:8],"little")+8
    if end>len(raw):
        return False
    off=12
    valid=False
    while off+8<=end:
        kind=raw[off:off+4]
        length=int.from_bytes(raw[off+4:off+8],"little")
        if kind in (b"ANIM", b"ANMF"):
            return False
        if kind==b"VP8 " and length>=10 and raw[off+11:off+14]==b"\x9d\x01\x2a":
            valid=True
        if kind==b"VP8L" and length>=5 and raw[off+8:off+9]==b"\x2f":
            valid=True
        off+=8+length+(length&1)
    return valid and off==end


try:
    from PIL import Image
except ImportError:
    Image=None


def decode_note():
    return ("已逐张解码。" if Image is not None else
            "仅核对图片结构，尚未解码。请用浏览器打开检查是否有坏图提示，逐镜查看原图。")


def panel_type(raw):
    if raw.startswith(b"\x89PNG\r\n\x1a\n") and _png(raw):
        ext="png"
    elif raw.startswith(b"\xff\xd8\xff") and _jpeg(raw):
        ext="jpg"
    elif raw[:4]==b"RIFF" and raw[8:12]==b"WEBP" and _webp(raw):
        ext="webp"
    else:
        raise ValueError("画面为空、损坏或格式不支持。请提供独立单帧 JPG、PNG 或 WebP")
    if Image is not None:
        try:
            with Image.open(io.BytesIO(raw)) as im:
                require(getattr(im,"n_frames",1)==1, "请提供单帧分镜图")
                im.load()
        except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
            raise ValueError("无法解码，请核对文件与尺寸") from exc
    return ext

def safe(text,n=24):
    # Keep Windows paths short enough even with an episode, scene and shot label.
    return re.sub(r'[\s<>:"/\\|?*\x00-\x1f]+',"_",text.strip())[:n].strip(" ._") or "分镜"

def stem(p):
    return safe(p["title"])+("_"+safe(p["episode"],12) if p.get("episode") else "")

def encode(raw):
    return base64.b64encode(raw).decode("ascii")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def dumps(p):
    return json.dumps(p,ensure_ascii=False,allow_nan=False,separators=(",",":")).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")

def asset_bytes(path,p):
    result=[]
    for a in p.get("assets",[]):
        if not a.get("frame"):
            result.append(None)
            continue
        img=path.parent/a["frame"]
        require(img.is_file(),f"{a['name']} 找不到独立资产图")
        result.append(img.read_bytes())
    return result

def pack_assets(p,refs,seen):
    require(len(refs)==len(p.get("assets",[])), "资产图与登记数不符")
    result=[]
    for n,(a,raw) in enumerate(zip(p.get("assets",[]),refs),1):
        if raw is None:
            result.append(None)
            continue
        try:
            ext=panel_type(raw)
        except (OSError,ValueError) as exc:
            raise ValueError(a["name"]+" 资产图损坏，请重新导出") from exc
        sha=digest(raw)
        require(sha not in seen, f"{a['name']} 与 {seen.get(sha)} 使用同一图，资产须独立于各镜，重复项目请合并")
        seen[sha]=a['name']
        name=f"{stem(p)}_资产{n:02d}_{safe(a['name'])}.{ext}"
        result.append(dict(name=name,img=encode(raw),mime="image/"+("jpeg" if ext=="jpg" else ext),sha=sha))
    return result

def assemble(p,images,refs=None,ends=None):
    """All offsets come from the same ZipFile. Store each payload once for both downloads."""
    check(p)
    require(len(images)==len(p["shots"]), "图数与镜数不符")
    ends=ends or {}
    require(all(type(i) is int and 1<=i<=len(images) for i in ends),"尾帧镜号无效")
    packs=[]
    pos=0
    seen={}
    width=max(2,len(str(len(images))))
    for k,scene in enumerate(p["scenes"],1):
        head=f"{stem(p)}_第{k:02d}场_{safe(scene['name'],18)}"
        buf=io.BytesIO()
        chunks=[]
        with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_STORED) as z:
            while pos<len(images) and p["shots"][pos]["scene"]==k:
                s=p["shots"][pos]
                pair=s.get("hasEnd",False)
                require(type(pair) is bool and (not pair or (p["mode"]=="B" and s.get("frameRole")=="首帧" and s.get("endImage"))),f"第{pos+1}镜双图应从首帧到尾帧")
                n=pos+1
                require((n in ends)==pair, f"第{n}镜缺尾帧原图或标记不一致")
                pictures=[("首帧",images[pos]),("尾帧",ends[n])] if pair else [("",images[pos])]
                for role,raw in pictures:
                    try:
                        ext=panel_type(raw)
                    except (ValueError,OSError) as e:
                        raise ValueError(f"第{pos+1}镜图片异常，{e}") from e
                    sha=digest(raw)
                    if sha in seen:
                        raise ValueError(f"第{pos+1}镜与第{seen[sha]}镜为同一文件，请逐镜核对独立草图")
                    seen[sha]=pos+1
                    name=f"{head}_第{pos+1:0{width}d}镜_{safe(s['title'],20)}{role}.{ext}"
                    before=buf.tell()
                    entry=zipfile.ZipInfo(name)
                    entry.create_system=0
                    entry.external_attr=0x20
                    z.writestr(entry,raw)
                    tail=buf.tell()
                    chunks.append(dict(name=name,header=encode(buf.getbuffer()[before:tail-len(raw)]),
                                       img=encode(raw),mime="image/"+("jpeg" if ext=="jpg" else ext),sha=sha))
                pos+=1
        packs.append(dict(name=f"{head}_分镜图_{len(chunks)}张.zip",parts=chunks,tail=encode(buf.getbuffer()[tail:])))
    require(sum(len(pkg["parts"]) for pkg in packs)==len(images)+len(ends),"主图和尾图数不符")
    plates=pack_assets(p,refs,seen) if refs is not None else []
    key="qiushi.5.1."+digest((dumps(p)+"".join(seen)).encode())[:24]
    out=dict(version="5.1",revision="5.1-r3",project=p,packages=packs,key=key,stem=stem(p))
    if any(plates):
        out["assetImages"]=plates
    return out

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def source(path):
    raw=load(path)
    check(raw)
    # No local paths, internal plans, or extra fields travel to the viewer.
    p={k:raw[k] for k in "mode title episode notice genre summary target tolerance featured extras overview methods tasks archive".split() if k in raw}
    if "visual" in raw:
        require(isinstance(raw["visual"],dict) and all(isinstance(x,str) for x in raw["visual"].values()),"visual 只填简短文字")
        p["visual"]={k:v for k,v in raw["visual"].items() if k in "medium genre style palette light ratio task referenceMode basis".split()}
    p["scenes"]=[{k:r[k] for k in "name when idea short cut bridge how".split() if k in r} for r in raw["scenes"]]
    if raw["mode"]=="B":
        p["assets"]=[{k:r[k] for k in (ASSET_FIELDS+" shots").split()} for r in raw["assets"]]
    keep=("scene title sec action camera sound cut tip compare compareReason "+(B_FIELDS+" frameRole pose" if raw["mode"]=="B" else C_FIELDS)).split()
    images=[]
    ends={}
    p["shots"]=[]
    for i,r in enumerate(raw["shots"],1):
        fields(r,"frame",f"第{i}镜")
        path_img=path.parent/r["frame"]
        require(path_img.is_file(), f"第{i}镜找不到本地原图 {r['frame']}")
        images.append(path_img.read_bytes())
        p["shots"].append({k:r[k] for k in keep if k in r})
        if "endFrame" in r or "endImage" in r:
            fields(r,"endFrame endImage",f"第{i}镜双图")
            require(raw["mode"]=="B" and r.get("frameRole")=="首帧", f"第{i}镜仅 B 首帧可加尾图")
            ends[i]=(path.parent/r["endFrame"]).read_bytes()
            p["shots"][-1].update(hasEnd=True,endImage=r["endImage"])
        elif r.get("hasEnd"):
            raise ValueError(f"第{i}镜须提供 endFrame 和 endImage")
    return assemble(p,images,asset_bytes(path,raw) if raw["mode"]=="B" else None,ends)

def render(obj):
    template=TEMPLATE.read_text(encoding="utf-8")
    require(template.count("@@PAYLOAD@@")==1, "HTML 模板缺数据入口")
    if "reviewReceipt" not in obj:
        status="内部预览 · 待完成逐图与连续性复核（待视觉复核）"
        if obj["project"]["mode"]=="B" and not all(obj.get("assetImages") or [None]):
            status+=" · 独立资产图未齐"
        template=template.replace('<main class="wrap">','<main class="wrap"><div class="plate-caution" role="status">'+status+'</div>',1)
    return dumps(obj).join(part.replace("@@TITLE@@",html.escape(obj["project"]["title"])) for part in template.split("@@PAYLOAD@@"))

def write_text(dest,text):
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as tmp:
        name=Path(tmp.name)
        tmp.write(text.encode("utf-8"))
    try:
        os.replace(name,dest)
    finally:
        if name.exists():
            name.unlink()

def main():
    ap=argparse.ArgumentParser(description="从逐镜图和 JSON 制作一份可离线查看和下载的 B/C 交互分镜")
    ap.add_argument("project",type=Path)
    ap.add_argument("output",type=Path)
    args=ap.parse_args()
    dest=args.output
    try:
        require(dest.suffix.lower()==".html", "输出文件应使用 .html 后缀")
        out=source(args.project)
        write_text(dest,render(out))
        print("预览稿。正式交付请用 check_storyboard_html.py 加 --plan、--project、--review 和 --final 输出。")
        print(f"交付 {out['project']['mode']} · {len(out['packages'])} 场 / {len(out['project']['shots'])} 镜 · {dest}　{decode_note()}")
    except ERRORS as e:
        ap.exit(1,f"未生成完整分镜 · {e}\n")

if __name__=="__main__":
    main()
