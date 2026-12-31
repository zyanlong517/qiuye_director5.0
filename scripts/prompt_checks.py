"""Structural prompt checks shared by the V5.1 B plan and HTML storyboard."""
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


def asset_issue(kind, value):
    """Check for usable, independent content; visual quality is reviewed separately."""
    if kind not in {"场景", "道具", "产品"}:
        return "类别限场景、道具或产品"
    if not usable(value) or re.fullmatch(
        r"(?:无[需须].*|不生成.*|随(?:场景|人物|角色|主图).*|同上.*|参[考照]上.*|"
        r"场景|道具|产品|参考图片生成提示词（可直接复制）|另见.*|已提供|见图|见附件)", clean(value)
    ) or re.fullmatch(r"[^，。；\n]+\.(?:png|jpe?g|webp)",clean(value)):
        return "缺独立可复制的%s参考图提示词" % kind
    # Reject bare names and placeholders, not short but specific visual descriptions.
    if len(clean(value)) < 8:
        return "%s提示词仅有短标签，请写出可见特征" % kind
    return ""
