<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>@@TITLE@@ · 秋拾脚本编导</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data: blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="theme-color" content="#121315">
<style>
:root{color-scheme:dark;--bg:#111214;--card:#1b1d20;--white:#f6f6f6;--body:#e1e2e5;--muted:#a9abb0;--quiet:#8c8f96;--line:#303237;--gold:#ffc35d;--rad:14px}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--white);font:15px/1.55 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased}
button,input{font:inherit;color:inherit;border:0;cursor:pointer;margin:0;touch-action:manipulation}
button{background:none;padding:0;display:inline-flex;justify-content:center;align-items:center;gap:7px;white-space:nowrap;transition:background-color .14s,color .14s,border-color .14s}
button:disabled{cursor:default;opacity:.38}
button:focus-visible,[tabindex]:focus-visible,input:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
svg{display:block}
.ico{width:1.23em;height:1.23em;stroke-width:1.8;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;flex:none}
.iPlay,.iPause,.iSkipBack,.iSkipForward,.iStar{fill:currentColor}
.iStar{stroke-width:1.25}
h1,h2,h3,p{margin:0}h1,h2,h3,.brand{font-weight:600}
[hidden]{display:none!important}
.wrap{width:92%;max-width:1504px;margin:0 auto}
header{background:#151618;border-bottom:1px solid #292b2f}
.headerinner{display:flex;height:68px;align-items:center;justify-content:space-between;gap:22px}
.brand,.brand div,.meta,.tools,.project,.headline,nav,.transport .controlrow,.timeheader,.hotkeys,.row,.secttitle,.dialogtitle{display:flex;align-items:center}
.brand{font-size:21px;gap:10px;letter-spacing:.025em;white-space:nowrap}
.brand>svg{color:var(--gold);margin-left:-3px;width:34px}
.brand span{display:flex;align-items:center;font-size:16px;color:#dbdce0;font-weight:520;letter-spacing:.055em}
.brand span:before{content:"";display:block;margin:0 12px 0 10px;width:1px;height:15px;background:#52555b}
nav{height:100%;gap:clamp(18px,2.4vw,45px)}
nav button{height:100%;position:relative;font-size:15px;color:#b6b8bf;letter-spacing:.015em;gap:8px}
nav button:hover,nav button.selected{color:var(--gold)}
nav button.selected{font-weight:600}
nav button.selected:after{content:"";position:absolute;bottom:-1px;width:100%;height:3px;background:var(--gold);border-radius:99px 99px 0 0}
#progress{gap:9px;color:#bfc1c6;font-size:13px;min-width:136px;justify-content:flex-end}
#progress:hover{color:white}#progress b{color:white;font-weight:600;font-variant-numeric:tabular-nums;margin-left:5px}
#ring{height:17px;width:17px;background:conic-gradient(var(--gold) var(--p,0%),#46494e 0);border-radius:50%;mask:radial-gradient(closest-side,transparent 68%,#000 73%)}
.headline{justify-content:space-between;gap:18px;padding:clamp(21px,3.1vh,32px) 0 clamp(19px,2.75vh,28px)}
.project{gap:22px}
h1{font-size:clamp(26px,2.2vw,36px);letter-spacing:.03em;line-height:1.33}
.meta{gap:12px;color:var(--muted);font-size:14px;font-variant-numeric:tabular-nums}
.meta i{width:3px;height:3px;border-radius:50%;background:#6d6f76}
.tools{gap:16px}
#switcher{padding:4px;border-radius:9px;background:#1a1c1f;box-shadow:inset 0 0 0 1px #292c31}
#switcher button{height:32px;font-size:14px;color:#acaeb4;padding:0 14px;border-radius:6px}
#switcher button:hover{color:white}
#switcher .selected{background:#373a40;color:#fff;box-shadow:0 1px 3px #0003}
.primary{background:var(--gold);color:#211a0e;font-size:14px;line-height:1;font-weight:600;height:40px;border-radius:9px;padding:0 19px;gap:9px}
.primary:hover{background:#ffd080}
.primary .ico{height:16px;width:16px}
#workspace{display:grid;grid-template-columns:minmax(0,1.75fr) minmax(380px,1fr);gap:0 clamp(17px,1.75vw,30px);align-items:start;padding-bottom:28px}
#player{position:relative;overflow:hidden;border-radius:var(--rad);isolation:isolate;background:#080908;border:1px solid #ffffff0d;box-shadow:0 4px 32px #0001;user-select:none;align-self:stretch;display:flex;align-items:center;justify-content:center}
.stage{position:relative;width:100%;aspect-ratio:16/9;cursor:pointer;overflow:hidden}
#scene{position:absolute;inset:0}
.art{display:block;width:100%;aspect-ratio:16/9;background-size:304% 304%;background-position:var(--x) var(--y);background-repeat:no-repeat;background-color:#242528}
.shotid{position:absolute;top:18px;left:19px;padding:6px 11px;border:1px solid #ffffff22;border-radius:7px;background:#111317c7;color:#dededf;backdrop-filter:blur(7px);font:500 13px/1.25 "SFMono-Regular",Menlo,monospace;letter-spacing:.02em}
.shotid b{color:#fff;font-weight:600}
.shotid i{opacity:.56;font-style:normal;margin:0 5px}
.transport{position:absolute;bottom:0;left:0;right:0;padding:38px 23px 9px;background:linear-gradient(transparent,#000b 51%,#000e);pointer-events:none}
.controlrow{gap:17px;height:45px;pointer-events:auto}
.space{flex:1}
.ic{width:28px;height:32px;font-size:16px;border-radius:6px}
.ic:hover:not(:disabled),#speed:hover{color:var(--gold);background:#ffffff10}
#pause{font-size:19px}
#prev,#next{font-size:14px}
#speed{font-size:14px;min-width:32px;height:28px;font-weight:600;border-radius:5px}
.timer,.mono{font-variant-numeric:tabular-nums}
.timer{font-size:13px;color:#c3c4c8;letter-spacing:.02em;display:flex;gap:7px}
#now{color:white;font-weight:550}
#cc.on{color:var(--gold)}
#caption{position:absolute;bottom:80px;width:90%;left:5%;pointer-events:none;display:flex;justify-content:center}
#caption span{font-size:clamp(14px,1.17vw,21px);padding:5px 14px;background:#000b;color:white;border-radius:6px;text-align:center}
.track{width:100%;height:18px;pointer-events:auto;position:relative}
#rail{height:4px;border-radius:3px;background:#ffffff61;position:absolute;top:7px;left:0;right:0}
#elapsed{display:block;height:100%;position:relative;background:var(--gold);border-radius:2px 0 0 2px}
#elapsed:after{content:"";width:12px;height:12px;position:absolute;right:-6px;top:-4px;background:var(--gold);border-radius:50%;box-shadow:0 1px 4px #0004;z-index:2}
#splits i{display:block;position:absolute;top:0;bottom:0;width:2px;background:#141414bd}
#seek{position:absolute;inset:0;margin:0;padding:0;width:100%;height:100%;opacity:0}
.track:focus-within{outline:1px dotted #ffffff80}
body.theater{overflow:hidden}
.theater #player{position:fixed;inset:0;z-index:10;border:none;border-radius:0;background:#050505}
.theater .stage{width:min(100%,177.77dvh);overflow:hidden}
.theater .transport{padding-bottom:20px}
.theater #caption{bottom:16%}
#inspector{background:var(--card);box-shadow:inset 0 0 0 1px #ffffff10;border-radius:var(--rad);padding:clamp(18px,1.75vw,30px);align-self:stretch;display:flex;flex-direction:column;justify-content:space-between;gap:16px}
#inspector .head{display:flex;align-items:center;gap:12px}
.head h2{font-size:clamp(20px,1.57vw,26px);line-height:1.3;letter-spacing:.025em}
.num{font:600 clamp(22px,1.65vw,27px)/1 Menlo,monospace;letter-spacing:-.065em;color:var(--gold)}
.donebtn{border:1px solid #3b3d42;color:#c2c5cb;padding:5px 10px;font-size:13px;gap:6px;border-radius:7px}
.donebtn.on{border-color:#5e938264;color:#99d8bb;background:#83dcb60e}
.donebtn:hover{border-color:#808184;color:white}
#inspector .action{font-size:clamp(15px,1.16vw,19px);line-height:1.72;letter-spacing:.014em;color:#e5e6e8;margin-top:clamp(12px,1.08vw,21px)}
.facts{display:grid;gap:clamp(9px,.92vw,16px);padding-top:clamp(14px,1.3vw,22px);border-top:1px solid #ffffff19;line-height:1.55;font-size:clamp(14px,1.04vw,16px)}
.fact{display:grid;grid-template-columns:5.15em 1fr;gap:.4em;color:var(--body)}
.fact label{display:flex;gap:9px;align-items:center;color:#a8abb3;align-self:start}
.fact label .ico{width:1.15em;height:1.15em}
.memo{padding:clamp(13px,1vw,18px) clamp(14px,1.15vw,20px);background:#25272b;border-radius:9px;font-size:clamp(14px,1.03vw,17px);color:var(--body);line-height:1.65}
.memo strong{display:flex;color:#cccfd5;gap:7px;align-items:center;font-size:.99em;font-weight:600;margin-bottom:3px}
.memo.gold{background:#302a20;color:#f3e0c0}
.memo.gold strong{color:var(--gold)}
.memo .ico{width:1.15em;height:1.15em}
.promptactions{display:flex;gap:11px}
.promptactions button,.secondary{border:1px solid #3d4046;background:#25272b;border-radius:8px;min-height:40px;font-size:clamp(13px,1vw,15px);padding:7px 13px;font-weight:500}
.promptactions button{flex:1}
.promptactions button:hover,.secondary:hover{background:#35383d;border-color:#555960}
.promptactions .ico,.secondary .ico{width:16px;height:16px}
#timeline{grid-column:1/-1;min-width:0;margin-top:clamp(22px,3.05vh,33px)}
.timeheader{justify-content:space-between;margin-bottom:15px}
.timeheader h2{font-size:18px;letter-spacing:.01em}
.hotkeys{display:flex;color:#94979e;font-size:12px;gap:6px}
.hotkeys span{width:9px}
kbd{display:inline-grid;place-items:center;border-radius:4px;height:21px;padding:0 6px;color:#b1b4bb;border:1px solid #34373c;background:#1c1e20;font:12px/1 -apple-system,sans-serif}
#strip{display:grid;grid-template-columns:repeat(9,minmax(0,1fr));gap:clamp(10px,1vw,16px);scrollbar-width:none}
.thumb{display:block;position:relative;text-align:left;min-width:0}
.smallart{position:relative;display:block;border-radius:8px;isolation:isolate}
.smallart .art{border-radius:inherit;filter:brightness(.83);transition:filter .16s}
.thumb:hover .art,.thumb.selected .art{filter:none}
.thumb.selected .smallart:before{content:"";position:absolute;inset:-4px;border:2px solid var(--gold);border-radius:11px}
.duration,.tick{position:absolute;bottom:5px;right:5px;background:#070707c9;border-radius:4px;color:#f9f9f9;padding:2px 5px;font:500 12px/1.16 -apple-system,sans-serif}
.tick{background:#23604d;color:white;top:5px;left:5px;right:auto;bottom:auto;padding:2px}
.thumbcap{font-size:clamp(12px,.96vw,15px);display:flex;align-items:center;gap:7px;margin:10px 0 0;color:#c3c5ca;line-height:1.5}
.thumbcap b,.count{font:500 .98em/1 Menlo,monospace;color:#94979e}
.thumbcap .ico{width:1em;height:1em;margin-left:auto;color:var(--gold)}
.selected .thumbcap,.selected .thumbcap b{color:var(--gold)}
#page{padding-bottom:56px}
.section,.card{border:1px solid var(--line);background:var(--card);border-radius:var(--rad);padding:24px}
.section{margin-bottom:18px}
.secttitle,.dialogtitle{justify-content:space-between;gap:15px;margin-bottom:18px}
.secttitle h2,.dialogtitle h2{font-size:19px}
.secttitle p,.subtle{color:var(--muted);font-size:14px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.card{padding:0;overflow:hidden}
.card .smallart{border-radius:0}
.card .art{filter:none}
.openart{display:block;width:100%}
.openart:hover .art{filter:brightness(1.09)}
.cardbody{padding:18px 20px 22px}
.cardbody p{margin-top:8px;color:#c7c9cf;font-size:15px;line-height:1.7}
.row{gap:12px}
.row h3{font-size:18px;letter-spacing:.02em}
.row .count{color:var(--gold);font-size:18px}
.link{font-size:14px;color:var(--gold);font-weight:500}
.link:hover{text-decoration:underline;text-underline-offset:4px}
.row .iStar{color:var(--gold)}
.smallart .duration{pointer-events:none}
.card .duration{bottom:11px;right:11px;font-size:13px}
.asset .secondary{width:100%;margin-top:16px}
.asset .cardbody{display:flex;flex-direction:column;flex:1}
.asset .cardbody p{flex:1}
.card.asset{display:flex;flex-direction:column}
.headline .pagehead{display:flex;gap:16px;align-items:center}
.summary{display:grid;grid-template-columns:1.25fr 1fr;overflow:hidden;border-radius:var(--rad);background:#1c1e21;align-items:center}
.summary .art{height:100%;aspect-ratio:auto;background-size:304% 304%}
.summary figure{margin:0;aspect-ratio:16/9}
.summary article{padding:24px 9%}
.eyebrow{font-size:14px;color:var(--gold);letter-spacing:.06em;font-weight:550}
.summary h2{font:600 clamp(23px,2.2vw,35px)/1.55 "Songti SC",serif;margin:12px 0 14px}
.summary p{font-size:16px;line-height:1.85;color:#d4d6dc}
.segment{padding:23px;text-align:left;align-items:flex-start;flex-direction:column;white-space:normal;justify-content:flex-start}
.segment:hover{border-color:var(--gold)}
.segment p{color:#c7c9cf;font-size:15px;line-height:1.65}
.segment h3{font-size:20px;margin:6px 0}
.segment .link{margin-top:5px}
.below{margin-top:20px}
.guide{display:grid;grid-template-columns:minmax(0, .93fr) minmax(0, 1.07fr);gap:24px;align-items:start}
.guide .card .donebtn{flex-shrink:0}
.guide .art{border-radius:0}
.guide .cardbody{padding:20px 22px}
.guide p{color:#ced0d4;line-height:1.8}
.stripmini{display:flex;gap:8px;padding:0 0 18px;overflow:auto}
.stripmini button{color:var(--muted);min-width:45px;padding:8px;border-radius:6px;font:14px Menlo,monospace;background:#222428}
.stripmini button.selected{color:var(--gold);background:#493b26}
.checklist .job{display:flex;align-items:center;gap:18px;border-top:1px solid var(--line);padding:14px 0}
.checklist .job:first-of-type{border:0}
.job .art{width:128px;border-radius:6px}
.job p{color:var(--muted);margin-top:4px;font-size:14px}
.job .row h3{font-size:17px}
.job .donebtn{padding:7px 14px;font-size:14px}
.bar{height:5px;border-radius:99px;background:#36383b;overflow:hidden;margin:0 0 14px}
.bar i{display:block;background:var(--gold);height:100%}
dialog{color:var(--white);padding:0;background:#202225;border:1px solid #ffffff26;width:min(560px,90vw);border-radius:16px;max-height:88vh}
dialog::backdrop{background:#000a;backdrop-filter:blur(6px)}
.dialoginner{padding:24px}
.prompttext{color:#dddfe5;line-height:1.85;background:#151619;border-radius:10px;padding:18px;margin-bottom:18px;user-select:all}
#toast{position:fixed;bottom:30px;left:50%;transform:translate(-50%,8px);padding:10px 18px;color:white;font-weight:500;font-size:14px;background:#373b3fee;border:1px solid #ffffff25;border-radius:9px;box-shadow:0 6px 20px #0004;pointer-events:none;opacity:0;transition:opacity .15s,transform .15s;z-index:12;text-align:center;max-width:90vw;width:max-content}
#toast.up{opacity:1;transform:translate(-50%,0)}
@media(min-width:1550px) and (min-height:960px){.headerinner{height:76px}.headline{padding:34px 0 30px}#inspector{padding:31px}.timeheader{margin-bottom:20px}#timeline{margin-top:33px}}
@media(max-width:1280px){
.wrap{width:93%}.headerinner{height:62px}.brand{font-size:19px}.brand span{font-size:15px}.brand svg{width:32px}
nav{gap:2.1vw}nav button{font-size:14px}
#workspace{grid-template-columns:minmax(0,1.68fr) minmax(361px,1fr)}
#inspector{gap:14px;padding:19px}.memo{padding:11px 14px}
.headline{padding:21px 0}.timeheader{margin-bottom:13px}#timeline{margin-top:22px}
.facts{gap:10px;padding-top:13px}.action{margin-top:10px!important}
.promptactions button{min-height:38px}.transport{padding:35px 17px 5px}
}
@media(min-width:1001px) and (max-height:810px){
.headerinner{height:58px}.headline{padding:18px 0}
#timeline{margin-top:18px}.timeheader{margin-bottom:12px}
#inspector{padding:18px 21px;gap:12px}
#inspector .action{font-size:15px;margin-top:10px}
.facts{padding-top:12px;gap:9px}.memo{padding:11px 13px}.thumbcap{margin-top:8px}
.wrap{max-width:max(1150px,min(1440px,168vh))}
}
@media(max-width:1120px){
#inspector{padding:17px;gap:12px}.head h2{font-size:20px}
.headerinner{gap:12px}nav button{gap:5px}nav{gap:1.7vw}
#progress{min-width:106px}.meta{gap:10px;font-size:13px}.project{gap:16px}
#workspace{grid-template-columns:1.55fr 1fr;gap:0 16px}
.facts{font-size:13px;gap:8px;padding-top:10px}.memo{font-size:13px}
#inspector .action{font-size:14px}
.promptactions button{font-size:13px;padding:7px 6px}
#strip{gap:10px}.thumbcap{font-size:12px;gap:4px}.thumbcap .ico{display:none}
}
@media(max-width:980px){
.headerinner{height:auto;display:grid;grid-template-columns:1fr 1fr;gap:0}
.brand,#progress{height:56px}
nav{grid-row:2;grid-column:1/-1;justify-content:space-between;height:45px;gap:12px;overflow:auto;scrollbar-width:none}
nav button{font-size:14px}#workspace{display:flex;flex-direction:column;gap:0}
#timeline{width:100%;margin-top:20px;order:2}#inspector{width:100%;order:3;margin-top:20px;padding:23px;gap:18px}
#strip{padding:4px;margin:-4px;overflow:auto;display:flex;gap:14px}
.thumb{flex:none;width:120px}.thumbcap{font-size:13px;gap:7px}.thumbcap .ico{display:block}
.headline{padding:21px 0}.project{align-items:flex-start;flex-direction:column;gap:4px}
h1{font-size:24px}.primary{height:38px;padding:0 15px}#switcher button{height:30px}
.facts{grid-template-columns:1fr;gap:10px;font-size:15px}
.memo,#inspector .action{font-size:15px}.promptactions button{font-size:14px}
.timeheader h2{font-size:17px}
#inspector .head{gap:10px}
#inspector .action{margin-top:14px!important}
.grid{grid-template-columns:1fr 1fr;gap:14px}
.summary{grid-template-columns:1fr}.summary figure{aspect-ratio:16/9}.summary article{padding:24px}
.guide{display:block}.guide .card{margin-bottom:18px}
.section{padding:18px}
}
@media(max-width:660px){
.wrap{width:calc(100% - 32px)}
.brand{font-size:18px;gap:7px}.brand svg{width:29px}.brand span{font-size:14px}
.headerinner{grid-template-columns:1fr auto}.brand span:before{height:13px;margin:0 8px}
#progress{font-size:12px;gap:6px}#ring{width:14px;height:14px}
nav{height:41px;gap:18px;justify-content:space-between}
nav button{font-size:13px}nav .ico{display:none}
.headline{padding:17px 0 16px;position:relative}
h1{font-size:22px;font-weight:620}.project{gap:5px}.meta{font-size:12px;gap:8px}
.tools{gap:8px}
#switcher{background:none;padding:0;box-shadow:none}
#switcher button{padding:0 8px;font-size:13px;height:34px;background:#222429;border:1px solid #34363a;gap:5px;border-radius:7px}
#switcher button.selected{display:none}
#replay{padding:0 10px;height:34px;font-size:13px;border-radius:7px;gap:5px}
#replay .ico{width:13px;height:13px}
.shotid{top:11px;left:11px;font-size:11px;padding:4px 7px;border-radius:5px}
#player{border-radius:10px}
.transport{padding:28px 12px 3px}
.controlrow{gap:7px;height:36px}
.timer{font-size:11px;gap:4px}
.ic{width:26px;font-size:14px}#prev,#next{font-size:12px}#pause{font-size:16px}#speed{font-size:13px}
#rail{height:3px}.track{height:13px}#elapsed:after{width:10px;height:10px;right:-5px}
#caption{bottom:58px}#caption span{font-size:12px;padding:3px 7px}
.timeheader{margin-bottom:11px}.timeheader h2{font-size:16px}
.hotkeys{display:none}
#strip{gap:11px;scroll-snap-type:x proximity}
.thumb{width:104px;scroll-snap-align:center}.thumbcap{font-size:12px;gap:6px;margin-top:8px}
.duration{font-size:11px;bottom:3px;right:3px}
#inspector{padding:18px 16px;gap:14px;margin-top:17px}.head h2{font-size:19px}.num{font-size:20px}
.facts{font-size:14px}.fact{grid-template-columns:4.7em 1fr}.fact label{gap:7px}
.memo{font-size:14px;padding:13px}
.promptactions button{font-size:13px;gap:6px;padding:9px 5px;min-height:43px}
.grid{grid-template-columns:1fr}
.cardbody,.section,.segment,.dialoginner{padding:16px}
.secttitle{flex-wrap:wrap;gap:8px;margin-bottom:12px}.secttitle h2{font-size:17px}
.job .art{width:78px}.checklist .job{gap:10px}
.job .donebtn{font-size:12px;padding:7px;gap:3px}.job .row h3{font-size:14px}.job .row{gap:8px}.job .count{font-size:14px}.job p{font-size:12px}
.job .donebtn .ico{display:none}
.summary p{font-size:15px}.summary article{padding:19px}
}
@media(max-width:395px){
.wrap{width:calc(100% - 24px)}#switcher button{font-size:12px;padding:0 7px}#switcher .ico{display:none}
#replay{padding:0 8px;font-size:12px}.tools{gap:6px}.headline{gap:4px}nav{gap:13px}
}
@media(max-width:350px){#replay .ico{display:none}.meta{font-size:11px;gap:6px}.promptactions button{font-size:12px}.controlrow{gap:3px}.thumb{width:88px}}
.segment .link{display:inline-flex;align-items:center;gap:6px}
@media(min-width:981px) and (max-width:1190px){
body:not(.theater) #player{align-items:flex-start}
body:not(.theater) #player .transport{padding-top:22px}
}
@media(max-width:980px){
.timeheader:after{content:"滑动选镜";font-size:12px;color:var(--quiet)}.hotkeys{display:none}
}
:root{--gold:#ffc262;--bg:#111214}
html{scrollbar-gutter:stable}
body{font-variant-numeric:tabular-nums}
.art{background-repeat:no-repeat;background-position:var(--x) var(--y);background-size:var(--sx) var(--sy)}
.summary .art{background-size:var(--sx) var(--sy)}
.headerinner{height:60px}
.headline{padding:18px 0}
.wrap{max-width:1500px;width:93%}
.project h1{font-size:clamp(25px,2.03vw,32px)}
.meta{gap:10px;color:#b6b9be}
.playmodes{display:flex;gap:10px}
#sceneplay,#replay{font-size:14px;height:38px;min-height:0;padding:0 16px}
#switcher button{height:30px}
#chapters{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin-bottom:19px;scrollbar-width:none}
.chap{background:#1c1e21;border:1px solid #ffffff0d;border-radius:10px;text-align:left;padding:6px;display:flex;align-items:center;justify-content:flex-start;gap:13px;position:relative;overflow:hidden;line-height:1.5;min-width:0}
.chap .art{height:clamp(44px,3.45vw,56px);width:auto;border-radius:5px;flex-shrink:0;filter:brightness(.87)}
.chap:hover{background:#25272b}
.chap.selected{border:1px solid var(--gold);background:#30291f;box-shadow:0 0 0 1px #ffc26225 inset}
.chap.selected .art{filter:none}
.chap b{font-weight:570;display:flex;align-items:center;gap:8px;font-size:15px;color:#efefef}
.chap b i{font:500 14px Menlo,monospace;color:#afb1b6}
.chap em{display:block;margin-top:2px;color:#a2a5ab;font:normal 12px/1.5 -apple-system,"PingFang SC",sans-serif}
.chap.selected b,.chap.selected i{color:var(--gold)}.chap.selected em{color:#ebd8b7}
.chap .ico{position:absolute;right:12px;top:12px;color:#80ceaf}
#workspace{grid-template-columns:minmax(0,1.65fr) minmax(369px,1fr);column-gap:21px;padding-bottom:24px}
#inspector{gap:12px;padding:clamp(17px,1.47vw,26px)}
#inspector .action{font-size:clamp(15px,1.14vw,18px);line-height:1.68;margin-top:12px}
#inspector .head{gap:10px}.head h2{font-size:clamp(20px,1.55vw,26px)}
.head .filmsec{font-size:13px;color:var(--muted);border-radius:6px;padding:2px 7px;background:#282b2e}
.quickdone{display:flex;gap:7px}
.quickdone button{padding:5px 8px}
.quickdone .ico{width:15px;height:15px}
.facts{padding-top:clamp(11px,.95vw,20px);gap:clamp(8px,.78vw,14px);font-size:clamp(14px,1.07vw,16px)}
.memo{padding:11px 15px;line-height:1.6;font-size:clamp(14px,1vw,16px)}
.memo strong{margin-bottom:3px}
.memo.bridge{background:#223036;color:#d1ebee}
.memo.bridge strong{color:#8dd0d6}
.memo.bridge button{font-weight:600}
#scope{background:#ffffff1c;padding:3px 8px;color:#e3e3e7;border-radius:5px;font-size:12px}
#scope:hover,#scope.active,#loop.on{color:var(--gold)}
#loop{height:30px;min-width:25px}
.controlrow{gap:clamp(10px,1vw,20px);height:41px}
.transport{padding:36px 21px 6px}
#caption{bottom:71px}
.theater #caption{bottom:14%}
#timeline{margin-top:19px}
#strip{gap:12px;grid-template-columns:repeat(var(--shots),minmax(0,1fr))}
.timeheader{margin-bottom:12px;gap:13px}
.timeheader h2{font-size:16px}
#here{display:inline-flex;align-items:center;gap:10px;font-size:13px;color:#a6a9af}
#here span{font-size:12px;letter-spacing:.01em;line-height:1.35;color:#ced0d6;background:#232529;padding:2px 7px;border-radius:5px}
.timeheader button{font-size:13px;color:#c8cbd2}
.timeheader button:hover,.timeheader button:focus-visible{color:var(--gold)}
.timeheader .split{height:14px;width:1px;background:#34363a}
.thumbcap{margin-top:8px;font-size:13px;gap:6px;overflow:hidden;text-overflow:ellipsis}
.thumbcap i{overflow:hidden;text-overflow:ellipsis;font-style:normal}
.thumbcap .ico{width:12px;height:12px}
.thumb .smallart{border-radius:7px}
.thumb.selected .smallart:before{border-radius:10px}
#long{grid-column:1/-1;margin-top:20px;display:flex;width:100%;align-items:center;gap:17px}
#ruler{height:28px;flex:1;position:relative}
#segmentrow{height:100%;display:flex;border-radius:6px;overflow:hidden}
#segmentrow span{height:100%;background:var(--color);display:flex;align-items:center;justify-content:center;font-weight:510;color:#e7e8eb;border-right:3px solid var(--bg);font-size:12px;line-height:1;gap:6px}
#segmentrow span:last-child{border-right:none}
#segmentrow span.active{filter:brightness(1.35);color:white;box-shadow:inset 0 0 0 1px #ffffff55}
#segmentrow span i{font-size:11px;font-style:normal;opacity:.8}
#whole{position:absolute;inset:0;width:100%;height:100%;padding:0;opacity:0;cursor:pointer}
#needle{position:absolute;pointer-events:none;top:-4px;bottom:-4px;width:2px;background:#fff3d7;box-shadow:1px 1px 5px #0007}
#needle:before{content:"";position:absolute;top:-2px;left:-4px;border-radius:1px;border-top:7px solid var(--gold);border-left:5px solid transparent;border-right:5px solid transparent}
#ruler:focus-within{outline:1px solid #888b90;outline-offset:2px}
#seeklabel{position:absolute;bottom:calc(100% + 9px);transform:translateX(-50%);font-size:12px;pointer-events:none;background:#3b3d40;border:1px solid #ffffff20;box-shadow:0 3px 9px #0009;padding:3px 9px;white-space:nowrap;border-radius:6px}
.labelfull{font-size:14px;font-weight:500;color:#e7e7e9}
.clockfull{color:#94989f;font-size:13px;white-space:nowrap}
.clockfull b{font-weight:520;color:#dddfe6}
.theater #chapters{visibility:hidden}
.job .donebtn,.quickdone .donebtn{gap:6px}
summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:12px;line-height:1.6}
summary::-webkit-details-marker{display:none}
.sc{margin-bottom:15px;padding:15px 19px;border-radius:12px;border:1px solid #ffffff10;background:#191a1d}
.sc[open]{padding-bottom:22px}
.sc .fold{color:var(--muted);transition:transform .16s}
.sc[open] .fold{transform:rotate(90deg)}
.sc summary .art{width:74px;border-radius:6px}
.sc summary b{font-size:17px;font-weight:600}.summarytag{font-family:Menlo,monospace;color:var(--gold)}
.sc .grid,.sc .joblist{margin-top:17px}
.sc .card{background:#212327}
.sc summary .extra{margin-left:auto;color:#acb1b7;font-size:14px}
.sc .extra b{font:inherit;color:var(--white)}
.sc .bar{width:100px;margin:0;height:4px}
.sc .cardbody{padding:16px 18px 18px}
.pagebar{display:flex;gap:13px;align-items:center;flex-wrap:wrap;margin:4px 0 18px}
.pagebar h2{font-size:19px}.pagebar .subtle{font-size:13px}
.pagebar .secondary{min-height:34px;padding:6px 11px}
.pagebar .secondary.on{background:#372e20;border-color:#b88b46;color:var(--gold)}
.grid{gap:17px}
.direction{padding:11px 15px;color:#dfdfe3;font-size:14px;width:100%;white-space:normal;justify-content:flex-start;text-align:left;gap:11px;background:#222428;border-radius:7px;margin-top:16px}
.direction .ico{color:var(--gold)}.direction:hover{background:#343639}
.checklist .job{gap:18px}
.job .art{width:92px}
.job p{font-size:13px}
.job .row h3{font-size:16px}.job .count{font-size:16px}
.job .quickdone{margin-left:auto}
.job .quickdone .donebtn{padding:7px 14px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-bottom:22px}
.stats>div{background:var(--card);border:1px solid #ffffff0f;border-radius:10px;padding:14px 17px}
.stats b{font-weight:600;font-size:18px}
.stats .bar{margin:10px 0 0}
.guide .section{padding:21px}
.guide .cardbody{padding:16px 19px}
.guide .memo{margin-top:15px}
.stripmini{gap:10px}
.stripmini button{min-width:49px;flex-shrink:0}
.stripmini button:hover{background:#343639}
#box.wide{width:min(790px,94vw)}
.transpair{display:grid;grid-template-columns:1fr 1fr;gap:15px}
.transpair .art{border-radius:9px}
#box h2{font-size:19px}
.jumptext{margin:9px 0 16px;font-size:14px;color:#ced0d5}
#db h3{margin:6px 0 8px}
#db p{line-height:1.78}
#db .bottom{display:flex;align-items:center;justify-content:space-between;margin-top:22px}
#db .bottom button{font-size:14px}
#db .pivots{display:flex;align-items:center;gap:11px}
#db .pivots button{height:34px;width:34px;background:#303235;border-radius:7px}
.guide .row{flex-wrap:wrap}.quiettext{font-size:13px;color:#babdc3;margin-top:12px}
@media(min-width:981px) and (max-height:860px){
.headerinner{height:52px}.headline{padding:13px 0}
#chapters{margin-bottom:14px}
.chap{padding:5px;gap:10px}.chap .art{height:42px}
.chap b{font-size:14px}.chap em{line-height:1.35}
#timeline{margin-top:13px}.timeheader{margin-bottom:9px}
#long{margin-top:14px}#ruler{height:25px}#workspace{padding-bottom:15px}
#inspector{gap:11px;padding:17px 19px}#inspector .action{margin-top:9px}
.facts{padding-top:10px;gap:8px;font-size:14px}.memo{font-size:14px;padding:10px 12px}
.thumbcap{margin-top:7px}
.wrap{max-width:max(1110px,min(1350px,155vh))}
}
@media(min-width:981px) and (max-height:780px){
#inspector .action{font-size:14px}.wrap{max-width:1160px}
#inspector .memo{font-size:13px}
#workspace{grid-template-columns:1.55fr 1fr}
}
@media(max-width:1210px){
#workspace{column-gap:16px;grid-template-columns:1.6fr 1fr}
#inspector{padding:16px;gap:12px}
.chap{gap:8px}.chap b{gap:6px;font-size:14px}.chap .art{height:39px}
#inspector .head{gap:8px}
#inspector .num{font-size:21px}#inspector h2{font-size:18px}
.facts{font-size:13px}.memo{font-size:13px}
#strip{gap:10px}.thumbcap{font-size:12px;gap:5px}.thumbcap .ico{display:none}
#inspector .action{font-size:14px}
.tools{gap:12px}
}
@media(min-width:981px) and (max-width:1080px){
#workspace{grid-template-columns:1.55fr 1fr}
#chapters{gap:8px}.chap em{font-size:11px}.chap .art{height:33px}.chap b{font-size:13px}
.quickdone .donebtn{padding:5px 7px;font-size:12px}
#inspector .head .filmsec{display:none}
#inspector .head{gap:6px}#inspector{gap:10px}
}
@media(max-width:980px){
#workspace{display:flex;gap:0}
#chapters{display:flex;overflow:auto;gap:10px;margin-bottom:14px;scroll-snap-type:x proximity}
.chap{flex:none;min-width:160px;scroll-snap-align:center}
#timeline{margin-top:14px;order:2}
#long{order:3;gap:12px;margin-top:15px}#inspector{order:4;padding:19px;gap:14px}
.timeheader:after{display:none}
.timeheader{gap:11px}
#strip{gap:13px}#strip .thumb{min-width:105px}
#inspector .action,.facts,.memo{font-size:15px}
#ruler{height:26px}
#segmentrow span{font-size:12px;gap:4px}
.meta{gap:8px}.tools{gap:8px}
.playmodes{gap:8px}
.headline{gap:10px;padding:16px 0}
#sceneplay,#replay{padding:0 11px}
.clockfull{font-size:12px}
.stripmini{padding-bottom:12px}
}
@media(max-width:740px){
.headerinner{grid-template-columns:1fr auto}
nav .ico{display:none}
.headline{flex-wrap:wrap;gap:13px}
.project{width:100%;flex-direction:row;justify-content:space-between;align-items:center}
.tools{width:100%;justify-content:space-between}
#switcher button{font-size:13px;height:27px;display:inline-flex!important;padding:0 8px;gap:5px;border-radius:6px}
#switcher{display:flex;box-shadow:inset 0 0 0 1px #ffffff15;background:#191b1e;padding:3px;border-radius:8px}
#switcher .selected{background:#35383b;border-color:transparent}
#switcher button:not(.selected){background:transparent;border-color:transparent}
#sceneplay,#replay{font-size:13px;height:33px;min-height:0;padding:0 10px;gap:6px}
.headline{padding:14px 0 12px}
#replay .ico,#sceneplay .ico{width:14px;height:14px}
#long{gap:8px}
#segmentrow span{font-size:11px;border-right-width:2px}#segmentrow span i{display:none}
#ruler{height:22px}.labelfull{font-size:12px}.clockfull{font-size:12px}
#chapters{margin-bottom:12px;gap:8px}
.chap{min-width:146px;gap:8px;padding:5px}
.chap .art{height:31px}.chap b{font-size:13px;gap:5px;line-height:1.28}.chap b i{font-size:12px}
.chap em{font-size:11px;line-height:1.24}
#inspector{padding:16px;gap:12px;margin-top:14px}
#inspector .action,.memo,.facts{font-size:14px}
#inspector .action{margin-top:10px!important}
.timeheader h2{font-size:15px}#here{font-size:12px;gap:4px}
#here em,.timeheader .split{display:none}#here span{font-size:11px}
.timeheader{gap:9px;margin-bottom:10px}
.timeheader button{font-size:12px;gap:5px}
.controlrow{gap:5px;height:34px}.transport{padding:24px 10px 4px}
#scope{font-size:11px;padding:3px 5px}
#loop{font-size:13px}#speed{min-width:25px}
#caption{bottom:54px}
#inspector .head{gap:7px}.head .filmsec{display:none}.quickdone .donebtn{font-size:12px;padding:5px 7px;gap:4px}
#strip .thumb{width:101px;min-width:101px}.thumbcap{font-size:12px;gap:5px}
#strip{gap:10px}
#inspector h2{font-size:17px}#inspector .num{font-size:19px}
#long .clockfull{display:none}
#ruler{height:24px}
#db h3{font-size:16px}.transpair{gap:9px}.jumptext{font-size:12px}
#db .bottom .primary{font-size:12px}
#db .pivots{gap:6px;font-size:12px}.sc{padding:13px 10px}.sc summary .art,.sc summary .bar{display:none}
summary{gap:6px}.sc summary b{font-size:15px}.sc summary .extra{font-size:12px}
.sc summary .extra span{display:none}
.pagebar{gap:9px}.pagebar .secondary{padding:5px 9px;font-size:13px}
.pagebar h2{width:100%;font-size:17px}
.stats{gap:8px;margin-bottom:14px}.stats>div{padding:9px}.stats b{font-size:16px}
.stats .row{align-items:flex-start;flex-direction:column;gap:4px}.stats .row .space{display:none}
.job .art{width:60px}.job .row h3{font-size:14px}.job .row{gap:6px}.job .count{font-size:13px}
.job p{font-size:11px}.job .quickdone{gap:5px}.job .quickdone .donebtn{padding:5px;font-size:12px;gap:3px}
.job .donebtn .ico{display:block;width:13px;height:13px}
.checklist .job{gap:9px}
}
@media(max-width:460px){
#switcher .ico{display:none}.tools{gap:5px}
#sceneplay,#replay{padding:0 10px}.playmodes{gap:7px}
.project{gap:7px}.meta{font-size:12px;gap:6px}
.chap .ico{display:none}.quickdone{gap:5px}#inspector .quickdone .donebtn{padding:5px 7px}
}
@media(max-width:370px){
#sceneplay .ico,#replay .ico,#here{display:none}
#switcher button{padding:0 6px}#sceneplay,#replay{padding:0 8px}.meta{font-size:11px}
#inspector{padding:14px 12px}.quickdone .donebtn{padding:4px 5px!important}#inspector .head{gap:5px}
.job .art{width:46px}.job .quickdone .donebtn{padding:4px!important}
#scope{display:none}
}
@media(max-width:980px){.headerinner{height:auto}.brand,#progress{height:51px}}
@media(min-width:981px) and (min-height:861px) and (max-height:970px){
.wrap{max-width:146vh}#workspace{padding-bottom:15px}#long{margin-top:17px}
.headline{padding:16px 0}.headerinner{height:58px}
}
#needle{background:linear-gradient(to bottom,#fff6dc 16%,transparent 16%,transparent 80%,#fff6dc 80%);box-shadow:none}
#segmentrow span.active{filter:brightness(1.19)}
#timeline .timeheader button:hover{color:var(--gold)}
#whole{touch-action:none}
@media(max-width:660px){.shotid{top:9px;left:9px}.headline{padding-top:12px}}
.headline .tools{margin-left:auto}
.comparebtn{margin-left:auto;font-size:13px;font-weight:500;gap:5px;color:var(--gold);text-decoration:underline;text-decoration-color:#ffc26270;text-underline-offset:4px}
.comparebtn:hover{color:#ffe0a7}
.comparebtn .ico{width:14px;height:14px}
#db .compare .jumptext{font-size:13px}
@media(max-width:510px){#db .compare{grid-template-columns:1fr}.compare .jumptext{margin:6px 0 9px}#box.wide:has(.compare){max-height:94dvh}}
.chapter-card{position:relative;min-width:0}
.chapter-card .chap{width:100%;height:100%;padding-right:44px}
.scene-dl,.frame-dl{line-height:1.25;font-size:13px;gap:6px;letter-spacing:.01em}
.frame-dl .ico,.scene-dl .ico{width:16px;height:16px;stroke-width:1.9}
.frame-dl{color:#fff;border-radius:7px;background:#111317cb;box-shadow:inset 0 0 0 1px #ffffff2a,0 2px 10px #0002;backdrop-filter:blur(7px);-webkit-backdrop-filter:blur(7px);height:32px;padding:0 11px;font-weight:520}
.frame-dl:hover,.frame-dl:focus-visible{color:var(--gold);background:#171612f2}
#snap,.pic-card>.frame-dl{position:absolute;right:18px;top:17px;z-index:3}
.pic-card{position:relative}
.pic-card>.frame-dl{right:12px;top:12px;height:30px;padding:0 9px}
.scene-dl small,.chapter-dl span{display:none}
.chapter-dl{position:absolute;right:9px;top:50%;transform:translateY(-50%);background:#ffffff09;box-shadow:inset 0 0 0 1px #ffffff13;width:32px;height:34px;border-radius:7px;color:#c1c4ca}
.chap.selected+.chapter-dl{background:#ffc26214;box-shadow:inset 0 0 0 1px #ffc26238;color:var(--gold)}
.chapter-dl:hover,.chap.selected+.chapter-dl:hover,.summary-dl:hover{background:var(--gold);color:#25201a}
.chapter-dl .ico{width:17px;height:17px}
#pack{display:inline-flex;align-items:center}
.timeheader .row-dl{color:var(--gold);font-weight:520}
.timeheader .row-dl:hover{color:#ffda9d}
.summary-dl{color:#f8ca7e;border:1px solid #ffffff16;border-radius:7px;background:#ffffff05;height:33px;padding:0 11px;margin-left:4px}
.summary-dl small{display:inline;font-size:12px;opacity:.85}
.summary-dl small:before{content:'·';margin-right:6px}
@media(max-width:1280px) and (min-width:981px){
.chap .art{height:38px}.chap b{font-size:14px;gap:6px}.chapter-card .chap{gap:9px;padding-right:40px}
.chapter-dl{right:7px;width:28px;height:32px}
}
@media(max-width:1110px) and (min-width:981px){
.chap .art{height:30px}.chap b{font-size:13px;gap:4px}.chapter-card .chap{gap:6px;padding-right:32px}
.chap b i{font-size:12px}.chap em{font-size:11px}.chapter-dl{right:5px;width:25px;background:none;box-shadow:none}
.sc .bar{display:none}
}
@media(max-width:980px){
.chapter-card{flex:none;scroll-snap-align:center;min-width:203px}
.chapter-card .chap{min-width:0;scroll-snap-align:none;gap:9px}
.chap .art{height:36px}.chapter-dl{width:31px;height:32px;right:7px}
.sc .bar,.sc .extra span,.summary-dl small{display:none}
.sc summary{gap:8px}
.sc.checklist summary .art{display:none}
}
@media(max-width:740px){
.chapter-card{min-width:182px}
.chapter-card .chap{gap:7px;padding-right:40px}
.chap .art{height:31px}
.chapter-dl{right:5px}
.timeheader{gap:10px}
.timeheader button{gap:4px;font-size:12px}
.timeheader button .ico{width:14px;height:14px}
#snap{top:10px;right:10px}
.frame-dl{height:30px;font-size:12px;padding:0 9px}
.shotid{top:10px;min-height:30px;display:flex;align-items:center}
.summary-dl{font-size:12px;height:31px;gap:4px;padding:0 7px;margin-left:0}
.summary-dl .ico{width:14px;height:14px}
#box .pic-card>.frame-dl{right:7px;top:7px;height:27px;font-size:12px}
.sc .extra{white-space:nowrap}
}
@media(max-width:480px){
.timeheader{gap:8px}.timeheader #bridge .ico,.timeheader #refs .ico{display:none}
.timeheader button{font-size:12px}
.sc summary{gap:6px}.sc summary .extra{font-size:11px}
.sc summary b{font-size:14px}.sc summary .summarytag{font-size:13px}
.sc:not(.checklist) summary .extra,.sc.checklist summary .extra{margin-left:auto}
}
@media(max-width:380px){
#here{display:none}
.sc:not(.checklist) summary .extra{display:none}
.sc:not(.checklist) summary .summary-dl{margin-left:auto}
}
@media(min-width:981px){
.chapter-card .chap .art{width:clamp(36px,calc(100% - 105px),96px);height:auto;aspect-ratio:16/9}
}
@media(min-width:981px) and (max-width:1280px){
.chapter-card .chap .art{width:clamp(36px,calc(100% - 100px),74px)}
}
@media(min-width:981px) and (max-width:1110px){
.chapter-card .chap .art{width:clamp(36px,calc(100% - 91px),64px)}
}

/* Fit real source frames without cropping, regardless of aspect ratio. */
.art,.summary .art,#scene .art{background-position:center;background-repeat:no-repeat;background-size:contain}
#scene .art{height:100%;aspect-ratio:auto;background-color:#101113}
#nav{min-width:0;overflow-x:auto;scrollbar-width:none}
#nav button,#progress,.quickdone,.brand{flex-shrink:0}
.headline,.project,.meta,.row,.head,.timeheader,.pagebar,.tools{flex-wrap:wrap}
.project,.headline h1,.sc summary>b,.chap span,.job>div,.grid>*,.summary>*,.guide>*,.cardbody,.facts,.fact div,.head h2{min-width:0;overflow-wrap:anywhere}
.project h1,.cardbody h3,.job h3,#inspector h2,.segment h3{white-space:normal;overflow-wrap:anywhere}
#segmentrow span{overflow:hidden;min-width:0;flex-shrink:0;white-space:nowrap;border:none;box-shadow:inset -1px 0 var(--bg)}
#segmentrow em{font-style:normal;overflow:hidden;text-overflow:ellipsis}
.chap b span,.chap em,#here{overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.chap b span{display:block}
#here{max-width:24%}
#here span{margin-left:0}
#inspector .memo strong{flex-wrap:wrap}
.next-scene,.notice{display:flex;justify-content:flex-start;text-align:left;white-space:normal;color:#e6b975;font-size:13px;line-height:1.5;gap:6px}
.next-scene{margin-top:6px}
.notice{color:#b8babf;font-size:12px}
.next-scene .ico,.notice .ico{width:14px;height:14px}
#caption{pointer-events:none;overflow-wrap:anywhere;max-height:42%;overflow:auto}
#caption span{white-space:normal}
#inspector .action,.fact div,.memo,.cardbody p,.guide p,.summary p,.prompttext,.direction,.segment p{white-space:pre-wrap;overflow-wrap:anywhere}
.sc summary>b{white-space:normal;line-height:1.45}
.sc summary .extra,.sc summary .summary-dl{flex-shrink:0}
#player{min-width:0}
#inspector{min-width:0}
#inspector .head h2{flex:1}
#inspector .head .space{display:none}
#inspector .facts .fact{grid-template-columns:4.3em 1fr}
.groupname{font-size:20px;margin:28px 0 15px}
.records{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr));gap:14px;align-items:start}
.records .card{padding:16px 20px}
dl.kv{margin:0;font-size:14px;line-height:1.65;font-weight:400;letter-spacing:.01em}
.kv>div{display:grid;grid-template-columns:minmax(65px,6.3em) minmax(0,1fr);column-gap:15px;padding:10px 0;align-items:start}
.kv>div+div{border-top:1px solid #ffffff10}
.kv dt,.kv dd{margin:0;white-space:pre-line;overflow-wrap:anywhere;color:#dedee1}
.kv dt{color:var(--gold)}
.records:has(> :only-child) .kv>div{grid-template-columns:minmax(70px,16%) minmax(0,1fr)}
.asset .kv{margin-top:9px;font-size:13px}
.asset .kv>div{grid-template-columns:5em 1fr}
.flag[aria-pressed="true"]{color:#9fdec6}
.timings{font-size:15px;color:var(--gold);padding-top:20px;line-height:1.8}
#box{overflow:auto}
.portrait .pic-card .art,.portrait .asset .art,.portrait .transpair .art,.portrait .summary figure{aspect-ratio:4/5;max-height:56vh}
.portrait .summary figure{margin:auto;width:100%;max-height:46vh}
.portrait .summary figure .art{height:100%;width:100%}
.portrait .smallart{background:#222327}
.portrait #strip .art{aspect-ratio:1/1.08}
@media(min-width:981px){
 #chapters{grid-template-columns:repeat(var(--count),minmax(0,1fr))}
 #chapters.many{display:flex;overflow-x:auto}
 #chapters.many .chapter-card{flex:0 0 clamp(198px,19%,280px)}
 #strip{grid-template-columns:repeat(var(--shots),minmax(96px,1fr));overflow:auto;max-width:calc(100% + 8px);padding:4px;margin:-4px;scrollbar-width:thin;scrollbar-color:#5f6369 #1e2022}
 #strip .thumb{width:100%;max-width:156px;align-self:start}
 #strip:has(>.thumb:nth-last-child(1):first-child),#strip:has(>.thumb:nth-last-child(-n+6):first-child){grid-template-columns:repeat(var(--shots),minmax(96px,145px))}
 .portrait #workspace{grid-template-columns:minmax(320px,.86fr) minmax(395px,1.14fr)}
 .portrait:not(.theater) #player .stage{height:clamp(410px,55vh,675px);width:100%;aspect-ratio:auto}
 .portrait:not(.theater) #player{background:#101113}
 .portrait #strip .thumb{max-width:110px}
 .portrait #strip{grid-template-columns:repeat(var(--shots),minmax(86px,108px))}
 body:not(.theater) #inspector{max-height:max(455px,54vh);overflow:auto;scrollbar-width:thin;scrollbar-color:#53565d #222}
 .portrait:not(.theater) #inspector{max-height:max(465px,55vh)}
}
@media(max-width:980px){
 .portrait:not(.theater) #player .stage{height:min(53vh,540px);aspect-ratio:auto}
 .portrait #strip .thumb{width:88px;min-width:88px}
 #timeline,#strip,#workspace,.pagebar{min-width:0}
 .project h1{max-width:100%}
 #inspector .quickdone{margin-left:auto}
}
@media(max-width:540px){
 .portrait:not(.theater) #player .stage{height:min(50vh,440px)}
 .portrait #strip .thumb{width:78px;min-width:78px}
 #here,.timeheader .split{display:none}
 #inspector .head h2{min-width:3em}
 .records .card{padding:12px 15px}
 .summarytag{flex-shrink:0}
 .pagebar h2{font-size:17px}
 .kw,.kv>div,.records:has(> :only-child) .kv>div{grid-template-columns:minmax(64px,23%) minmax(0,1fr);gap:12px}
 .sc summary .extra{display:none}
 .sc summary .summary-dl{margin-left:auto}
 .pic-card .cardbody{padding:16px}
}
.portrait.theater #player .stage{width:100%;height:100%;aspect-ratio:auto}
@media print{body{background:white!important;color:black}button,.tools,#chapters,#toast,header{display:none!important}article,.job,.sc{break-inside:avoid}.sc{break-inside:auto}*{print-color-adjust:exact}}

@media(min-width:981px){
 .portrait:not(.theater) #player .stage{height:clamp(390px,49vh,650px)}
 .portrait:not(.theater) #inspector{max-height:clamp(390px,49vh,650px)}
 .portrait #strip{grid-template-columns:repeat(var(--shots),minmax(80px,88px))!important}
 .portrait #strip .art{aspect-ratio:1.07}
 .portrait #long{margin-top:13px}
}
@media(min-width:981px) and (max-height:800px){
 .portrait:not(.theater) #player .stage{height:max(352px,47vh)}
 .portrait:not(.theater) #inspector{max-height:max(352px,47vh)}
 .portrait #strip .art{aspect-ratio:1.35}
 .portrait #inspector{gap:9px}
 .portrait #inspector .memo{padding:9px 13px}
 .portrait #inspector .facts{padding-top:8px}
 .portrait #inspector p.action{margin-top:4px}
}


#badframes {padding:10px 14px;background:#421e19;color:#ffd5c8;border-left:3px solid #ff8469;border-radius:5px;overflow-wrap:anywhere}
.timer,.clockfull{font-variant-numeric:tabular-nums;white-space:nowrap}
@media(max-width:600px){.timer,.clockfull{font-size:11px}}
/* Separate design references from the filmstrip. Opening the reference board never starts the player. */
#asset-entry{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
#asset-notice,.plate-caution{color:#ffcf83;background:#2b241a;border-left:3px solid #e5a947;padding:10px 15px;margin-bottom:16px;border-radius:4px;overflow-wrap:anywhere;white-space:pre-line}
.atlas-bar,.atlas-actions,.plate-links,.atlas-heading,.plate-footer,.plate-intro{display:flex;align-items:center;flex-wrap:wrap;gap:10px}
.atlas-bar{border-block:1px solid var(--line);padding:13px 0;margin:2px 0 24px}
.atlas-bar button{color:#c6c9d1;min-height:34px;padding:6px 13px;border-radius:8px;font-size:14px;gap:9px}
.atlas-bar button:hover,.atlas-bar .selected{background:#302a20;color:var(--gold)}
.atlas-bar button span{font-size:13px;font-variant-numeric:tabular-nums;opacity:.8}
.atlas-bar small{font-size:13px;color:#aeb2ba;margin-left:auto}
.atlas-block+.atlas-block{margin-top:34px}
.atlas-heading{gap:14px;margin-bottom:14px}
.atlas-heading h2{font-size:20px;letter-spacing:.025em}
.atlas-heading h2 span{color:var(--gold);font-size:15px;margin-right:10px;font-variant-numeric:tabular-nums}
.atlas-heading p{font-size:14px;color:#b6bac2}
.atlas-heading button{margin-left:auto}
.plate-card{display:flex;flex-direction:column}
.plate-card .cardbody{display:flex;flex-direction:column;flex:1;padding:16px 18px 18px}
.plate-card h3{font-size:18px;line-height:1.4}
.plate-card .cardbody p{margin:7px 0 12px;line-height:1.65;font-size:14px}
.plate-visual,.plate-missing{display:flex;position:relative;background:#0c0d0f;width:100%;aspect-ratio:16/9;align-items:center;justify-content:center;border-bottom:1px solid var(--line)}
.plate-visual{cursor:zoom-in;overflow:hidden}
.plate-visual:focus-visible{outline-offset:-3px}
.plate-visual img{position:absolute;width:100%;height:100%;inset:0;object-fit:contain}
.plate-visual span{position:absolute;right:10px;top:10px;background:#121315bf;border:1px solid #ffffff22;color:white;border-radius:7px;padding:6px;font-size:14px}
.plate-visual:hover span{color:var(--gold);background:#151619}
.plate-missing{color:#ffd093;gap:8px;font-size:14px}
.plate-card details{margin:0 0 14px}
.plate-card summary{cursor:pointer;font-size:13px;color:#bbc0c9;width:max-content}
.plate-card summary:hover{color:var(--gold)}
.plate-card .kv>div{font-size:13px;grid-template-columns:4.5em minmax(0,1fr);padding:7px 0}
.plate-links{margin-top:auto;gap:6px;max-height:118px;overflow:auto;padding:1px 0}
.plate-links span{font-size:13px;color:#afb2b9;margin-right:3px}
.plate-links button{padding:4px 9px;min-height:30px;background:#292d31;border-radius:6px;color:#dfe3eb;font:13px/1.45 Menlo,Consolas,monospace}
.plate-links button:hover,.plate-links button:focus-visible{color:var(--gold);background:#403626}
.atlas-actions{border-top:1px solid var(--line);padding-top:13px;margin-top:14px;gap:9px}
.atlas-actions button{flex:1;padding:6px 8px;font-size:13px}
.atlas-actions .asset-prompt{color:#ffcf80;border-color:#6e5835;background:#302a20}
.atlas-actions .asset-prompt:hover{background:#403524}
.plate-footer{justify-content:flex-end;padding-top:24px}
#box.preview{width:min(1220px,96vw);max-height:96vh;max-height:96dvh;background:#18191b}
#box.preview .dialoginner{padding:16px}
#box.preview .dialogtitle{margin-bottom:13px}
#box.preview #dt{overflow-wrap:anywhere}
.plate-full{display:block;width:100%;height:min(72vh,850px);height:min(72dvh,850px);object-fit:contain;background:#0c0d0f}
.plate-controls{display:flex;align-items:center;gap:14px;justify-content:space-between;margin-top:14px;flex-wrap:wrap}
.frame-use{font-size:13px;color:#efc782;text-align:left;white-space:normal;line-height:1.6;justify-content:flex-start}
.frame-use:hover{text-decoration:underline}
.frame-use .ico{width:15px;height:15px}
#db .compare-why{margin-top:10px;color:#ffce78;background:#352e23;border-radius:8px;padding:10px 13px;white-space:pre-wrap;overflow-wrap:anywhere}
@media(min-width:981px){
 .atlas-grid:has(> .plate-card:nth-child(2):last-child){grid-template-columns:repeat(2,minmax(0,1fr))}
 .atlas-grid>.plate-card:only-child{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,1.32fr) minmax(300px,1fr)}
 .atlas-grid>.plate-card:only-child>.plate-visual,.atlas-grid>.plate-card:only-child>.plate-missing{height:100%;border:0;border-right:1px solid var(--line);min-height:270px}
}
@media(max-width:680px){
 #asset-entry{width:100%;gap:8px}
 #asset-entry button{flex:1;font-size:13px;padding:7px 12px}
 .atlas-bar{gap:4px;padding:8px 0 10px;margin-bottom:16px}
 .atlas-bar button{padding:5px 7px;font-size:13px;gap:5px}
 .atlas-bar button span{font-size:12px}
 .atlas-bar small{margin:3px 0 0 7px}
 .atlas-heading{gap:5px 10px;margin-bottom:10px}
 .atlas-heading h2{font-size:18px}
 .atlas-heading p{font-size:13px;order:3;flex-basis:100%}
 .atlas-heading button{font-size:13px}
 .plate-card .cardbody{padding:15px}
 .plate-links button{min-height:34px}
 #box.preview .dialoginner{padding:11px}
 #box.preview #dt{font-size:16px}
 .plate-full{height:auto;max-height:63vh;max-height:63dvh}
 .plate-controls{gap:6px}
 .plate-controls .secondary{padding:6px 8px}
 .plate-controls .pivots .ic{width:30px!important}
}
/* One project look, one shot clock. Optional end frames use the same shot number. */
.look{display:flex;gap:10px 0;flex-wrap:wrap;align-items:baseline;padding:14px 16px;background:linear-gradient(105deg,#2c271f,#1a1c20 72%);border:1px solid #ffffff12;border-radius:10px;margin-bottom:14px;line-height:1.55;font-size:14px}
.look strong{color:var(--gold);margin-right:18px;letter-spacing:.05em}
.look span{color:#e8e6e2;overflow-wrap:anywhere}
.look span+span{margin-left:13px;padding-left:13px;border-left:1px solid #ffffff2e}
#edition{padding:16px 0 28px;border-top:1px solid var(--line);color:var(--muted);font-size:13px;overflow-wrap:anywhere}
#snap,.frame-role{display:flex;gap:7px;align-items:center}
.frame-role{padding:0 10px;height:32px;border:1px solid #ffffff21;font-size:13px;color:#f6ce8b;border-radius:7px;background:#141519e3;line-height:1.3}
.pic-card>.frame-role{position:absolute;left:12px;top:12px;z-index:2;height:30px}
.frame-role.two{padding:2px;gap:2px}
.frame-role button{height:100%;border-radius:5px;color:#f1f1f1;padding:0 11px}
.frame-role button[aria-pressed=true]{background:var(--gold);color:#251908;font-weight:600}
.guide .openart{cursor:zoom-in}
.guide .section.current-frame{border-color:#997c49}
@media(max-width:680px){
 .look{font-size:13px;padding:10px 12px;gap:6px 8px}
 .look strong{margin-right:0}
 .look span,.look span+span{padding:2px 6px;margin:0;border:0;background:#ffffff0b;border-radius:4px}
 #edition{font-size:12px}
 .frame-role{height:30px;font-size:12px}
 .frame-role button{padding:0 8px}
}
@media(max-width:380px){#snap .frame-dl{padding:0 8px}#snap .frame-role.two+.frame-dl span{display:none}}
</style></head>
<body>
<svg aria-hidden="true" width="0" height="0" style="position:absolute"><defs><symbol id="iPanelsTopLeft" viewBox="0 0 24 24"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/></symbol><symbol id="iLayoutGrid" viewBox="0 0 24 24"><rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/></symbol><symbol id="iSquarePlay" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 9.003a1 1 0 0 1 1.517-.859l4.997 2.997a1 1 0 0 1 0 1.718l-4.997 2.997A1 1 0 0 1 9 14.996z"/></symbol><symbol id="iPlay" viewBox="0 0 24 24"><path d="M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z"/></symbol><symbol id="iSkipBack" viewBox="0 0 24 24"><path d="M17.971 4.285A2 2 0 0 1 21 6v12a2 2 0 0 1-3.029 1.715l-9.997-5.998a2 2 0 0 1-.003-3.432z"/><path d="M3 20V4"/></symbol><symbol id="iSkipForward" viewBox="0 0 24 24"><path d="M21 4v16"/><path d="M6.029 4.285A2 2 0 0 0 3 6v12a2 2 0 0 0 3.029 1.715l9.997-5.998a2 2 0 0 0 .003-3.432z"/></symbol><symbol id="iRepeat" viewBox="0 0 24 24"><path d="m17 2 4 4-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14"/><path d="m7 22-4-4 4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/></symbol><symbol id="iCaptions" viewBox="0 0 24 24"><rect width="18" height="14" x="3" y="5" rx="2" ry="2"/><path d="M7 15h4M15 15h2M7 11h2M13 11h4"/></symbol><symbol id="iMaximize" viewBox="0 0 24 24"><path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M21 8V5a2 2 0 0 0-2-2h-3"/><path d="M3 16v3a2 2 0 0 0 2 2h3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/></symbol><symbol id="iBlend" viewBox="0 0 24 24"><circle cx="9" cy="9" r="7"/><circle cx="15" cy="15" r="7"/></symbol><symbol id="iBoxes" viewBox="0 0 24 24"><path d="M2.97 12.92A2 2 0 0 0 2 14.63v3.24a2 2 0 0 0 .97 1.71l3 1.8a2 2 0 0 0 2.06 0L12 19v-5.5l-5-3-4.03 2.42Z"/><path d="m7 16.5-4.74-2.85"/><path d="m7 16.5 5-3"/><path d="M7 16.5v5.17"/><path d="M12 13.5V19l3.97 2.38a2 2 0 0 0 2.06 0l3-1.8a2 2 0 0 0 .97-1.71v-3.24a2 2 0 0 0-.97-1.71L17 10.5l-5 3Z"/><path d="m17 16.5-5-3"/><path d="m17 16.5 4.74-2.85"/><path d="M17 16.5v5.17"/><path d="M7.97 4.42A2 2 0 0 0 7 6.13v4.37l5 3 5-3V6.13a2 2 0 0 0-.97-1.71l-3-1.8a2 2 0 0 0-2.06 0l-3 1.8Z"/><path d="M12 8 7.26 5.15"/><path d="m12 8 4.74-2.85"/><path d="M12 13.5V8"/></symbol><symbol id="iX" viewBox="0 0 24 24"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></symbol><symbol id="iClapperboard" viewBox="0 0 24 24"><path d="m12.296 3.464 3.02 3.956"/><path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3z"/><path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="m6.18 5.276 3.1 3.899"/></symbol><symbol id="iBookOpen" viewBox="0 0 24 24"><path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/></symbol><symbol id="iUsers" viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><path d="M16 3.128a4 4 0 0 1 0 7.744"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><circle cx="9" cy="7" r="4"/></symbol><symbol id="iWandSparkles" viewBox="0 0 24 24"><path d="m21.64 3.64-1.28-1.28a1.21 1.21 0 0 0-1.72 0L2.36 18.64a1.21 1.21 0 0 0 0 1.72l1.28 1.28a1.2 1.2 0 0 0 1.72 0L21.64 5.36a1.2 1.2 0 0 0 0-1.72"/><path d="m14 7 3 3"/><path d="M5 6v4"/><path d="M19 14v4"/><path d="M10 2v2"/><path d="M7 8H3"/><path d="M21 16h-4"/><path d="M11 3H9"/></symbol><symbol id="iListChecks" viewBox="0 0 24 24"><path d="M13 5h8"/><path d="M13 12h8"/><path d="M13 19h8"/><path d="m3 17 2 2 4-4"/><path d="m3 7 2 2 4-4"/></symbol><symbol id="iLightbulb" viewBox="0 0 24 24"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></symbol><symbol id="iDownload" viewBox="0 0 24 24"><path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/></symbol><symbol id="iCheck" viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></symbol><symbol id="iCircleCheck" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></symbol><symbol id="iCircle" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/></symbol><symbol id="iStar" viewBox="0 0 24 24"><path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.123 2.123 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.123 2.123 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.122 2.122 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.122 2.122 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.122 2.122 0 0 0 1.597-1.16z"/></symbol><symbol id="iVideo" viewBox="0 0 24 24"><path d="m16 13 5.223 3.482a.5.5 0 0 0 .777-.416V7.87a.5.5 0 0 0-.752-.432L16 10.5"/><rect x="2" y="6" width="14" height="12" rx="2"/></symbol><symbol id="iAudioLines" viewBox="0 0 24 24"><path d="M2 10v3"/><path d="M6 6v11"/><path d="M10 3v18"/><path d="M14 8v7"/><path d="M18 5v13"/><path d="M22 10v3"/></symbol><symbol id="iScissors" viewBox="0 0 24 24"><circle cx="6" cy="6" r="3"/><path d="M8.12 8.12 12 12"/><path d="M20 4 8.12 15.88"/><circle cx="6" cy="18" r="3"/><path d="M14.8 14.8 20 20"/></symbol><symbol id="iColumns2" viewBox="0 0 24 24"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M12 3v18"/></symbol><symbol id="iChevronRight" viewBox="0 0 24 24"><path d="m9 18 6-6-6-6"/></symbol><symbol id="iCopy" viewBox="0 0 24 24"><rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></symbol><symbol id="iPause" viewBox="0 0 24 24"><rect x="14" y="3" width="5" height="18" rx="1"/><rect x="5" y="3" width="5" height="18" rx="1"/></symbol><symbol id="iMinimize" viewBox="0 0 24 24"><path d="M8 3v3a2 2 0 0 1-2 2H3"/><path d="M21 8h-3a2 2 0 0 1-2-2V3"/><path d="M3 16h3a2 2 0 0 1 2 2v3"/><path d="M16 21v-3a2 2 0 0 1 2-2h3"/></symbol><symbol id="iArrowRight" viewBox="0 0 24 24"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></symbol><symbol id="iScanLine" viewBox="0 0 24 24"><path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><path d="M7 12h10"/></symbol><symbol id="iArrowUpRight" viewBox="0 0 24 24"><path d="M7 7h10v10"/><path d="M7 17 17 7"/></symbol><symbol id="iListFilter" viewBox="0 0 24 24"><path d="M2 5h20"/><path d="M6 12h12"/><path d="M9 19h6"/></symbol><symbol id="iUpload" viewBox="0 0 24 24"><path d="M12 3v12"/><path d="m17 8-5-5-5 5"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/></symbol><symbol id="iChevronLeft" viewBox="0 0 24 24"><path d="m15 18-6-6 6-6"/></symbol></defs></svg>
<header>
<div class="wrap headerinner">
<div class="brand"><svg viewBox="0 0 40 36" width="37" height="34" aria-hidden="true"><g fill="currentColor"><path d="M4 10.7 34 2a2.2 2.2 0 0 1 2.8 1.6l1.1 4L5.2 17z"/><path fill-rule="evenodd" d="M5.1 18H38v12a4 4 0 0 1-4 4H9a4 4 0 0 1-4-4zm13.6 3.6v9l8.3-4.5z"/></g><path d="m11 7 6 7m4-10 6 7" stroke="#131416" stroke-width="2.6"/></svg><div>秋拾<span>脚本编导</span></div></div>
<nav aria-label="项目目录" id="nav"></nav>
<button id="progress"><span id="ring"></span><span id="counter"></span></button>
</div></header>
<main class="wrap">
<p id="badframes" role="alert" hidden></p>
<section class="headline">
<div class="project"><h1>@@TITLE@@</h1><div class="meta"></div></div>
<div class="tools">
<div id="switcher"><button id="detail" data-view="spot"><svg class="ico iPanelsTopLeft" aria-hidden="true"><use href="#iPanelsTopLeft"/></svg> 逐镜</button><button id="grid" data-view="wall"><svg class="ico iLayoutGrid" aria-hidden="true"><use href="#iLayoutGrid"/></svg> 故事板</button></div>
<div id="asset-entry" hidden><button class="secondary" data-op="all" id="asset-scope"></button><button class="primary" data-tab="0">进入分镜 <svg class="ico iArrowRight" aria-hidden="true"><use href="#iArrowRight"/></svg></button></div>
<div class="playmodes"><button id="sceneplay" class="secondary" title="从本场第一镜播放，到场尾停止"><svg class="ico iSquarePlay" aria-hidden="true"><use href="#iSquarePlay"/></svg> 本场预演</button><button id="replay" title="按分镜时长播放静态草图，无音轨" class="primary"><svg class="ico iPlay" aria-hidden="true"><use href="#iPlay"/></svg> 全片预演</button></div>
</div>
</section>
<div id="chapters" aria-label="按场次查看"></div><div id="workspace">
<div id="player">
<div class="stage" id="canvas" role="button" tabindex="0" aria-label="播放或暂停分镜预演">
<div id="scene"></div><div class="shotid" id="shotid"></div>
<div id="caption"></div>
</div>
<div id="snap"></div>
<div class="transport">
<div class="track"><div id="rail"><span id="elapsed"></span><div id="splits"></div></div>
<input id="seek" type="range" min="0" max="1" value="0" step=".001" aria-label="预演时间" /></div>
<div class="controlrow">
<button id="prev" class="ic" title="上一镜（←）" aria-label="上一镜"><svg class="ico iSkipBack" aria-hidden="true"><use href="#iSkipBack"/></svg></button>
<button id="pause" class="ic" title="播放或暂停（空格）" aria-label="播放或暂停"><svg class="ico iPlay" aria-hidden="true"><use href="#iPlay"/></svg></button>
<button id="next" class="ic" title="下一镜（→）" aria-label="下一镜"><svg class="ico iSkipForward" aria-hidden="true"><use href="#iSkipForward"/></svg></button>
<div class="timer"><span id="now"></span><span> / </span><span id="endtime">00:00</span></div>
<button id="scope" title="切换全片与本场播放范围">全片</button><div class="space"></div><button id="loop" aria-label="循环本场" title="循环本场"><svg class="ico iRepeat" aria-hidden="true"><use href="#iRepeat"/></svg></button><button id="cc" class="ic" aria-label="显示对白与声音说明" title="对白与声音说明"><svg class="ico iCaptions" aria-hidden="true"><use href="#iCaptions"/></svg></button>
<button id="speed" aria-label="切换播放速度" title="切换播放速度">1×</button>
<button class="ic" id="enlarge" aria-label="放大预演" title="放大预演"><svg class="ico iMaximize" aria-hidden="true"><use href="#iMaximize"/></svg></button>
</div>
</div></div>
<aside id="inspector" aria-label="当前镜头"></aside>
<section id="timeline">
<div class="timeheader"><h2>本场分镜</h2><span id="here"></span><span class="space"></span><span id="pack"></span><span class="split"></span><button id="bridge"><svg class="ico iBlend" aria-hidden="true"><use href="#iBlend"/></svg> 转场衔接</button><span class="split"></span><button id="refs"><svg class="ico iBoxes" aria-hidden="true"><use href="#iBoxes"/></svg> 本场素材</button></div>
<div id="strip"></div></section>
<section id="long"><div class="labelfull">全片时间线</div><div id="ruler"><div id="segmentrow"></div><div id="needle"></div><div id="seeklabel" hidden></div><input id="whole" type="range" min="0" max="1" step=".001" aria-label="定位到全片任意时间"></div><div class="clockfull"><b id="globaltime"></b> / 00:00</div></section>
</div>
<section id="page" hidden></section>
<footer id="edition"></footer>
</main>
<dialog id="box"><div class="dialoginner"><div class="dialogtitle"><h2 id="dt"></h2><button id="close" class="ic" aria-label="关闭"><svg class="ico iX" aria-hidden="true"><use href="#iX"/></svg></button></div><div id="db"></div></div></dialog>
<input id="restore" type="file" accept=".json,application/json" hidden><div id="toast" role="status"></div>
<noscript>请把分镜文件保存到本地，用支持 JavaScript 的浏览器打开。</noscript>
<script type="application/json" id="qiushi-project">@@PAYLOAD@@</script>
<script>

const $=id=>document.getElementById(id),pad=n=>String(n).padStart(2,'0');
const bundle=JSON.parse($('qiushi-project').textContent),raw=bundle.project;
const esc=t=>t.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const protect=v=>Array.isArray(v)?v.map(protect):(v&&typeof v==='object'?Object.fromEntries(Object.entries(v).map(([k,x])=>[esc(k),protect(x)])):typeof v==='string'?esc(v):v);
const P=protect(raw),isB=P.mode==='B',steps=isB?['图片','视频']:['准备','拍摄'],jobName=isB?'制作清单':'拍摄清单',jobTab=isB?4:3;
const tabs=isB?['<svg class="ico iClapperboard" aria-hidden="true"><use href="#iClapperboard"/></svg> 带图分镜','<svg class="ico iBookOpen" aria-hidden="true"><use href="#iBookOpen"/></svg> 创作总览','<svg class="ico iUsers" aria-hidden="true"><use href="#iUsers"/></svg> 角色场景','<svg class="ico iWandSparkles" aria-hidden="true"><use href="#iWandSparkles"/></svg> AI 制作指导','<svg class="ico iListChecks" aria-hidden="true"><use href="#iListChecks"/></svg> 制作清单']:['<svg class="ico iClapperboard" aria-hidden="true"><use href="#iClapperboard"/></svg> 带图分镜','<svg class="ico iBookOpen" aria-hidden="true"><use href="#iBookOpen"/></svg> 项目总览','<svg class="ico iLightbulb" aria-hidden="true"><use href="#iLightbulb"/></svg> 秋拾方法依据','<svg class="ico iListChecks" aria-hidden="true"><use href="#iListChecks"/></svg> 拍摄清单'];
const pages=isB?[story,overview,catalogue,guide,checklist]:[story,overview,methods,checklist];
if(isB&&P.archive){pages.push(archive);tabs.push('<svg class="ico iBookOpen" aria-hidden="true"><use href="#iBookOpen"/></svg> 剧情档案')}
let prep=Array(P.tasks.length).fill(false);
const data=P.shots.map(s=>({...s,c:s.scene-1}));
$('edition').textContent=['秋拾脚本编导 V'+bundle.version, bundle.revision?'修订 '+bundle.revision:'', isB?'交付 B':'交付 C', raw.visual?.medium||(isB?'AI 分镜':'实拍分镜'), raw.visual?.task].filter(Boolean).join(' · ');
const colors=['#405961','#876544','#3a526f','#66526f','#915b59','#50694b','#645840'];
let clock=0,head=0;
const chapters=P.scenes.map((c,k)=>{
 const first=head,begin=clock;
 while(head<data.length && data[head].c===k)clock+=data[head++].sec;
 return {...c,begin,end:clock,first,n:head-first,cover:first,short:c.short||c.name,bridge:c.bridge||'衔接方法',how:c.how||c.cut,color:colors[k%colors.length]}
});
const assets=(P.assets||[]).map(a=>{
 const lookup={};for(let n of a.shots)lookup[data[n-1].scene]??=n;
 return {...a,pos:a.shots[0],lookup,scenes:Object.keys(lookup).map(Number)}
});
const assetFiles=isB&&Array.isArray(bundle.assetImages)?bundle.assetImages:[];
const assetFirst=assets.some((_,i)=>assetFiles[i]),badAssets=new Set();
if(assetFirst)tabs[2]='<svg class="ico iBoxes" aria-hidden="true"><use href="#iBoxes"/></svg> 资产图';
const marks=[],total=data.reduce((t,d,i)=>{marks[i]=t;return t+d.sec},0),N=data.length, rates=[1,1.25,1.5,2,.5,.75];
// Match the actual cuts. Whole-second stories retain the compact clock.
const precision = data.reduce((places,{sec})=>Math.max(places,
  [0,1,2].find(n=>Math.abs(sec*10**n-Math.round(sec*10**n))<1e-8)??3),0);
const unit=10**precision;
function time(seconds,live=false){
 const ticks=live?Math.floor(seconds*unit+1e-7):Math.round(seconds*unit);
 const suffix=precision?'.'+String(ticks%unit).padStart(precision,'0'):'';
 return pad(Math.floor(ticks/unit/60))+':'+pad(Math.floor(ticks/unit)%60)+suffix;
}
const key=bundle.key;
const group=i=>chapters[data[i].c],items=c=>data.slice(c.first,c.first+c.n);
const spot=()=>!tab&&view==='spot', featured=i=>i+1===P.featured||P.extras?.includes(i+1);
let idx=0,T=marks[idx],tab=assetFirst?2:0,view='spot',running=false,loop=false,mode='full',start=0,end=total,rate=0,raf=0,last=0,large=false,captions=false,saveable=true,messageTimer,filter=false,stats=Array(N).fill(0),allAssets=assetFirst;
let folded=[new Set(),new Set()];
const toast=msg=>{$('toast').textContent=msg;$('toast').classList.add('up');clearTimeout(messageTimer);messageTimer=setTimeout(()=>$('toast').classList.remove('up'),2400)};
// Each scene is already packaged. The same JPGs serve the main image, the
// thumbnail and both downloads. No network, clipboard or file permissions.
const packages=bundle.packages;
// Map both directions: a second file adds a ZIP entry, never a shot or more time.
const photoFiles=packages.flatMap(a=>a.parts),fileByShot=[],shotByFile=[];
data.forEach((s,i)=>{
 fileByShot.push(shotByFile.length);shotByFile.push(i);
 if(s.hasEnd)shotByFile.push(i);
});
const fileId=(i,tail)=>fileByShot[i]+(data[i].hasEnd&&tail?1:0);
const currentEnd=()=>!!data[idx].hasEnd && T>=marks[idx]+data[idx].sec/2;
const artRules=document.createElement('style');
artRules.textContent=photoFiles.map((f,i)=>'.art.a'+i+'{background-image:url("data:'+f.mime+';base64,'+f.img+'")}').join('');
document.head.appendChild(artRules);
const firstImage=new Image();
firstImage.onload=()=>document.body.classList.toggle('portrait',firstImage.naturalWidth<firstImage.naturalHeight);
firstImage.src='data:'+photoFiles[0].mime+';base64,'+photoFiles[0].img;
// Decode a bounded number of images at once. This also covers builds without Pillow.
const unreadable = new Set();
async function verifyPictures(){
 const warning=$('badframes');
 document.documentElement.dataset.frames='checking';
 let next=0;
 async function read(){
  while(next<photoFiles.length+assetFiles.length){
   const i=next++,j=i-photoFiles.length,f=j<0?photoFiles[i]:assetFiles[j],image=new Image();
   if(j>=0&&!f)continue;
   try{
    const src='data:'+f.mime+';base64,'+f.img;
    if(typeof image.decode==='function'){image.src=src;await image.decode()}
    else await new Promise((ok,no)=>{image.onload=ok;image.onerror=no;image.src=src});
    if(!image.naturalWidth||!image.naturalHeight)throw Error('empty');
   }catch{
    if(j<0)unreadable.add(shotByFile[i]);
    else{
     badAssets.add(j);
     if($('box').open&&previewIndex===j)$('box').close();
     if(tab===2&&assetFirst)updatePage();
    }
    warning.hidden=false;
    const labels=[];
    if(unreadable.size)labels.push('第 '+Array.from(unreadable).sort((a,b)=>a-b).map(i=>pad(i+1)).join('、')+' 镜图片无法读取。受影响的图片和整场下载已暂停。');
    if(badAssets.size)labels.push('资产图无法读取（'+Array.from(badAssets,j=>raw.assets[j].name).join('、')+'）。');
    warning.textContent=labels.join(' ')+'请核对原图并重新导出。';
   }
  }
 }
 await Promise.all([read(),read()]);
 document.documentElement.dataset.frames=(unreadable.size||badAssets.size)?'error':'ok';
}
function binary(text){
  const src=atob(text), bytes=new Uint8Array(src.length);
  for(let i=0;i<src.length;i++)bytes[i]=src.charCodeAt(i);
  return bytes;
}
function fileDownload(name, parts, type, label){
  const link=document.createElement('a');
  const url=URL.createObjectURL(new Blob(parts,{type}));
  link.href=url;link.download=name;link.hidden=true;
  document.body.appendChild(link);
  try {
    if(!('download' in link)){
      toast('请用系统浏览器打开这份 HTML 再下载。');return;
    }
    link.click();
    toast('已请求下载 · '+label);
  } finally {
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
  }
}
function saveShot(i,tail){
  if(unreadable.has(i))return toast('第 '+pad(i+1)+' 镜图片损坏，请先重新导出。');
  const f=photoFiles[fileId(i,tail)];
  fileDownload(f.name,[binary(f.img)],f.mime,'第 '+pad(i+1)+' 镜 · '+data[i].title+'  '+f.name.split('.').pop().toUpperCase());
}
function saveScene(k){
  if(Array.from(unreadable).some(i=>data[i].c===k))return toast('本场有无法读取的图片，请先重新导出。');
  const pack=packages[k], chunks=[];
  for(const p of pack.parts)chunks.push(binary(p.header),binary(p.img));
  chunks.push(binary(pack.tail));
  fileDownload(pack.name,chunks,'application/zip',chapters[k].name+' · '+pack.parts.length+' 张分镜图  ZIP');
}
function frameButton(i,label='下载分镜图',tail=false){
  const pair=data[i].hasEnd,role=pair?(tail?'尾帧':'首帧'):'分镜图';
  if(pair)label='下载'+role;
  const alt='下载第 '+pad(i+1)+' 镜「'+data[i].title+'」'+role+'（原图）';
  return `<button type="button" class="frame-dl" data-save-shot="${i}" data-tail="${tail?1:0}" aria-label="${alt}" title="${alt}"><svg class="ico iDownload" aria-hidden="true"><use href="#iDownload"/></svg> <span>${label}</span></button>`;
}
function packButton(k,where){
  const c=chapters[k],count=packages[k].parts.length, alt='下载第 '+pad(k+1)+' 场「'+c.name+'」全部 '+count+' 张分镜图（ZIP）';
  return `<button type="button" class="scene-dl ${where}" data-save-scene="${k}" title="${alt}" aria-label="${alt}"><svg class="ico iDownload" aria-hidden="true"><use href="#iDownload"/></svg> <span>下载本场</span><small>${count} 张</small></button>`;
}

function select(el,y){el.classList.toggle('selected',y);el.setAttribute('aria-pressed',y)}
function recenter(container,item){if(!item||container.scrollWidth<=container.clientWidth)return;const w=container.clientWidth;let l=item.getBoundingClientRect().left-container.getBoundingClientRect().left;container.scrollLeft+=l-(w-item.offsetWidth)/2}
function art(i,tail=false){return `<span class="art plate${data[i].c} a${fileId(i,tail)}" role="img" aria-label="第 ${pad(i+1)} 镜，${data[i].title}${tail?'尾帧':data[i].frameRole||''}"></span>`}
function thumbImage(i){return `<span class="smallart">${art(i)}<span class="duration">${data[i].sec}s</span>${stats[i]===3?'<span class="tick"><svg class="ico iCheck" aria-hidden="true"><use href="#iCheck"/></svg></span>':''}</span>`}
function done(i){return `<span class="quickdone">${[1,2].map(k=>{let ok=!!(stats[i]&k),label=steps[k-1];return `<button class="donebtn ${ok?'on':''}" title="第${i+1}镜 · ${ok?'取消':'标记'}${label}完成" aria-label="第${i+1}镜${label}完成" data-done="${i}" data-task="${k}" aria-pressed="${ok}">${ok?'<svg class="ico iCircleCheck" aria-hidden="true"><use href="#iCircleCheck"/></svg>':'<svg class="ico iCircle" aria-hidden="true"><use href="#iCircle"/></svg>'} ${label}</button>`}).join('')}</span>`}
function progress(first=0,n=N,list=stats){let state=list.slice(first,first+n);let im=state.filter(t=>t&1).length,vid=state.filter(t=>t&2).length,fin=state.filter(t=>t===3).length;return {im,vid,fin,pc:fin===n?100:Math.min(99.9,Math.round(500*(im+vid)/n)/10)}}
function valid(s){return s&&s.project===key&&Array.isArray(s.tasks)&&s.tasks.length===N&&Array.isArray(s.prep)&&s.prep.length===P.tasks.length&&s.prep.every(x=>typeof x==="boolean")&&s.tasks.every(n=>Number.isInteger(n)&&n>=0&&n<=3)}
try{const old=JSON.parse(localStorage.getItem(key)||'null');if(valid(old)){stats=old.tasks;prep=old.prep}}catch{saveable=false}
const packet=()=>JSON.stringify({project:key,title:raw.title,tasks:stats,prep,updated:new Date().toISOString()},null,2);
function persist(){try{localStorage.setItem(key,packet());saveable=true}catch{saveable=false;toast('浏览器未开放存储，离开前请导出进度。')}}
function count(){let p=progress();$('ring').style.setProperty('--p',p.pc+'%');$('counter').innerHTML=`${isB?"制作":"拍摄"}进度 <b>${p.pc}%</b>`;$('progress').title=`${steps[0]} ${p.im} 镜，${steps[1]} ${p.vid} 镜，进入${jobName}`}
function exportData(){let file=new Blob([packet()],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(file);a.download=`${bundle.stem}_进度_${new Date().toISOString().slice(0,19).replace(/[:T]/g,'-')}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)}
let pending=null;
async function restore(){const file=$('restore').files[0];$('restore').value='';if(!file)return;
try{if(file.size>100000)throw Error();let obj=JSON.parse(await file.text());if(!valid(obj))throw Error();pending=obj;
$('dt').textContent='恢复本片进度';$('db').innerHTML=`<p>当前进度 ${progress().pc}%，存档进度 ${progress(0,N,pending.tasks).pc}%。恢复后，存档中的勾选会替换当前记录。</p><div class="bottom"><button class="secondary" data-op="cancel">取消</button><button class="primary" data-op="accept">恢复存档</button></div>`;$('box').showModal()
}catch{toast('请选用本项目同一版本导出的进度文件。')}}
function mark(i,k){
pause();stats[i]^=k;persist();count();
if(spot()){detail();renderStrip();follow()}
else if(tab===jobTab)renderJobs(true);
let label=steps[k-1];toast(`第 ${pad(i+1)} 镜 · ${label}${(stats[i]&k)?'已完成':'已取消完成'}${saveable?'':'，请导出进度'}`)
}
function renderChapters(){
$('chapters').innerHTML=chapters.map((c,k)=>`<div class="chapter-card"><button class="chap" data-ch="${k}" aria-label="第 ${k+1} 场 ${c.name} ${time(c.begin)} 到 ${time(c.end)}" title="${c.name} · 第 ${pad(c.first+1)}–${pad(c.first+c.n)} 镜">${art(c.cover)}<span><b><i>${pad(k+1)}</i><span>${c.name}</span></b><em>${time(c.begin)}　·　${c.n} 镜</em></span></button>${packButton(k,'chapter-dl')}</div>`).join('');
$('segmentrow').innerHTML=chapters.map((c,k)=>`<span style="width:${(c.end-c.begin)*100/total}%;--color:${c.color}"><i>${pad(k+1)}</i><em>${c.short}</em></span>`).join('')
}
function highlight(){
let k=data[idx].c;
Array.from($('chapters').children).forEach((el,t)=>select(el.firstElementChild,t===k&&!(isB&&tab===2&&allAssets)));
Array.from($('segmentrow').children).forEach((el,t)=>el.classList.toggle('active',t===k));recenter($('chapters'),$('chapters').children[k])
}
function renderStrip(){
const c=group(idx);$('strip').style.setProperty('--shots',c.n);$('strip').dataset.ch=data[idx].c;
$('strip').innerHTML=items(c).map((s,l)=>{let i=c.first+l;return `<button class="thumb" aria-label="第 ${pad(i+1)} 镜，${s.title}，${s.sec}秒" data-index="${i}">${thumbImage(i)}<span class="thumbcap"><b>${pad(i+1)}</b><i>${s.title}</i>${featured(i)?'<svg class="ico iStar" aria-hidden="true"><use href="#iStar"/></svg>':''}</span></button>`}).join('')
}
function follow(){
const strip=$('strip'),c=group(idx),n=idx-c.first;
if(strip.dataset.ch!==String(data[idx].c))renderStrip();
Array.from(strip.children).forEach((x,k)=>select(x,k===n));recenter(strip,strip.children[n]);
$('here').innerHTML=`<em style="font-style:normal">${c.name}　</em><span>${pad(n+1)} / ${pad(c.n)}</span>`;
highlight()
}
function subt(){ $('cc').classList.toggle('on',captions);$('cc').setAttribute('aria-pressed',captions);$('caption').innerHTML=captions?`<span>${data[idx].sound}${isB?'':'　'+data[idx].fx}</span>`:''}
function detail(){
let d=data[idx],c=group(idx),at=d.c<chapters.length-1&&idx===c.first+c.n-1,choice=featured(idx);
$('inspector').innerHTML=`<div><div class="head"><span class="num">${pad(idx+1)}</span><h2>${d.title}</h2><span class="filmsec">${d.sec} 秒</span><span class="space"></span>${done(idx)}</div><p class="action">${d.action}</p></div>
<div class="facts"><div class="fact"><label><svg class="ico iVideo" aria-hidden="true"><use href="#iVideo"/></svg> ${isB?'运镜':'机位'}</label><div>${d.camera}</div></div>
<div class="fact"><label><svg class="ico iAudioLines" aria-hidden="true"><use href="#iAudioLines"/></svg> 声音</label><div>${d.sound}${isB?'':'　'+d.fx}</div></div>
<div class="fact"><label><svg class="ico iScissors" aria-hidden="true"><use href="#iScissors"/></svg> 剪辑</label><div>${d.cut}</div></div></div>
<div class="memo ${choice?'gold':''}"><strong>${choice?'<svg class="ico iStar" aria-hidden="true"><use href="#iStar"/></svg> 导演推荐':'<svg class="ico iLightbulb" aria-hidden="true"><use href="#iLightbulb"/></svg> 导演提示'}${d.compare?'<button class="comparebtn" data-op="parallel"><svg class="ico iColumns2" aria-hidden="true"><use href="#iColumns2"/></svg> 前后对照</button>':""}</strong>${d.tip}${at?`<button class="next-scene" data-bridge="${d.c}"><svg class="ico iBlend" aria-hidden="true"><use href="#iBlend"/></svg> 转入${chapters[d.c+1].name} <svg class="ico iChevronRight" aria-hidden="true"><use href="#iChevronRight"/></svg></button>`:''}</div>${P.notice?`<button class="notice" ${isB?'data-tab="3"':'data-op="shoot"'}>${P.notice} <svg class="ico iChevronRight" aria-hidden="true"><use href="#iChevronRight"/></svg></button>`:''}
${roleText(d)?`<button class="frame-use" data-tab="3">${roleText(d)} ${icon('ArrowUpRight')}</button>`:''}
<div class="promptactions">${isB?'<button data-copy="'+(currentEnd()?'endImage':'image')+'"><svg class="ico iCopy" aria-hidden="true"><use href="#iCopy"/></svg> 复制'+(d.hasEnd?(currentEnd()?'尾帧':'首帧'):'图片')+'提示词</button><button data-copy="video"><svg class="ico iCopy" aria-hidden="true"><use href="#iCopy"/></svg> 复制视频提示词</button>':'<button data-op="shoot"><svg class="ico iVideo" aria-hidden="true"><use href="#iVideo"/></svg> 现场拍法与替代</button><button data-op="method"><svg class="ico iBookOpen" aria-hidden="true"><use href="#iBookOpen"/></svg> 方法依据</button>'}</div>`;
}
function shootNotes(){
 pause();const d=data[idx];$('dt').textContent='第 '+pad(idx+1)+' 镜 · '+raw.shots[idx].title;
 $('db').innerHTML=fields({'镜头任务':d.task,'画面构图':d.composition,'机位与光线':d.camera,'人物动作':d.action,'同期声':d.sound,'音乐音效':d.fx,'剪辑接点':d.cut,'准备与替代':d.prep,'方法依据':d.method});$('box').showModal()
}
function show(){
$('inspector').scrollTop=0;
$('snap').innerHTML=frameRole(idx,true)+frameButton(idx,'下载分镜图',currentEnd());
if($('pack').dataset.c!==String(data[idx].c)){$('pack').dataset.c=String(data[idx].c);$('pack').innerHTML=packButton(data[idx].c,'row-dl')}
$('scene').innerHTML=art(idx,currentEnd());$('shotid').innerHTML=`<b>${pad(idx+1)}</b><i>/</i>${N}`;subt();detail();follow();$('prev').disabled=idx===0;$('next').disabled=idx===N-1
}
function windowMode(m,k=data[idx].c){
mode=m;
if(m==='part'){start=chapters[k].begin;end=chapters[k].end}
else if(m==='bridge'){start=marks[chapters[k+1].first-1];end=marks[chapters[k+1].first+1]??total}
else{start=0;end=total}
if(mode!=='part')loop=false;
$('scope').textContent={full:'全片',part:'本场',bridge:'转场'}[mode];$('scope').classList.toggle('active',m!=='full');
$('loop').classList.toggle('on',loop);$('loop').setAttribute('aria-pressed',loop);
$('loop').title=loop?'关闭循环':'循环本场';
$('endtime').textContent=time(end-start);$('seek').max=end-start;
$('splits').innerHTML=(m==='full'?chapters.map(c=>c.begin):marks).filter(t=>t>start&&t<end).map(t=>`<i style="left:${100*(t-start)/(end-start)}%"></i>`).join('');
}
function at(t){let n=0;while(n<N-1&&marks[n+1]<=t+1e-9)n++;return n}
function setTime(t,force=false){
const wasEnd=currentEnd();
T=Math.max(start,Math.min(t,end));const pos=at(Math.min(T,end-.00001));
if(pos!==idx||force||wasEnd!==currentEnd()){idx=pos;show()}
$('elapsed').style.width=(T-start)/(end-start)*100+'%';$('needle').style.left='calc('+T*100/total+'% - 1px)';
$('now').textContent=time(T-start,true);$('globaltime').textContent=time(T,true);
$('seek').value=T-start;$('whole').value=T;
}
function tick(t){
if(!running)return;
let v=T+(Math.max(0,t-last)/1000)*rates[rate];last=t;
if(v>=end&&loop)v=start+(v-start)%(end-start);
setTime(v);if(T>=end)pause();else raf=requestAnimationFrame(tick)
}
function pause(){running=false;cancelAnimationFrame(raf);$('pause').innerHTML='<svg class="ico iPlay" aria-hidden="true"><use href="#iPlay"/></svg>';$('canvas').setAttribute('aria-pressed','false')}
function play(){if(running)return;if(T>=end)setTime(start);running=true;$('canvas').setAttribute('aria-pressed','true');$('pause').innerHTML='<svg class="ico iPause" aria-hidden="true"><use href="#iPause"/></svg>';last=performance.now();raf=requestAnimationFrame(tick)}
function toggle(){running?pause():play()}
function theater(){large=!large;document.body.classList.toggle('theater',large);$('enlarge').innerHTML=large?'<svg class="ico iMinimize" aria-hidden="true"><use href="#iMinimize"/></svg>':'<svg class="ico iMaximize" aria-hidden="true"><use href="#iMaximize"/></svg>';$('enlarge').title=large?'退出放大（Esc）':'放大预演';$('enlarge').setAttribute('aria-label',$('enlarge').title);$('canvas').focus({preventScroll:true});for(const el of [document.querySelector('header'),document.querySelector('.headline'),$('chapters'),$('timeline'),$('long'),$('inspector')])el.inert=large}
function jump(n){if(n<0||n>=N)return;pause();if(mode==='bridge')windowMode('full');if(mode==='part'&&data[idx].c!==data[n].c)windowMode('part',data[n].c);setTime(marks[n],true)}
function openShot(n,tail=false){idx=+n;T=marks[idx]+(tail?data[idx].sec/2:0);windowMode('full');navigate(0,'spot')}
function run(m,k){pause();loop=false;windowMode(m,k);T=start;idx=at(T);navigate(0,'spot');play()}
function switchCh(k){
pause();allAssets=false;idx=chapters[k].first;T=marks[idx];windowMode(mode==='part'?'part':'full',k);
if(!tab&&view==='wall'){folded[0].delete(k);updatePage();$('block'+k).scrollIntoView({block:'start'})}
else updatePage();
}
function groupHead(c,k,jobs){
let p=progress(c.first,c.n);
return `<summary><span class="fold"><svg class="ico iChevronRight" aria-hidden="true"><use href="#iChevronRight"/></svg></span>${art(c.cover)}<span class="summarytag">${pad(k+1)}</span><b>${c.name}</b><span class="extra">${jobs?`<span>${steps[0]} ${p.im}/${c.n}　 ·　${steps[1]} ${p.vid}/${c.n}　</span><b>${p.pc}%</b>`:`<span>第 ${pad(c.first+1)}–${pad(c.first+c.n)} 镜　 ·　</span>${time(c.begin)} – ${time(c.end)}`}</span>${jobs?`<span class="bar"><i style="width:${p.pc}%"></i></span>`:'' }${packButton(k,'summary-dl')}</summary>`
}
function story(){
return `<div class="pagebar"><h2>全片故事板</h2><span class="subtle">${chapters.length} 场 · ${N} 镜</span><div class="space"></div><button class="secondary" data-op="expand">展开全部</button><button class="secondary" data-op="fold">收起全部</button></div>`+chapters.map((c,k)=>`<details class="sc" id="block${k}" data-c="${k}" ${folded[0].has(k)?'':'open'}>${groupHead(c,k,false)}
<div class="grid">${items(c).map((s,j)=>{let i=c.first+j;return `<article class="card pic-card">
${frameRole(i)}${frameButton(i,"下载")}<button class="openart" data-open="${i}" aria-label="打开第 ${i+1} 镜">${thumbImage(i)}</button><div class="cardbody"><div class="row"><span class="count">${pad(i+1)}</span><h3>${s.title}</h3>${featured(i)?'<svg class="ico iStar" aria-hidden="true"><use href="#iStar"/></svg>':''}<div class="space"></div><button class="link" data-open="${i}">看分镜 <svg class="ico iChevronRight" aria-hidden="true"><use href="#iChevronRight"/></svg></button></div><p>${s.action}</p></div></article>`}).join('')}</div>
${k<chapters.length-1?`<button class="direction" data-bridge="${k}"><svg class="ico iBlend" aria-hidden="true"><use href="#iBlend"/></svg> ${c.name} → ${chapters[k+1].name}　${c.cut} <span class="space"></span><svg class="ico iChevronRight" aria-hidden="true"><use href="#iChevronRight"/></svg></button>`:''}</details>`).join('')}
function fields(o){
 return '<dl class="kv">'+Object.entries(o).map(([label,text])=>`<div><dt>${label}</dt><dd>${text}</dd></div>`).join('')+'</dl>'
}
function cards(title,rows){
 return `<h2 class="groupname">${title}</h2><div class="records">${rows.map(o=>`<article class="card">${fields(o)}</article>`).join('')}</div>`
}
function taskCards(){
 return `<h2 class="groupname">${isB?'按制作顺序准备':'现场准备与拍摄顺序'}</h2><div class="records">${P.tasks.map((o,i)=>filter&&prep[i]?'':`<article class="card"><button class="secondary flag" aria-pressed="${prep[i]}" data-prep="${i}">${prep[i]?'<svg class="ico iCircleCheck" aria-hidden="true"><use href="#iCircleCheck"/></svg> 已完成':'<svg class="ico iCircle" aria-hidden="true"><use href="#iCircle"/></svg> 待完成'} · ${pad(i+1)}</button>${fields(o)}</article>`).join('')}</div>`
}
function methods(){return cards("秋拾方法依据",P.methods)}
function archive(){return cards("剧情档案",P.archive)}
function overview(){
 const delta=+(total-P.target).toFixed(4);
 return `<div class="summary"><figure>${art(Math.max(P.featured-1,0))}</figure><article><div class="eyebrow">${P.episode?P.episode+'　/　':''}${P.genre}</div><h2>${P.title}</h2><p>${P.summary}</p></article></div>
 <div class="timings">${N} 镜　·　目标 ${P.target} 秒　·　逐镜合计 ${+total.toFixed(4)} 秒　·　相差 ${Math.abs(delta)} 秒　·　${delta===0?'时长吻合':'在允许误差内'}</div>
 <div class="grid below">${chapters.map((c,n)=>`<button class="card segment" data-open="${c.first}"><span class="eyebrow">第 ${pad(n+1)} 场　·　${time(c.begin)} – ${time(c.end)}</span><h3>${c.name} · ${c.when}</h3><p>${c.idea}</p><span class="link">看这一场 <svg class="ico iArrowRight" aria-hidden="true"><use href="#iArrowRight"/></svg></span></button>`).join('')}${chapters.length>1?`<button class="card segment" data-bridge="0"><span class="eyebrow">导演笔记</span><h3>${chapters.length-1} 处转场怎么接</h3><p>${chapters[0].cut}</p><span class="link">逐组看转场 <svg class="ico iArrowRight" aria-hidden="true"><use href="#iArrowRight"/></svg></span></button>`:''}</div>`+cards('项目设定',[P.overview])+(isB?methods():'')
}
// Only independent design images belong on the asset board. Missing slots retain their prompts.
const icon=id=>`<svg class="ico i${id}" aria-hidden="true"><use href="#i${id}"/></svg>`;
const assetKinds=[
 ['人物三视图','对照正面、侧面和背面，确认五官、发型与服装。'],
 ['场景图','先看出入口、光源与固定物件，再确认人物站位。'],
 ['道具与产品','核对形状、材质，以及使用前后的变化。']
];
const kindOf=a=>['人物','角色'].includes(a.kind)?0:a.kind==='场景'?1:2;
let assetFilter=-1,previewIndex=-1;
const assetsShown=()=>assets.map((a,i)=>i).filter(i=>allAssets||assets[i].scenes.includes(data[idx].c+1));
const plateReady=i=>!!assetFiles[i]&&!badAssets.has(i);
function loadPlates(container){
 for(const node of container.querySelectorAll('img[data-plate]')){
  const f=assetFiles[+node.dataset.plate];
  if(f)node.src='data:'+f.mime+';base64,'+f.img;
 }
}
function savePlate(i){
 if(!plateReady(i))return toast('原图尚未就绪，请核对素材。');
 const f=assetFiles[i];fileDownload(f.name,[binary(f.img)],f.mime,raw.assets[i].name+' · 资产原图');
}
function plateCard(i){
 const a=assets[i],ready=plateReady(i);
 const links=a.shots.filter(n=>allAssets||data[n-1].c===data[idx].c).slice().sort((a,b)=>a-b);
 return `<article class="card plate-card">
 ${ready?`<button class="plate-visual" data-preview="${i}" aria-label="放大${a.name}"><img loading="lazy" data-plate="${i}" alt="${a.name}"><span>${icon('Maximize')}</span></button>`:`<div class="plate-missing">${icon('ScanLine')}${badAssets.has(i)?'图片无法读取':'待补独立参考图'}</div>`}
 <div class="cardbody"><div class="plate-intro"><h3>${a.name}</h3><span class="space"></span><span class="subtle">${a.kind}</span></div>
 <p>${a.info}</p><details><summary>对照要点与允许变化</summary>${fields({'对照要点':a.reference,'允许变化':a.change})}</details>
 <div class="plate-links"><span>关联镜头</span>${links.map(n=>`<button data-open="${n-1}" title="${data[n-1].title}" aria-label="进入第 ${pad(n)} 镜 ${data[n-1].title}">${pad(n)}</button>`).join('')}</div>
 <div class="atlas-actions">${ready?`<button class="secondary" data-save-asset="${i}">${icon('Download')} 下载原图</button>`:''}<button class="secondary asset-prompt" data-asset="${i}">${icon('Copy')} 查看提示词</button></div></div></article>`;
}
function look(){
 const v=P.visual;
 if(!v)return '';
 const values=[v.genre,v.medium,v.style,v.ratio,v.palette,v.light,v.referenceMode==='文字约束'?'仅文字约束':v.referenceMode].filter(Boolean);
 return values.length?'<div class="look"><strong>视觉设定</strong>'+values.map(x=>'<span>'+x+'</span>').join('')+'</div>':'';
}
function atlas(){
 const list=assetsShown(),groups=assetKinds.map((_,k)=>list.filter(i=>kindOf(assets[i])===k));
 if(assetFilter>=0&&!groups[assetFilter].length)assetFilter=-1;
 const categories=['全部','人物','场景','道具与产品'].map((title,k)=>{
  const count=k?groups[k-1].length:list.length,chosen=assetFilter===k-1;
  return count?`<button class="${chosen?'selected':''}" data-category="${k-1}" aria-pressed="${chosen}">${title}<span>${count}</span></button>`:'';
 }).join('');
 const missing=list.filter(i=>!assetFiles[i]).length;
 const body=groups.map((ids,k)=>{
  if(!ids.length||assetFilter>=0&&assetFilter!==k)return '';
  return `<section class="atlas-block"><div class="atlas-heading"><h2><span>${pad(k+1)}</span>${assetKinds[k][0]}</h2><p>${assetKinds[k][1]}</p></div><div class="grid atlas-grid">${ids.map(plateCard).join('')}</div></section>`;
 }).join('');
 return `${look()}${P.notice?`<p id="asset-notice">${P.notice}</p>`:''}${missing?`<p class="plate-caution">还有 ${missing} 项缺少独立参考图，可先查看提示词。</p>`:''}
 <div class="atlas-bar">${categories}<small>${allAssets?'全片':'第 '+pad(data[idx].c+1)+' 场'} · 点图放大，点镜号看分镜</small></div>
 ${body||'<p class="subtle">本场没有登记资产，可切换到全片查看。</p>'}
 <div class="plate-footer"><button class="secondary" data-op="toTop">回到顶部</button><button class="primary" data-tab="0">进入分镜 ${icon('ArrowRight')}</button></div>`;
}
function previewPlate(i){
 if(!plateReady(i))return;
 previewIndex=i;
 const available=assetKinds.flatMap((_,k)=>assetsShown().filter(j=>(assetFilter<0||assetFilter===k)&&kindOf(assets[j])===k&&plateReady(j)));
 const j=available.indexOf(i),n=available.length;
 $('dt').textContent=raw.assets[i].name+' · '+assetKinds[kindOf(assets[i])][0];
 $('box').classList.add('preview');
 $('db').innerHTML=`<img class="plate-full" data-plate="${i}" alt="${assets[i].name}">
 <div class="plate-controls"><div class="pivots">${n>1?`<button class="ic" aria-label="上一张资产图" data-prev-plate="${available[(j+n-1)%n]}">${icon('ChevronLeft')}</button>${j+1} / ${n}<button class="ic" aria-label="下一张资产图" data-next-plate="${available[(j+1)%n]}">${icon('ChevronRight')}</button>`:''}</div>
 <button class="secondary" data-save-asset="${i}">${icon('Download')} 下载原图</button></div>`;
 loadPlates($('db'));
 if(!$('box').open)$('box').showModal();
 $('box').scrollTop=0;
}
$('box').addEventListener('keydown',e=>{
 if(previewIndex<0||e.altKey||e.metaKey||e.ctrlKey)return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
  e.preventDefault();$('db').querySelector(e.key==='ArrowLeft'?'[data-prev-plate]':'[data-next-plate]')?.click();
 }
});
function frameRole(i,interactive=false){
 const s=data[i];
 if(!isB||!s.frameRole)return '';
 if(!s.hasEnd||!interactive)return '<span class="frame-role">'+(s.hasEnd?'首帧 / 尾帧':s.frameRole)+'</span>';
 return '<div class="frame-role two" role="group" aria-label="选择当前镜头画面">'+
  ['首帧','尾帧'].map((role,j)=>'<button data-frame-choice="'+j+'" aria-pressed="'+(currentEnd()===!!j)+'">'+role+'</button>').join('')+'</div>';
}
function roleText(d){
 if(!isB||!d.frameRole)return '';
 if(d.hasEnd)return currentEnd()?'尾帧 · 动作在这张图结束':'首帧 · 从图中状态开始';
 return d.frameRole==='首帧'?'首帧 · 从图中状态开始':d.frameRole==='尾帧'?'尾帧 · 动作在这张图结束':'关键姿态 · 另备起始画面';
}
function catalogue(){
if(assetFirst)return atlas();
const k=data[idx].c;
return `${look()}<div class="pagebar"><h2>${allAssets?'全片':group(idx).name} · 角色与素材</h2><span class="subtle">图为分镜摘图，可另复制设定提示词</span><div class="space"></div><button class="secondary" data-op="all">${allAssets?'只看本场':'查看全部素材'}</button></div><div class="grid">${assets.map((a,i)=>{if(!allAssets&&!a.scenes.includes(k+1))return '';const p=allAssets?a.pos-1:(a.lookup?.[k+1]||a.pos)-1;
return `<article class="card asset">${art(p)}<div class="cardbody"><div class="row"><h3>${a.name}</h3><span class="subtle">${a.kind} · 第 ${pad(p+1)} 镜参考</span></div><p>${a.info}</p>${fields({"允许变化":a.change,"基准图":a.reference,"使用镜号":a.shots.join("、")})}<button class="secondary" data-asset="${i}"><svg class="ico iScanLine" aria-hidden="true"><use href="#iScanLine"/></svg> 查看${['角色','人物'].includes(a.kind)?'角色三视图':a.kind+'图'}提示词</button></div></article>`}).join('')}</div>`
}
function guide(){
const d=data[idx],c=group(idx);
return `<div class="stripmini">${items(c).map((e,n)=>`<button class="${idx===c.first+n?'selected':''}" data-guide="${n+c.first}" aria-pressed="${idx===n+c.first}">${pad(n+c.first+1)}</button>`).join('')}</div>
<div class="guide"><div class="card pic-card">${frameRole(idx,true)}${frameButton(idx,'下载分镜图',currentEnd())}<button class="openart" data-zoom-frame aria-label="放大分镜图">${art(idx,currentEnd())}</button><div class="cardbody"><div class="row"><span class="count">${pad(idx+1)}</span><h3>${d.title} · ${d.sec} 秒</h3><div class="space"></div><button class="link" data-open="${idx}">回到分镜 <svg class="ico iArrowUpRight" aria-hidden="true"><use href="#iArrowUpRight"/></svg></button></div><p>${d.cut}</p><div class="memo"><strong><svg class="ico iLightbulb" aria-hidden="true"><use href="#iLightbulb"/></svg> 制作提醒</strong>${d.tip}</div>${fields({...(roleText(d)?{"图的用途":roleText(d)}:{}),...(d.frameRole==="关键姿态"&&d.pose?{"关键姿态":d.pose}:{}),"生成方式":d.approach,"参考素材":d.refs,"开始与结束":d.edge,"生成难度":d.difficulty,"风险与替代":d.risk})}</div></div><div>${[['image',d.hasEnd?'首帧图片提示词':'图片提示词'],...(d.hasEnd?[['endImage','尾帧图片提示词']]:[]),['video','视频提示词']].map(([key,name])=>`<article class="section${d.hasEnd&&key===(currentEnd()?'endImage':'image')?' current-frame':''}"><div class="secttitle"><h2>${name}</h2><button class="secondary" data-copy="${key}" aria-label="复制${name}"><svg class="ico iCopy" aria-hidden="true"><use href="#iCopy"/></svg> 复制</button></div><p>${d[key]}</p></article>`).join('')}</div></div>`
}
function checklist(){
let st=progress();
let result=`<div class="pagebar"><h2>${jobName}</h2><button class="secondary ${filter?'on':''}" aria-pressed="${filter}" data-op="filter">${filter?'<svg class="ico iListFilter" aria-hidden="true"><use href="#iListFilter"/></svg> 显示全部':'<svg class="ico iListFilter" aria-hidden="true"><use href="#iListFilter"/></svg> 仅看未完成'}</button><div class="space"></div><button class="secondary" data-op="export"><svg class="ico iDownload" aria-hidden="true"><use href="#iDownload"/></svg> 导出进度</button><button class="secondary" data-op="import"><svg class="ico iUpload" aria-hidden="true"><use href="#iUpload"/></svg> 恢复进度</button></div>
<div class="stats">${[[steps[0]+'完成',st.im],[steps[1]+'完成',st.vid],['两项均完成',st.fin]].map(([label,x])=>`<div><div class="row"><span class="subtle">${label}</span><span class="space"></span><b>${x} / ${N}</b></div><div class="bar"><i style="width:${100*x/N}%"></i></div></div>`).join('')}</div>`;
result+=chapters.map((c,k)=>{
const jobs=items(c).map((s,j)=>{let i=c.first+j;if(filter&&stats[i]===3)return '';
return `<div class="job"><button data-open="${i}" aria-label="查看第 ${i+1} 镜">${art(i)}</button><div><div class="row"><span class="count">${pad(i+1)}</span><h3>${s.title}</h3></div><p>${time(marks[i])} – ${time(marks[i]+s.sec)}　·　${s.sec} 秒</p></div>${done(i)}</div>`}).join('');
return jobs?`<details class="sc checklist" data-c="${k}" ${folded[1].has(k)?'':'open'}>${groupHead(c,k,true)}<div class="joblist">${jobs}</div></details>`:''}).join('');
if(filter&&st.fin===N)result+=`<p class="section">全部 ${N} 镜都已完成，点击「显示全部」可重新检查。</p>`;
return result+`<p class="subtle">镜头进度按每镜两项等权计算。下方各项准备单独记录。${saveable?'勾选保存在当前浏览器。换设备或移动文件前请先导出进度。':'浏览器未开放本地存储，请在关闭页面之前导出进度。'}</p>`+taskCards()}
function renderJobs(keep){let y=scrollY;$('page').innerHTML=checklist();if(keep)window.scrollTo(0,y)}
function updatePage(){
let single=spot(),onBoard=assetFirst&&tab===2;
$('asset-entry').hidden=!onBoard;
document.querySelector('.playmodes').hidden=onBoard;
if(onBoard){
 $('asset-scope').hidden=chapters.length<2;
 $('asset-scope').textContent=allAssets?'只看本场':'查看全片资产';
}
$('workspace').hidden=!single;$('page').hidden=single;
$('switcher').hidden=tab!==0;$('chapters').hidden=!(single || (isB && ((tab===2&&!(onBoard&&allAssets))||tab===3)));
select($('grid'),view==='wall');select($('detail'),view==='spot');
Array.from($('nav').children).forEach(b=>select(b,+b.dataset.tab===tab));highlight();
if(single){$('page').innerHTML='';renderStrip();setTime(T,true)}
else{$('page').innerHTML=pages[tab]();if(onBoard)loadPlates($('page'));if(isB&&tab===3)recenter($('page').querySelector('.stripmini'),$('page').querySelector('.stripmini .selected'))}
}
function navigate(n,v='spot',currentOnly=false){
pause();tab=n;view=v;allAssets=assetFirst&&tab===2&&!currentOnly;assetFilter=-1;updatePage();window.scrollTo(0,0);recenter($('nav'),$('nav').querySelector('[data-tab="'+tab+'"]'))
}
function bridge(k){
pause();const a=chapters[k],b=chapters[k+1],i=b.first;
$('dt').textContent=`${raw.scenes[k].name} → ${raw.scenes[k+1].name}`;$('box').classList.add('wide');
$('db').innerHTML=`<div class="transpair">${[i-1,i].map(n=>`<div class="pic-card">${frameButton(n,"下载",n<i&&!!data[n].hasEnd)}<button class="openart" data-open="${n}" data-tail="${n<i&&data[n].hasEnd?1:0}">${art(n,n<i&&!!data[n].hasEnd)}</button><div class="jumptext">第 ${pad(n+1)} 镜　${data[n].title} · ${data[n].sec} 秒</div></div>`).join('')}</div><h3>${a.bridge}</h3><p>${a.how}</p><div class="bottom"><div class="pivots"><button class="ic" data-bridge="${k-1}" aria-label="上一处转场" ${k===0?'disabled':''}><svg class="ico iChevronLeft" aria-hidden="true"><use href="#iChevronLeft"/></svg></button>${k+1} / ${chapters.length-1}<button class="ic" data-bridge="${k+1}" aria-label="下一处转场" ${k===chapters.length-2?'disabled':''}><svg class="ico iChevronRight" aria-hidden="true"><use href="#iChevronRight"/></svg></button></div><button class="primary" data-pair="${k}"><svg class="ico iPlay" aria-hidden="true"><use href="#iPlay"/></svg> 连播这两镜</button></div><div class="quiettext">预演只播放静帧。打开字幕键可看对白和声音提示。</div>`;
if(!$('box').open)$('box').showModal();
}

let currentPrompt='';
function modal(title,txt){
currentPrompt=txt;$('dt').textContent=title;
$('db').innerHTML=`<p class="prompttext"></p><button class="primary" data-copy="prompt"><svg class="ico iCopy" aria-hidden="true"><use href="#iCopy"/></svg> 复制提示词</button>`;
$('db').querySelector('.prompttext').textContent=txt;
$('box').showModal();
}
async function copyText(type,button){
pause();
const content=type==='prompt'?currentPrompt:raw.shots[idx][type];
let ok=false;
try{await navigator.clipboard.writeText(content);ok=true}catch{
let tmp=document.createElement('textarea');tmp.style='position:fixed;top:0;left:0;opacity:.001;font-size:16px';tmp.value=content;
($('box').open?$('db'):document.body).append(tmp);tmp.focus();tmp.select();
try{ok=document.execCommand('copy')}catch{}tmp.remove();button.focus({preventScroll:true})
}
if(ok){
if(type==='prompt')$('box').close();
toast((type==='prompt'?'':`第 ${pad(idx+1)} 镜 · ${type==='video'?'视频':type==='endImage'?'尾帧':data[idx].hasEnd?'首帧':'图片'}`)+'提示词已复制');
}else{
if(!$('box').open)modal('请手动复制提示词',content);
const r=document.createRange();r.selectNodeContents($('db').querySelector('p'));const sel=getSelection();sel.removeAllRanges();sel.addRange(r);
$('dt').textContent='已选中文字，请手动复制';
}
}


const navOrder=tabs.map((_,i)=>i);
if(assetFirst)navOrder.unshift(navOrder.splice(2,1)[0]);
$('nav').innerHTML=navOrder.map(i=>`<button data-tab="${i}">${tabs[i]}</button>`).join('');
$('restore').onchange=restore;
const ops={
toTop:()=>window.scrollTo(0,0),parallel,method:()=>navigate(2),shoot:shootNotes,export:exportData,import:()=>$('restore').click(),cancel:()=>$('box').close(),accept:()=>{if(!pending)return;stats=pending.tasks;prep=pending.prep;pending=null;persist();$('box').close();count();filter=false;renderJobs(false);toast('制作进度已恢复')},filter:()=>{filter=!filter;folded[1].clear();renderJobs(false)},expand:()=>{folded[0].clear();updatePage()},fold:()=>{folded[0]=new Set(chapters.keys());updatePage()},all:()=>{allAssets=!allAssets;assetFilter=-1;updatePage()}
};
document.addEventListener('toggle',e=>{
const t=e.target;if(!t.isConnected||!t.matches('details.sc'))return;
let f=folded[t.classList.contains('checklist')?1:0];
if(t.open)f.delete(+t.dataset.c);else f.add(+t.dataset.c)
},true);
document.addEventListener('click',e=>{
const b=e.target.closest('button');if(!b)return;
const a=b.dataset;
if(a.frameChoice!=null){
 pause();
 T=marks[idx]+(+a.frameChoice?data[idx].sec/2:0);
 if(spot())setTime(T,true);else updatePage();
 (spot()?$('snap'):$('page')).querySelector('[data-frame-choice="'+a.frameChoice+'"]')?.focus({preventScroll:true});
 return;
}
if(a.zoomFrame!=null){
 pause();
 const f=photoFiles[fileId(idx,currentEnd())];
 $('dt').textContent='第 '+pad(idx+1)+' 镜 · '+(currentEnd()?'尾帧':raw.shots[idx].frameRole||'分镜图');
 $('box').classList.add('preview');
 $('db').innerHTML='<img class="plate-full" alt="分镜原图"><div class="plate-controls">'+frameButton(idx,'下载分镜图',currentEnd())+'</div>';
 $('db').querySelector('img').src='data:'+f.mime+';base64,'+f.img;
 $('box').showModal();
 return;
}
if(a.category!=null){assetFilter=+a.category;updatePage();return}
if(a.preview!=null||a.prevPlate!=null||a.nextPlate!=null){
 previewPlate(+(a.preview??a.prevPlate??a.nextPlate));
 if(a.preview==null)$('db').querySelector(a.prevPlate!=null?'[data-prev-plate]':'[data-next-plate]')?.focus({preventScroll:true});
 return;
}
if(a.saveShot!=null||a.saveScene!=null||a.saveAsset!=null){
 e.preventDefault();e.stopPropagation();
 try{if(a.saveAsset!=null)savePlate(+a.saveAsset);else if(a.saveShot!=null)saveShot(+a.saveShot,a.tail==="1");else saveScene(+a.saveScene)}
 catch(err){console.error(err);toast("下载未能启动，请用系统浏览器打开 HTML 再试。")}return;
}
if(a.prep!=null){let i=+a.prep;prep[i]=!prep[i];persist();renderJobs(true);return} 
if(a.tab!=null)navigate(+a.tab);
else if(a.ch!=null)switchCh(+a.ch);
else if(a.view)navigate(0,a.view);
else if(a.open!=null){if($('box').open)$('box').close();openShot(a.open,a.tail==="1")}
else if(a.index!=null)jump(+a.index);
else if(a.done!=null)mark(+a.done,+a.task);
else if(a.op)ops[a.op]();
else if(a.pair!=null){$('box').close();run('bridge',+a.pair)}
else if(a.bridge!=null)bridge(+a.bridge);
else if(a.guide!=null){idx=+a.guide;T=marks[idx];windowMode('full');updatePage()}
else if(a.asset!=null){const it=assets[+a.asset];modal(raw.assets[+a.asset].name+' · '+(['角色','人物'].includes(it.kind)?'三视图':'参考图')+'提示词',raw.assets[+a.asset].prompt)}
else if(a.copy)copyText(a.copy,b);
});
$('prev').onclick=()=>jump(idx-1);$('next').onclick=()=>jump(idx+1);
$('pause').onclick=toggle;$('canvas').onclick=toggle;
$('seek').oninput=()=>{setTime(+$('seek').value+start);last=performance.now()};
const fullTime=x=>Math.min(total,Math.max(0,total*(x-$('ruler').getBoundingClientRect().left)/$('ruler').clientWidth));
function wholeTo(t){if(mode!=='full')windowMode('full');setTime(t);last=performance.now()}
$('whole').oninput=()=>wholeTo(+$('whole').value);
let pointer=false;
$('whole').addEventListener('pointerdown',e=>{pointer=true;wholeTo(fullTime(e.clientX));e.currentTarget.setPointerCapture(e.pointerId);e.preventDefault()});
$('whole').addEventListener('pointermove',e=>{const t=fullTime(e.clientX);if(pointer)wholeTo(t);if(e.pointerType!=='mouse')return;const tag=$('seeklabel');tag.hidden=false;tag.textContent=time(t)+' · 第 '+pad(at(t)+1)+' 镜';tag.style.left='clamp(55px,'+t/total*100+'%,100% - 55px)'});
$('whole').onpointerup=$('whole').onpointercancel=$('whole').onlostpointercapture=()=>pointer=false;
$('whole').onpointerleave=()=>$('seeklabel').hidden=true;
$('loop').onclick=()=>{loop=!loop;windowMode('part');setTime(T);toast(loop?'本场播完后将从场头循环':'已关闭循环，本场结束时停止')};
$('scope').onclick=()=>{loop=false;windowMode(mode==='full'?'part':'full');setTime(T);toast(mode==='part'?'播放范围切到本场':'播放范围切到全片')};
$('cc').onclick=()=>{captions=!captions;subt()};
$('enlarge').onclick=theater;
$('speed').onclick=()=>{rate=(rate+1)%rates.length;$('speed').textContent=rates[rate]+'×'};
$('close').onclick=()=>$('box').close();$('box').onclick=e=>{if(e.target===$('box'))$('box').close()};$('box').onclose=()=>{if(!$('box').open){previewIndex=-1;$('box').classList.remove('wide','preview')}};
$('replay').onclick=()=>run('full',0);$('sceneplay').onclick=()=>run('part',data[idx].c);
$('bridge').onclick=()=>bridge(Math.min(data[idx].c,chapters.length-2));$('refs').onclick=()=>isB?navigate(2,'spot',true):navigate(jobTab);
document.addEventListener('keydown',e=>{
if($('box').open||!spot()||e.altKey||e.metaKey||e.ctrlKey)return;
if(e.key==='Escape'&&large){theater();return}
if(e.target.tagName==='INPUT'&&e.code!=='Space')return;
if(e.code==='Space'&&e.target.closest('button'))return;
if(e.code==='Space'||(e.code==='Enter'&&e.target===$('canvas'))){e.preventDefault();if(!e.repeat)toggle()}
if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();jump(idx+(e.key==='ArrowLeft'?-1:1))}
});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
window.addEventListener('resize',()=>{if(spot())follow()});
let touch;
$('canvas').addEventListener('touchstart',e=>{touch=e.touches[0]},{passive:true});
$('canvas').addEventListener('touchend',e=>{if(!touch)return;let dx=e.changedTouches[0].clientX-touch.clientX,dy=e.changedTouches[0].clientY-touch.clientY;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.5){if(e.cancelable)e.preventDefault();jump(idx+(dx<0?1:-1))}touch=null},{passive:false});
$('whole').max=total;
$('progress').dataset.tab=jobTab;
document.querySelector('.clockfull').lastChild.textContent=' / '+time(total);
document.querySelector('.meta').innerHTML=[P.episode,time(total),chapters.length+' 场',N+' 镜'].filter(Boolean).join('<i></i>');
if(!isB)$('refs').innerHTML='<svg class="ico iListChecks" aria-hidden="true"><use href="#iListChecks"/></svg> 拍摄清单';
if(chapters.length===1){$('bridge').hidden=true;$('bridge').previousElementSibling.hidden=true}
document.documentElement.style.setProperty('--count',Math.min(chapters.length,5));
if(chapters.length>5)$('chapters').classList.add('many');
count();renderChapters();windowMode('full');updatePage();verifyPictures();



function parallel(){
pause();let pair=[idx,data[idx].compare-1].sort((x,y)=>x-y);
$('dt').textContent='前后对照';$('box').classList.add('wide');
$('db').innerHTML=`<div class="transpair compare">${pair.map(n=>`<div class="pic-card">${frameButton(n,"下载")}<button class="openart" data-open="${n}">${art(n)}</button><div class="jumptext">第 ${pad(n+1)} 镜 · ${time(marks[n])} · ${group(n).name}</div></div>`).join('')}</div>
<h3>${data[pair[0]].title} → ${data[pair[1]].title}</h3><p>${data[pair[0]].action}<br>${data[pair[1]].action}</p>
${data[idx].compareReason?`<p class="compare-why">${data[idx].compareReason}</p>`:''}
<div class="bottom">${pair.map(n=>`<button class="${n===idx?'secondary':'primary'}" data-open="${n}">${n===idx?'返回':'跳到'}第 ${pad(n+1)} 镜 <svg class="ico iArrowRight" aria-hidden="true"><use href="#iArrowRight"/></svg></button>`).join('')}</div>`;
$('box').showModal()
}


</script></body></html>
<!--
ISC License

Copyright (c) 2026 Lucide Icons and Contributors

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

---

The following Lucide icons are derived from the Feather project:

airplay, alert-circle, alert-octagon, alert-triangle, aperture, arrow-down-circle, arrow-down-left, arrow-down-right, arrow-down, arrow-left-circle, arrow-left, arrow-right-circle, arrow-right, arrow-up-circle, arrow-up-left, arrow-up-right, arrow-up, at-sign, calendar, cast, check, chevron-down, chevron-left, chevron-right, chevron-up, chevrons-down, chevrons-left, chevrons-right, chevrons-up, circle, clipboard, clock, code, columns, command, compass, corner-down-left, corner-down-right, corner-left-down, corner-left-up, corner-right-down, corner-right-up, corner-up-left, corner-up-right, crosshair, database, divide-circle, divide-square, dollar-sign, download, external-link, feather, frown, hash, headphones, help-circle, info, italic, key, layout, life-buoy, link-2, link, loader, lock, log-in, log-out, maximize, meh, minimize, minimize-2, minus-circle, minus-square, minus, monitor, moon, more-horizontal, more-vertical, move, music, navigation-2, navigation, octagon, pause-circle, percent, plus-circle, plus-square, plus, power, radio, rss, search, server, share, shopping-bag, sidebar, smartphone, smile, square, table-2, tablet, target, terminal, trash-2, trash, triangle, tv, type, upload, x-circle, x-octagon, x-square, x, zoom-in, zoom-out

The MIT License (MIT) (for the icons listed above)

Copyright (c) 2013-present Cole Bemis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
-->
