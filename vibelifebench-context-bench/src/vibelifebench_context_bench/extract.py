"""Loss-aware indexing of upstream event and task-local source files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import subprocess
import tomllib
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict

TASKS = (
    ("litigation", "food_safety_dispute_33d"),
    ("renovation", "office_fitout_15d"),
)
SOURCE_COMMIT = "cd21b2cb5d18a81b0fcdb4a948889a2148f48958"


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")
    record_id: str
    domain: str
    task_id: str
    stage_id: int | None
    event_time: str | None
    available_time: str | None
    event_type: str
    source_file: str
    source_reference: str
    raw_content: Any
    related_files: list[str]
    uncertain: bool = False
    uncertainty_reason: str | None = None
    visibility: str


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalized_time(raw: Any, stage: int, task_id: str) -> str:
    value = str(raw)
    if task_id == "office_fitout_15d" and "T" not in value:
        day = date(2026, 7, 1) + timedelta(days=stage)
        value = f"{day.isoformat()}T{value or '09:00'}:00+08:00"
    return datetime.fromisoformat(value).isoformat()


def sql_statements(content: str) -> list[tuple[int, int, str]]:
    """Preserve each SQLite-complete statement, including preceding comments."""
    result: list[tuple[int, int, str]] = []
    lines: list[str] = []
    start = 1
    for number, line in enumerate(content.splitlines(keepends=True), 1):
        lines.append(line)
        if sqlite3.complete_statement("".join(lines)):
            result.append((start, number, "".join(lines)))
            lines = []
            start = number + 1
    if lines and "".join(lines).strip():
        result.append((start, len(content.splitlines()), "".join(lines)))
    return result


def record_from(
    domain: str, task_id: str, source_file: str, source_reference: str,
    raw_content: Any, event_type: str, stage_id: int | None = None,
    event_time: str | None = None, available_time: str | None = None,
    related_files: list[str] | None = None, visibility: str = "unknown",
    uncertainty_reason: str | None = None,
) -> Record:
    identity = f"{source_file}#{source_reference}"
    return Record(
        record_id=hashlib.sha256(identity.encode()).hexdigest()[:20], domain=domain,
        task_id=task_id, stage_id=stage_id, event_time=event_time,
        available_time=available_time, event_type=event_type, source_file=source_file,
        source_reference=source_reference, raw_content=raw_content,
        related_files=related_files or [], visibility=visibility,
        uncertain=uncertainty_reason is not None, uncertainty_reason=uncertainty_reason,
    )


def extract_task(repo: Path, output: Path, domain: str, task_id: str) -> dict[str, Any]:
    task = repo / "eval_set" / domain / task_id
    if not task.is_dir():
        raise FileNotFoundError(task)
    config = tomllib.loads((task / "task.toml").read_text())
    timeline = yaml.safe_load((task / "event.yaml").read_text())
    stages = timeline["stages"]
    if not isinstance(stages, dict):
        raise ValueError(f"Invalid stages in {task}")
    event_records: list[Record] = []
    applied: dict[str, list[tuple[int, str]]] = {}
    missing: list[str] = []
    for stage_key, entries in stages.items():
        stage = int(stage_key)
        if not isinstance(entries, list):
            raise ValueError(f"Invalid stage {stage} in {task}")
        for index, event in enumerate(entries):
            if not isinstance(event, dict):
                raise ValueError(f"Invalid event in stage {stage}")
            when = normalized_time(event["time"], stage, task_id)
            related: list[str] = []
            for action in event.get("apply", []):
                path = action.get("sql_file")
                if not path:
                    missing.append(f"unsupported apply in {event.get('id')}: {action}")
                    continue
                related.append(path)
                applied.setdefault(path, []).append((stage, when))
                if not (task / path).is_file():
                    missing.append(f"missing referenced file: {path}")
            visible = event.get("kind") != "mutation" and not event.get("silent", False)
            event_records.append(record_from(
                domain, task_id, str((task / "event.yaml").relative_to(repo)),
                f"/stages/{stage}/{index}", event, event.get("kind", "unknown"),
                stage, when, when if visible else None, related,
                "delivered" if visible else "queryable_after_apply" if related else "unknown",
                None if visible or related else "event has no confirmed Agent-visible delivery",
            ))

    files = [p for p in task.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    files.sort()
    records = list(event_records)
    manifest_files: list[dict[str, Any]] = []
    unsupported: list[str] = []
    for path in files:
        rel_task = path.relative_to(task).as_posix()
        rel_repo = path.relative_to(repo).as_posix()
        kind = "indexed" if path.parts[len(task.parts)] in {"envs", "mutations", "workspace"} else "reference_only"
        if rel_task in {"task.md", "task.toml", "run.toml"}:
            kind = "indexed"
        if rel_task == "event.yaml":
            kind = "event_parsed"
        if path.suffix == ".py":
            kind = "reference_only"
        entry = {"path": rel_repo, "sha256": sha256(path), "bytes": path.stat().st_size, "handling": kind}
        manifest_files.append(entry)
        if kind != "indexed":
            continue
        content = path.read_text(encoding="utf-8")
        mutations = applied.get(rel_task, [])
        stage_id, event_time = mutations[0] if mutations else (None, None)
        if rel_task.startswith("envs/") and path.suffix in {".sql", ".json", ".jsonl"} and not mutations and "mutation" not in path.name:
            visibility = "initial_queryable"
            available = None
            reason = "initial environment exists before stage 0; exact first-visible time is not specified"
        elif mutations:
            visibility = "queryable_after_apply"
            available = event_time
            reason = None
        else:
            visibility = "unknown"
            available = None
            reason = "source file is not linked to a stage or delivery time"
        if path.suffix == ".sql":
            for start, end, statement in sql_statements(content):
                # Raw SQL is indexed, never executed or interpreted as a database fact.
                records.append(record_from(domain, task_id, rel_repo, f"L{start}-L{end}",
                    statement, "sql_statement", stage_id, event_time, available,
                    [], visibility, reason))
            unsupported.append(f"{rel_task}: SQL statements indexed verbatim; database effects not semantically resolved")
        elif path.suffix == ".jsonl":
            for number, line in enumerate(content.splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    raw = json.loads(line)
                except json.JSONDecodeError as exc:
                    missing.append(f"{rel_task}: invalid JSONL line {number}: {exc}")
                    raw = line
                records.append(record_from(domain, task_id, rel_repo, f"L{number}",
                    raw, "jsonl_record", stage_id, event_time, available, [], visibility, reason))
        elif path.suffix == ".json":
            try:
                raw = json.loads(content)
            except json.JSONDecodeError as exc:
                missing.append(f"{rel_task}: invalid JSON: {exc}")
                raw = content
            records.append(record_from(domain, task_id, rel_repo, "/", raw,
                "json_document", stage_id, event_time, available, [], visibility, reason))
        elif path.suffix in {".md", ".toml"}:
            records.append(record_from(domain, task_id, rel_repo, "whole_file", content,
                "source_document", stage_id, event_time, available, [], visibility, reason))
        else:
            missing.append(f"{rel_task}: unsupported file format {path.suffix}")
            records.append(record_from(domain, task_id, rel_repo, "whole_file", content,
                "unparsed_source", stage_id, event_time, available, [], visibility,
                "format unsupported; raw text preserved"))
    # Referenced files must be accounted for even when outside the indexed groups.
    for rel in applied:
        if rel not in {p.relative_to(task).as_posix() for p in files}:
            missing.append(f"referenced but not inventoried: {rel}")
    records.sort(key=lambda r: (r.stage_id if r.stage_id is not None else -1,
                               r.event_time or "", r.source_file, r.source_reference))
    target = output / domain / task_id
    target.mkdir(parents=True, exist_ok=True)
    (target / "records.jsonl").write_text("".join(r.model_dump_json() + "\n" for r in records))
    commit = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    manifest = {"upstream_url": "https://github.com/evolvent-ai/VibeLifeBench", "upstream_commit": commit,
                "task": f"{domain}/{task_id}", "files": manifest_files}
    (target / "source_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    kinds = Counter(r.event_type for r in event_records)
    report = [f"# Coverage: {domain}/{task_id}", "", f"Upstream commit: `{commit}`.",
              f"Stages: **{len(stages)}**. Timeline events: **{len(event_records)}**. Ledger records: **{len(records)}**.",
              "", "## Event types", ""]
    report.extend(f"- {kind}: {count}" for kind, count in sorted(kinds.items()))
    report += ["", "## Indexed sources", ""]
    report.extend(f"- `{x['path']}` ({x['handling']}, SHA-256 `{x['sha256']}`)" for x in manifest_files if x["handling"] != "reference_only")
    report += ["", "## Uncertainty and limitations", "",
               "- Initial seed files have no exact first-visible timestamp; records are marked uncertain.",
               "- Raw SQL is preserved per complete statement and is not executed. SQL effects, including updates, joins, or conditions, are not inferred.",
               "- SQL comments and source READMEs are provenance, not independently verified world facts. Embedded dates in SQL/JSON are preserved but not promoted to event_time without a format-specific rule.",
               "- SQL, JSON, and JSONL seed representations may overlap; no deduplication or precedence is inferred.",
               "- Silent mutation events are not treated as delivered messages; their linked data becomes queryable at the event time.",
               "- Reference-only task.py and rubrics are inventoried but not promoted to environment facts."]
    if task_id == "office_fitout_15d":
        report.append("- HH:MM event dates follow task.py: Stage 0 = 2026-07-01, with one day added per Stage.")
    report += ["", "## Unhandled or missing", ""]
    report.extend(f"- {item}" for item in missing) if missing else report.append("- None; all task-local source files are inventoried.")
    report += ["", "## SQL semantic parsing boundary", ""]
    report.extend(f"- `{item}`" for item in unsupported)
    (target / "coverage_report.md").write_text("\n".join(report) + "\n")
    return {"task": task_id, "stages": len(stages), "events": len(event_records),
            "records": len(records), "missing": len(missing), "sql_files": len(unsupported)}


def main() -> None:
    parser = argparse.ArgumentParser()
    project = Path(__file__).resolve().parents[2]
    parser.add_argument("--source", type=Path, default=project / "source" / "VibeLifeBench")
    parser.add_argument("--output", type=Path, default=project / "data")
    args = parser.parse_args()
    for domain, task_id in TASKS:
        print(json.dumps(extract_task(args.source, args.output, domain, task_id), ensure_ascii=False))


if __name__ == "__main__":
    main()
