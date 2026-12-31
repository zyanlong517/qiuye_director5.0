#!/usr/bin/env python3
"""Build a compact, path-free routing index for the 95 internal cases."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "references" / "method-card-evidence.jsonl"
OUTPUT = ROOT / "references" / "case-routing-index.jsonl"

DISPLAY_NAME_FIXES = {
    "hmm銆倄ls.xls": "hmm.xls（原文件名编码异常）",
}

TOPIC_ALIASES = {
    "企业、工厂宣传片": ["企业", "工厂", "品牌", "广告", "TVC", "产品", "工业", "医院", "公司"],
    "城市宣传片、旅拍短片": ["城市", "旅拍", "旅行", "风光", "文旅", "街道", "探索", "空间"],
    "婚礼类": ["婚礼", "爱情", "新人", "仪式", "情感"],
    "学校毕业季、宣传片、歌颂教师类": ["校园", "学校", "毕业", "青春", "教师", "招生"],
    "政企街道、社区公益、消防公安类短片": ["政企", "社区", "公益", "乡村", "街道", "消防", "公安", "人物事迹"],
    "故事、剧情片": ["剧情", "故事", "人物", "冲突", "关系", "反转", "悬疑", "温情"],
    "日常vlog、生活记录": ["Vlog", "日常", "生活", "记录", "流程", "体验"],
    "美食类短片": ["美食", "做饭", "餐饮", "咖啡", "食物", "制作过程"],
    "运动、成长、励志类短片": ["运动", "成长", "励志", "训练", "挑战", "人物弧光"],
    "露营、小清新 情绪短片": ["露营", "治愈", "情绪", "小清新", "居家", "踏青", "氛围"],
}

PROBLEM_RULES = {
    "开场与留人": ["开头", "开场", "悬念", "吸引", "第一镜", "片头", "疑问"],
    "结构与推进": ["结构", "叙事", "推进", "铺垫", "高潮", "结尾", "重复", "章节"],
    "景别与构图": ["景别", "构图", "远景", "中景", "近景", "特写", "前景", "纵深", "俯拍", "仰拍"],
    "运镜与动作": ["运镜", "推镜", "拉镜", "摇镜", "跟镜", "手持", "动作", "移动镜头", "降格", "升格"],
    "剪辑与转场": ["剪辑", "转场", "硬切", "遮挡", "匹配", "衔接", "快切", "跳切", "蒙太奇"],
    "声音与节奏": ["声音", "音效", "音乐", "节奏", "环境声", "同期声", "旁白", "重音"],
    "情绪与关系": ["情绪", "关系", "视线", "隔阂", "温情", "压迫", "治愈", "浪漫", "紧张"],
    "产品与商业表达": ["产品", "品牌", "卖点", "企业形象", "工艺", "功能", "广告", "TVC", "商业"],
    "执行与低成本": ["手机", "低成本", "补拍", "素材", "可拍", "现场", "器材", "灯光"],
}

METHOD_RULES = {
    "QS-A01": ["地点", "人物", "动作", "交代", "定场"],
    "QS-A02": ["悬念", "疑问", "延后揭示", "未解", "开门"],
    "QS-A03": ["镜头组", "叙事任务", "结构", "段落"],
    "QS-A04": ["准备", "过程", "结果", "流程", "制作"],
    "QS-A05": ["问题", "行动", "成果", "公益", "政企"],
    "QS-A06": ["重复", "物件", "母题", "呼应", "回收"],
    "QS-A07": ["状态变化", "转折", "音乐进入", "色彩变化", "行动开始"],
    "QS-B01": ["远景", "近景", "特写", "景别"],
    "QS-B02": ["前景", "后景", "留白", "纵深", "层次"],
    "QS-B03": ["人物关系", "站位", "视线", "调度", "隔阂"],
    "QS-B04": ["人小", "环境大", "渺小", "规模", "压力"],
    "QS-B05": ["群像", "轮廓", "局部", "身份"],
    "QS-B06": ["质感", "细节", "触感", "微距"],
    "QS-B07": ["主观", "视线", "观察", "第一人称"],
    "QS-B08": ["轴线", "方向", "空间", "连续"],
    "QS-C01": ["动作连续", "动势", "方向匹配", "顺接"],
    "QS-C02": ["形状", "轮廓", "颜色", "匹配剪辑", "相似性"],
    "QS-C03": ["遮挡", "门框", "车辆", "遮挡转场"],
    "QS-C04": ["章节", "细节", "脚步", "钥匙", "拉链"],
    "QS-C05": ["情绪空镜", "画外音", "环境", "过渡"],
    "QS-D01": ["现场声", "环境声", "音乐进入", "声音建立空间"],
    "QS-D02": ["声音先入", "J-cut", "提前进入", "声源"],
    "QS-D03": ["重音", "卡点", "拟音", "动作峰值"],
    "QS-D04": ["字幕", "文字", "旁白", "身份", "数据"],
    "QS-E01": ["低成本", "替代", "手机", "现场条件"],
    "QS-E02": ["补拍", "关键动作", "素材不足", "过程"],
    "QS-E03": ["安全", "授权", "隐私", "合规"],
    "QS-E04": ["检查清单", "准备", "道具", "器材"],
    "QS-P01": ["产品进入", "使用场景", "卖点", "产品"],
    "QS-P02": ["功能", "细节", "结果", "产品"],
    "QS-P03": ["工艺", "品质", "可信", "生产"],
    "QS-P04": ["空间", "动线", "门店", "民宿", "酒店"],
    "QS-P05": ["品牌故事", "情绪", "人物关系", "产品作用"],
}


def useful_score(text: str) -> int:
    score = min(len(text), 240) // 20
    for words in PROBLEM_RULES.values():
        score += sum(3 for word in words if word.lower() in text.lower())
    if "|" in text:
        score += 3
    if 20 <= len(text) <= 260:
        score += 4
    return score


def main() -> None:
    grouped: dict[str, list[dict]] = defaultdict(list)
    with EVIDENCE.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                row = json.loads(line)
                grouped[row["case_id"]].append(row)

    records = []
    for case_id in sorted(grouped):
        rows = grouped[case_id]
        first = rows[0]
        combined = "\n".join(row.get("text", "") for row in rows)
        combined_lower = combined.lower()
        problem_scores = []
        for tag, words in PROBLEM_RULES.items():
            hits = sum(combined_lower.count(word.lower()) for word in words)
            if hits:
                problem_scores.append((hits, tag))
        problem_scores.sort(key=lambda item: (-item[0], item[1]))
        # 长拉片几乎都会偶然提到“声音、构图、剪辑”等词。只保留证据中
        # 出现强度最高的问题标签，避免每个案例被错误标成“什么都适用”。
        problem_tags = [tag for _, tag in problem_scores[:5]]
        method_scores = []
        for method, words in METHOD_RULES.items():
            matched = [word for word in words if word.lower() in combined_lower]
            if matched:
                method_scores.append((len(matched), method, matched))
        method_scores.sort(key=lambda item: (-item[0], item[1]))
        method_candidates = [method for _, method, _ in method_scores[:10]]
        matched_terms = []
        for _, _, terms in method_scores[:10]:
            matched_terms.extend(terms)
        aliases = TOPIC_ALIASES.get(first["topic"], [])
        ranked_rows = sorted(rows, key=lambda row: (-useful_score(row.get("text", "")), row.get("row", 0)))
        examples = []
        seen = set()
        for row in ranked_rows:
            text = re.sub(r"\s+", " ", row.get("text", "")).strip()
            if len(text) < 12 or text in seen:
                continue
            seen.add(text)
            examples.append({
                "sheet": row.get("sheet"),
                "row": row.get("row"),
                "text": text[:260],
            })
            if len(examples) == 8:
                break
        search_terms = []
        for item in aliases + problem_tags + matched_terms:
            if item and item not in search_terms:
                search_terms.append(item)
        records.append({
            "case_id": case_id,
            "topic": first["topic"],
            "topic_aliases": aliases,
            "source_file": DISPLAY_NAME_FIXES.get(first["source_file"], first["source_file"]),
            "source_relative": first["source_relative"],
            "evidence_rows": len(rows),
            "problem_tags": problem_tags,
            "method_candidates": method_candidates,
            "search_terms": search_terms,
            "representative_evidence": examples,
        })

    with OUTPUT.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"WROTE {len(records)} cases -> {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
