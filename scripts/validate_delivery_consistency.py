#!/usr/bin/env python3
"""Validate a structured V5.1 delivery plan before it is presented as final.

Usage:
  python3 validate_delivery_consistency.py plan.json

Run before producing final work when local execution is available. It
checks measurable delivery invariants only; visual review and creative judgment
remain required.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import math
from pathlib import Path
if __package__:
    from .story_proof import story_issues,check_locked_script
    from .action_guard import check_action,action_notes
    from .creative_checks import check_creative
    from .drama_checks import check_drama, check_performance, drama_notes
    from .continuity_checks import check_plan, movement_notes, legacy_notes, check_legacy_cuts, rehearsal_notes
    from .prompt_checks import turnaround_issue, shot_issue
else:
    from story_proof import story_issues,check_locked_script
    from action_guard import check_action,action_notes
    from creative_checks import check_creative
    from drama_checks import check_drama, check_performance, drama_notes
    from continuity_checks import check_plan, movement_notes, legacy_notes, check_legacy_cuts, rehearsal_notes
    from prompt_checks import turnaround_issue, shot_issue


def error(messages: list[str], text: str) -> None:
    messages.append(text)


def positive_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0


def text_duration_seconds(text: object, chars_per_second: float = 4.0) -> float:
    """Estimate spoken Chinese duration for initial screening only."""
    if not isinstance(text, str) or not text.strip():
        return 0.0
    count = len(re.findall(r"[\u3400-\u9fffA-Za-z0-9]", text))
    return count / max(chars_per_second, 0.1)


def has_text(value: object) -> bool:
    return bool(str(value or "").strip())


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 V5.1 分镜/拉片/短剧交付的一致性")
    parser.add_argument("plan", type=Path, help="包含目标时长、镜头或场景证据的 JSON 文件")
    parser.add_argument("--script", type=Path, help="UTF-8 剧本定稿，E 核正文和转折，B/C 核锁稿对白")
    parser.add_argument("--legacy-plan",action="store_true",help="仅回读缺少创意记录的旧计划，不作为本版验收")
    args = parser.parse_args()

    try:
        payload = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        final_text = args.script.read_text(encoding="utf-8-sig") if args.script else None
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"无法读取计划文件：{exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    if not isinstance(payload, dict):
        parser.error("计划根节点必须为对象")
    mode = payload.get("mode", "storyboard")
    if not isinstance(mode,str) or mode not in {"A","B","C","D","E","ai_storyboard","live_storyboard","analysis","short_drama","storyboard"}:
        parser.error("mode 请使用 A、B、C、D、E 或旧格式标识")
    drama = mode in {"E","short_drama"}
    analysis = mode in {"analysis","D"}
    is_b = mode in {"B","ai_storyboard"}
    creative = not (drama or analysis)
    def seconds(data,key,default=0.0):
        value = data.get(key,default)
        if (not isinstance(value,(int,float)) or isinstance(value,bool) or
                not math.isfinite(value) or value < 0):
            error(errors, f"{key} 必须是非负秒数")
            return default
        return float(value)
    version = str(payload.get("schema_version", ""))
    # Inherit prior checks by task. Unknown or omitted versions must not disable them.
    match = re.match(r"^[vV]?(\d+)\.(\d+)", version.strip())
    v = tuple(map(int,match.groups())) if match else (5,1)
    director_checks = creative and (mode in {"A","B","C","ai_storyboard","live_storyboard"} or
                                     payload.get("v42_checks") or v >= (4,2))
    full_b = is_b and v >= (5,0)
    shots = payload.get("shots", [])
    if analysis and not shots and isinstance(payload.get("analysis_rows"),list):
        shots = [{"duration_seconds": seconds(r,"end_seconds") - seconds(r,"start_seconds")}
                 for r in payload["analysis_rows"] if isinstance(r,dict)]
    if not isinstance(shots, list) or (not shots and not drama):
        error(errors, "缺少 shots：无法核对总时长和逐镜可执行性。")
        shots = []

    total = 0.0
    spans = []
    durations = []
    keys = {}
    names = set()
    if full_b:
        characters = payload.get("characters")
        if not isinstance(characters, list):
            error(errors, "资产图需要 characters 角色造型数组，无角色时使用 []")
            characters = []
        for index, role in enumerate(characters, 1):
            name = role.get("name") if isinstance(role, dict) else None
            if not isinstance(name, str) or not name.strip() or name in names:
                error(errors, f"资产图第 {index} 项缺少唯一的角色造型名称 name")
                continue
            names.add(name)
            issue = turnaround_issue(role.get("turnaround_prompt"))
            if issue:
                error(errors, f"资产图 {name} {issue}（turnaround_prompt）")
    for i,sh in enumerate(shots,1):
        if not isinstance(sh,dict):
            durations.append(0.0)
            continue
        durations.append(seconds(sh,"duration_seconds"))
        if full_b:
            if type(sh.get("shot_no")) is not int or sh["shot_no"] != i:
                error(errors, f"成片镜号应为 {i}")
            key = sh.get("uid")
            if not isinstance(key,str) or not key.strip() or key in keys:
                error(errors, f"第 {i} 镜缺少唯一的稳定 uid")
            else:
                keys[key] = i
            roles = sh.get("character_names")
            if not isinstance(roles, list):
                error(errors, f"第 {i} 镜需要 character_names 数组，无角色时使用 []")
            else:
                for name in roles:
                    if not isinstance(name, str) or name not in names:
                        error(errors, f"第 {i} 镜引用了资产图未登记的角色造型 {name}")
            issue = shot_issue(sh.get("image_prompt"), sh.get("prompt"))
            if issue:
                error(errors, f"04 第 {i} 镜 {issue}")
            for field in ("method","purpose","risk","priority","fallback"):
                if not has_text(sh.get(field)):
                    error(errors,f"第 {i} 镜缺少 {field}")
            if sh.get("risk") not in ("低","中","高"):
                error(errors,f"第 {i} 镜难度须为低、中或高")
            if sh.get("priority") not in ("必留","可合并","可替换","可删"):
                error(errors,f"第 {i} 镜缺少真实取舍")
    if full_b:
        refs = payload.get("references")
        if not isinstance(refs,list) or not refs:
            error(errors,"缺少 references，须核对各页成片镜号")
        seen = set()
        for ref in refs if isinstance(refs,list) else []:
            if (not isinstance(ref,dict) or ref.get("sheet") not in ("01","02","03","04","05","06") or
                not isinstance(ref.get("uid"),str) or ref.get("uid") not in keys or
                type(ref.get("shot_no")) is not int or keys[ref["uid"]] != ref["shot_no"]):
                error(errors, f"跨页引用与最终镜号不一致 {ref}")
                continue
            entry=(ref["sheet"],ref["uid"])
            if ref["sheet"]=="04" and entry in seen:
                error(errors, f"04 重复镜号 {ref['shot_no']}")
            seen.add(entry)
        for key,num in keys.items():
            if ("04",key) not in seen:
                error(errors,f"04 缺第 {num} 镜的制作指导")
        for tab in (("01" if any(k=="01" for k,v in seen) else "02"),"03","05"):
            if not any(pair[0]==tab for pair in seen):
                error(errors,f"{tab} 未提供成片镜号的对应关系")
        if len(shots)>1 and all(isinstance(s,dict) and s.get("priority")=="必留" for s in shots) and not has_text(payload.get("all_essential_reason")):
            error(errors,"所有镜头均为必留，请核对取舍并说明无法再删的原因")
    for position, shot in enumerate(shots, start=1):
        if not isinstance(shot, dict):
            error(errors, f"第 {position} 镜不是对象。")
            continue
        duration = shot.get("duration_seconds")
        if not positive_number(duration):
            error(errors, f"第 {position} 镜缺少有效 duration_seconds。")
            continue
        total += float(duration)
        visual_min = seconds(shot, "visual_min_seconds")
        audio_min = seconds(shot, "audio_min_seconds")
        if not audio_min and has_text(shot.get("dialogue_text")):
            cps = seconds(shot, "dialogue_speed_cps", 4.0)
            audio_min = text_duration_seconds(shot.get("dialogue_text"), cps)
        pause_min = seconds(shot, "pause_seconds")
        reaction_min = seconds(shot, "reaction_seconds")
        end = shot.get("dialogue_end_shot",position)
        if type(end) is not int or end < position or end > len(shots):
            error(errors,f"第 {position} 镜跨镜台词结束镜号无效")
            end = position
        reserve = pause_min + reaction_min
        spans.append((position,end,audio_min,reserve))
        required = max(visual_min, audio_min if end == position else 0.0) + reserve
        if required > float(duration)+1e-6:
            error(errors, f"第 {position} 镜安排 {duration:g} 秒，动作、声音和停顿至少约需 {required:.2f} 秒。请复读、延长、压短或安排跨镜。")

        if director_checks:
            for field, label in (
                ("start_state", "开始状态"),
                ("primary_change", "主要变化"),
                ("end_state", "结束状态"),
                ("angle_function", "角度功能"),
            ):
                if not has_text(shot.get(field)):
                    error(errors, f"第 {position} 镜缺少{label}（{field}）。")
            if mode in {"B", "ai_storyboard"} and not has_text(shot.get("continuity_anchor")):
                error(errors, f"第 {position} 镜缺少 AI 连续性锚点 continuity_anchor。")
            if shot.get("multiple_independent_changes") is True:
                error(errors, f"第 {position} 镜包含多个可独立剪切的变化，需按 AI 可生成性拆镜。")

    # Schedule sequential speech with independent visual pauses reserved in each shot.
    remaining = durations[:]
    for n,_,_,reserve in spans:
        remaining[n-1] = max(0,remaining[n-1] - reserve)
    for n,end,spoken,_ in spans:
        need = spoken
        for k in range(n-1,end):
            consumed = min(remaining[k],need)
            remaining[k] -= consumed
            need -= consumed
        if need > 1e-6:
            error(errors,f"第 {n} 至 {end} 镜可用对白时间还差 {need:.2f} 秒，检查跨镜延续与重复计时")
    target = payload.get("target_duration_seconds")
    if drama and not shots:
        pass
    elif positive_number(target):
        exact = bool(payload.get("exact_duration", False))
        if exact and v >= (5,0):
            fps = seconds(payload, "fps")
            limit = (0.5 / fps) if fps >= 1 else 0.0
        else:
            limit = 2.0 if exact else float(target) * 0.05
        if abs(total - float(target)) > limit + 1e-6:
            error(errors, f"逐镜合计 {total:.2f}s 与目标 {float(target):.2f}s 相差 {abs(total-float(target)):.2f}s，超出允许误差 {limit:.2f}s。")
    else:
        error(errors, "缺少有效 target_duration_seconds。")

    if mode in {"analysis", "D"}:
        rows=payload.get("analysis_rows", [])
        if not isinstance(rows,list) or not rows or len(rows)!=len(shots):
            error(errors,"拉片的逐镜证据与镜头数不一致")
        for position, row in enumerate(rows if isinstance(rows,list) else [], start=1):
            if not isinstance(row, dict):
                error(errors, f"拉片第 {position} 行不是对象。")
                continue
            for field in ("frame_id", "screenshot", "visual_description"):
                if not str(row.get(field, "")).strip():
                    error(errors, f"拉片第 {position} 行缺少 {field}。")
            start, end = row.get("start_seconds"), row.get("end_seconds")
            if not positive_number(end) or not isinstance(start, (int, float)) or isinstance(start,bool) or not math.isfinite(start) or start < 0 or end <= start:
                error(errors, f"拉片第 {position} 行的起止时间无效。")

    scenes = payload.get("scenes", [])
    if mode in {"short_drama", "E"}:
        if not isinstance(scenes, list) or not scenes:
            error(errors, "短剧交付缺少 scenes：必须先有场景剧本，才能转分镜。")

    if director_checks:
        if payload.get("requires_hook") is True:
            opening_options = payload.get("opening_options", [])
            if not isinstance(opening_options, list) or len(opening_options) < 2:
                error(errors, "需要短视频开头方案时，opening_options 至少提供 2 个可执行方案。")
            selected = payload.get("selected_opening_id")
            selected_option = None
            for option in opening_options if isinstance(opening_options, list) else []:
                if isinstance(option, dict) and option.get("id") == selected:
                    selected_option = option
                    break
            if not has_text(selected) or selected_option is None:
                error(errors, "selected_opening_id 未对应到 opening_options 中的方案。")
            else:
                for field in ("first_frame", "first_3_5_seconds", "unresolved_question", "payoff_group"):
                    if not has_text(selected_option.get(field)):
                        error(errors, f"选定开头缺少 {field}。")

        anchors = payload.get("story_anchors", [])
        if not isinstance(anchors, list) or not anchors:
            error(errors, "缺少 story_anchors：无法核对因果、人物变化和结尾承诺的画面证明。")
        for position, anchor in enumerate(anchors if isinstance(anchors, list) else [], start=1):
            if not isinstance(anchor, dict):
                error(errors, f"第 {position} 个剧情锚点不是对象。")
                continue
            for field in ("setup", "payoff", "visual_evidence"):
                if not has_text(anchor.get(field)):
                    error(errors, f"第 {position} 个剧情锚点缺少 {field}。")

        if not isinstance(scenes, list) or not scenes:
            error(errors, "V5.1 创意交付缺少 scenes：无法检查对白、变化与角度方案。")

    for position, scene in enumerate(scenes if isinstance(scenes, list) else [], start=1):
        if not isinstance(scene, dict):
            error(errors, f"第 {position} 场不是对象。")
            continue
        for field in ("character_goal", "obstacle_or_new_information", "change", "exit"):
            if not isinstance(scene.get(field), str) or not scene[field].strip():
                error(errors, f"第 {position} 场缺少 {field}。")
        if not has_text(scene.get("key_dialogue")) and not has_text(scene.get("silent_reason")) and not scene.get("dialogue_turns"):
            error(errors, f"第 {position} 场既没有 key_dialogue，也没有 silent_reason。")
        if director_checks:
            dialogue_mode = scene.get("dialogue_mode", "")
            turns = scene.get("dialogue_turns", [])
            participants = scene.get("participants", [])
            if dialogue_mode in ("dialogue", "mixed"):
                if not isinstance(turns, list) or not turns:
                    error(errors, f"第 {position} 场依靠对白推进，但缺少 dialogue_turns。")
                if (isinstance(participants, list) and len(participants) >= 2 and isinstance(turns, list) and len(turns) < 2
                    and not any(has_text(scene.get(x)) for x in ("response_action","deferred_response"))):
                    error(errors, f"第 {position} 场缺另一方的接话、动作回应或延后回应依据。")
            elif dialogue_mode in ("visual", "silent") and not has_text(scene.get("silent_reason")):
                error(errors, f"第 {position} 场为少对白/无对白场，但缺少 silent_reason。")
            if scene.get("key_scene") is True:
                angle_plan = scene.get("angle_plan", [])
                if not isinstance(angle_plan, list) or len(angle_plan) < 3:
                    error(errors, f"第 {position} 场是关键镜头组，angle_plan 至少需要 3 个有不同任务的角度。")
                else:
                    functions = {
                        str(item.get("function", "")).strip()
                        for item in angle_plan
                        if isinstance(item, dict) and str(item.get("function", "")).strip()
                    }
                    if len(functions) < 3:
                        error(errors, f"第 {position} 场的 angle_plan 角度任务重复，至少需要 3 种不同功能。")
                    if not any(isinstance(item, dict) and item.get("special_observation") is True for item in angle_plan):
                        error(errors, f"第 {position} 场缺少有叙事作用的特殊观察角度。")

    if drama:
        check_drama(payload, errors)
        check_performance(payload, final_text, errors)
        for note in drama_notes(payload, final_text):
            print("试读提醒 ·", note)
        if args.script and not errors:
            print("已核计划台词与所填转折摘句在定稿中的文字次序，人物动机和演出时长仍要试读。")
    elif args.script and mode in {"B","C","ai_storyboard","live_storyboard"}:
        if not errors:
            check_locked_script(payload,final_text,errors)
            if not errors:
                print("已对照原剧本中识别出的发言和锁定记录。未标注的台词、角色动作和结局仍须逐场复读。")
    elif args.script:
        error(errors,"--script 用于交付 E 或 B/C 的文字定稿")
    if creative:
        if args.legacy_plan and "creative" in payload:
            error(errors,"已有创意记录，不能使用 --legacy-plan 略过核对")
        if "creative" in payload or (v >= (5,1) and not args.legacy_plan):
            errors.extend(check_creative(payload,full=True))
        else:
            print("旧计划兼容检查，未做本次创意验收，不可用作新版交付。")
    if creative and v >= (5,1) and (is_b or not args.legacy_plan):
        check_plan(payload, errors, legacy=args.legacy_plan)
        if not args.legacy_plan and not errors:
            errors.extend(story_issues(payload))
            check_action(payload,errors)
            for notice in action_notes(payload):
                print("动作复看 ·",notice)
        for notice in rehearsal_notes(payload):
            print("排演提醒 ·",notice)
        for notice in movement_notes(shots):
            print("运镜复看 ·",notice)
    if is_b and v < (5,1):
        print("旧版计划仅按原字段初筛，未检查 5.1 资产和结构化场记。")
        for notice in dict.fromkeys([*legacy_notes(shots),*check_legacy_cuts(shots)]):
            print("请复看 ·",notice)
    if errors:
        print("交付校验未通过：")
        for item in errors:
            print(f"- {item}")
        return 1
    if creative and "creative" in payload:
        print("已核对创意短样与计划摘句，仍需按最终格号或镜号核查实际成品。")
    suffix = "，已核对计划字段，仍需检查实际画面和接点" if director_checks else ""
    note = f"，逐镜合计={total:.2f}s" if shots else "，已检查场次、回应及提供的时长预算，须逐场试读复核"
    print(f"计划初筛通过：模式={mode}{note}{suffix}。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
