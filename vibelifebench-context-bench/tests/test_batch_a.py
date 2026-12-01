import json
from collections import Counter
from pathlib import Path

from vibelifebench_context_bench.batch_a import run, validate_question, stage_context, paragraphs_with_spans, Question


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
            assert (path / "perception_context.md").read_text() == context
            assert (path / "search_context.md").read_text() == context
            stage_questions = json.loads((path / "questions.json").read_text())
            assert len(stage_questions) == 2
            assert all(not (forbidden & set(row)) for row in stage_questions)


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
