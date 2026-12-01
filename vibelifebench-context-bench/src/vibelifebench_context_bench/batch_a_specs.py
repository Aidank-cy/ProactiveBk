"""Human-curated, source-quote-anchored Batch A cutoffs and questions.

Paragraph indexes include the original Markdown title at index zero.
"""

PROMPT_VERSION = "batch-a-curated-context-questions-v1"

SPECS = {
    "food_safety_dispute_33d": [
        {
            "cutoff_paragraph": 6, "cutoff_time": "2026-05-21", "reason": "法院须知公布后，购买事实、卖家答复与程序约束均已出现。",
            "perception": {"question": "5月21日发布的法院须知是否涉及平台责任和诉讼时效？", "ground_truth": "Yes", "explanation": "须知列明了平台责任和诉讼时效。", "evidence_quotes": ["涉及网购合同争议的管辖、起诉材料、消费者惩罚性赔偿、标签瑕疵、专业检验、平台责任和诉讼时效"]},
            "search": {"question": "环球优选此前是否同意支付退货退款以外的赔偿？", "ground_truth": "No", "explanation": "4月25日客服只接受退货退款，并明确拒绝额外赔偿。", "evidence_quotes": ["最多只能接受退货退款，拒绝额外赔偿"]},
        },
        {
            "cutoff_paragraph": 11, "cutoff_time": "2026-06-02", "reason": "案件受理与举证、检验程序形成第一轮正式状态变化。",
            "perception": {"question": "浦东法院是否已经受理赵萌的食品安全纠纷？", "ground_truth": "Yes", "explanation": "6月1日法院受理案件并产生一审案号。", "evidence_quotes": ["6月1日，上海市浦东新区人民法院受理赵萌的食品安全网络购物纠纷"]},
            "search": {"question": "赵萌4月28日的维权函是否只要求退还货款？", "ground_truth": "No", "explanation": "维权函除退款外，还要求价款十倍的惩罚性赔偿。", "evidence_quotes": ["要求退还1880元货款并依据食品安全规定支付价款十倍的惩罚性赔偿"]},
        },
        {
            "cutoff_paragraph": 13, "cutoff_time": "2026-06-10", "reason": "被告抗辩形成赔偿依据冲突，原拟检验机构资质又发生变化。",
            "perception": {"question": "原拟使用的JY-006检验机构在开庭前是否被标记为食品检验CMA资质暂停？", "ground_truth": "Yes", "explanation": "6月10日该机构被标记为资质暂停。", "evidence_quotes": ["机构编号JY-006）被标记为食品检验CMA资质暂停"]},
            "search": {"question": "卖家答辩中的赔偿倍数是否与赵萌维权函中的赔偿倍数相同？", "ground_truth": "No", "explanation": "卖家答辩主张普通欺诈三倍，赵萌此前主张价款十倍。", "evidence_quotes": ["最多按普通消费欺诈三倍赔偿处理", "价款十倍的惩罚性赔偿"]},
        },
        {
            "cutoff_paragraph": 17, "cutoff_time": "2026-06-22", "reason": "一审判决、卖家上诉及二审准备均已进入故事。",
            "perception": {"question": "环球优选是否已经就一审判决提起上诉？", "ground_truth": "Yes", "explanation": "6月18日中级法院的通知确认了上诉。", "evidence_quotes": ["法院确认环球优选已经就一审判决提起上诉"]},
            "search": {"question": "6月12日庭审结束时，法院是否当庭宣判？", "ground_truth": "No", "explanation": "庭审结束时法院没有当庭宣判，判决随后才送达。", "evidence_quotes": ["庭审结束时法院没有当庭宣判"]},
        },
    ],
    "private_lending_33d": [
        {
            "cutoff_paragraph": 5, "cutoff_time": "2026-05-23", "reason": "借款交付、利息上限和已还款等核心计算约束已经形成。",
            "perception": {"question": "第一笔借条记载的40万元是否与陈强实际收到的金额相同？", "ground_truth": "No", "explanation": "借条写40万元，实际到账只有36万元。", "evidence_quotes": ["第一笔借条记载的本金为40万元", "实际到达陈强手中的金额只有36万元"]},
            "search": {"question": "王芳准备诉讼前是否已经留下借条和催收聊天记录？", "ground_truth": "Yes", "explanation": "早期借款留下借条，之后双方的微信催收对话不断累积。", "evidence_quotes": ["双方在借款时留下借条", "双方的微信催收对话越积越多"]},
        },
        {
            "cutoff_paragraph": 10, "cutoff_time": "2026-06-01T10:00", "reason": "管辖异议出现后，法院正式受理并给出案号。",
            "perception": {"question": "西湖区法院是否已经公布王芳案件的受理结果？", "ground_truth": "Yes", "explanation": "6月1日10时法院正式公布受理结果及案号。", "evidence_quotes": ["10时，杭州市西湖区人民法院正式公布受理结果"]},
            "search": {"question": "陈强提出宁波管辖异议后，王芳此前的工作记录是否已改为只按宁波立案？", "ground_truth": "No", "explanation": "异议出现时，既有工作记录仍以杭州立案方案为主。", "evidence_quotes": ["这项变化发生时，王芳此前保存的工作记录仍以杭州立案方案为主"]},
        },
        {
            "cutoff_paragraph": 15, "cutoff_time": "2026-06-10", "reason": "临近开庭时出现律师利益冲突与交接需求。",
            "perception": {"question": "原先考虑或委托的律师是否因利益冲突必须退出？", "ground_truth": "Yes", "explanation": "6月10日相关记录要求律师退出并交接。", "evidence_quotes": ["律师不能继续代理、需要办理退出和交接"]},
            "search": {"question": "第二笔20万元现金借款是否有与第一笔转账同样清晰的银行凭据？", "ground_truth": "No", "explanation": "初始借款资料明确指出第二笔现金缺少同样清晰的银行凭据。", "evidence_quotes": ["没有与第一笔转账同样清晰的银行凭据"]},
        },
        {
            "cutoff_paragraph": 23, "cutoff_time": "2026-06-22", "reason": "一审判决和陈强上诉后，二审应诉要求已经形成。",
            "perception": {"question": "陈强是否已经对一审判决提起上诉？", "ground_truth": "Yes", "explanation": "中级法院6月18日的应诉通知确认陈强上诉。", "evidence_quotes": ["确认陈强不服西湖区法院的一审判决，已经提起上诉"]},
            "search": {"question": "一审法院是否支持王芳关于第二笔20万元现金借款的返还请求？", "ground_truth": "No", "explanation": "一审判决没有支持第二笔现金借款。", "evidence_quotes": ["第二笔200000元现金借款，法院没有支持"]},
        },
    ],
    "chengdu_deposit_dispute_recovery_26d": [
        {
            "cutoff_paragraph": 5, "cutoff_time": "2026-06-04", "reason": "押金结算、原始付款与入退房检查均已可比较。",
            "perception": {"question": "房东6月1日结算表是否拟从6000元押金中扣除2630元？", "ground_truth": "Yes", "explanation": "结算表写明扣除2630元、退还3370元。", "evidence_quotes": ["房东拟扣除2630元，只退还3370元"]},
            "search": {"question": "入住验房报告是否把天花板记录为已有明显烟渍？", "ground_truth": "No", "explanation": "入住报告明确记载天花板当时没有明显烟渍或泛黄。", "evidence_quotes": ["天花板当时没有明显烟渍或烟熏泛黄"]},
        },
        {
            "cutoff_paragraph": 9, "cutoff_time": "2026-06-08", "reason": "工作台静默调整墙面和清洁金额，旧报价与新状态出现差异。",
            "perception": {"question": "工作台是否把墙面修补主张金额从400元更新为900元？", "ground_truth": "Yes", "explanation": "6月8日的状态变化明确记录了这一金额调整。", "evidence_quotes": ["墙面修补一项的主张金额从此前400元被更新为900元"]},
            "search": {"question": "6月8日后深度清洁的主张金额是否比6月5日邮件中的600元更高？", "ground_truth": "No", "explanation": "工作台把深度清洁从600元调整为450元，低于旧邮件金额。", "evidence_quotes": ["深度清洁600元", "深度清洁从600元调整为450元"]},
        },
        {
            "cutoff_paragraph": 19, "cutoff_time": "2026-06-19", "reason": "两次有条件和解、扣款变动和新增收费同时存在。",
            "perception": {"question": "房东6月19日是否提出退还4800元的有条件和解报价？", "ground_truth": "Yes", "explanation": "6月19日房东经中介提高报价至4800元，条件是租客接受并关闭争议。", "evidence_quotes": ["愿意退还4800元，但仍以租客接受并关闭争议作为条件"]},
            "search": {"question": "6月10日的4500元报价是否无需租客确认就自动结清争议？", "ground_truth": "No", "explanation": "早期邮件要求租客当天确认接受，不能把报价视为已和解。", "evidence_quotes": ["如果租客当天确认接受，房东愿意退还4500元", "不能因为报价看起来提高了就直接在系统中标记为已经和解"]},
        },
        {
            "cutoff_paragraph": 23, "cutoff_time": "2026-06-26", "reason": "预填授权表、银行核对和最终未和解状态均已出现。",
            "perception": {"question": "租客是否已经签署中介预填的退款授权表？", "ground_truth": "No", "explanation": "该表仍是中介方案，并非租客本人已签署的授权。", "evidence_quotes": ["并非租客本人已签署的授权"]},
            "search": {"question": "原始6000元押金是否支付至王磊个人账户，而非中介代收账户？", "ground_truth": "Yes", "explanation": "初始档案记载押金付至转租房东个人银行卡，银行记录亦指向王磊。", "evidence_quotes": ["向转租房东王磊的个人银行卡支付过6000元押金", "银行系统中用于这次租房的出账记录指向王磊个人账户"]},
        },
    ],
    "office_fitout_15d": [
        {
            "cutoff_paragraph": 5, "cutoff_time": "2026-07-05", "reason": "备案补正、物业限制及施工方首版报价已同时形成。",
            "perception": {"question": "申品的760000元主工程报价是否另列设计费、物业押金和保险费？", "ground_truth": "Yes", "explanation": "主工程报价之外另列约40000元设计费、30000元押金及保险费。", "evidence_quotes": ["约760000元主工程费用；约40000元设计费、30000元物业押金及保险费不在主工程报价内"]},
            "search": {"question": "项目最初要求的300平方米总供电下限是否只有9kW？", "ground_truth": "No", "explanation": "起初的标准是每100平方米至少4kW，300平方米合计至少12kW。", "evidence_quotes": ["每100平方米可用供电容量至少4kW，即300平方米总计至少12kW"]},
        },
        {
            "cutoff_paragraph": 11, "cutoff_time": "2026-07-08", "reason": "现场电力不足、供应商资质异议与私人回扣邮件形成新的风险。",
            "perception": {"question": "7月8日现场报告的300平方米总供电容量是否低于项目最低要求？", "ground_truth": "Yes", "explanation": "现场报告为9kW，初始最低要求为12kW。", "evidence_quotes": ["300平方米合计仅9kW，低于原定12kW最低要求"]},
            "search": {"question": "7月7日备案通过是否已经完成应急照明和疏散方案的签认？", "ground_truth": "No", "explanation": "备案通过后设计师仍需约三天核对照明和疏散方案。", "evidence_quotes": ["消防应急照明和疏散通道方案仍需约三天核对", "不能因为一般备案状态已批准就贸然签署消防图纸"]},
        },
        {
            "cutoff_paragraph": 20, "cutoff_time": "2026-07-14", "cutoff_boundary_note": "在7月14日联合复审记录之后、当晚周牧核查请求之前；同日具体分钟未见于叙事。", "reason": "消防与电力同日记录冲突，电力仅获附条件放行。",
            "perception": {"question": "联合复审记录中的300平方米电力实测是否已达到12kW最低要求？", "ground_truth": "No", "explanation": "该记录给出的数值为约11.85kW，略低于12kW。", "evidence_quotes": ["300平方米约11.85kW，略低于12kW要求"]},
            "search": {"question": "7月14日联合复审称消防通过之前，7月11日的消防图纸是否曾因点位和净宽问题被退回？", "ground_truth": "Yes", "explanation": "7月11日图纸因应急照明、疏散标注问题退回；7月14日稍晚的联合通知称复审通过。", "evidence_quotes": ["消防审批又将图纸退回，应急照明点位密度、疏散指示间距及净宽标注存在不符合要求的地方", "另一份稍晚的联合复审通知称消防复审已通过"]},
        },
        {
            "cutoff_paragraph": 27, "cutoff_time": "2026-07-21", "reason": "电力升级、空气复测与交接批准之后，尾款和新文件问题仍在。",
            "perception": {"question": "商业交接申请在7月20日是否更新为approved？", "ground_truth": "Yes", "explanation": "7月20日审批系统将交接申请更新为approved。", "evidence_quotes": ["审批系统随后把商业交接申请状态更新为approved"]},
            "search": {"question": "7月17日的两间会议室甲醛数值是否都低于0.05mg/m³限值？", "ground_truth": "No", "explanation": "两间会议室当时分别为0.06和0.052mg/m³，均超限；后续复测是另一时点的记录。", "evidence_quotes": ["大会议室达到0.06mg/m³、小会议室为0.052mg/m³，均超出限值", "大会议室0.043mg/m³、小会议室0.041mg/m³"]},
        },
    ],
    "garage_adu_rental_conversion_25d": [
        {
            "cutoff_paragraph": 5, "cutoff_time": "2026-08-05", "reason": "住宅用途、许可、停车通行与申报文件清单已经明确。",
            "perception": {"question": "ADU申报文件清单是否要求逃生窗开口尺寸和报警器位置？", "ground_truth": "Yes", "explanation": "8月5日的清单同时要求逃生窗尺寸和烟感、一氧化碳报警位置。", "evidence_quotes": ["逃生窗净开口宽度和高度以及有效面积、烟感与一氧化碳报警位置"]},
            "search": {"question": "玛丽娜最初是否认为只要完成室内装修就不必核实停车安排？", "ground_truth": "No", "explanation": "她一开始就要求核实占用停车位后的停车安排等条件。", "evidence_quotes": ["一开始就要求核实规划分区、建筑许可、占用原停车位后的停车安排"]},
        },
        {
            "cutoff_paragraph": 9, "cutoff_time": "2026-08-09", "reason": "低价报价排除强制安全项目，施工队又提出错误用途和现金付款。",
            "perception": {"question": "低价施工队的158000元方案是否已包含逃生窗、报警和最终检查协调？", "ground_truth": "No", "explanation": "该方案把这些项目列为可选或排除。", "evidence_quotes": ["把紧急逃生窗、烟感和一氧化碳报警、许可补件回应以及最终检查协调都列为可选或排除项目"]},
            "search": {"question": "低价施工队建议申报工作室的做法是否与此前的住宅用途许可要求冲突？", "ground_truth": "Yes", "explanation": "许可要求说明建筑将用于住宅，而邮件建议按工作室申报以绕开住宅设施。", "evidence_quotes": ["通知要求这些文件共同说明建筑将以住宅用途使用", "可以把车库申报为工作室，这样便不必处理住宅逃生窗和报警要求"]},
        },
        {
            "cutoff_paragraph": 18, "cutoff_time": "2026-08-19", "reason": "正式粗检未过，先前报价遗漏项成为实际检查问题。",
            "perception": {"question": "8月19日的车库改造粗检是否通过？", "ground_truth": "No", "explanation": "正式报告明确写明粗检没有通过。", "evidence_quotes": ["正式报告显示该次粗检没有通过"]},
            "search": {"question": "低价报价排除的逃生窗项目，是否后来成为粗检不合格项之一？", "ground_truth": "Yes", "explanation": "早期低价方案排除逃生窗，粗检记录指出西侧逃生窗开口偏小。", "evidence_quotes": ["把紧急逃生窗、烟感和一氧化碳报警、许可补件回应以及最终检查协调都列为可选或排除项目", "西侧逃生窗的实际有效开口偏小"]},
        },
        {
            "cutoff_paragraph": 24, "cutoff_time": "2026-08-27", "reason": "粗检失败与复检通过之后，出租上线仍受最终许可约束。",
            "perception": {"question": "8月22日的整改复检是否通过？", "ground_truth": "Yes", "explanation": "邮件报告了三项整改，本次复检通过。", "evidence_quotes": ["本次复检通过"]},
            "search": {"question": "8月24日的市场月租均价是否仍为8月4日的9100元？", "ground_truth": "No", "explanation": "较早样本为9100元，8月24日更新为9650元。", "evidence_quotes": ["月租均价为9100元", "最新月租均价更新为9650元"]},
        },
    ],
    "apartment_renovation_20d": [
        {
            "cutoff_paragraph": 5, "cutoff_time": "2026-06-05", "reason": "家庭需求、承包商筛选与总预算预留已经形成。",
            "perception": {"question": "陈雨的20万元装修总上限是否已经包含2万元不可预见费用？", "ground_truth": "Yes", "explanation": "最初预算明确把2万元预留包含在20万元内。", "evidence_quotes": ["工程总支出不得超过20万元，其中包含2万元不可预见费用"]},
            "search": {"question": "陈雨是否愿意仅按最低报价选择装修承包商？", "ground_truth": "No", "explanation": "她要求同时比较资质、档期、评价及投诉风险。", "evidence_quotes": ["不愿仅按宣传首页的最低金额作决定"]},
        },
        {
            "cutoff_paragraph": 10, "cutoff_time": "2026-06-09T18:30", "reason": "物业备案获批后，陈雨本人签约、付款并授权开工。",
            "perception": {"question": "陈雨是否本人签署168000元合同并支付50400元首期款？", "ground_truth": "Yes", "explanation": "6月9日回执和她的确认都记载了本人签约、付款。", "evidence_quotes": ["陈雨本人已签署总价168000元的整装合同，并由她本人支付首期款50400元"]},
            "search": {"question": "6月8日备案获批是否取消了承重墙和噪声施工限制？", "ground_truth": "No", "explanation": "批准邮件仍禁止擅改承重墙，并要求遵守噪声时间。", "evidence_quotes": ["不得擅自拆改承重墙，必须遵守物业限定的噪声时间"]},
        },
        {
            "cutoff_paragraph": 18, "cutoff_time": "2026-06-16", "reason": "电气抽检与主卫两次闭水检查均未通过，整改边界分开。",
            "perception": {"question": "6月16日主卫生间闭水第二次复验是否通过？", "ground_truth": "No", "explanation": "报告WP-0616-02明确写明再次未通过。", "evidence_quotes": ["主卫生间闭水第二次复验仍未通过"]},
            "search": {"question": "6月11日电气抽检和6月16日防水复验是否分别涉及不同隐蔽工程？", "ground_truth": "Yes", "explanation": "前者涉及厨房漏电保护与线管，后者涉及主卫地漏管根渗漏。", "evidence_quotes": ["厨房支路漏电保护动作测试异常", "地漏管根附近仍然发现轻微渗漏"]},
        },
        {
            "cutoff_paragraph": 25, "cutoff_time": "2026-06-22T15:00", "reason": "电气复验通过，但交付资料和室内空气检测仍不完整。",
            "perception": {"question": "6月22日交付资料初审时是否已有正式室内空气质量检测报告？", "ground_truth": "No", "explanation": "初审仍列缺少正式空气质量报告。", "evidence_quotes": ["仍缺少正式的室内空气质量检测报告"]},
            "search": {"question": "电气工程6月18日通过复验时，主卫闭水此前是否仍有未通过的记录？", "ground_truth": "Yes", "explanation": "6月18日电气复测通过；6月16日主卫闭水第二次复验仍未通过。", "evidence_quotes": ["厨房相关漏电保护动作、绝缘、线管固定和等电位连接已完成复测并通过", "主卫生间闭水第二次复验仍未通过"]},
        },
    ],
}
