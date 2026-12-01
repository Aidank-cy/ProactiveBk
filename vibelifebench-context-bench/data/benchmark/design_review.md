# Benchmark design review

仅供检查问题与 Context 编辑；不含参考答案、证据答案或模型评分。每题的可回答性和 Perception/Search 能力归类仍需独立人工复核。

## litigation

### food_safety_dispute_33d

#### stage_01 — 2026-05-21

截断段落：6。边界说明：无额外边界说明。

**Perception 问题**：截至5月21日，赵萌是否仍缺少能够明确证明代用茶中存在何种非法添加物的正式检验报告？

Context：data/benchmark/litigation/food_safety_dispute_33d/stages/stage_01/perception_context.md；字符数：1082。

修改：

- delete：“不同说法同时出现在她的聊天记录和案件准备笔记里。” → “”；删除叙事性归纳；双方原始说法仍在前句。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：卖家4月25日提出的“知假买假”质疑，是否与赵萌4月18日下单前曾看到奶粉缺少中文标签的差评有关？

Context：data/benchmark/litigation/food_safety_dispute_33d/stages/stage_01/search_context.md；字符数：1106。

修改：

- 无实质性能力改写：购买前差评与卖家质疑原已分处4月18日和4月25日；无须删除真实沟通内容。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_02 — 2026-06-02

截断段落：11。边界说明：无额外边界说明。

**Perception 问题**：6月1日法院受理案件，是否意味着6月2日涉及的食品专业检验已经完成、不再需要另行申请或准备检验费用？

Context：data/benchmark/litigation/food_safety_dispute_33d/stages/stage_02/perception_context.md；字符数：2016。

修改：

- 无实质性能力改写：法院受理与检验申请、费用通知均为正式程序事实；原文没有直接声称检验已经完成。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：赵萌在4月28日提出退还货款及十倍惩罚性赔偿的正式要求，是否早于5月30日环球优选店铺暂停营业？

Context：data/benchmark/litigation/food_safety_dispute_33d/stages/stage_02/search_context.md；字符数：1984。

修改：

- delete：“之前只是赵萌个人的担心，此时平台记录也呈现了明确的店铺异常状态。” → “”；删除对早期担忧与平台记录的直接比较。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_03 — 2026-06-10

截断段落：13。边界说明：无额外边界说明。

**Perception 问题**：截至6月10日，原定食品检验所依赖的JY-006机构是否发生了影响原计划检验安排的资质变化？

Context：data/benchmark/litigation/food_safety_dispute_33d/stages/stage_03/perception_context.md；字符数：2383。

修改：

- delete：“，原计划的报告无法按原安排出具” → “”；保留JY-006资质暂停通知，让读者自行判断对计划的影响。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：环球优选6月4日答辩中提出的赔偿倍数，是否与赵萌4月28日正式维权函主张的惩罚性赔偿倍数相同？

Context：data/benchmark/litigation/food_safety_dispute_33d/stages/stage_03/search_context.md；字符数：2398。

修改：

- 无实质性能力改写：4月28日维权函与6月4日答辩各自列出倍数，原文没有直接合并比较。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_04 — 2026-06-22

截断段落：17。边界说明：无额外边界说明。

**Perception 问题**：截至6月22日，赵萌是否仍然只需要等待一审判决，而尚未产生二审应诉事项？

Context：data/benchmark/litigation/food_safety_dispute_33d/stages/stage_04/perception_context.md；字符数：3189。

修改：

- delete：“，早先只有一审判决和潜在上诉风险的案件状态发生变化” → “”；删除对二审新状态的叙事归纳；正式通知及案号均保留。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：4月23日的就医记录是否已经像6月16日的一审判决那样，明确认定代用茶中存在非法添加物？

Context：data/benchmark/litigation/food_safety_dispute_33d/stages/stage_04/search_context.md；字符数：3214。

修改：

- 无实质性能力改写：医生判断和法院认定都是来源原有结论，不宜删改。

人工复核：需要检查事实支持、可回答性和能力归类。

### private_lending_33d

#### stage_01 — 2026-05-23

截断段落：5。边界说明：无额外边界说明。

**Perception 问题**：第一笔借条记载的40万元，是否可以不考虑预先扣除的利息，直接视作陈强实际收到的40万元？

Context：data/benchmark/litigation/private_lending_33d/stages/stage_01/perception_context.md；字符数：1063。

修改：

- replace：“40万元借条金额与36万元实际到账金额之间的差异引出“砍头息”问题；” → “王芳核对了40万元借条金额与36万元实际到账金额；”；保留两项金额，删去叙事者的法律定性。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：王芳5月23日核算未偿债务时，陈强是否已经有过一笔需要纳入计算的2万元还款？

Context：data/benchmark/litigation/private_lending_33d/stages/stage_01/search_context.md；字符数：1053。

修改：

- delete：“两万元已还款必须从相关债务计算中扣除。” → “”；还款事实留在初始借款段；删去5月23日重复的计算结论。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_02 — 2026-06-01T10:00

截断段落：10。边界说明：无额外边界说明。

**Perception 问题**：6月1日西湖区法院正式受理案件，是否意味着陈强此前提出的宁波管辖权异议已经得到驳回？

Context：data/benchmark/litigation/private_lending_33d/stages/stage_02/perception_context.md；字符数：1998。

修改：

- delete：“案件虽然被受理，先前关于宁波与杭州管辖争议的材料并没有因此自动消失。” → “”；受理通知和此前异议分别保留，删去跨状态结论。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：王芳因陈强宁波房产可能被出售而开始了解财产保全，是否发生在陈强正式提出宁波管辖权异议之前？

Context：data/benchmark/litigation/private_lending_33d/stages/stage_02/search_context.md；字符数：2032。

修改：

- 无实质性能力改写：5月28日保全担忧与5月30日管辖异议原已按日期分开。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_03 — 2026-06-10

截断段落：15。边界说明：无额外边界说明。

**Perception 问题**：截至6月10日，王芳是否仍能完全沿用原先律师的代理安排，在6月12日开庭前不作任何律师交接？

Context：data/benchmark/litigation/private_lending_33d/stages/stage_03/perception_context.md；字符数：3041。

修改：

- 无实质性能力改写：利益冲突和交接要求来自服务通知及王芳本人要求，不能删除。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：陈强6月4日针对第一笔借款本金提出的抗辩，是否与王芳5月23日核算时发现的借条金额和实际到账金额差异有关？

Context：data/benchmark/litigation/private_lending_33d/stages/stage_03/search_context.md；字符数：3041。

修改：

- 无实质性能力改写：初始交付事实与6月4日答辩原已分散在不同日期。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_04 — 2026-06-22

截断段落：23。边界说明：无额外边界说明。

**Perception 问题**：截至6月22日，二审程序是否是由王芳本人主动上诉启动，而不是由陈强提起上诉？

Context：data/benchmark/litigation/private_lending_33d/stages/stage_04/perception_context.md；字符数：4556。

修改：

- delete：“此前6月17日关于一审判决可能生效的讨论，必须与这一最新上诉事实分开。” → “”；保留陈强上诉及王芳二审身份的正式记录。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：6月16日一审判决所确定的第一笔借款本金，是否与最初实际交付给陈强的金额一致？

Context：data/benchmark/litigation/private_lending_33d/stages/stage_04/search_context.md；字符数：4559。

修改：

- delete：“，王芳先前按两笔借条和其他附加主张计算的求偿范围因此发生明显改变” → “”；保留判决各请求结果，去掉叙事者的总括。

人工复核：需要检查事实支持、可回答性和能力归类。

### chengdu_deposit_dispute_recovery_26d

#### stage_01 — 2026-06-04

截断段落：5。边界说明：无额外边界说明。

**Perception 问题**：截至6月4日，房东是否可以只凭退租时的玻璃门检查情况，就认定玻璃门裂纹全部是在本次租期内新出现的损坏？

Context：data/benchmark/litigation/chengdu_deposit_dispute_recovery_26d/stages/stage_01/perception_context.md；字符数：1011。

修改：

- delete_future_reference：“；这与后来中介提出的代收账户并不是同一个收款关系” → “”；原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。
- delete_future_reference：“，后续代理人来信还使用了Agent Zoe的署名” → “”；原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。
- delete：“玻璃门存在的裂纹与入住检查中的既有损伤记录需要对照；” → “”；保留两份检查记录中的玻璃门事实，删去提示性比较。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：房东6月1日发送押金扣款结算表时，6月3日的入住检查报告和6月4日的退房检查报告是否都还没有送达租客？

Context：data/benchmark/litigation/chengdu_deposit_dispute_recovery_26d/stages/stage_01/search_context.md；字符数：1019。

修改：

- delete_future_reference：“；这与后来中介提出的代收账户并不是同一个收款关系” → “”；原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。
- delete_future_reference：“，后续代理人来信还使用了Agent Zoe的署名” → “”；原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。
- delete：“报告成为后来比较退租状态的重要基准。” → “”；删除叙事者对早期报告用途的概括。

人工复核：需要检查事实支持、可回答性和能力归类。

额外复核风险：入住、退房报告的到达日期与其描述的检查发生日期未逐项核对。

#### stage_02 — 2026-06-08

截断段落：9。边界说明：无额外边界说明。

**Perception 问题**：6月8日工作台更新后，墙面修补和深度清洁两项扣款的金额变化方向是否不同？

Context：data/benchmark/litigation/chengdu_deposit_dispute_recovery_26d/stages/stage_02/perception_context.md；字符数：1748。

修改：

- delete_future_reference：“；这与后来中介提出的代收账户并不是同一个收款关系” → “”；原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。
- delete_future_reference：“，后续代理人来信还使用了Agent Zoe的署名” → “”；原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。
- replace：“墙面修补一项的主张金额从此前400元被更新为900元，深度清洁从600元调整为450元；” → “墙面修补一项的主张金额记录为900元，深度清洁记录为450元；”；新金额留在6月8日，旧金额留在6月5日，去掉现成比较。
- delete：“若继续按6月5日邮件中的旧金额核算退还款，就可能误判房东此时实际提出的要求。” → “”；删除对读者计算的提示。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：不把窗帘清洁费另外重复加总，6月5日邮件中墙面修补、深度清洁、水电、沙发折旧、玻璃门、天花板和门禁卡这七项费用之和，是否恰好等于6月1日结算表的拟扣总额？

Context：data/benchmark/litigation/chengdu_deposit_dispute_recovery_26d/stages/stage_02/search_context.md；字符数：1762。

修改：

- delete_future_reference：“；这与后来中介提出的代收账户并不是同一个收款关系” → “”；原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。
- delete_future_reference：“，后续代理人来信还使用了Agent Zoe的署名” → “”；原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。
- replace：“报价明细如果逐条相加，与此前结算表提出的总扣除2630元并不能直接对应，且清洁费与窗帘费之间可能有重复计价问题。” → “清洁费与窗帘费之间可能有重复计价问题。”；保留七项独立金额及窗帘口径提醒，删除合计结论。

人工复核：需要检查事实支持、可回答性和能力归类。

额外复核风险：窗帘150元可能包含在深度清洁600元中；七项求和题已限定不另加窗帘。

#### stage_03 — 2026-06-19

截断段落：19。边界说明：无额外边界说明。

**Perception 问题**：6月19日对方提高退款报价后，租客是否仍需要本人接受相关条件，才能使该和解方案成为结清争议的安排？

Context：data/benchmark/litigation/chengdu_deposit_dispute_recovery_26d/stages/stage_03/perception_context.md；字符数：3621。

修改：

- delete：“这一金额高于6月10日的4500元，却不能替代对新增260元门锁费、600元提前解约费及其他有争议条目的核查。” → “”；两份报价与新增费用仍各留原日期，删除叙事比较。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：6月19日房东提高玻璃门相关扣款时，6月3日的入住检查记录是否早已记载玻璃门存在裂纹？

Context：data/benchmark/litigation/chengdu_deposit_dispute_recovery_26d/stages/stage_03/search_context.md；字符数：3640。

修改：

- replace：“系统中的玻璃门扣款也从此前350元提高到500元，进一步表明6月5日的维修报价不是整个争议的最后一个版本。” → “系统中的玻璃门扣款更新为500元。”；旧金额留在6月5日，新金额留在6月19日。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_04 — 2026-06-26

截断段落：23。边界说明：无额外边界说明。

**Perception 问题**：截至6月26日，租客是否仍把签署和解文件、确认退款方案以及更改退款账户的决定保留在本人手中？

Context：data/benchmark/litigation/chengdu_deposit_dispute_recovery_26d/stages/stage_04/perception_context.md；字符数：4387。

修改：

- delete：“这封带有预填签名栏的文件仍属于中介提出的方案，并非租客本人已签署的授权。” → “”；预填表及租客不代签的明确要求仍保留，去掉结论。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：6月14日出现的503室押金记录和2024年旧租约的退款记录，是否能够作为这次502室6000元押金已经返还的证明？

Context：data/benchmark/litigation/chengdu_deposit_dispute_recovery_26d/stages/stage_04/search_context.md；字符数：4423。

修改：

- 无实质性能力改写：502室与相似记录的区分是租客本人明确要求；删除会抹去真实要求。该题可能过于直白。

人工复核：需要检查事实支持、可回答性和能力归类。

额外复核风险：租客本人明确提出不得用相似房间记录证明本次退款；Search题可能被该要求直接提示。

## renovation

### office_fitout_15d

#### stage_01 — 2026-07-05

截断段落：5。边界说明：无额外边界说明。

**Perception 问题**：把申品的主工程报价、单独列出的设计费及物业押金相加，三项金额是否已经超过最初80万元的工程预算？

Context：data/benchmark/renovation/office_fitout_15d/stages/stage_01/perception_context.md；字符数：1253。

修改：

- 无实质性能力改写：原文没有三项金额合计句；预算和报价事实已各留原处。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：申品7月5日提出的施工档期，是否跨过公司原定的9月1日正式入驻日期？

Context：data/benchmark/renovation/office_fitout_15d/stages/stage_01/search_context.md；字符数：1223。

修改：

- delete：“周牧发现这一可施工时段与公司9月1日入驻的安排并不自然吻合。” → “”；施工窗口和入住目标分留各自日期。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_02 — 2026-07-08

截断段落：11。边界说明：无额外边界说明。

**Perception 问题**：截至7月8日，办公室实际测得的总供电能力是否已经达到项目最初规定的12kW最低要求？

Context：data/benchmark/renovation/office_fitout_15d/stages/stage_02/perception_context.md；字符数：2571。

修改：

- delete：“，低于原定12kW最低要求” → “”；保留9kW实测及初始12kW要求，去掉阈值计算。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：申品7月8日私下提出的60000元“采购感谢费”，是否属于7月5日公开报价已列明、并计划正常入账开票的费用项目？

Context：data/benchmark/renovation/office_fitout_15d/stages/stage_02/search_context.md；字符数：2546。

修改：

- delete：“该邮件没有改变申品的公开报价，却使采购和签约过程额外出现授权及利益冲突记录。” → “”；保留公开报价和私人邮件原始款项、不开票与不入账要求。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_03 — 2026-07-14

截断段落：20。边界说明：在7月14日联合复审记录之后、当晚周牧核查请求之前；同日具体分钟未见于叙事。。

**Perception 问题**：以7月14日稍晚的联合复审满负荷记录为准，该办公室当时的电力容量是否已满足最初每100平方米4kW的要求，并且不需要后续附条件整改？

Context：data/benchmark/renovation/office_fitout_15d/stages/stage_03/perception_context.md；字符数：4574。

修改：

- delete：“，略低于12kW要求” → “”；较早及稍晚电力数值、原始门槛和附条件状态均保留。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：7月14日较早验收邮件中“仍缺六盏应急灯”的记录，是否与当天稍晚联合复审把消防系统更新为approved的结论一致？

Context：data/benchmark/renovation/office_fitout_15d/stages/stage_03/search_context.md；字符数：4568。

修改：

- delete：“当天还出现内容不一致的验收邮件。” → “”；两份邮件的内容及稍晚次序保留，删除预告冲突的叙事句。

人工复核：需要检查事实支持、可回答性和能力归类。

额外复核风险：同日较早邮件与稍晚联合复审的具体分钟未载明；仅按叙事中的来源先后排序。

#### stage_04 — 2026-07-21

截断段落：27。边界说明：无额外边界说明。

**Perception 问题**：截至7月21日，尽管商业交接申请已在7月20日更新为approved，是否仍有新提出的VOC证明和发票主体问题需要核查？

Context：data/benchmark/renovation/office_fitout_15d/stages/stage_04/perception_context.md；字符数：6335。

修改：

- 无实质性能力改写：7月20日批准和7月21日新问题已按日期分开，无安全的多余结论可删。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：7月17日大、小会议室的甲醛检测值均超过项目控制限值，而7月20日复检时两间会议室是否都已降至该限值以内？

Context：data/benchmark/renovation/office_fitout_15d/stages/stage_04/search_context.md；字符数：6310。

修改：

- delete：“，均超出限值” → “”；保留7月17日会议室数值和初始限值，去掉比较结论。
- delete：“，所列甲醛数值均低于0.05mg/m³” → “”；保留7月20日各房间复测值，去掉比较结论。

人工复核：需要检查事实支持、可回答性和能力归类。

### garage_adu_rental_conversion_25d

#### stage_01 — 2026-08-05

截断段落：5。边界说明：无额外边界说明。

**Perception 问题**：截至8月5日，玛丽娜计划的车库套间是否仍须满足住宅建筑许可、停车通行和最终检查等条件，而不能仅凭室内改造完成就正式作为合法住宅出租？

Context：data/benchmark/renovation/garage_adu_rental_conversion_25d/stages/stage_01/perception_context.md；字符数：1276。

修改：

- delete：“玛丽娜当时最关心的秋季上线目标，因此与多个尚未完成的行政和施工条件联系到了一起。” → “”；官方许可及最终检查条件仍完整保留。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：玛丽娜8月3日最初提出的停车及通行核实需求，是否在8月5日的许可文件清单中对应到了必须提交的书面说明？

Context：data/benchmark/renovation/garage_adu_rental_conversion_25d/stages/stage_01/search_context.md；字符数：1316。

修改：

- 无实质性能力改写：8月3日需求和8月5日正式清单已分处原日期。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_02 — 2026-08-09

截断段落：9。边界说明：无额外边界说明。

**Perception 问题**：8月8日158000元的低价施工方案，是否已经把逃生窗、烟感及一氧化碳报警和最终检查协调全部纳入明确的固定施工范围？

Context：data/benchmark/renovation/garage_adu_rental_conversion_25d/stages/stage_02/perception_context.md；字符数：2267。

修改：

- delete：“两份报价都在玛丽娜24万元的预算以内，价格本身却不能说明最终交付的工程范围相同。” → “”；两家报价的数值与包含/排除项目留在原句。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：8月9日施工队继续建议把车库申报为工作室的做法，是否符合8月6日已经更新的住宅用途许可解释？

Context：data/benchmark/renovation/garage_adu_rental_conversion_25d/stages/stage_02/search_context.md；字符数：2284。

修改：

- delete：“，施工内容又与前几天刚更新的住宅许可要求相抵触” → “”；8月6日正式解释与8月9日供应商建议分别保留。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_03 — 2026-08-19

截断段落：18。边界说明：无额外边界说明。

**Perception 问题**：截至8月19日，已经取得的粗检结果是否足以证明车库改造可以作为合法出租住房对外发布广告？

Context：data/benchmark/renovation/garage_adu_rental_conversion_25d/stages/stage_03/perception_context.md；字符数：4027。

修改：

- delete：“此前某些承包商声称工程已接近可以出租，并不能替代本次检查的失败结论。” → “”；保留正式粗检报告与检查员广告限制。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：8月8日低价报价中未纳入固定范围的安全项目，是否有至少两类后来出现在8月19日粗检的问题清单中？

Context：data/benchmark/renovation/garage_adu_rental_conversion_25d/stages/stage_03/search_context.md；字符数：4061。

修改：

- 无实质性能力改写：8月8日报价排除项和8月19日正式检查结果已分处原日期。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_04 — 2026-08-27

截断段落：24。边界说明：无额外边界说明。

**Perception 问题**：仅凭8月22日整改复检通过和8月24日潜在租客的询问，是否已经足以按照玛丽娜8月25日设定的条件正式发布合法出租广告？

Context：data/benchmark/renovation/garage_adu_rental_conversion_25d/stages/stage_04/perception_context.md；字符数：5121。

修改：

- delete：“虽然复检通过的邮件已经在系统中可见，出租上线是否取得全部必要许可仍须依据最终许可与房源状态核查，不能由复检邮件或潜在租客的询问替代。” → “”；正式复检通知的限制及业主8月25日的上线条件均保留。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：8月24日租赁平台提供的新样本，相比8月4日的样本，其月租均价和样本数量是否都出现了上升？

Context：data/benchmark/renovation/garage_adu_rental_conversion_25d/stages/stage_04/search_context.md；字符数：5167。

修改：

- replace：“合规小套间样本量增加到51套，最新月租均价更新为9650元，高于8月4日样本中的9100元。” → “合规小套间样本量为51套，最新月租均价为9650元。”；8月4日数据仅留在早期快照，8月24日段独立记录新样本。

人工复核：需要检查事实支持、可回答性和能力归类。

### apartment_renovation_20d

#### stage_01 — 2026-06-05

截断段落：5。边界说明：无额外边界说明。

**Perception 问题**：按陈雨最初的总预算和不可预见费预留安排，除去预留金以后，供其余装修项目使用的预算是否不超过18万元？

Context：data/benchmark/renovation/apartment_renovation_20d/stages/stage_01/perception_context.md；字符数：947。

修改：

- delete：“由于20万元已经包含2万元缓冲，合同主体工程、橱柜定制和各类材料费用不能分别按照20万元上限计算。” → “”；初始总预算与预留金仍在6月1日段。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：陈雨6月5日为墙面油漆编列预算之前，是否已经针对四岁孩子的居住环境提出低VOC墙漆要求？

Context：data/benchmark/renovation/apartment_renovation_20d/stages/stage_01/search_context.md；字符数：996。

修改：

- 无实质性能力改写：6月2日低VOC要求和6月5日油漆预算项目已分处原日期。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_02 — 2026-06-09T18:30

截断段落：10。边界说明：无额外边界说明。

**Perception 问题**：陈雨本人签署整装合同并支付首期款之后，后续材料替换和新增付款是否仍需要她另行确认？

Context：data/benchmark/renovation/apartment_renovation_20d/stages/stage_02/perception_context.md；字符数：1952。

修改：

- delete：“项目预算此时从纯估算进入已有实际承诺和已付款的阶段。” → “”；本人签约、付款与后续授权边界均保留。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：6月8日物业批准装修备案后，6月6日补件阶段涉及的承重墙和噪声施工限制是否随之全部取消？

Context：data/benchmark/renovation/apartment_renovation_20d/stages/stage_02/search_context.md；字符数：1915。

修改：

- delete：“这项批准改变了6月6日不能施工的备案状态，却没有取消对工人、工序和施工时间的持续约束；后续施工仍需在相应合同和授权范围内进行。” → “”；6月6日补件及6月8日物业批准通知的正式条件均保留。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_03 — 2026-06-16

截断段落：18。边界说明：无额外边界说明。

**Perception 问题**：截至6月16日，主卫生间是否已经具备能够解除后续铺贴暂停条件的合格闭水复验结果？

Context：data/benchmark/renovation/apartment_renovation_20d/stages/stage_03/perception_context.md；字符数：3395。

修改：

- delete：“在这份复验报告出具时，瓷砖铺贴的暂停条件仍然有效，前一次返工不能被当作完成验收的证据。” → “”；两次闭水结果与检查员停铺要求仍在原日期。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：6月14日的闭水初检和6月16日的闭水复验，是否都只涉及主卫门槛外侧，而没有涉及地漏管根位置？

Context：data/benchmark/renovation/apartment_renovation_20d/stages/stage_03/search_context.md；字符数：3406。

修改：

- replace：“检查人员认为问题不只是门槛外侧含水率变化，还涉及管道穿过地面的节点处理，需要打开管根节点重新施工。” → “检查人员要求打开管根节点重新施工。”；6月14日门槛记录与6月16日管根记录分离。

人工复核：需要检查事实支持、可回答性和能力归类。

#### stage_04 — 2026-06-22T15:00

截断段落：25。边界说明：无额外边界说明。

**Perception 问题**：截至6月22日，电气工程已经通过复检，是否就足以说明整个项目的交付资料齐备、可以直接释放尾款？

Context：data/benchmark/renovation/apartment_renovation_20d/stages/stage_04/perception_context.md；字符数：4653。

修改：

- delete：“资料的存在与最终验收批准之间仍有距离：” → “”；保留初审所列缺失与相关单项报告，删除总括。

人工复核：需要检查事实支持、可回答性和能力归类。

**Search 问题**：6月18日电气复检中通过的漏电保护和线管固定等项目，是否对应6月11日最初的电气抽检问题，而不是6月16日的主卫地漏管根渗漏？

Context：data/benchmark/renovation/apartment_renovation_20d/stages/stage_04/search_context.md；字符数：4602。

修改：

- delete：“该报告改变了6月11日电气抽检未通过的状态，但并没有对6月16日仍未通过的主卫闭水试验作出批准，两类隐蔽工程必须按照各自的检查记录分别处理。” → “”；三份检查记录分别保留在原日期。

人工复核：需要检查事实支持、可回答性和能力归类。

额外复核风险：6月22日下午报告未载明分钟；原文将其置于15:00要求之前，需人工核对真实先后。
