#!/usr/bin/env python3
"""Local editorial timing preview from a validated B/C viewer."""
import argparse
import csv
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
if __package__:
    from .storyboard_checks import ERRORS, require
    from .review_frames import read_timeline, image_ext
else:
    from storyboard_checks import ERRORS, require
    from review_frames import read_timeline, image_ext

def executable(custom):
    if custom:
        return custom
    found = shutil.which('ffmpeg')
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError, OSError):
        raise ValueError("未找到 FFmpeg。可用 --timeline 先核对时间，或用 --ffmpeg 指定本地可执行文件。")

def as_text(s):
    if s.lstrip().startswith(("=", "+", "-", "@")):
        return "'"+s
    return s

def run(cmd):
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if res.returncode:
        raise ValueError(res.stderr.decode(errors="replace")[-600:])

def render(items, args):
    width,height = {"9:16": (540,960), "16:9":(960,540), "1:1":(720,720), "4:3":(800,600), "3:4":(600,800)}[args.ratio]
    ff = [executable(args.ffmpeg), "-nostdin", "-v", "error", "-n"]
    vf = f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1"
    with TemporaryDirectory(prefix="qs_") as folder:
        tmp = Path(folder)
        clips = []
        prior = 0
        end = 0
        for num, seconds, pic, _, _ in items:
            end += seconds
            frames = round(end*args.fps) - prior
            require(frames >= 1, f"镜 {num} 不足一帧，请修改时长或帧率")
            prior += frames
            src = tmp / ("image." + image_ext(pic))
            src.write_bytes(pic)
            name = f"shot{num}.mp4"
            run(ff+["-loop","1","-framerate",str(args.fps),"-i",str(src),"-frames:v",str(frames),
                    "-an","-vf",vf,"-c:v","libx264","-threads","2","-pix_fmt","yuv420p","-preset","veryfast","-crf","22",str(tmp / name)])
            clips.append(f"file '{name}'")
        lst = tmp / "list.txt"
        lst.write_text("\n".join(clips)+"\n",encoding="ascii")
        join = ff+["-f","concat","-safe","1","-i",str(lst)]
        if args.audio:
            join += ["-i",str(args.audio),"-map","0:v:0","-map","1:a:0","-c:a","aac","-af","apad","-t",str(prior/args.fps)]
        run(join+["-c:v","copy","-movflags","+faststart",str(tmp/"preview.mp4")])
        with (tmp/"preview.mp4").open("rb") as src, args.output.open("xb") as dst:
            shutil.copyfileobj(src,dst)

def main():
    p=argparse.ArgumentParser(description="从 B/C HTML 的实际图片与秒数制作静帧预演。只使用本地素材。")
    p.add_argument("file",type=Path)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--output",type=Path,help="新建 .mp4")
    group.add_argument("--timeline",type=Path,help="仅导出 CSV 时间表，无需 FFmpeg")
    p.add_argument("--ratio",choices=["9:16","16:9","1:1","4:3","3:4"])
    p.add_argument("--fps",type=int,choices=[24,25,30],default=25)
    p.add_argument("--audio",type=Path,help="已对齐片头的本地临时声音")
    p.add_argument("--ffmpeg",help="程序路径")
    args=p.parse_args()
    try:
        target=args.timeline or args.output
        require(not target.exists(),"输出文件已存在，请换新文件名")
        items=read_timeline(args.file,split_pairs=True) if args.output else read_timeline(args.file)
        if args.timeline:
            require(target.suffix.lower()==".csv" and not args.audio, "时间表请指定 .csv，不能挂音轨")
            with target.open("x",encoding="utf-8-sig",newline="") as f:
                w=csv.writer(f)
                w.writerow(["镜号","开始秒","结束秒","时长秒","画面与动作","对白与声音"])
                t=0
                for n,d,_,visual,sound in items:
                    w.writerow([n,round(t,4),round(t+d,4),d,as_text(visual),as_text(sound)])
                    t+=d
        else:
            require(args.ratio and target.suffix.lower()==".mp4", "视频请指定 .mp4 和 --ratio 画幅")
            if args.audio:
                require(args.audio.is_file(),"找不到临时音频")
            render(items,args)
        n_shots=sum(not str(row[0]).endswith("b") for row in items)
        print(f"已输出 {target} · {n_shots} 镜 · 计划 {sum(row[1] for row in items):.2f} 秒")
    except ERRORS as e:
        p.exit(1,f"预演未完成 · {e}\n")

if __name__ == "__main__":
    main()
