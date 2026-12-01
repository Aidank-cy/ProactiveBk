import json
from pathlib import Path

import pytest
import yaml

from vibelifebench_context_bench.extract import TASKS, extract_task, normalized_time, sha256


PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / "source" / "VibeLifeBench"


@pytest.mark.parametrize("domain,task_id", TASKS)
def test_stage_event_parsing_and_order(tmp_path, domain, task_id):
    summary = extract_task(SOURCE, tmp_path, domain, task_id)
    source_task = SOURCE / "eval_set" / domain / task_id
    stages = yaml.safe_load((source_task / "event.yaml").read_text())["stages"]
    expected = [(int(stage), item) for stage, items in stages.items() for item in items]
    records = [json.loads(line) for line in (tmp_path / domain / task_id / "records.jsonl").read_text().splitlines()]
    event_records = [r for r in records if r["source_file"].endswith("/event.yaml")]
    assert summary["stages"] == len(stages)
    assert summary["events"] == len(expected) == len(event_records)
    assert [r["stage_id"] for r in event_records] == sorted(r["stage_id"] for r in event_records)
    for stage in stages:
        times = [r["event_time"] for r in event_records if r["stage_id"] == int(stage)]
        assert times == sorted(times)
    assert {r["raw_content"]["id"] for r in event_records} == {e["id"] for _, e in expected}
    for r in event_records:
        assert r["event_time"] == normalized_time(r["raw_content"]["time"], r["stage_id"], task_id)
        assert (SOURCE / r["source_file"]).is_file()
        for related in r["related_files"]:
            assert (source_task / related).is_file()


@pytest.mark.parametrize("domain,task_id", TASKS)
def test_all_critical_sources_manifested_and_traceable(tmp_path, domain, task_id):
    extract_task(SOURCE, tmp_path, domain, task_id)
    source_task = SOURCE / "eval_set" / domain / task_id
    target = tmp_path / domain / task_id
    manifest = json.loads((target / "source_manifest.json").read_text())
    indexed = {item["path"]: item for item in manifest["files"]}
    critical = [source_task / name for name in ("task.md", "task.toml", "event.yaml")]
    critical += [p for folder in ("envs", "mutations", "workspace")
                 if (source_task / folder).exists() for p in (source_task / folder).rglob("*") if p.is_file()]
    for path in critical:
        relative = path.relative_to(SOURCE).as_posix()
        assert relative in indexed
        assert indexed[relative]["sha256"] == sha256(path)
    records = [json.loads(line) for line in (target / "records.jsonl").read_text().splitlines()]
    record_sources = {r["source_file"] for r in records}
    assert all(p.relative_to(SOURCE).as_posix() in record_sources for p in critical)
    for record in records:
        assert (SOURCE / record["source_file"]).is_file()
        assert record["record_id"] and record["source_reference"]
    assert "SQL statements indexed verbatim" in (target / "coverage_report.md").read_text()


def test_silent_mutation_visibility_and_initial_seed_uncertainty(tmp_path):
    extract_task(SOURCE, tmp_path, "litigation", "food_safety_dispute_33d")
    records = [json.loads(line) for line in (tmp_path / "litigation" / "food_safety_dispute_33d" / "records.jsonl").read_text().splitlines()]
    silent = [r for r in records if r["event_type"] == "mutation"]
    assert silent and all(r["available_time"] is None for r in silent)
    initial = [r for r in records if "/init.sql" in r["source_file"]]
    assert initial and all(r["uncertain"] and r["available_time"] is None for r in initial)
    staged_sql = [r for r in records if "mutation_" in r["source_file"] and r["event_type"] == "sql_statement"]
    assert staged_sql and all(r["stage_id"] is not None and r["available_time"] for r in staged_sql)


def test_jsonl_seed_is_indexed_as_initial_data(tmp_path):
    extract_task(SOURCE, tmp_path, "renovation", "office_fitout_15d")
    records = [json.loads(line) for line in (tmp_path / "renovation" / "office_fitout_15d" / "records.jsonl").read_text().splitlines()]
    seed_rows = [r for r in records if r["event_type"] == "jsonl_record"]
    assert seed_rows and all(r["visibility"] == "initial_queryable" and r["uncertain"] for r in seed_rows)
