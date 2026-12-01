"""Structural checks for generated Full Context artifacts.

These checks never certify factual fidelity; unresolved claims remain for review.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .extract import TASKS
from .narrative import ENTITY_RE, FIRST_PERSON_RE, SUMMARY_RE, load_records, raw_text


def validate_task(target: Path) -> dict:
    records = load_records(target / "records.jsonl")
    by_id = {record["record_id"]: record for record in records}
    sections = json.loads((target / "narrative_sections.json").read_text())
    body = (target / "full_context.md").read_text().strip()
    audit = json.loads((target / "context_audit.json").read_text())
    issues: list[str] = []
    stage_ids = [section.get("stage_id") for section in sections]
    expected_stages = sorted({record["stage_id"] for record in records
                              if record["source_file"].endswith("/event.yaml")})
    if stage_ids != expected_stages:
        issues.append("section Stage sequence does not match event.yaml")
    joined = "\n\n".join(section.get("text", "").strip() for section in sections if section.get("text", "").strip())
    if body != joined:
        issues.append("full_context.md differs from narrative_sections.json")
    used: set[str] = set()
    for section in sections:
        if not isinstance(section.get("text"), str) or not section["text"].strip():
            issues.append(f"empty section at Stage {section.get('stage_id')}")
        ids = section.get("source_record_ids", [])
        if not isinstance(ids, list):
            issues.append(f"invalid source_record_ids at Stage {section.get('stage_id')}")
            continue
        for item in ids:
            if item not in by_id:
                issues.append(f"unknown source record ID: {item}")
            elif by_id[item]["stage_id"] is not None and by_id[item]["stage_id"] > section.get("stage_id", -1):
                issues.append(f"future-stage source ID {item} in Stage {section.get('stage_id')}")
            else:
                used.add(item)
    event_ids = {record["record_id"] for record in records
                 if record["source_file"].endswith("/event.yaml")}
    uncited_events = sorted(event_ids - used)
    if uncited_events:
        issues.append(f"{len(uncited_events)} event.yaml records uncited")
    if SUMMARY_RE.search(body):
        issues.append("summary phrase detected")
    if FIRST_PERSON_RE.search(body):
        issues.append("possible first-person sentence detected")
    cited_text = "\n".join(raw_text(by_id[item]) for item in used)
    unsupported_entities = sorted(set(ENTITY_RE.findall(body)) - set(ENTITY_RE.findall(cited_text)))
    if unsupported_entities:
        issues.append(f"{len(unsupported_entities)} date, amount, or identifier strings are absent from cited records")
    result = {
        "stage_count": len(sections), "event_count": len(event_ids),
        "cited_event_count": len(event_ids) - len(uncited_events),
        "cited_record_count": len(used), "character_count": len(body),
        "uncited_event_record_ids": uncited_events,
        "unsupported_entity_strings": unsupported_entities,
        "automatic_issues": issues,
        "manual_review_required": [
            "Narrative factual fidelity, person names, source conflicts, and chronological prose order cannot be certified automatically.",
            "SQL effects and initial environment first-visible times remain uncertain.",
        ],
        "automatically_verified_as_factual": False,
        "generation_mode": audit.get("generation_mode", "unknown"),
    }
    (target / "context_validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return result


def main() -> None:
    project = Path(__file__).resolve().parents[2]
    for domain, task_id in TASKS:
        target = project / "data" / domain / task_id
        result = validate_task(target)
        print(f"{task_id}: {result['stage_count']} stages, {result['cited_event_count']}/{result['event_count']} events, "
              f"{result['character_count']} chars, {len(result['automatic_issues'])} automatic issues")


if __name__ == "__main__":
    main()
