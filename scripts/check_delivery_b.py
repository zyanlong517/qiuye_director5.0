#!/usr/bin/env python3
"""Read-only V5.0 full-B xlsx check. Uses Python's standard library."""
from __future__ import annotations
import argparse
import math
import posixpath
import re
from pathlib import Path
if __package__:
    from .prompt_checks import turnaround_issue, shot_issue
else:
    from prompt_checks import turnaround_issue, shot_issue
from urllib.parse import unquote
from zipfile import ZipFile, BadZipFile
from xml.etree import ElementTree as ET

TABS = ["01 带图分镜", "02 创作总览", "03 角色场景", "04 AI制作指导", "05 制作清单"]
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
BAD = (ValueError, KeyError, IndexError, TypeError, OSError, BadZipFile, ET.ParseError)

def require(test, msg):
    if not test:
        raise ValueError(msg)

def rels(z, name):
    folder, leaf = posixpath.split(name)
    path = posixpath.join(folder, "_rels", leaf + ".rels")
    if path not in z.namelist():
        return {}
    return {r.get("Id"): posixpath.normpath(posixpath.join(folder, unquote(r.get("Target")))).lstrip("/")
            for r in ET.fromstring(z.read(path)) if r.get("TargetMode") != "External"}

def text_nodes(node):
    return "".join(t.text or "" for t in node.iterfind(".//{*}t"))

def read_cells(xml, strings):
    rows = {}
    formulas = []
    for node in xml.iterfind(".//{*}sheetData/{*}row/{*}c"):
        addr = node.get("r")
        col, row = re.fullmatch(r"([A-Z]+)(\d+)", addr).groups()
        kind = node.get("t", "n")
        require(kind != "e", f"{addr} 存在计算错误")
        val = node.findtext("{*}v", "")
        formula = node.findtext("{*}f")
        if formula:
            require("#REF!" not in formula.upper(), f"{addr} 公式引用已失效")
            formulas.append(formula.replace("$", "").upper())
        if kind == "s":
            val = strings[int(val)]
        elif kind == "inlineStr":
            val = text_nodes(node)
        elif kind == "n" and val:
            val = float(val)
        if val != "" and val is not None:
            rows.setdefault(int(row), {})[col] = val
    return rows, formulas

def pictures(z, sheet, filename):
    links = rels(z, filename)
    result = {}
    for drawing in sheet.findall("{*}drawing"):
        path = links[drawing.get(RID+"id")]
        assets = rels(z, path)
        for anchor in ET.fromstring(z.read(path)):
            blip = anchor.find(".//{*}pic/{*}blipFill/{*}blip")
            if blip is None:
                continue
            point = anchor.find("{*}from")
            require(point is not None, "草图须锚定在对应分镜单元格")
            row = int(point.findtext("{*}row")) + 1
            col = int(point.findtext("{*}col"))
            if col != 1:
                continue
            require(row not in result, f"第 {row} 行有多张重叠图")
            image = assets.get(blip.get(RID+"embed"))
            require(image and image in z.namelist(), f"第 {row} 行缺少内嵌草图")
            data = z.read(image)
            require(data.startswith((b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")), f"第 {row} 行请嵌入有效的 JPG 或 PNG")
            result[row] = data
    return result

def data_rows(rows, tab):
    header = next((i for i in sorted(rows) if i <= 5 and "镜号" in str(rows[i].get("A", ""))), None)
    require(header, f"{tab} 前五行的 A 列找不到镜号表头")
    indices = [i for i in sorted(rows) if i > header and str(rows[i].get("A","")).strip()]
    require(indices and indices == list(range(header+1, header+1+len(indices))), f"{tab} 镜头行空缺或不连续")
    for num, i in enumerate(indices,1):
        require(rows[i].get("A") == num, f"{tab} A{i} 应为成片镜号 {num}（数值）")
    return indices

def check_characters(rows):
    header = next((i for i in sorted(rows) if i <= 5 and
                   rows[i].get("C") == "角色三视图生成提示词"), None)
    require(header, "03 C 列应为角色三视图生成提示词")
    require(rows[header].get("A") == "类别" and rows[header].get("B") == "固定名称",
            "03 A、B 列应为类别、固定名称")
    entries = [(i, row) for i, row in sorted(rows.items()) if i > header]
    require(entries, "03 请列出实际角色、场景或道具")
    names = set()
    for i, row in entries:
        kind = str(row.get("A", "")).strip()
        name = str(row.get("B", "")).strip()
        require(kind and name, f"03 第 {i} 行请填写类别和固定名称")
        if re.search("人物|角色|主角|配角|动物|拟人|演员|主人公|^[男女]主$|^人设$", kind):
            require(name not in names, f"03 B{i} 同一角色不同造型请用不同名称")
            names.add(name)
            issue = turnaround_issue(row.get("C"))
            require(not issue, f"03 C{i} {name} {issue}")


def inspect_workbook(path, *, timeline_only=False):
    with ZipFile(path) as z:
        names = z.namelist()
        bookfile = "xl/workbook.xml"
        root = ET.fromstring(z.read(bookfile))
        sheets = root.findall("./{*}sheets/{*}sheet")
        tabs = [s.get("name") for s in sheets]
        require(tabs in (TABS, TABS+["06 剧情档案"]), "表名或顺序不符，应为 "+" → ".join(TABS)+"，连载可末尾加 06 剧情档案")
        require(all(s.get("state","visible") == "visible" for s in sheets), "有隐藏的工作表")
        for view in root.iterfind(".//{*}workbookView"):
            require(int(view.get("activeTab", "0")) == 0 and int(view.get("firstSheet", "0")) == 0,
                    "默认活动页和首个可见标签均应是 01")
        strings = [text_nodes(v) for v in ET.fromstring(z.read("xl/sharedStrings.xml"))] if "xl/sharedStrings.xml" in names else []
        links = rels(z, bookfile)
        tables = []
        for i, meta in enumerate(sheets):
            filename = links[meta.get(RID+"id")]
            sheet = ET.fromstring(z.read(filename))
            for view in sheet.iterfind(".//{*}sheetView"):
                selected = view.get("tabSelected", "0") in {"1","true"}
                require(not (i and selected), f"请取消 {tabs[i]} 的选中状态")
                if i == 0:
                    require(view.get("topLeftCell","A1") == "A1", "01 应从左上角打开")
            if i == 0:
                images = pictures(z, sheet, filename)
                hidden = {int(r.get('r')) for r in sheet.iterfind(".//{*}sheetData/{*}row") if r.get("hidden") in {"true","1"}}
                for col in sheet.iterfind(".//{*}cols/{*}col"):
                    if int(col.get('min')) <= 2 <= int(col.get('max')):
                        require(col.get('hidden') not in {'1','true'} and float(col.get('width','1'))>0,"草图列被隐藏")
            if not timeline_only and i in (2, 3):
                for col in sheet.iterfind(".//{*}cols/{*}col"):
                    for number in ((3,) if i == 2 else (4, 5)):
                        if int(col.get("min")) <= number <= int(col.get("max")):
                            require(col.get("hidden") not in {"1","true"} and float(col.get("width","1"))>0,
                                    f"{tabs[i]} 提示词列被隐藏")
                for r in sheet.iterfind(".//{*}sheetData/{*}row"):
                    if r.get("hidden") in {"1","true"} or r.get("ht") == "0":
                        require(not any(c.find("{*}v") is not None or c.find("{*}is") is not None for c in r),
                                f"{tabs[i]} 第 {r.get('r')} 行被隐藏")
            cells, formulas = read_cells(sheet, strings)
            require(len(cells)>1, tabs[i]+" 缺少内容")
            tables.append((cells,formulas))
        shots = tables[0][0]
        guide = tables[3][0]
        rows = data_rows(shots,tabs[0])
        matching = data_rows(guide,tabs[3])
        require("时长" in str(shots[rows[0]-1].get("E","")), "01 E 列应为时长（秒）")
        header = guide[matching[0]-1]
        require("视频生成提示词" in str(header.get("E","")), "04 E 列应为视频生成提示词（仅供参考）")
        if not timeline_only:
            check_characters(tables[2][0])
            require(header.get("D") == "镜头图片生成提示词", "04 D 列应为镜头图片生成提示词")
            require([header.get(c) for c in "FGH"] == ["开始与结束","生成难度","风险与替代"],
                    "04 F、G、H 列应为开始与结束、生成难度、风险与替代")
        require(len(rows)==len(matching),"01 与 04 的镜头数量不一致")
        for view in ET.fromstring(z.read(links[sheets[0].get(RID+"id")])).iterfind(".//{*}sheetView"):
            pane = view.find("{*}pane")
            if pane is not None and pane.get("topLeftCell"):
                start = re.fullmatch(r"([A-Z]+)(\d+)", pane.get("topLeftCell"))
                require(start and start[1] in ("A","B") and int(start[2])<=rows[0], "01 已滚动到首镜以外，请返回第一张图")
        require(set(rows)==set(images), "01 镜头行和 B 列图片不一一对应，检查行号 "+str(sorted(set(rows)^set(images))))
        require(not set(rows)&hidden, "存在隐藏的镜头")
        first, last = rows[0], rows[-1]
        total_pattern = rf"SUM\('01 带图分镜'!E{first}:E{last}\)"
        require(any(re.search(total_pattern,f) for f in tables[1][1]), "02 请用 SUM 汇总 01 的全部逐镜秒数")
        timeline = []
        for n,(i,j) in enumerate(zip(rows,matching),1):
            if not timeline_only:
                issue = shot_issue(guide[j].get("D"), guide[j].get("E"))
                require(not issue, f"04 第 {n} 镜 D{j} / E{j} {issue}")
            for cells,cols,label in [(shots[i],"CDEFGH","01"),(guide[j],"BCDEFG" if timeline_only else "BCDEFGH","04")]:
                for c in cols:
                    require(str(cells.get(c,"")).strip(), f"{label} 第 {n} 镜 {c} 列为空")
            d = shots[i]['E']
            require(isinstance(d,float) and math.isfinite(d) and d>0, f"第 {n} 镜秒数无效")
            require("QS-" not in str(shots[i]["G"]), f"第 {n} 镜请给出实际剪辑点")
            timeline.append((n, d, images[i], str(shots[i]['C']), str(shots[i]['F'])))
        return timeline

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="检查交付 B 的实际 xlsx，默认只读")
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        items = inspect_workbook(args.file)
    except BAD as exc:
        parser.exit(1, f"交付 B 未通过 · {exc}\n")
    print(f"结构通过 · 01 首开 · {len(items)} 镜 / {len(items)} 图 / {sum(t[1] for t in items):.2f} 秒 · 03 三视图栏与 04 逐镜图像、视频栏已检查。请另做画面与剧情复核。")
