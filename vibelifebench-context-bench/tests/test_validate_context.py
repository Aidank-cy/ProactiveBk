import json

from vibelifebench_context_bench.validate_context import validate_task


def test_validate_context_reports_structural_and_entity_issues(tmp_path):
    record = {"record_id": "r1", "stage_id": 0, "source_file": "eval_set/x/event.yaml",
              "event_type": "user_message", "raw_content": {"body": "周牧预算为 ¥80 元。"}}
    (tmp_path / "records.jsonl").write_text(json.dumps(record, ensure_ascii=False) + "\n")
    text = "周牧预算为 ¥90 元。"
    (tmp_path / "full_context.md").write_text(text + "\n")
    (tmp_path / "narrative_sections.json").write_text(json.dumps([
        {"stage_id": 0, "text": text, "source_record_ids": ["r1"]}], ensure_ascii=False))
    (tmp_path / "context_audit.json").write_text('{"generation_mode":"subagent"}')
    result = validate_task(tmp_path)
    assert result["cited_event_count"] == 1
    assert result["unsupported_entity_strings"] == ["¥90"]
    assert result["automatically_verified_as_factual"] is False
    assert (tmp_path / "context_validation.json").is_file()


def test_validate_context_rejects_missing_event_and_summary(tmp_path):
    record = {"record_id": "r1", "stage_id": 0, "source_file": "eval_set/x/event.yaml",
              "event_type": "user_message", "raw_content": {"body": "周牧开工。"}}
    (tmp_path / "records.jsonl").write_text(json.dumps(record, ensure_ascii=False) + "\n")
    text = "综上所述，周牧开工。"
    (tmp_path / "full_context.md").write_text(text + "\n")
    (tmp_path / "narrative_sections.json").write_text(json.dumps([
        {"stage_id": 0, "text": text, "source_record_ids": []}], ensure_ascii=False))
    (tmp_path / "context_audit.json").write_text('{"generation_mode":"subagent"}')
    result = validate_task(tmp_path)
    assert result["uncited_event_record_ids"] == ["r1"]
    assert "summary phrase detected" in result["automatic_issues"]
