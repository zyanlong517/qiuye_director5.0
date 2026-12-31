"""Structural prompt checks shared by the V5.0 B plan and workbook."""
import re


def clean(value):
    return re.sub(r"\s+", "", value).casefold() if isinstance(value, str) else ""


def usable(value):
    text = clean(value).strip("。.，,！!…—-_/ ")
    return bool(text) and not re.fullmatch(
        r"(?:无|略|不适用|待定|待补(?:充)?|待填(?:写)?|待生成|占位(?:符)?|同上|同前|参考图|"
        r"同(?:上一|前一|\d+)镜|(?:详?见|参考|参照)(?:上文|上图|草图|[a-h]?\d+|第?\d+镜)|"
        r"n/?a|todo|tbd|none|null|角色三视图生成提示词|镜头图片生成提示词)", text)


def turnaround_issue(value):
    if not usable(value):
        return "缺可复制的角色三视图生成提示词"
    directions = (r"正面|正视|正向|前视|前面|\bfront",
                  r"侧面|侧视|侧身|侧向|\bside|\bprofile",
                  r"背面|背视|背向|后视|后背|\bback|\brear")
    if not all(re.search(p, value, re.I) for p in directions):
        return "角色三视图应写全正面、侧面和背面"
    return ""


def shot_issue(image, video):
    if not usable(image):
        return "缺可复制的镜头图片生成提示词（image_prompt）"
    if not usable(video):
        return "缺视频生成提示词或静帧后期操作（prompt）"
    if clean(image) == clean(video):
        return "图片与视频提示词相同，请分别写单幅画面与动态或后期操作"
    return ""
