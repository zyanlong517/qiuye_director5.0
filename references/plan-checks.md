# V5.1 计划校验

于技能根目录执行 `python3 scripts/validate_delivery_consistency.py "计划.json"` 做计划检查。B/C 的 HTML 还要按[导出与核验](storyboard-html.md)检查实际成品并目检。计划用于创作与验收，项目数据用于构建页面，二者从同一份定稿提取，字段用途不同。用户无需准备 JSON。没有脚本能力时按同一规则逐项检查。只聊方案、局部改稿、仅求大纲时不为校验补造资料或镜头。

B 计划与项目顶层共用[视觉设定 visual](visual-checks.md)。如采用首尾双图，计划同镜另填 `end_image_prompt`，不得影响镜数和时长。

## 交付 A、B、C 的创意检查

新建分镜先按[三种拍法](creative/README.md)准备顶层 `creative`，字段和成品检查见[创意计划示例](creative/plan.md)。正式创作按现行 5.1 格式，A 也用 shots，一格一条，顺序为阅读顺序。只有明确先审文字、局部调整或能力受限没法做完整文件时，用[简段检查](creative/plan.md)核对受影响部分，不为试写强填生产计划。旧计划只读复核才可用 `--legacy-plan`，旧结果不能作为新交付验收。D 和独立 E 不提供创意字段。

## 计划字段

- 顶层用 `schema_version` 字符串 "5.1" 和 `mode` 大写代号。B/C 提供主线 `shots` 数组、`target_duration_seconds` 正数、是否精确 `exact_duration` 布尔值、已知时传入帧率 `fps`、场景 `scenes` 和 `story_anchors`。A 按同一结构提供六格或九格，不限定转折格号。逐镜核对首尾状态、机位功能与角度。
- A 在每条的 `shot_text`、`sound_text` 留存逐格说明中实际的动作和声音。B/C 对应 HTML 的 `action`、`sound` 原文，导出后和成品逐字对照，不用创作意图代替观众看到的动作。每镜有 `duration_seconds, start_state, primary_change, end_state, angle_function`。纯定格可将首尾填为同一画面，`primary_change` 记录本格新信息。需要多个独立动作时先拆。用 `visual_min_seconds` 表达动作或屏幕文字最低辨认时间。台词只写净口述字串 `dialogue_text`，优先给实读时长 `audio_min_seconds`，未实读按 `dialogue_speed_cps` 估计（默认中文每秒 4 字）。额外不重叠的反应和留白用 `reaction_seconds, pause_seconds`。一句跨镜时仅在开始镜记录全文及最后承载它的成片镜号 `dialogue_end_shot`，不要重复计时。程序按先后分配给各镜剩余秒数，同时发生的声画取较长一方，特殊重叠对白另行核听并用实际时长。
- C 实拍每镜记录 `shot_no`、`scene_no` 和实际机位 `camera`。有人物出镜时在每镜的 `character_names` 登记固定名，`state_in` 记录入画时的画侧、视线和道具状态，`state_change` 只记变化项，方便与草图实测位置比较。沿用下方场记写法，不为实拍补造生成提示词。
- 每个场景提供 `character_goal, obstacle_or_new_information, change, exit`。非人物片用主体目的和状态。对白场用 `dialogue_mode` 为 dialogue 或 mixed，加 `participants`、`dialogue_turns`（两方交流含对方的回应，若只听见一人说话，用 response_action 记录动作回应，或 deferred_response 交代中断和稍后的承接）。无对白用 silent 或 visual，写 `silent_reason`。关键场 `key_scene: true` 的 `angle_plan` 至少比较三个不同 function 的角度，其中一个用 `special_observation: true` 标识有用的特殊观察。仅把有价值的角度剪入成片。
- 每条锚点用成片原句说明铺垫和结果，无剧情片取体验的开始、变化和画面证据。需要短视频开头时设 `requires_hook: true`，`opening_options` 至少两个不同 id，`selected_opening_id` 指向选定项，含 `first_frame, first_3_5_seconds, unresolved_question, payoff_group`。
- D 用实际 `analysis_rows`（`frame_id, screenshot, visual_description, start_seconds, end_seconds`）和目标时长，可由起止时间算出逐镜秒数。E 的完整剧本每集每版独立校验，按[剧本字段](short-drama/scene-script.md)写 scenes 的实际动作、对白、回应与时间预算，另做试读。场景剧本转为 B 时走完整 B 检查。

## 把原作对到分镜

- **拆镜前。** B/C 遇到已经锁定的用户剧本或 E 定稿，`creative.source` 选“锁稿”。先在计划顶层依原稿顺序留存 `"locked_dialogue":[{"speaker":"母亲","text":"钱还我。"}]`。这只是单句格式示意，实际逐句保留所有发言，无对白填空数组。保留一份原文，不从成品反推。整句分多镜也只记一次。原剧本确实改定后，按新定稿重新登记，不为让程序通过而改原话。
- **拆镜后。** A/B/C 在 `story_anchors` 的每项写 `{"at":[2,8],"setup":"他把钱递过去","payoff":"钱还我","visual_evidence":"母亲收起笑容，伸出手"}`。数字依次指铺垫与结果的最终格号或镜号，可同镜。前两段分别摘自对应镜的 `shot_text` 或 `sound_text`，最后一段从结果镜的 `shot_text` 摘实际可见的动作或状态。声音揭底可摘听者反应。另记 `meaning` 说明原作意思。片尾的关键选择要单列，逐条与原作复读，防止画面和计划一起偏离。
- **交锋。** 同场 `action_plan` 再填 `at`，顺序是转折镜和结果镜。例，`"at":[5,6],"turn":"他主动松开铜环","result":"船尾已经离开栈桥"`。用这两镜的实际动作或声音原词，在 `goal, layout` 交代动机与位置，在各镜 `action_beat` 交代怎样借力、落点与反应。交锋前后拿什么、在哪一侧、有没有出鞘，分别看图和听声源设计。
- **锁稿核对。** 每场用含 `speaker, text` 的 `dialogue_turns`。逐镜 `sound_text` 写如 阿宁“妈，开饭了。” 或 妈妈画外音“哎。”，每句显式给出固定说话人。音效和屏幕字标明用途。原稿是 UTF-8 带角色标记的剧本时，另运行 `python3 scripts/validate_delivery_consistency.py 计划.json --script 定稿.md` 核对发言顺序、姓名、措辞。场标、动作行和单句写法见下方「从实际定稿反查」。受限或原稿格式不明确时，打开原文逐句比对，不能假称已自动核完。
- 旧计划可初筛。新的 B/C 正式制作要补齐上述记录。没有脚本工具时也按相同步骤复核。所有内部数据由工作台准备，不向用户索要表格。

## 不能改动的事实和跨场变化

先从原稿提取贯穿规则。A/B/C 有跨场关键物件或始终不变的事实时，在计划里加 `story_rules`。例如 `[{"key":"佩刀.状态","initial":"连鞘","fixed":true,"avoid":["拔刀出鞘","刀入鞘一声"]},{"key":"怀表.归属","initial":"母亲"}]`。在可见镜头的 `state_in` 登记同名键，`state_change` 写实际变化，断开或省略时用 `bridges` 写可见的交接依据。固定项不能靠过渡豁免。avoid 为可选的字面排除短语，只填肯定动作，不把解释或否定句写到生成词里。规则须来自该片，避免照抄。程序无法从原片推断遗漏的规则，最后仍要和原稿对读。

## 分镜前后对照

- **分场。** A 只做一个场景，各格可省略 `scene_no`。B/C 每镜写 `shot_no`、`scene_no`、`shot_text`、`camera` 和 `sound_text`。镜号按全片连续编号，场号从 1 按成片顺序递增，每场至少有一镜。结尾另起一场就要分配镜头。用户明确合场或删戏时同步定稿和分场，不能为消除提示自行删掉一场。
- **台词。** B/C 将每场 `dialogue_turns` 按说话次序写成含 `speaker`、`text` 的记录，兼容净台词字符串。动作回应另记。逐句核对说话人，旁白、画外、内心等标清来源。净台词从该场起句镜的 `dialogue_text` 对回 `sound_text` 原话，环境声、音效和概述不能替代。一镜多句用 `｜` 隔开净台词。例，`还给我！｜不行。` 对应“雨声中，女镖师说‘还给我！’，黑衣人说‘不行。’”。若只有 `key_dialogue`，填原句。跨镜对白按上方写明结束镜号，声音栏可在起句镜写全句并注明延续，也可将原话分写在相邻两个声音栏的末尾和开头。另行复读语气、说话人、否定词和数字，确认每句时长。
- **机位和场记。** A 纯静格可只写取景、动作和声音。A/C 有人物或承接道具时按下文用 `character_names`、`state_in`、`state_change` 记录位置与交接，换边用 `bridges` 给出对应的可见依据。涉及运动时补 `camera` 和 `camera_plan`，比较动静、路径和落点。A/B/C 有交锋均写下文的 `action_plan` 及每格或每镜的 `action_beat`。A/C 无需填写 B 的生图、视频提示词和资产表。
- **复核。** 不能运行脚本时也逐场点数，先按角色复读所有原话和回应，再看每一格或镜头的机位、前一镜的结束状态和下一镜的开始状态。缺项返回相应场次修改，按成片顺序再核一次。

## B 的编号与制作策略

每镜还要有稳定的 `uid`、成片顺序 `shot_no`、`continuity_anchor, method, character_names, image_prompt, prompt, purpose, priority, risk, fallback`。priority 取必留、可合并、可替换或可删，risk 为低、中、高。确需全部必留时在 `all_essential_reason` 给原因。

顶层 `characters` 为出镜角色数组，每项含 `name`（角色及造型固定名）与 `turnaround_prompt`（角色三视图提示词）。每镜 `character_names` 填本镜出现的造型名数组，须在角色场景登记。无人项目及空镜用空数组。计划每镜的 `image_prompt` 与 `prompt` 分别写入项目的 `image` 与 `video`，单幅图片与视频或静帧后期分开写全。具体见[生图提示词](image-prompts.md)。

先用稳定键组织各页，导出前按成片顺序生成镜号及 `references` 数组。每项如 `{"sheet":"01","uid":"phone-down","shot_no":36}`，其中 `sheet` 是[交付 B](delivery-b.md)内部页签索引。01 资产图、03 创作总览、04 AI 制作指导、05 制作清单均记录实际引用，多镜分项登记，制作指导须与带图分镜一一对应。可选的 06 剧情档案只登记本集镜号，往集另记集号和场次。例如原稿第 23 镜拆为“抱出被子”“扣下手机”，给不同 uid，若成片为 35、36 镜，扣手机的引用都应指向 36。原稿号仅作注，最后按动作回看。

## B 5.1 的资产、运镜和场记

下列数据供能执行脚本的工作台内部使用。用同一份数据生成各页并从状态推导提示词，避免逐页自由重写。没有脚本就按同样问题检查内容。原格式的 5.0 计划只能做旧版初筛和方位提醒，不能充当 5.1 验收。

- 顶层 `assets` 登记场景、道具和产品，每项有类别 `kind`、唯一固定名 `name` 和独立参考提示词 `image_prompt`。登记至少一个环境，纯色底或影棚按实际情况写，不强加道具。将计划中的角色与非角色合并成 HTML 项目的 `assets`，两类参考提示词分别取自 `turnaround_prompt` 与 `image_prompt`，都写入对应项的 `prompt`。每镜 `asset_names` 与 `character_names` 合并为 `refs` 的固定名清单，不漏物件交接镜。按固定名反查，生成每项的升序整数镜号数组 `shots`。
- `camera` 原样写入项目同镜的 `camera`。每镜 `camera_plan` 写 `move` 与 `reason`。固定、锁机、定格、静帧给出画内变化或停留理由。移动时另写 `trigger, path, pace, land`，同一动词原样写进运镜说明和视频提示词，例如「横移」。三处统一方向，分段写“先向左跟拍，停住，再向右摇”。不要将演员左行当成摄影机左移。后期裁切、变焦或移焦要区分来源。重复运镜触发复看时，由创作者重新判断节奏。
- 每镜 `scene_no` 为所用场次在 scenes 中的位置，从 1 起。遇到武戏、追逐或其他交锋，该场写 `action_scene: true` 和 `action_plan`，填 `goal, layout, turn, result, at`，转折与结果从实际镜头摘句。每个关联镜头用 `action_beat` 写本镜在攻守或反应中的作用。
- `state_in` 为一组短键值，写会影响连续性的事实，用 `固定名.属性` 作键。同一角色始终用同一键写站位、姿态或方向。新建同框或正反打计划单列「固定名.画侧」，取值为「画左」「画右」「居中」「画外」，并另记实际位置，同一物件记录归属或状态。镜内发生的变化只把变化后的键值写进 `state_change`，其余自动沿用。画外暂不写该项，再见时与上次出现比较。全空镜至少记场景光向或地标。数值用短字符串，同义状态保持同一写法。人物自身和摄影机左右分开记。手部交接、不在场等有实际含义的状态写具体词。单幅图片 `image` 默认画起幅。若确需中间或结束的单幅图，在本镜标 image_at 为 key 或 end，按对应动作阶段复核。
- 场次内按同名键匹配前次结束与本次开始。若是移动机位、调度、反打或时间省略造成的合理跳变，逐项在 `bridges` 中用对应键写清可见依据。不可用一句「合理」批量豁免。明确起止的新场次分别跟踪，跨场的同一人物、服装、道具和损坏状态还要连看复核。动作进度与文字语义、未声明的状态、观众是否看懂仍需导演判断。

下面只展示本镜新增字段。上一镜店主仍持钥匙，下一镜从顾客左手已经握牢开始。真实项目还需本页上方的逐镜字段。

```json
{
  "scene_no": 1,
  "asset_names": ["修表铺","黄铜钥匙"],
  "camera": "双人近景，随递出的手向左横移，停在两手相接处",
  "camera_plan": {"move":"横移","reason":"延后揭示顾客是否愿意收下","trigger":"店主伸手","path":"沿柜台向左","pace":"先缓后停","land":"两手相接"},
  "state_in": {"顾客.站位":"柜台外","店主.站位":"柜台内","顾客.画侧":"画左","店主.画侧":"画右","黄铜钥匙.归属":"店主右手"},
  "state_change": {"黄铜钥匙.归属":"顾客左手"}
}
```

导出前运行计划初筛。B/C 先出内部预览。初核执行 `python3 scripts/check_storyboard_html.py "成品.html" --project "项目.json" --plan "计划.json"`。核对页面、镜号、场次、推荐、时长与运镜。B 核对参考素材和逐镜提示词，C 核对现场任务、构图、同期声、音效、方法与替代方案。按[场记复核](continuity-review.md)逐图回读，记录与当前文件绑定，改动后需再次核对。只有文字或结构检查不能标记图像已通过。最后按[正式导出](storyboard-html.md)加 `--final` 生成交付件。

## 从实际定稿反查

交付 E 有完整纯文字定稿时，用 UTF-8 的 Markdown 或 TXT 执行 `python3 scripts/validate_delivery_consistency.py 计划.json --script 定稿.md`。内部核对稿保留场标（例如 1-1、第 1 场、场景 1）。每次发言单独写“角色名　台词”，动作或画面字用 ▲ 起行。逐场检查说话人、整句、先后、增删和时长，无对白场也要检查新增发言。无明确场标或自由格式净稿只有部分对照能力，需人工按场复读，检查人物、否定词、数字和新增台词。关键转折可在结果场把触发和选择的两段原词放进 `turn_evidence`，例见[场景剧本](short-drama/scene-script.md)。最终仍要试读并检查情绪与因果。

交付 B/C 可在工作区执行 `python3 scripts/review_frames.py 成品.html 新建复核目录`，打开其中的 `看片.html`，先只看画面，再点开文字和声音，复核相邻镜头。工作台也可直接按镜号打开原图。按[选方案与审定稿](final-read.md)核对成品。独立阅读使用原始委托和正文，不让计划中的“作用”替证据解围。
