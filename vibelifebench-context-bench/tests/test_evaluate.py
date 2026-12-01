import json
import shutil
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from vibelifebench_context_bench.evaluate import (
    load_inputs, parse_response, run, sanitized_error,
)


PROJECT = Path(__file__).resolve().parents[1]


def fake_response(*, final="Yes", reasoning="Visible reasoning", finish="stop"):
    return {
        "id": "mock-response",
        "model": "deepseek-flash",
        "system_fingerprint": "mock-fingerprint",
        "choices": [{
            "index": 0, "finish_reason": finish,
            "message": {"role": "assistant", "content": final,
                        "reasoning_content": reasoning},
        }],
        "usage": {
            "prompt_tokens": 100, "completion_tokens": 20,
            "completion_tokens_details": {"reasoning_tokens": 17},
        },
    }


class FakeClient:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.calls = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls.append(kwargs)
        reply = next(self.replies)
        if isinstance(reply, Exception):
            raise reply
        return reply


@pytest.fixture
def isolated_project(tmp_path):
    source = PROJECT / "data/benchmark"
    target = tmp_path / "data/benchmark"
    shutil.copytree(source, target)
    return tmp_path, target, tmp_path / "results/deepseek_v4_1_flash"


def test_preflight_loads_all_48_and_stage_context_hashes(isolated_project):
    project, benchmark, _ = isolated_project
    rows, inputs, full_contexts = load_inputs(project, benchmark)
    assert len(rows) == 48
    assert len(inputs["contexts"]) == 48
    assert len(full_contexts) == 6
    assert all(row["_context"] for row in rows)


def test_mock_success_persists_raw_reasoning_and_resume(isolated_project):
    project, benchmark, results = isolated_project
    client = FakeClient([fake_response(final="Yes", reasoning="完整可见思考"),
                         fake_response(final="No", reasoning=None)])
    first = run(project, benchmark, results, limit=1, client=client)
    assert first["success"] == 1
    second = run(project, benchmark, results, limit=2, resume=True, client=client)
    assert second["success"] == 2
    assert len(client.calls) == 2
    assert all(call["extra_body"] == {"thinking": {"type": "enabled"}} for call in client.calls)
    assert all(call["reasoning_effort"] == "high" for call in client.calls)
    assert len(client.calls[0]["messages"]) == 2
    records = [json.loads(line) for line in (results / "responses.jsonl").read_text().splitlines()]
    assert {record["explanation"] for record in records} == {"完整可见思考", None}
    with_reasoning = next(record for record in records if record["explanation"])
    without_reasoning = next(record for record in records if record["explanation"] is None)
    assert with_reasoning["reasoning_source"] == "reasoning_content"
    assert without_reasoning["reasoning_missing_reason"] == "reasoning_content_not_returned"
    for record in records:
        assert json.loads((project / record["raw_response_file"]).read_text())["id"] == "mock-response"


def test_mock_abnormal_json_and_truncated_response_keep_raw(isolated_project):
    project, benchmark, results = isolated_project
    client = FakeClient([{"id": "bad", "choices": "not-a-list"},
                         fake_response(final="Yes", finish="length")])
    run(project, benchmark, results, limit=2, client=client)
    records = [json.loads(line) for line in (results / "responses.jsonl").read_text().splitlines()]
    assert {record["status"] for record in records} == {"unparseable", "incomplete"}
    bad = next(record for record in records if record["status"] == "unparseable")
    short = next(record for record in records if record["status"] == "incomplete")
    assert bad["raw_response_file"]
    assert short["answer"] == "Yes"
    assert json.loads((project / short["raw_response_file"]).read_text())["choices"][0]["finish_reason"] == "length"


def test_mock_api_failure_and_retry_attempts_are_separate(isolated_project):
    project, benchmark, results = isolated_project
    RateLimitError = type("RateLimitError", (Exception,), {})
    client = FakeClient([RateLimitError("temporary"), fake_response()])
    run(project, benchmark, results, limit=1, max_retries=1, client=client)
    record = json.loads(next((results / "response_records").glob("*.json")).read_text())
    assert record["status"] == "success"
    assert len(record["attempts"]) == 2
    assert (project / record["attempts"][0]["error_file"]).is_file()
    assert (project / record["attempts"][1]["raw_response_file"]).is_file()
    assert record["api_error"] is None


def test_mock_hard_api_failure_stays_recorded(isolated_project):
    project, benchmark, results = isolated_project
    client = FakeClient([RuntimeError("service rejected request")])
    run(project, benchmark, results, limit=1, client=client)
    record = json.loads(next((results / "response_records").glob("*.json")).read_text())
    assert record["status"] == "api_error"
    assert record["api_error"]
    assert record["raw_response_file"] is None
    assert (project / record["attempts"][0]["error_file"]).is_file()


def test_parse_response_does_not_invent_reasoning():
    parsed = parse_response(fake_response(final="No", reasoning=None))
    assert parsed["answer"] == "No"
    assert parsed["explanation"] is None
    assert parsed["reasoning_source"] is None
    assert "[REDACTED]" in sanitized_error(RuntimeError("sk-abcdefghijklmnopqrstuvwx"))


def test_full_mock_export_contains_every_input_and_response(isolated_project):
    project, benchmark, results = isolated_project
    client = FakeClient([fake_response() for _ in range(48)])
    counts = run(project, benchmark, results, client=client)
    assert counts["success"] == 48
    archive = results / "export_for_review.zip"
    assert archive.is_file()
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        index = json.loads(z.read("file_index.json"))
        assert len(index["question_mapping"]) == 48
        assert sum(name.endswith("/full_context.md") for name in names) == 6
        assert sum(name.endswith("_context.md") and "/stages/" in name for name in names) == 48
        assert sum("/raw_responses/" in name and name.endswith(".json") for name in names) == 48
        assert "results/deepseek_v4_1_flash/responses.jsonl" in names
