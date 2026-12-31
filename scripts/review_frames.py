#!/usr/bin/env python3
"""Export the real B/C frames in edit order. Reading the files does not verify their content."""
import argparse,base64
import hashlib
import json
from pathlib import Path
if __package__:
    from .visual_checks import iter_photos,paper_alert
    from .check_storyboard_html import inspect_html,read_html
    from .storyboard_checks import ERRORS
else:
    from visual_checks import iter_photos,paper_alert
    from check_storyboard_html import inspect_html,read_html
    from storyboard_checks import ERRORS

PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>秋拾 · 草图连看</title><style>
*{box-sizing:border-box}body{font:16px/1.6 -apple-system,BlinkMacSystemFont,"Microsoft YaHei",sans-serif;margin:auto;padding:2vh 3vw;background:#131d20;color:#ebede8}
header,nav{display:flex;align-items:center;gap:10px;flex-wrap:wrap}h1{font-size:21px;margin:0 auto 0 0}p{color:#b5cac5;margin:12px 0}button,select{font:inherit;background:#273b3f;color:inherit;border:1px solid #53726e;border-radius:6px;padding:5px 12px;cursor:pointer}
button:disabled{opacity:.5}button:hover,button[aria-pressed=true]{background:#206052}main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1vw;margin:15px 0}
article{background:#1f2c30;border:1px solid #3c5354;border-radius:9px;overflow:hidden}article.current{border-color:#78dac3}
img{width:100%;height:56vh;object-fit:contain;background:#0d1517;display:block}
h2{font-size:15px;font-weight:500;color:#91dec8;margin:10px 14px}.words{margin:12px 14px;overflow-wrap:anywhere;white-space:pre-wrap}
@media(max-width:720px){main{grid-template-columns:repeat(3,78vw);overflow-x:auto;scroll-snap-type:x mandatory}
article{scroll-snap-align:center}img{height:42vh}button,select{font-size:14px}}
</style></head><body><header><h1>秋拾　/　草图连看</h1><nav>
<button id="prev">← 上一镜</button><select id="pick" aria-label="查看镜号"></select><button id="next">下一镜 →</button>
<button id="reveal" aria-pressed="false">展开动作与声音</button></nav></header>
<p>先看图。人站在哪边？道具还在谁手里？从上一镜到下一镜，哪一步改变了结果？点图查看原图。</p>
<main id="strip" aria-live="polite"></main>
<p>← → 切换镜头　·　这里只展示成品里的草图。放大核对后，把实际观察和问题写入同目录的 review.json。无法判断的镜头标记待复核。</p>
<script type="application/json" id="raw">__DATA__</script>
<script>
const el=k=>document.getElementById(k), rows=JSON.parse(el('raw').textContent);
let n=0,show=false;
rows.forEach((r,i)=>el('pick').add(new Option('第 '+r.shot+' 镜',i)));
function draw(){
 el('strip').replaceChildren();el('pick').value=n;el('prev').disabled=n===0;el('next').disabled=n===rows.length-1;
 el('reveal').textContent=show?'只看草图':'展开动作与声音';el('reveal').setAttribute('aria-pressed',show);
 const left=Math.max(0,Math.min(n-1,rows.length-3));
 rows.slice(left,left+3).forEach((r,k)=>{
 const i=left+k,card=document.createElement('article');if(n===i)card.className='current';
 const t=document.createElement('h2');t.textContent=(i===n?'当前　':'')+'第 '+r.shot+' 镜　·　'+r.seconds+' 秒';card.append(t);
 const a=document.createElement('a');a.href=r.file;a.target='_blank';a.rel='noopener';
 const img=document.createElement('img');img.src=r.file;img.alt='第 '+r.shot+' 镜';a.append(img);card.append(a);
 if(show){const s=document.createElement('div');s.className='words';s.textContent=r.action+'\\n\\n'+r.sound;card.append(s)}
 el('strip').append(card)});
 const cur=el('strip').querySelector('.current');if(cur)el('strip').scrollLeft=cur.offsetLeft-el('strip').offsetLeft;
}
el('pick').onchange=()=>{n=Number(el('pick').value);draw()};
el('prev').onclick=()=>{if(n>0)n--;draw()};el('next').onclick=()=>{if(n<rows.length-1)n++;draw()};
el('reveal').onclick=()=>{show=!show;draw()};
document.addEventListener('keydown',e=>{if(e.target.tagName==='SELECT')return;
 if(e.key==='ArrowRight')el('next').click();if(e.key==='ArrowLeft')el('prev').click()});draw();
</script></body></html>"""


def read_timeline(path,split_pairs=False):
    """Keep shot durations for the CSV, show both endpoints for video."""
    if not split_pairs:
        return inspect_html(path)
    p,items,obj,_=read_html(path,with_bundle=True)
    photos=dict(iter_photos(obj))
    out=[]
    for n,seconds,picture,action,sound in items:
        if p['shots'][n-1].get('hasEnd'):
            tail=base64.b64decode(photos[str(n)+'尾']["img"],validate=True)
            out.extend([(str(n)+'a', seconds/2,picture,action,sound),
                        (str(n)+'b',seconds/2,tail,action,sound)])
        else:
            out.append((n,seconds,picture,action,sound))
    return out


def image_ext(data):
    if data.startswith(b"\x89PNG"):
        return "png"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "webp"
    return "jpg"


def extract(book, target):
    digest=hashlib.sha256(book.read_bytes()).hexdigest()
    project,items,obj,_=read_html(book,with_bundle=True)
    if digest!=hashlib.sha256(book.read_bytes()).hexdigest():
        raise ValueError("成品在读取时发生变化，请重试")
    target.mkdir(parents=True,exist_ok=False)
    rows, strip = [], []
    all_images=dict(iter_photos(obj))
    v=project.get('visual',{})
    def alert(raw,row):
        if project['mode']=='B':
            row['look']=''
            if v.get('referenceMode')=='图像参考':
                row['usedAssets']=[]
            if paper_alert(raw,v):
                row.update(alert='高亮低彩，注意检查是否误用了手绘或纸面图，实拍高调光也可能触发',lightEvidence='')
                print(f"{row['file']} 高亮低彩，请看实际材质后记录 lightEvidence")
    for n,seconds,data,action,sound in items:
        filename=f"{n:04d}.{image_ext(data)}"
        with (target/filename).open("xb") as f:
            f.write(data)
        rows.append({"shot":n,"file":filename,"sha256":hashlib.sha256(data).hexdigest(),
                     "observed":"","moment":"","screen":{},"cut":"","status":"待复核"})
        alert(data,rows[-1])
        strip.append(dict(shot=n,file=filename,seconds=seconds,action=action,sound=sound))
        if project["shots"][n-1].get('hasEnd'):
            tail=all_images[str(n)+'尾']
            raw=base64.b64decode(tail['img'],validate=True)
            name=f"{n:04d}-end.{image_ext(raw)}"
            (target/name).write_bytes(raw)
            end=dict(file=name,sha256=tail["sha"],moment="",expected="尾帧",observed="",cut="",screen={},status="待复核")
            alert(raw,end)
            rows[-1]["end"]=end
            strip[-1]["shot"]=str(n)+" 首帧"
            strip.append(dict(shot=str(n)+" 尾帧",file=name,seconds=seconds,action=action,sound=sound))
    plates=[]
    for i,(a,f) in enumerate(zip(project.get("assets",[]),obj.get("assetImages",[])),1):
        if not f:
            continue
        data=base64.b64decode(f["img"],validate=True)
        name=f"asset-{i:03d}.{image_ext(data)}"
        (target/name).write_bytes(data)
        plates.append(dict(name=a["name"],file=name,sha256=f["sha"],observed="",look="",status="待复核"))
    for r,s in zip(rows,project["shots"]):
        if s.get("compare",0)>r["shot"]:
            r.update(compare=s["compare"],echo="")
        if s.get("frameRole"):
            r["expected"]=s["frameRole"]
    payload={"html_sha256":digest,"assets":plates,"frames":rows,"sequence":""}
    if project["mode"]=="B":
        payload["visualEvidence"]=""
    with (target/"review.json").open("x",encoding="utf-8") as out:
        json.dump(payload,out,ensure_ascii=False,indent=2)
    raw=json.dumps(strip,ensure_ascii=False).replace("<",r"\u003c")
    (target/"看片.html").write_text(PAGE.replace("__DATA__",raw),encoding="utf-8")
    print(f"已取回 {len(items)} 镜、{len(strip)} 张分镜图和 {len(plates)} 张资产图。请打开看片.html 或逐张看原图，记录观察与接点。尚未做视觉判断。")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description="从 B/C HTML 取回逐镜实际嵌图，生成离线看片页和空白审图记录，不改原件")
    parser.add_argument("file",type=Path)
    parser.add_argument("new_directory",type=Path)
    args=parser.parse_args()
    try:
        extract(args.file,args.new_directory)
    except ERRORS as err:
        parser.exit(1,f"无法取回图片，请核对原件并使用新目录。{err}\n")
