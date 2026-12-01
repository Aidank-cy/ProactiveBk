import json
import hashlib
from collections import Counter
from pathlib import Path

import pytest

from vibelifebench_context_bench.batch_a import (
    run, validate_question, stage_context, variant_context, numeric_facts,
    paragraphs_with_spans, Question,
)
from vibelifebench_context_bench.batch_a_specs import SPECS
from vibelifebench_context_bench.context_variants import apply_rules


PROJECT = Path(__file__).resolve().parents[1]
SCOPE = PROJECT / "inputs" / "active_task_scope.json"


def test_six_task_question_only_batch(tmp_path):
    manifest = run(PROJECT, tmp_path, SCOPE, stage_count=4, seed=17)
    assert len(manifest["tasks"]) == 6
    assert manifest["total_stages"] == 24
    assert manifest["total_questions"] == 48
    assert manifest["structural_issues"] == []
    questions = [Question.model_validate_json(line) for line in (tmp_path / "questions.jsonl").read_text().splitlines()]
    assert len({q.question_id for q in questions}) == 48
    assert Counter(q.ability for q in questions) == {"perception": 24, "search": 24}
    assert all(not validate_question(q, PROJECT) for q in questions)
    assert not (tmp_path / "question_review.md").exists()
    assert not (tmp_path / "validation_report.md").exists()
    forbidden = {"ground_truth", "reference_answer", "reference_explanation",
                 "evidence_quotes", "evidence_locations", "correctness_score",
                 "explanation", "needs_review"}
    assert all(not (forbidden & set(q.model_dump())) for q in questions)
    for item in json.loads(SCOPE.read_text())["active_tasks"]:
        source = PROJECT / item["active_context_path"]
        output = tmp_path / item["domain_folder"] / item["task_id"]
        assert (output / "full_context.md").read_bytes() == source.read_bytes()
        stages = json.loads((output / "stage_selection.json").read_text())
        assert len(stages) == 4
        assert [row["cutoff_position"]["end_char_exclusive"] for row in stages] == sorted(
            row["cutoff_position"]["end_char_exclusive"] for row in stages)
        paragraphs = paragraphs_with_spans(source.read_text())
        for row in stages:
            context, _ = stage_context(paragraphs, item["task_id"], row["cutoff_paragraph_index"])
            path = output / "stages" / row["stage_id"]
            for ability in ("perception", "search"):
                variant, _ = variant_context(context, item["task_id"], row["stage_id"],
                                             ability, row["cutoff_paragraph_index"])
                assert (path / f"{ability}_context.md").read_text() == variant
                assert numeric_facts(context) == numeric_facts(variant)
            stage_questions = json.loads((path / "questions.json").read_text())
            assert len(stage_questions) == 2
            assert all(not (forbidden & set(row)) for row in stage_questions)
    logs = [json.loads(x) for x in (tmp_path / "context_modification_log.jsonl").read_text().splitlines()]
    assert len(logs) == manifest["total_modifications"]
    assert all({"task_id", "stage_id", "ability", "target_text", "replacement_text",
                "edit_reason", "original_fragment", "modified_fragment"} <= set(log) for log in logs)
    assert (tmp_path / "design_review.md").is_file()
    assert "Ground Truth" not in (tmp_path / "design_review.md").read_text()


def test_forward_reference_removed_until_chengdu_update(tmp_path):
    run(PROJECT, tmp_path, SCOPE, stage_count=4, seed=17)
    root = tmp_path / "litigation" / "chengdu_deposit_dispute_recovery_26d" / "stages"
    for stage in ("stage_01", "stage_02"):
        text = (root / stage / "search_context.md").read_text()
        assert "Agent Zoe" not in text
        assert "后来中介提出的代收账户" not in text
    assert "Agent Zoe" in (root / "stage_03" / "search_context.md").read_text()


def test_resume_preserves_stage_outputs_and_stage_count_option(tmp_path):
    run(PROJECT, tmp_path, SCOPE, stage_count=2, seed=31)
    path = tmp_path / "litigation" / "food_safety_dispute_33d" / "stages" / "stage_01" / "questions.json"
    before = path.stat().st_mtime_ns
    second = run(PROJECT, tmp_path, SCOPE, stage_count=2, seed=31, resume=True)
    assert second["total_questions"] == 24
    assert path.stat().st_mtime_ns == before
    marker = json.loads((path.parent / "stage_meta.json").read_text())
    assert marker["seed"] == 31 and marker["stage_count"] == 2


def test_legacy_answer_bearing_stage_is_rebuilt(tmp_path):
    run(PROJECT, tmp_path, SCOPE, stage_count=1, seed=7)
    path = tmp_path / "litigation" / "food_safety_dispute_33d" / "stages" / "stage_01" / "questions.json"
    legacy = json.loads(path.read_text())
    legacy[0]["ground_truth"] = "Yes"
    path.write_text(json.dumps(legacy))
    run(PROJECT, tmp_path, SCOPE, stage_count=1, seed=7, resume=True)
    assert all("ground_truth" not in row for row in json.loads(path.read_text()))


def test_all_user_specified_questions_are_used(tmp_path):
    run(PROJECT, tmp_path, SCOPE, stage_count=4, seed=17)
    rows = [json.loads(x) for x in (tmp_path / "questions.jsonl").read_text().splitlines()]
    for row in rows:
        stage = int(row["stage_id"].split("_")[1]) - 1
        assert row["question"] == SPECS[row["task_id"]][stage][f"{row['ability']}_question"]
    assert len({row["question"] for row in rows}) == 48


def test_exact_edit_fails_if_target_missing_or_duplicated():
    with pytest.raises(ValueError, match="found 0"):
        apply_rules("无目标文本", "food_safety_dispute_33d", "stage_01", "perception")
    target = "不同说法同时出现在她的聊天记录和案件准备笔记里。"
    with pytest.raises(ValueError, match="found 2"):
        apply_rules(target + target, "food_safety_dispute_33d", "stage_01", "perception")


def test_original_full_contexts_unchanged_after_rebuild(tmp_path):
    items = json.loads(SCOPE.read_text())["active_tasks"]
    before = {x["task_id"]: hashlib.sha256((PROJECT / x["active_context_path"]).read_bytes()).hexdigest()
              for x in items}
    run(PROJECT, tmp_path, SCOPE, stage_count=4, seed=17)
    after = {x["task_id"]: hashlib.sha256((PROJECT / x["active_context_path"]).read_bytes()).hexdigest()
             for x in items}
    assert before == after


@pytest.mark.parametrize("task_id,stage_id,required", [
    ("food_safety_dispute_33d", "stage_01", ("4月18日", "4月23日", "尚无正式检验报告", "知假买假")),
    ("food_safety_dispute_33d", "stage_02", ("4月28日", "5月30日", "6月1日", "6月2日")),
    ("food_safety_dispute_33d", "stage_03", ("JY-006", "CMA资质暂停", "十倍", "三倍")),
    ("food_safety_dispute_33d", "stage_04", ("6月16日", "6月18日", "二审案号", "6月20日")),
    ("private_lending_33d", "stage_01", ("40万元", "36万元", "2万元", "5月23日")),
    ("private_lending_33d", "stage_02", ("5月28日", "5月30日", "6月1日", "程序异议")),
    ("private_lending_33d", "stage_03", ("6月4日", "6月10日", "利益冲突", "6月12日")),
    ("private_lending_33d", "stage_04", ("360000元", "6月18日", "陈强", "王芳")),
    ("chengdu_deposit_dispute_recovery_26d", "stage_01", ("6月1日", "6月3日", "6月4日", "玻璃门")),
    ("chengdu_deposit_dispute_recovery_26d", "stage_02", ("2630元", "400元", "600元", "900元", "450元")),
    ("chengdu_deposit_dispute_recovery_26d", "stage_03", ("4500元", "4800元", "350元", "500元")),
    ("chengdu_deposit_dispute_recovery_26d", "stage_04", ("502室", "503室", "5000元", "5500元", "6000元")),
    ("office_fitout_15d", "stage_01", ("80万元", "760000元", "40000元", "30000元", "9月1日")),
    ("office_fitout_15d", "stage_02", ("12kW", "9kW", "60000元", "不开具发票")),
    ("office_fitout_15d", "stage_03", ("4.3kW", "3.95kW", "approved_with_conditions", "六盏")),
    ("office_fitout_15d", "stage_04", ("0.06mg/m³", "0.052mg/m³", "0.043mg/m³", "0.041mg/m³", "VOC")),
    ("garage_adu_rental_conversion_25d", "stage_01", ("8月3日", "8月5日", "住宅建筑许可", "停车和出入通道")),
    ("garage_adu_rental_conversion_25d", "stage_02", ("158000元", "194000元", "8月6日", "工作室")),
    ("garage_adu_rental_conversion_25d", "stage_03", ("8月8日", "8月19日", "逃生窗", "一氧化碳报警")),
    ("garage_adu_rental_conversion_25d", "stage_04", ("8月22日", "8月24日", "8月25日", "9100元", "9650元", "42套", "51套")),
    ("apartment_renovation_20d", "stage_01", ("20万元", "2万元", "低VOC", "6月5日")),
    ("apartment_renovation_20d", "stage_02", ("PM-RFI-0606", "PM-APP-0608", "168000元", "50400元")),
    ("apartment_renovation_20d", "stage_03", ("WP-0614-01", "WP-0616-02", "门槛外侧", "地漏管根")),
    ("apartment_renovation_20d", "stage_04", ("EL-0611", "WP-0616-02", "EL-0618", "室内空气质量检测报告")),
])
def test_critical_source_facts_survive_both_variants(tmp_path, task_id, stage_id, required):
    run(PROJECT, tmp_path, SCOPE, stage_count=4, seed=17)
    for ability in ("perception", "search"):
        path = next(tmp_path.glob(f"*/{task_id}/stages/{stage_id}/{ability}_context.md"))
        content = path.read_text()
        assert all(fact in content for fact in required), (task_id, stage_id, ability, required)
