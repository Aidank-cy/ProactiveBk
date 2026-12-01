"""Stage-wise, source-traceable Full Context generation."""

from __future__ import annotations

import argparse
import gzip
import json
import os
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .extract import TASKS

PROMPT_VERSION = "full-context-zh-v1"
INSTRUCTIONS = """将给定的 VibeLifeBench 原始记录改写为自然连贯的中文第三人称事实叙事。
只能依据给定记录写作。按记录的可见时间与 Stage 顺序推进。保留人物背景、目标、约束、金额、日期、编号、邮件、通知及状态变化。
不同来源冲突时分别归属于各自来源，不替其裁定。SQL 注释、README、评分规则不是独立的环境事实；SQL 语义不确定时不要猜测，列入 uncertain_record_ids。
不能添加总结、评论、建议、问题或未来 Stage 信息。不能使用第一人称；将原话转述为第三人称。
返回 JSON 对象，键为 text（仅故事正文）、source_record_ids（确实写入正文的来源 ID）、uncertain_record_ids（无法可靠转写的来源 ID）、conflicts（来源冲突的对象，含 record_ids 与 description）。
source_record_ids 只填给定 ID，不能以列出 ID 的方式代替正文。不得凭空添加事实。"""
SUMMARY_RE = re.compile(r"(?:截至目前|综上所述|回顾整个任务|总的来说|总而言之|总体来看|任务时间线到此)")
FIRST_PERSON_RE = re.compile(r"(?:^|[。！？\n])\s*(?:我|我们|咱们)")
ENTITY_RE = re.compile(r"(?:[¥￥]\s*\d[\d,.]*|\d[\d,.]*\s*元|20\d{2}[-/年]\d{1,2}(?:[-/月]\d{1,2}日?)?|\b(?:prov|ins|rule|case|NO)[_-][A-Za-z0-9_-]+\b)")


def raw_text(record: dict[str, Any]) -> str:
    content = record["raw_content"]
    if not isinstance(content, str):
        return json.dumps(content, ensure_ascii=False, sort_keys=True)
    if record["event_type"] == "sql_statement":
        # Upstream SQL comments may discuss future checks. They are retained in
        # the ledger, but are not facts to send to the narrative model.
        return "\n".join(line for line in content.splitlines() if not line.lstrip().startswith("--"))
    return content


def load_records(path: Path) -> list[dict[str, Any]]:
    if path.is_file():
        content = path.read_text()
    elif path.with_suffix(path.suffix + ".gz").is_file():
        with gzip.open(path.with_suffix(path.suffix + ".gz"), "rt", encoding="utf-8") as handle:
            content = handle.read()
    else:
        raise FileNotFoundError(path)
    records = [json.loads(line) for line in content.splitlines() if line.strip()]
    ids = [r["record_id"] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate record_id in {path}")
    return records


def ordered_records(records: list[dict[str, Any]]) -> dict[int, list[dict[str, Any]]]:
    """Initial material precedes Stage 0; staged source changes follow their event."""
    groups: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        if record["event_type"] == "source_document" and not record["source_file"].endswith(
            ("/workspace/USER.md", "/workspace/IDENTITY.md", "/workspace/PERSONA.md")
        ):
            # Developer instructions and task descriptions are provenance, not world facts.
            continue
        if record["event_type"] == "sql_statement" and not raw_text(record).strip():
            # Comments remain in the ledger but cannot become narrative facts.
            continue
        group = record["stage_id"] if record["stage_id"] is not None else 0
        groups[group].append(record)
    for stage, values in groups.items():
        values.sort(key=lambda r: (r["event_time"] or "", 0 if r["source_file"].endswith("/event.yaml") else 1,
                                   r["source_file"], r["source_reference"]))
    return dict(sorted(groups.items()))


def fragments(record: dict[str, Any], limit: int) -> list[dict[str, Any]]:
    """Split a single huge source without dropping bytes of its raw content."""
    content = raw_text(record)
    template = {"record_id": record["record_id"], "part": 0, "parts": 0,
                "event_type": record["event_type"], "event_time": record["event_time"],
                "available_time": record["available_time"], "visibility": record["visibility"],
                "source_file": record["source_file"], "source_reference": record["source_reference"],
                "raw_content_fragment": ""}
    pieces: list[str] = []
    cursor = 0
    while cursor < len(content) or not pieces:
        low, high = 1, min(len(content) - cursor, limit)
        if not high:
            pieces.append("")
            break
        best = 0
        while low <= high:
            middle = (low + high) // 2
            template["raw_content_fragment"] = content[cursor:cursor + middle]
            if len(json.dumps(template, ensure_ascii=False)) + 80 <= limit:
                best = middle
                low = middle + 1
            else:
                high = middle - 1
        if not best:
            raise ValueError(f"Cannot fit source fragment {record['record_id']} within limit")
        pieces.append(content[cursor:cursor + best])
        cursor += best
    return [{**template, "part": i + 1, "parts": len(pieces), "raw_content_fragment": piece}
            for i, piece in enumerate(pieces)]


def make_batches(records: list[dict[str, Any]], max_input_chars: int) -> list[list[dict[str, Any]]]:
    if max_input_chars < 2500:
        raise ValueError("--max-input-chars must be at least 2500")
    batches: list[list[dict[str, Any]]] = []
    batch: list[dict[str, Any]] = []
    used = 0
    for record in records:
        for fragment in fragments(record, max_input_chars):
            encoded = json.dumps(fragment, ensure_ascii=False)
            size = len(encoded)
            if size > max_input_chars:
                raise ValueError(f"Cannot fit source fragment {record['record_id']} within limit")
            if batch and used + size > max_input_chars:
                batches.append(batch)
                batch, used = [], 0
            batch.append(fragment)
            used += size
    if batch:
        batches.append(batch)
    return batches


def plan_task(records: list[dict[str, Any]], max_input_chars: int) -> dict[str, Any]:
    groups = ordered_records(records)
    batches = {stage: make_batches(values, max_input_chars) for stage, values in groups.items()}
    return {"groups": groups, "batches": batches,
            "stages": len(groups), "calls": sum(len(v) for v in batches.values()),
            "estimated_input_chars": sum(len(json.dumps(batch, ensure_ascii=False)) for stage in batches for batch in batches[stage]),
            "estimated_input_tokens": sum(len(json.dumps(batch, ensure_ascii=False)) for stage in batches for batch in batches[stage]) // 2,
            "excluded_reference_records": len(records) - sum(len(v) for v in groups.values())}


def validate_chunk(response: dict[str, Any], batch: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    allowed = {part["record_id"] for part in batch}
    used = response.get("source_record_ids")
    uncertain = response.get("uncertain_record_ids", [])
    if not isinstance(response.get("text"), str) or not isinstance(used, list) or not isinstance(uncertain, list):
        raise ValueError("Model output must contain text, source_record_ids, uncertain_record_ids")
    if not set(used).issubset(allowed) or not set(uncertain).issubset(allowed):
        raise ValueError("Model returned unknown source record ID")
    if SUMMARY_RE.search(response["text"]):
        raise ValueError("Model output contains a summary phrase")
    return used, uncertain


def generate_task(records: list[dict[str, Any]], max_input_chars: int, model: str,
                  client: Any, max_output_tokens: int = 3000) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    plan = plan_task(records, max_input_chars)
    sections: list[dict[str, Any]] = []
    review: list[dict[str, Any]] = []
    conflicts: list[dict[str, Any]] = []
    coverage: set[str] = set()
    usage = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    previous_tail = ""
    for stage, batches in plan["batches"].items():
        chunks: list[str] = []
        section_ids: set[str] = set()
        for index, batch in enumerate(batches):
            payload = {"stage": stage, "batch": index + 1, "batch_count": len(batches),
                       "previous_narrative_tail_for_style_only": previous_tail[-500:], "source_records": batch}
            response = client.responses.create(
                model=model, instructions=INSTRUCTIONS,
                input=json.dumps(payload, ensure_ascii=False),
                text={"format": {"type": "json_object"}},
                max_output_tokens=max_output_tokens,
            )
            try:
                parsed = json.loads(response.output_text)
            except (json.JSONDecodeError, TypeError) as exc:
                raise ValueError(f"Invalid model JSON at stage {stage}, batch {index + 1}") from exc
            used, uncertain = validate_chunk(parsed, batch)
            chunks.append(parsed["text"].strip())
            section_ids.update(used)
            coverage.update(used)
            review.extend({"record_id": item, "reason": "model marked source as uncertain", "stage": stage} for item in uncertain)
            for conflict in parsed.get("conflicts", []):
                if isinstance(conflict, dict) and set(conflict.get("record_ids", [])).issubset({x["record_id"] for x in batch}):
                    conflicts.append({"stage": stage, **conflict})
            if response.usage:
                for key in usage:
                    usage[key] += getattr(response.usage, key, 0) or 0
            previous_tail = parsed["text"]
        section_text = "\n\n".join(x for x in chunks if x)
        sections.append({"stage_id": stage, "text": section_text,
                         "source_record_ids": sorted(section_ids), "batch_count": len(batches)})
    processed_ids = {r["record_id"] for values in plan["groups"].values() for r in values}
    event_ids = {r["record_id"] for r in records if r["source_file"].endswith("/event.yaml")}
    missing_events = sorted(event_ids - coverage)
    review.extend({"record_id": item, "reason": "stage event was not cited in generated narrative"} for item in missing_events)
    review.extend({"record_id": item, "reason": "processed input not cited in generated narrative"}
                  for item in sorted(processed_ids - coverage - event_ids))
    full_text = "\n\n".join(s["text"] for s in sections if s["text"])
    source_by_id = {r["record_id"]: r for r in records}
    source_corpus = "\n".join(raw_text(source_by_id[item]) for item in coverage)
    unsupported_entities = sorted(set(ENTITY_RE.findall(full_text)) - set(ENTITY_RE.findall(source_corpus)))
    review.extend({"entity": item, "reason": "generated date, amount, or identifier not matched verbatim in cited source"}
                  for item in unsupported_entities)
    if SUMMARY_RE.search(full_text):
        review.append({"reason": "summary phrase detected in final text"})
    if FIRST_PERSON_RE.search(full_text):
        review.append({"reason": "possible first-person narration detected"})
    # These checks cannot prove prose truth, person identity, or conflict completeness.
    review.append({"reason": "manual review required: factual fidelity, third-person voice, person names, and conflicting source claims"})
    audit = {"prompt_version": PROMPT_VERSION, "model": model,
             "generated_at": datetime.now(timezone.utc).isoformat(), "token_usage": usage,
             "stage_count": len(sections), "planned_calls": plan["calls"],
             "processed_record_count": len(processed_ids), "cited_record_count": len(coverage),
             "event_record_count": len(event_ids), "uncited_event_record_ids": missing_events,
             "uncited_record_ids": sorted(processed_ids - coverage),
             "conflicts": conflicts, "manual_review": review,
             "automatically_verified": False}
    return sections, audit


def main() -> None:
    parser = argparse.ArgumentParser()
    project = Path(__file__).resolve().parents[2]
    parser.add_argument("--data", type=Path, default=project / "data")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--max-input-chars", type=int, default=12000)
    parser.add_argument("--max-output-tokens", type=int, default=3000)
    args = parser.parse_args()
    if not args.dry_run and (not os.getenv("OPENAI_API_KEY") or not os.getenv("OPENAI_MODEL")):
        parser.error("OPENAI_API_KEY and OPENAI_MODEL are required for generation; use --dry-run to inspect batches")
    client = None
    if not args.dry_run:
        from openai import OpenAI
        client = OpenAI()
    for domain, task_id in TASKS:
        target = args.data / domain / task_id
        records = load_records(target / "records.jsonl")
        plan = plan_task(records, args.max_input_chars)
        if args.dry_run:
            planned_ids = {r["record_id"] for values in plan["groups"].values() for r in values}
            event_ids = {r["record_id"] for r in records if r["source_file"].endswith("/event.yaml")}
            report = {"task": task_id, "dry_run": True, "stage_count": plan["stages"],
                      "planned_calls": plan["calls"], "estimated_input_chars": plan["estimated_input_chars"],
                      "estimated_input_tokens_rough": plan["estimated_input_tokens"],
                      "planned_record_count": len(planned_ids),
                      "planned_event_count": len(event_ids & planned_ids),
                      "unplanned_event_record_ids": sorted(event_ids - planned_ids),
                      "uncertain_input_record_count": sum(r["uncertain"] for r in records if r["record_id"] in planned_ids),
                      "excluded_reference_records": plan["excluded_reference_records"],
                      "stages": {str(stage): {"record_count": len(plan["groups"][stage]),
                                              "batch_count": len(plan["batches"][stage])}
                                 for stage in plan["groups"]},
                      "manual_review_required": [
                          "initial environment first-visible timestamps are unspecified",
                          "SQL statements are preserved but database effects are not semantically resolved",
                          "SQL, JSON, and JSONL seed representations may overlap",
                          "model narrative and conflicts cannot be validated without an actual API response",
                      ],
                      "model": os.getenv("OPENAI_MODEL"), "max_input_chars": args.max_input_chars}
            (target / "narrative_dry_run.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
            print(json.dumps(report, ensure_ascii=False))
            continue
        sections, audit = generate_task(records, args.max_input_chars, os.environ["OPENAI_MODEL"], client,
                                        args.max_output_tokens)
        (target / "context_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n")
        if audit["uncited_event_record_ids"]:
            raise RuntimeError(f"{task_id}: {len(audit['uncited_event_record_ids'])} stage events uncited; see context_audit.json")
        (target / "narrative_sections.json").write_text(json.dumps(sections, ensure_ascii=False, indent=2) + "\n")
        full_text = "\n\n".join(section["text"] for section in sections if section["text"])
        (target / "full_context.md").write_text(full_text + "\n")
        print(json.dumps({"task": task_id, "stage_count": len(sections), "characters": len(full_text),
                          "uncited_events": len(audit["uncited_event_record_ids"]),
                          "manual_review": len(audit["manual_review"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
