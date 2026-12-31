# V5.0 计划校验

在有 Python 3 的工作台用同一份内部数据生成计划、草图及工作簿。于技能根目录执行 `python3 scripts/validate_delivery_consistency.py "计划.json"`。这是计划检查。B 最终文件还需执行 `python3 scripts/check_delivery_b.py "成品.xlsx"` 并目检。用户无需准备 JSON。没有脚本能力时按同一规则逐项检查。只聊方案、局部改稿、仅求大纲时不为校验补造表格或镜头。

## 计划字段

- 顶层用 `schema_version` 字符串 "5.0" 和 `mode` 大写代号。B/C 提供主线 `shots` 数组、`target_duration_seconds` 正数、是否精确 `exact_duration` 布尔值、已知时传入帧率 `fps`、场景 `scenes` 和 `story_anchors`。A 需要核时可用同一结构。旧版创意表的首尾状态、机位功能与角度检查持续生效。
- 每镜有 `duration_seconds, start_state, primary_change, end_state, angle_function`。纯定格可将首尾填为同一画面，`primary_change` 记录本格新信息。需要多个独立动作时先拆。用 `visual_min_seconds` 表达动作或屏幕文字最低辨认时间。台词只写净口述字串 `dialogue_text`，优先给实读时长 `audio_min_seconds`，未实读按 `dialogue_speed_cps` 估计（默认中文每秒 4 字）。额外不重叠的反应和留白用 `reaction_seconds, pause_seconds`。一句跨镜时仅在开始镜记录全文及最后承载它的成片镜号 `dialogue_end_shot`，不要重复计时。程序按先后分配给各镜剩余秒数，同时发生的声画取较长一方，特殊重叠对白另行核听并用实际时长。
- 每个场景提供 `character_goal, obstacle_or_new_information, change, exit`。非人物片用主体目的和状态。对白场用 `dialogue_mode` 为 dialogue 或 mixed，加 `participants`、`dialogue_turns`（双方交流含对方的回应）。无对白用 silent 或 visual，写 `silent_reason`。关键场 `key_scene: true` 的 `angle_plan` 至少比较三个不同 function 的角度，其中一个用 `special_observation: true` 标识有用的特殊观察。仅把有价值的角度剪入成片。
- 每条锚点有 `setup, payoff, visual_evidence`，无剧情片改填体验的开始、变化和画面证据。需要短视频开头时设 `requires_hook: true`，`opening_options` 至少两个不同 id，`selected_opening_id` 指向选定项，含 `first_frame, first_3_5_seconds, unresolved_question, payoff_group`。
- D 用实际 `analysis_rows`（`frame_id, screenshot, visual_description, start_seconds, end_seconds`）和目标时长，可由起止时间算出逐镜秒数。E 完整场景可只传 `scenes`，对白试读和目标时长仍另核。场景剧本转为 B 时走完整 B 检查。

## B 的编号与制作策略

每镜还要有稳定的 `uid`、成片顺序 `shot_no`、`continuity_anchor, method, character_names, image_prompt, prompt, purpose, priority, risk, fallback`。priority 取必留、可合并、可替换或可删，risk 为低、中、高。确需全部必留时在 `all_essential_reason` 给原因。

顶层 `characters` 为出镜角色数组，每项含 `name`（03 B 的角色及造型名）与 `turnaround_prompt`（03 C 三视图提示词）。每镜 `character_names` 填本镜出现的造型名数组，必须能在 03 找到。无人项目用空数组，空镜也填空数组。每镜 `image_prompt` 对应 04 D 单幅图片提示词，原 `prompt` 对应 04 E 视频或静帧后期提示，两格分别完整填写。具体见[生图提示词](image-prompts.md)。

先用稳定键组织各页，再在导出前从最终排列算出镜号，生成 `references` 数组。连载的 06 可列本集引用，往集内容只保留原集号和场次，不混进当前镜号。每项如 `{"sheet":"02","uid":"phone-down","shot_no":36}`。02 的剧情、03 的资产、04 的每条指导、05 的制作批次均列实际引用。一项涉及多个镜头时拆成多个引用。04 与 01 一一对应。例，原稿 23 拆为“抱出被子”“扣下手机”，给不同 uid，若最终为 35、36 镜，所有关于扣手机的引用均须指向 36。原稿编号只能作注。最后按动作回看工作簿，不凭镜号连续就宣布内容正确。
