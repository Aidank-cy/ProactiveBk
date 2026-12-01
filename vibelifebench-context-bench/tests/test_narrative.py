import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from vibelifebench_context_bench.narrative import (
    SUMMARY_RE, fragments, generate_task, make_batches, ordered_records,
    plan_task, validate_chunk,
)


def source(record_id, stage, text, event_type="user_message", event_time=None):
    return {
        "record_id": record_id, "stage_id": stage, "event_time": event_time,
        "available_time": event_time, "event_type": event_type,
        "source_file": "eval_set/x/task/event.yaml" if event_type == "user_message" else "eval_set/x/task/envs/email/init.sql",
        "source_reference": "/stages/0/0", "raw_content": text,
        "visibility": "delivered" if event_type == "user_message" else "initial_queryable",
    }


def test_large_source_is_split_without_loss():
    record = source("big", 0, "长文本\n" * 5000)
    parts = fragments(record, 2500)
    assert len(parts) > 1
    assert "".join(part["raw_content_fragment"] for part in parts) == record["raw_content"]
    assert all(len(json.dumps(part, ensure_ascii=False)) <= 2500 for part in parts)
    batches = make_batches([record], 2500)
    assert sum(len(batch) for batch in batches) == len(parts)


def test_stage_order_and_workspace_background():
    initial = source("background", None, "周牧是公司 COO。", "source_document")
    initial["source_file"] = "eval_set/x/task/workspace/USER.md"
    event1 = source("later", 1, "第二阶段。", event_time="2026-07-02T10:00:00+08:00")
    event0 = source("earlier", 0, "第一阶段。", event_time="2026-07-01T09:00:00+08:00")
    groups = ordered_records([event1, event0, initial])
    assert list(groups) == [0, 1]
    assert [x["record_id"] for x in groups[0]] == ["background", "earlier"]
    assert plan_task([event1, event0, initial], 2500)["stages"] == 2


class FakeResponses:
    def create(self, **kwargs):
        payload = json.loads(kwargs["input"])
        ids = sorted({x["record_id"] for x in payload["source_records"]})
        text = "周牧在 2026-07-01 提出了预算 ¥80 元的任务。"
        return SimpleNamespace(output_text=json.dumps({"text": text, "source_record_ids": ids,
                                                        "uncertain_record_ids": [], "conflicts": []}),
                               usage=SimpleNamespace(input_tokens=100, output_tokens=30, total_tokens=130))


def test_generation_tracks_sources_usage_and_entity_review():
    records = [source("event", 0, {"id": "a", "body": "周牧提出预算 ¥80 元。"},
                      event_time="2026-07-01T09:00:00+08:00")]
    client = SimpleNamespace(responses=FakeResponses())
    sections, audit = generate_task(records, 2500, "fake-model", client)
    assert sections[0]["source_record_ids"] == ["event"]
    assert audit["uncited_event_record_ids"] == []
    assert audit["token_usage"]["total_tokens"] == 130
    assert audit["automatically_verified"] is False
    assert any("generated date" in x["reason"] for x in audit["manual_review"])


def test_summary_and_unknown_source_rejected():
    batch = [{"record_id": "known"}]
    with pytest.raises(ValueError, match="unknown source"):
        validate_chunk({"text": "周牧行动。", "source_record_ids": ["invented"],
                        "uncertain_record_ids": []}, batch)
    with pytest.raises(ValueError, match="summary"):
        validate_chunk({"text": "综上所述，周牧行动。", "source_record_ids": ["known"],
                        "uncertain_record_ids": []}, batch)


def test_sql_comments_not_sent_to_model():
    record = source("sql", 0, "-- future result\nINSERT INTO messages VALUES ('present');", "sql_statement")
    assert "future result" not in fragments(record, 2500)[0]["raw_content_fragment"]
    assert "INSERT INTO messages" in fragments(record, 2500)[0]["raw_content_fragment"]
