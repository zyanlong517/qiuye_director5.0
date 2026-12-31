"""Inspect a few observable prompt mismatches. Never infer a pose from image bytes."""
import re
if __package__:
    from .action_guard import affirmative
else:
    from action_guard import affirmative

# Check a stated first state against the subsequent direction, leaving room for
# an explicit reversal. Disregard prohibitions and different shot roles.
_TRANSITIONS=(
    (r"披[着散]?发|披[着散]?(?:长发|头发)|头发(?:已经|已)?披散", r"(?:放下|散开|解开|松开)(?:了)?(?:头发|发髻|发辫)|把头发放下", r"扎起|盘起|束起"),
    (r"已经?坐(?:好|下|在)|坐在|坐定|落座|坐姿",r"(?:坐到|坐回|坐下|落座|入座)",r"起身|站起|起立|离座"),
    (r"门(?:扇)?(?:已|已经|完全|正)?(?:敞开|大开|全开|完全打开)",r"推开(?:房|这扇)?门|把门推开|开门",r"关上|掩上|合上|关闭"),
    (r"双?眼(?:睛)?(?:已|已经|紧紧)?(?:闭着|紧闭|闭上)",r"闭上(?:双眼|眼睛)|合上双眼",r"睁开|睁眼"),
    (r"(?:伞面|雨伞|油纸伞)(?:已|已经|完全)(?:张开|撑开)",r"撑开(?:雨|油纸)?伞",r"收伞|收起|合上"),
)
# Compare the selected instant to the rest of the *same* still prompt.
# Do not compare an end frame to an initial pose, or make assumptions from
# aspect ratio, camera placement, object colour, or a whole shot's synopsis.
_OBJECT = r"(?:短棍|木棍|棍|手机|雨伞|伞|刀鞘|剑鞘|球|钥匙|杯子|手帕|包袱|书本|锤子|瓶子|手枪|匕首|箭|笔)"
_TARGET_NOUN = r"(护心镜|镜面|锣面|铜锣|鼓面|门板|靶心|球拍|地面|墙面|墙壁|桌面|屏幕|按钮|开关|鼻尖|指尖)"
def _held(side):
    return (r"("+_OBJECT+r")(?:还|仍|刚|才|已|经|换|到|了|由|改|握|拿|抓|攥|留|停|在|他|她|的){0,6}"+side+r"手"
            r"|"+side+r"手(?:握|握住|持|手持|拿|拿着|握着|抓住|攥着|紧握)(?:一根|一个|一把|红绳|木制){0,3}("+_OBJECT+r")")


_PROP_PLACE = (
    r"("+_OBJECT+r")[还仍就握拿抓攥留停在他她的左右]{1,6}手[中里上]|(?:手握|握住|抓住|握着|攥着|拿着)(?:一根|一个|一把|红绳|木制){0,3}("+_OBJECT+r")",
    r"("+_OBJECT+r")(?:已经|还|仍|正|被|压|横|搁|躺|停|在){1,6}(?:木|长|楼|廊)?栏(?:杆)?上",
    r"("+_OBJECT+r")[已经横在倒躺落停到跌掉刚又滚至了回]{1,8}(?:地上|地面|脚边|青砖上|湿砖上|地板上|地[，。；]|地$)|("+_OBJECT+r")(?:刚|才)?从(?:木|廊|墙){0,3}栏(?:杆)?上(?:滚|落|掉|跌)下",
)
_STATES = (
    # States in one row are mutually exclusive; captured targets must agree.
    tuple(r"重心[都正已经还仍然在压落放留向移到于]{0,6}"+side+"脚" for side in ("前","后")),
    tuple(_held(side) for side in ("左","右")),
    (r"香灰(?:还|仍|保持|尚|是|呈|着){0,4}(?:直立|笔直|竖直)",
     r"香灰(?:已|还|经|仍|向下){0,4}(?:弯|成弧)",
     r"香灰(?:已|经|刚|正|在){0,4}(?:断开|断落|落地|落在)"),
    (r"(?:旗杆?|旗帜)(?:还|仍|握|拿|在|他|她|的){1,6}手[中里上]",
     r"(?:旗杆?|旗帜)(?:已|经|在|牢牢|稳稳|被){0,5}插(?:稳|好|在|进|上)|旗座上插(?:好|稳|着)"),
    (r"(?<![左右])(?:手臂|双手|两手|手)(?:还|仍|自然|都){0,3}垂(?:着|下|在)|垂着(?:双手|手臂|手)(?![中里])",
     r"(?:左|右|双|两)?拳(?:头)?(?:已|经|正|向前|全力){0,4}(?:直出|挥出|打出|击出|伸出)"),
    (r"(?:两人|两只手|双手|手掌|手指)(?:还|仍|尚)?(?:分开|未接触|没接触|没碰到|未相触|没有碰到)",
     r"(?:两人(?:的)?手|两双手|四只手|双手|手掌)(?:已|经|紧紧|相|交){0,4}(?:叠在一起|叠在两人|相握|握在一起|握住对方)"),
    (r"((?:大|前|后|屋|房|车|院|玻璃|木|铁|左|右)?门)(?:扇|已|经|完全|正|大|还|着){0,4}(?:敞开|打开|开着)",
     r"((?:大|前|后|屋|房|车|院|玻璃|木|铁|左|右)?门)(?:扇|已|经|完全|还|紧|正){0,4}(?:关闭|关严|合拢|闭着|关着|闭合)"),
    (r"(?:(?:距离|距|离开|离)"+_TARGET_NOUN+r"(?:还|仍|有|只|差|约){0,4}[半一二两三四五六七八九十几数零点0-9.]+(?:寸|指|尺|米|公分|厘米|毫米))",
     r"(?:抵|触|碰|点|撞|击|敲|顶|打|砸|贴)(?:在|上|到|中|响)(?:了)?"+_TARGET_NOUN),
    # A prop held in a hand can also rest on a rail.
    (_PROP_PLACE[0],_PROP_PLACE[2]), (_PROP_PLACE[1],_PROP_PLACE[2]),
)
_STATES = tuple(tuple(re.compile(expr) for expr in group) for group in _STATES)
_TARGET = {"镜面":"护心镜","铜锣":"锣面","短棍":"棍","木棍":"棍","雨伞":"伞"}
_CONDITIONAL = re.compile(r"(?:防止|准备|即将|马上|将要|将|等到|等|想要|尚未|不许|不要|没有|没|未|不|避免|禁止|不能|别|将会|尚未让|不可|不得)(?:让|把|画出|出现|再|看到|她|他|的|有|完全|提前|已经|已|重心|使|物件|让人看到){0,5}$")
_SKIP = re.compile(r"分屏|分格|多重曝光|双重曝光|镜中倒影|前后对比|多重残影|两个时刻|画中画")
_WHO = re.compile(r"父亲|母亲|儿子|女儿|男孩|女孩|男主|女主|男人|女人|他|她|甲|乙|丙")


def _states(text, group):
    values = {}
    for i,rule in enumerate(group):
        for match in rule.finditer(text):
            prefix=text[max(0,match.start()-22):match.start()]
            if _CONDITIONAL.search(prefix) or re.search(r"(?:另一|第二|别的)[个只枚把根柄扇张本]?[^。；，]{0,3}$",prefix) or re.match(r"之前|以前|的前一|前一刻|前夕|前的|前半秒|前一秒",text[match.end():]):
                continue
            obj=next((name for name in match.groups() if name),"")
            who=_WHO.findall(re.split(r"[。；，]",prefix)[-1])
            values.setdefault(_TARGET.get(obj,obj),{})[i]=(match.group(),who[-1] if who else "")
    return values


def _still_conflict(anchor, body):
    if _SKIP.search(body):
        return
    for group in _STATES:
        first=_states(anchor,group)
        if not first:
            continue
        rest=_states(body,group)
        for obj in first:
            if obj not in rest or len(first[obj])!=1 or len(rest[obj])!=1:
                continue
            (a,(x,left)),=first[obj].items()
            (b,(y,right)),=rest[obj].items()
            if a!=b and not (left and right and left!=right):
                return x,y


# Only compare an explicitly finished image to motion the video still asks
# to stage. The same event can legitimately reoccur after a visible reset.
_REPLAY = (
    (r"四只手叠在|两人的手叠在一起|双手(?:已经|已)?(?:包在|捧在|包住|捧住)[他她对方]+的?拳",
     r"(?:走回|走到|走近|伸出)[^。；]{0,26}(?:双手|两只手|两手|拳)[^。；]{0,16}(?:捧住|捧起|包住|叠在|包在)",r"松开|分开|分离|抽回|放开"),
    (r"(?:旗座|旗杆|旗帜|旗)上?(?:已经|已)?插(?:稳|好|在|进|上|着)",
     r"(?:将|把)?(?:红|镖|三角)?旗杆?(?:插进|插入|插到|插上)",r"拔起|拔出|拔下|取下|拔旗"),
    (r"手(?:已|经|还|正|仍)?扶(?:着|在|住)(?:车帮|车门|车把)",
     r"(?:走向|走到|走近)[^。；]{0,16}手扶上(?:车帮|车门|车把)",r"放开|松开|离开|松手"),
    (r"香灰(?:刚|已|经){0,4}(?:断开|断落|落在|落地)",r"香灰(?:在末端|从末端|终于|突然|慢慢)?(?:折断|断开|断了|掉下)",r"另|又一|重新点"),
)


def extra_prompt_issues(shot,start,end):
    image,video=shot['image'],shot['video']
    # A real location, light direction, subject relation, material or stable
    # identifying detail must survive removal of the state and the shot label.
    pose=shot.get('pose') or ''
    role=shot["frameRole"]
    anchor={"首帧":start,"尾帧":end,"关键姿态":pose}[role]
    rest=image.replace(anchor,"")
    clash=_still_conflict(anchor,rest)
    if clash:
        yield f"{role}状态「{clash[0]}」和图片正文「{clash[1]}」冲突。整幅图只画同一时刻，前后变化放入视频词"
    rest=re.sub(r"画面|拍摄|机位|静帧|单帧|镜头|特写|俯拍|仰拍|正面|侧面|全景|[远近中]景|平视|暖光|冷光|自然光|柔光|逆光|电影感|高清|写实|纯色|[0-9]+[:：][0-9]+","",rest)
    if not re.search(r"[左右侧上下内外前后旁沿角边对远近]|[木铁石布玻铜纸瓷墙窗门房台桌街路海河雨树天空影纹质雾面]|[站坐穿戴握夹扶躺挂朝靠贴叠]|[a-zA-Z]{3,}",rest) and len(re.sub(r"[^\w]","",rest))<8:
        yield "图片词需在景别、光线和瞬间状态之外补具体定位，例如主体在画面哪侧、材质或背景地标"
    tail=video.replace(start,'').replace(end,'')
    if not re.search(r"停在|停住|停顿|停留|停稳|悬停|停[了半一两三四五几0-9]|[一二两三四五六七八九十半0-9]拍|定住|切|[收落]幅|定格|余势|直到|保留|留[半一两三\d]|接[上下]|保持|落在|收尾|结束|持续|秒|帧|[0-9]s|hold|cut|settle|end",tail,re.I):
        yield "视频词还需交代动作在哪里落稳、停多久或何时接下一镜"
    if shot['frameRole']!='首帧':
        return
    swap=re.search(r"("+_OBJECT+r")从([左右])手?换到([左右])手",tail)
    if swap and swap[2]!=swap[3] and affirmative(tail,swap.group()):
        dst=swap[3]
        before=tail[:swap.start()]
        obj=_TARGET.get(swap[1],swap[1])
        if (obj in _states(anchor,(re.compile(_held(dst)),)) and
                not re.search(r"递|抛|接|交给|放下|换|松手|镜前|上一镜|回忆|倒放|重新",before)):
            yield f"首帧已由{dst}手持{obj}，视频却写「{swap.group()}」。核对换手前的握持位置"
    for initial,replay,reset in (() if clash else _REPLAY):
        result=re.search(initial,image)
        action=re.search(replay,tail)
        if (result and action and affirmative(image,result.group()) and affirmative(tail,action.group())
                and not re.search(reset+"|倒放|回忆|镜前|上一镜",tail[:action.start()])):
            yield f"首帧已写「{result.group()}」，视频又写「{action.group()}」。核对动作次序，可把完成的图标为尾帧"
            break
    for initial,replay,reset in _TRANSITIONS:
        if not re.search(initial,start+'。'+image):
            continue
        for text in (shot.get("action",""),video):
            found=next((m for m in re.finditer(replay,text) if affirmative(text[:m.end()],m.group())
                        and not re.search(reset,text[:m.start()]) and not re.search(r"镜前|上一镜|镜间|回忆|倒放|倒叙|反复",text[max(0,m.start()-14):m.start()])),None)
            if found:
                yield f"首帧已经呈现结果，后续又写「{found.group()}」。请从现有姿势接着演，或明确先发生的反向动作"
                break
