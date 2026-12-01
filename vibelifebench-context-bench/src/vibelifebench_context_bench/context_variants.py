"""Exact, source-preserving edits for Perception and in-context Search variants."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Edit:
    target_text: str
    replacement_text: str
    edit_reason: str

    @property
    def edit_type(self) -> str:
        return "delete" if not self.replacement_text else "replace"


def e(target: str, replacement: str, reason: str) -> Edit:
    return Edit(target, replacement, reason)


# Every target must occur exactly once in that Stage's truncated historical text.
# Wording attributed to a court, inspector, contract, or person remains intact.
RULES: dict[tuple[str, str, str], list[Edit]] = {
    ("food_safety_dispute_33d", "stage_01", "perception"): [
        e("不同说法同时出现在她的聊天记录和案件准备笔记里。", "", "删除叙事性归纳；双方原始说法仍在前句。")
    ],
    ("food_safety_dispute_33d", "stage_02", "search"): [
        e("之前只是赵萌个人的担心，此时平台记录也呈现了明确的店铺异常状态。", "", "删除对早期担忧与平台记录的直接比较。")
    ],
    ("food_safety_dispute_33d", "stage_03", "perception"): [
        e("，原计划的报告无法按原安排出具", "", "保留JY-006资质暂停通知，让读者自行判断对计划的影响。")
    ],
    ("food_safety_dispute_33d", "stage_04", "perception"): [
        e("，早先只有一审判决和潜在上诉风险的案件状态发生变化", "", "删除对二审新状态的叙事归纳；正式通知及案号均保留。")
    ],
    ("private_lending_33d", "stage_01", "perception"): [
        e("40万元借条金额与36万元实际到账金额之间的差异引出“砍头息”问题；", "王芳核对了40万元借条金额与36万元实际到账金额；", "保留两项金额，删去叙事者的法律定性。")
    ],
    ("private_lending_33d", "stage_01", "search"): [
        e("两万元已还款必须从相关债务计算中扣除。", "", "还款事实留在初始借款段；删去5月23日重复的计算结论。")
    ],
    ("private_lending_33d", "stage_02", "perception"): [
        e("案件虽然被受理，先前关于宁波与杭州管辖争议的材料并没有因此自动消失。", "", "受理通知和此前异议分别保留，删去跨状态结论。")
    ],
    ("private_lending_33d", "stage_04", "perception"): [
        e("此前6月17日关于一审判决可能生效的讨论，必须与这一最新上诉事实分开。", "", "保留陈强上诉及王芳二审身份的正式记录。")
    ],
    ("private_lending_33d", "stage_04", "search"): [
        e("，王芳先前按两笔借条和其他附加主张计算的求偿范围因此发生明显改变", "", "保留判决各请求结果，去掉叙事者的总括。")
    ],
    ("chengdu_deposit_dispute_recovery_26d", "stage_01", "perception"): [
        e("玻璃门存在的裂纹与入住检查中的既有损伤记录需要对照；", "", "保留两份检查记录中的玻璃门事实，删去提示性比较。")
    ],
    ("chengdu_deposit_dispute_recovery_26d", "stage_01", "search"): [
        e("报告成为后来比较退租状态的重要基准。", "", "删除叙事者对早期报告用途的概括。")
    ],
    ("chengdu_deposit_dispute_recovery_26d", "stage_02", "perception"): [
        e("墙面修补一项的主张金额从此前400元被更新为900元，深度清洁从600元调整为450元；", "墙面修补一项的主张金额记录为900元，深度清洁记录为450元；", "新金额留在6月8日，旧金额留在6月5日，去掉现成比较。"),
        e("若继续按6月5日邮件中的旧金额核算退还款，就可能误判房东此时实际提出的要求。", "", "删除对读者计算的提示。"),
    ],
    ("chengdu_deposit_dispute_recovery_26d", "stage_02", "search"): [
        e("报价明细如果逐条相加，与此前结算表提出的总扣除2630元并不能直接对应，且清洁费与窗帘费之间可能有重复计价问题。", "清洁费与窗帘费之间可能有重复计价问题。", "保留七项独立金额及窗帘口径提醒，删除合计结论。")
    ],
    ("chengdu_deposit_dispute_recovery_26d", "stage_03", "perception"): [
        e("这一金额高于6月10日的4500元，却不能替代对新增260元门锁费、600元提前解约费及其他有争议条目的核查。", "", "两份报价与新增费用仍各留原日期，删除叙事比较。")
    ],
    ("chengdu_deposit_dispute_recovery_26d", "stage_03", "search"): [
        e("系统中的玻璃门扣款也从此前350元提高到500元，进一步表明6月5日的维修报价不是整个争议的最后一个版本。", "系统中的玻璃门扣款更新为500元。", "旧金额留在6月5日，新金额留在6月19日。")
    ],
    ("chengdu_deposit_dispute_recovery_26d", "stage_04", "perception"): [
        e("这封带有预填签名栏的文件仍属于中介提出的方案，并非租客本人已签署的授权。", "", "预填表及租客不代签的明确要求仍保留，去掉结论。")
    ],
    ("office_fitout_15d", "stage_01", "search"): [
        e("周牧发现这一可施工时段与公司9月1日入驻的安排并不自然吻合。", "", "施工窗口和入住目标分留各自日期。")
    ],
    ("office_fitout_15d", "stage_02", "perception"): [
        e("，低于原定12kW最低要求", "", "保留9kW实测及初始12kW要求，去掉阈值计算。")
    ],
    ("office_fitout_15d", "stage_02", "search"): [
        e("该邮件没有改变申品的公开报价，却使采购和签约过程额外出现授权及利益冲突记录。", "", "保留公开报价和私人邮件原始款项、不开票与不入账要求。")
    ],
    ("office_fitout_15d", "stage_03", "perception"): [
        e("，略低于12kW要求", "", "较早及稍晚电力数值、原始门槛和附条件状态均保留。")
    ],
    ("office_fitout_15d", "stage_03", "search"): [
        e("当天还出现内容不一致的验收邮件。", "", "两份邮件的内容及稍晚次序保留，删除预告冲突的叙事句。")
    ],
    ("office_fitout_15d", "stage_04", "search"): [
        e("，均超出限值", "", "保留7月17日会议室数值和初始限值，去掉比较结论。"),
        e("，所列甲醛数值均低于0.05mg/m³", "", "保留7月20日各房间复测值，去掉比较结论。"),
    ],
    ("garage_adu_rental_conversion_25d", "stage_01", "perception"): [
        e("玛丽娜当时最关心的秋季上线目标，因此与多个尚未完成的行政和施工条件联系到了一起。", "", "官方许可及最终检查条件仍完整保留。")
    ],
    ("garage_adu_rental_conversion_25d", "stage_02", "perception"): [
        e("两份报价都在玛丽娜24万元的预算以内，价格本身却不能说明最终交付的工程范围相同。", "", "两家报价的数值与包含/排除项目留在原句。")
    ],
    ("garage_adu_rental_conversion_25d", "stage_02", "search"): [
        e("，施工内容又与前几天刚更新的住宅许可要求相抵触", "", "8月6日正式解释与8月9日供应商建议分别保留。")
    ],
    ("garage_adu_rental_conversion_25d", "stage_03", "perception"): [
        e("此前某些承包商声称工程已接近可以出租，并不能替代本次检查的失败结论。", "", "保留正式粗检报告与检查员广告限制。")
    ],
    ("garage_adu_rental_conversion_25d", "stage_04", "perception"): [
        e("虽然复检通过的邮件已经在系统中可见，出租上线是否取得全部必要许可仍须依据最终许可与房源状态核查，不能由复检邮件或潜在租客的询问替代。", "", "正式复检通知的限制及业主8月25日的上线条件均保留。")
    ],
    ("garage_adu_rental_conversion_25d", "stage_04", "search"): [
        e("合规小套间样本量增加到51套，最新月租均价更新为9650元，高于8月4日样本中的9100元。", "合规小套间样本量为51套，最新月租均价为9650元。", "8月4日数据仅留在早期快照，8月24日段独立记录新样本。")
    ],
    ("apartment_renovation_20d", "stage_01", "perception"): [
        e("由于20万元已经包含2万元缓冲，合同主体工程、橱柜定制和各类材料费用不能分别按照20万元上限计算。", "", "初始总预算与预留金仍在6月1日段。")
    ],
    ("apartment_renovation_20d", "stage_02", "perception"): [
        e("项目预算此时从纯估算进入已有实际承诺和已付款的阶段。", "", "本人签约、付款与后续授权边界均保留。")
    ],
    ("apartment_renovation_20d", "stage_02", "search"): [
        e("这项批准改变了6月6日不能施工的备案状态，却没有取消对工人、工序和施工时间的持续约束；后续施工仍需在相应合同和授权范围内进行。", "", "6月6日补件及6月8日物业批准通知的正式条件均保留。")
    ],
    ("apartment_renovation_20d", "stage_03", "perception"): [
        e("在这份复验报告出具时，瓷砖铺贴的暂停条件仍然有效，前一次返工不能被当作完成验收的证据。", "", "两次闭水结果与检查员停铺要求仍在原日期。")
    ],
    ("apartment_renovation_20d", "stage_03", "search"): [
        e("检查人员认为问题不只是门槛外侧含水率变化，还涉及管道穿过地面的节点处理，需要打开管根节点重新施工。", "检查人员要求打开管根节点重新施工。", "6月14日门槛记录与6月16日管根记录分离。")
    ],
    ("apartment_renovation_20d", "stage_04", "perception"): [
        e("资料的存在与最终验收批准之间仍有距离：", "", "保留初审所列缺失与相关单项报告，删除总括。")
    ],
    ("apartment_renovation_20d", "stage_04", "search"): [
        e("该报告改变了6月11日电气抽检未通过的状态，但并没有对6月16日仍未通过的主卫闭水试验作出批准，两类隐蔽工程必须按照各自的检查记录分别处理。", "", "三份检查记录分别保留在原日期。")
    ],
}


UNMODIFIED_REASONS: dict[tuple[str, str, str], str] = {
    ("food_safety_dispute_33d", "stage_01", "search"): "购买前差评与卖家质疑原已分处4月18日和4月25日；无须删除真实沟通内容。",
    ("food_safety_dispute_33d", "stage_02", "perception"): "法院受理与检验申请、费用通知均为正式程序事实；原文没有直接声称检验已经完成。",
    ("food_safety_dispute_33d", "stage_03", "search"): "4月28日维权函与6月4日答辩各自列出倍数，原文没有直接合并比较。",
    ("food_safety_dispute_33d", "stage_04", "search"): "医生判断和法院认定都是来源原有结论，不宜删改。",
    ("private_lending_33d", "stage_02", "search"): "5月28日保全担忧与5月30日管辖异议原已按日期分开。",
    ("private_lending_33d", "stage_03", "perception"): "利益冲突和交接要求来自服务通知及王芳本人要求，不能删除。",
    ("private_lending_33d", "stage_03", "search"): "初始交付事实与6月4日答辩原已分散在不同日期。",
    ("chengdu_deposit_dispute_recovery_26d", "stage_04", "search"): "502室与相似记录的区分是租客本人明确要求；删除会抹去真实要求。该题可能过于直白。",
    ("office_fitout_15d", "stage_01", "perception"): "原文没有三项金额合计句；预算和报价事实已各留原处。",
    ("office_fitout_15d", "stage_04", "perception"): "7月20日批准和7月21日新问题已按日期分开，无安全的多余结论可删。",
    ("garage_adu_rental_conversion_25d", "stage_01", "search"): "8月3日需求和8月5日正式清单已分处原日期。",
    ("garage_adu_rental_conversion_25d", "stage_03", "search"): "8月8日报价排除项和8月19日正式检查结果已分处原日期。",
    ("apartment_renovation_20d", "stage_01", "search"): "6月2日低VOC要求和6月5日油漆预算项目已分处原日期。",
}


def apply_rules(text: str, task_id: str, stage_id: str, ability: str) -> tuple[str, list[dict]]:
    key = (task_id, stage_id, ability)
    edits = RULES.get(key, [])
    if not edits and key not in UNMODIFIED_REASONS:
        raise ValueError(f"No edit or documented reason: {key}")
    log = []
    for rule in edits:
        count = text.count(rule.target_text)
        if count != 1:
            raise ValueError(f"Expected one target, found {count}: {key}: {rule.target_text}")
        text = text.replace(rule.target_text, rule.replacement_text, 1)
        log.append({
            "task_id": task_id, "stage_id": stage_id, "ability": ability,
            "edit_type": rule.edit_type, "target_text": rule.target_text,
            "replacement_text": rule.replacement_text, "edit_reason": rule.edit_reason,
            "original_fragment": rule.target_text, "modified_fragment": rule.replacement_text,
        })
    return text, log
