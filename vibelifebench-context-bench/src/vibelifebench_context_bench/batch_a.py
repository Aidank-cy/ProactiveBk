"""Build the six-task, stage-based Perception/Search benchmark from supplied prose."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from .batch_a_specs import PROMPT_VERSION, SPECS
from .narrative import FIRST_PERSON_RE, SUMMARY_RE


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question_id: str
    task_id: str
    domain: str
    stage_id: str
    cutoff_time: str
    ability: Literal["perception", "search"]
    context_file: str
    question: str
    ground_truth: Literal["Yes", "No"]
    explanation: str
    evidence_quotes: list[str]
    evidence_locations: list[dict]
    needs_review: bool
    review_reasons: list[str]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def paragraphs_with_spans(text: str) -> list[tuple[str, int, int]]:
    """Return nonempty Markdown paragraphs with exact original character spans."""
    result: list[tuple[str, int, int]] = []
    start = 0
    for match in re.finditer(r"\n\s*\n", text):
        segment = text[start:match.start()]
        if segment.strip():
            left = len(segment) - len(segment.lstrip())
            right = len(segment.rstrip())
            result.append((segment.strip(), start + left, start + right))
        start = match.end()
    segment = text[start:]
    if segment.strip():
        left = len(segment) - len(segment.lstrip())
        right = len(segment.rstrip())
        result.append((segment.strip(), start + left, start + right))
    return result


def selected_specs(specs: list[dict], stage_count: int) -> list[dict]:
    if not 1 <= stage_count <= len(specs):
        raise ValueError(f"--stages must be 1..{len(specs)} for the curated Batch A question bank")
    if stage_count == 4:
        return specs
    indexes = {1: [3], 2: [0, 3], 3: [0, 2, 3]}[stage_count]
    return [specs[index] for index in indexes]


def stage_context(paragraphs: list[tuple[str, int, int]], task_id: str,
                  cutoff: int) -> tuple[str, str]:
    content = "\n\n".join(part[0] for part in paragraphs[1:cutoff + 1])
    note = "仅移除 Markdown 标题并按事件段落截断；两种 Context 均保留该时间点前完整原文，未改写事实。"
    if task_id == "chengdu_deposit_dispute_recovery_26d" and cutoff < 13:
        # The supplied draft's opening paragraphs refer ahead to the June 12
        # intermediary proposal. Remove only these forward references until
        # that email enters the stage, preserving all current facts.
        changes = [
            ("，后续代理人来信还使用了Agent Zoe的署名", ""),
            ("；这与后来中介提出的代收账户并不是同一个收款关系", ""),
        ]
        for old, new in changes:
            if content.count(old) != 1:
                raise ValueError(f"Expected unique forward reference in {task_id}: {old}")
            content = content.replace(old, new)
        note = "移除标题和截断点之后的信息；早期段落对后续中介来信、代收账户的提前引用已删，相关事实在到达后续 Stage 时恢复。"
    return content + "\n", note


def make_question(item: dict, spec: dict, stage_id: str, ability: str,
                  context: str, context_path: Path, project: Path,
                  cutoff_paragraph: int) -> Question:
    design = spec[ability]
    locations = []
    for quote in design["evidence_quotes"]:
        start = context.find(quote)
        if start < 0:
            raise ValueError(f"Evidence not in {item['task_id']} {stage_id} {ability}: {quote}")
        paragraph_index = context[:start].count("\n\n") + 1
        locations.append({"paragraph_index": paragraph_index, "start_char": start,
                          "end_char": start + len(quote)})
    if ability == "search" and not any(place["paragraph_index"] < cutoff_paragraph for place in locations):
        raise ValueError(f"Search question lacks earlier evidence: {item['task_id']} {stage_id}")
    try:
        context_file = context_path.relative_to(project).as_posix()
    except ValueError:
        context_file = str(context_path)
    return Question(
        question_id=f"{item['domain_folder']}.{item['task_id']}.{stage_id}.{ability}",
        task_id=item["task_id"], domain=item["domain_folder"], stage_id=stage_id,
        cutoff_time=spec["cutoff_time"], ability=ability,
        context_file=context_file,
        question=design["question"], ground_truth=design["ground_truth"],
        explanation=design["explanation"], evidence_quotes=design["evidence_quotes"],
        evidence_locations=locations, needs_review=True,
        review_reasons=["事实支持和 Perception/Search 能力分类尚待独立人工复核"],
    )


def validate_question(question: Question, project: Path) -> list[str]:
    issues = []
    path = project / question.context_file
    if not path.is_file():
        return [f"missing context: {question.context_file}"]
    context = path.read_text(encoding="utf-8")
    if len(question.evidence_quotes) != len(question.evidence_locations) or not question.evidence_quotes:
        issues.append(f"invalid evidence count: {question.question_id}")
    for quote, location in zip(question.evidence_quotes, question.evidence_locations):
        start, end = location["start_char"], location["end_char"]
        if context[start:end] != quote:
            issues.append(f"evidence span mismatch: {question.question_id}")
        if quote not in context:
            issues.append(f"evidence missing: {question.question_id}")
        if context[:start].count("\n\n") + 1 != location["paragraph_index"]:
            issues.append(f"evidence paragraph mismatch: {question.question_id}")
    return issues


def generate_task(item: dict, project: Path, output: Path, stage_count: int,
                  seed: int, resume: bool) -> tuple[list[Question], dict]:
    source = project / item["active_context_path"]
    raw = source.read_bytes()
    text = raw.decode("utf-8")
    paragraphs = paragraphs_with_spans(text)
    if not paragraphs or not paragraphs[0][0].startswith("# "):
        raise ValueError(f"Unexpected supplied Full Context structure: {source}")
    task_id = item["task_id"]
    chosen = selected_specs(SPECS[task_id], stage_count)
    dest = output / item["domain_folder"] / task_id
    dest.mkdir(parents=True, exist_ok=True)
    full_copy = dest / "full_context.md"
    if full_copy.exists() and full_copy.read_bytes() != raw:
        raise ValueError(f"Output Full Context differs from supplied original: {full_copy}")
    if not full_copy.exists():
        full_copy.write_bytes(raw)
    question_rows: list[Question] = []
    selection_rows = []
    previous_cutoff = 0
    for number, spec in enumerate(chosen, 1):
        cutoff = spec["cutoff_paragraph"]
        if not previous_cutoff < cutoff < len(paragraphs):
            raise ValueError(f"Nonmonotone or invalid cutoff for {task_id}")
        previous_cutoff = cutoff
        stage_id = f"stage_{number:02d}"
        stage_dir = dest / "stages" / stage_id
        stage_dir.mkdir(parents=True, exist_ok=True)
        context, change_note = stage_context(paragraphs, task_id, cutoff)
        stage_key = sha256(json.dumps({"source_sha256": sha256(raw), "spec": spec,
                                       "seed": seed, "stage_count": stage_count,
                                       "version": PROMPT_VERSION}, ensure_ascii=False,
                                      sort_keys=True).encode())
        marker = stage_dir / "stage_meta.json"
        files = [stage_dir / "perception_context.md", stage_dir / "search_context.md", stage_dir / "questions.json"]
        use_existing = False
        if resume and marker.is_file() and all(path.is_file() for path in files):
            old = json.loads(marker.read_text())
            if old.get("stage_key") == stage_key and all(path.read_text() == context for path in files[:2]):
                existing = json.loads(files[2].read_text())
                if len(existing) == 2:
                    old_questions = [Question.model_validate(value) for value in existing]
                    if not any(validate_question(q, project) for q in old_questions):
                        question_rows.extend(old_questions)
                        use_existing = True
        if not use_existing:
            files[0].write_text(context, encoding="utf-8")
            files[1].write_text(context, encoding="utf-8")
            questions = [make_question(item, spec, stage_id, ability, context,
                                       stage_dir / f"{ability}_context.md", project, cutoff)
                         for ability in ("perception", "search")]
            write_json(files[2], [q.model_dump() for q in questions])
            write_json(marker, {"stage_key": stage_key, "stage_id": stage_id,
                                "source_sha256": sha256(raw), "cutoff_time": spec["cutoff_time"],
                                "cutoff_paragraph": cutoff, "prompt_version": PROMPT_VERSION,
                                "seed": seed, "stage_count": stage_count})
            question_rows.extend(questions)
        selection_rows.append({
            "stage_id": stage_id, "cutoff_time": spec["cutoff_time"],
            "cutoff_paragraph_index": cutoff,
            "cutoff_position": {"end_char_exclusive": paragraphs[cutoff][2]},
            "cutoff_boundary_note": spec.get("cutoff_boundary_note"),
            "selection_reason": spec["reason"],
            "events_before": [{"paragraph_index": index,
                               "event_excerpt": paragraphs[index][0].split("。", 1)[0] + "。"}
                              for index in range(1, cutoff + 1)],
            "context_sha256": sha256(context.encode("utf-8")),
            "context_change_note": change_note,
        })
    write_json(dest / "stage_selection.json", selection_rows)
    return question_rows, {"task_id": task_id, "domain": item["domain_folder"],
                           "status": "generated_needs_human_review", "source_context": item["active_context_path"],
                           "source_sha256": sha256(raw), "stage_count": len(chosen),
                           "question_count": len(question_rows)}


def review_markdown(questions: list[Question], selections: dict[str, list[dict]]) -> str:
    lines = ["# Batch A Question Review", "", "全部题目已通过结构和证据原文检查；事实支持与能力分类仍需人工审查。", ""]
    grouped: dict[str, dict[str, list[Question]]] = {}
    for question in questions:
        grouped.setdefault(question.domain, {}).setdefault(question.task_id, []).append(question)
    for domain, tasks in grouped.items():
        lines.extend([f"## {domain}", ""])
        for task_id, rows in tasks.items():
            lines.extend([f"### {task_id}", ""])
            by_stage: dict[str, list[Question]] = {}
            for row in rows:
                by_stage.setdefault(row.stage_id, []).append(row)
            stage_meta = {row["stage_id"]: row for row in selections[task_id]}
            for stage_id, stage_questions in by_stage.items():
                meta = stage_meta[stage_id]
                lines.extend([f"#### {stage_id} — {meta['cutoff_time']}", "",
                              f"截断位置：原始 Markdown 第 {meta['cutoff_paragraph_index']} 个事件段落后，字符位置 {meta['cutoff_position']['end_char_exclusive']}。",
                              f"选择原因：{meta['selection_reason']}",
                              f"Context 修改：{meta['context_change_note']}", ""])
                for question in stage_questions:
                    lines.extend([f"**{question.ability.capitalize()}**：{question.question}", "",
                                  f"答案：**{question.ground_truth}**。{question.explanation}", "",
                                  "证据：", ""])
                    for quote, location in zip(question.evidence_quotes, question.evidence_locations):
                        lines.append(f"- “{quote}”（段落 {location['paragraph_index']}，字符 {location['start_char']}–{location['end_char']}）")
                    lines.extend(["", "状态：`needs_review`。", ""])
    return "\n".join(lines).rstrip() + "\n"


def run(project: Path, output: Path, scope: Path, stage_count: int,
        seed: int, resume: bool = True) -> dict:
    active = json.loads(scope.read_text(encoding="utf-8"))["active_tasks"]
    if len(active) != 6 or {item["task_id"] for item in active} != set(SPECS):
        raise ValueError("Batch A requires exactly the six selected tasks")
    all_questions: list[Question] = []
    task_rows = []
    selections = {}
    for item in active:
        questions, task_info = generate_task(item, project, output, stage_count, seed, resume)
        all_questions.extend(questions)
        task_rows.append(task_info)
        selection_path = output / item["domain_folder"] / item["task_id"] / "stage_selection.json"
        selections[item["task_id"]] = json.loads(selection_path.read_text())
    if len(all_questions) != 6 * stage_count * 2:
        raise ValueError("Unexpected question count")
    if len({q.question_id for q in all_questions}) != len(all_questions):
        raise ValueError("Duplicate question ID")
    issues = [issue for q in all_questions for issue in validate_question(q, project)]
    for task in task_rows:
        rows = [q for q in all_questions if q.task_id == task["task_id"]]
        source_paragraphs = paragraphs_with_spans((project / task["source_context"]).read_text())
        if [q.stage_id for q in rows if q.ability == "perception"] != [f"stage_{i:02d}" for i in range(1, stage_count + 1)]:
            issues.append(f"Stage ordering mismatch: {task['task_id']}")
        for selection in selections[task["task_id"]]:
            stage = selection["stage_id"]
            context = (project / next(q.context_file for q in rows if q.stage_id == stage)).read_text()
            expected, _ = stage_context(source_paragraphs, task["task_id"], selection["cutoff_paragraph_index"])
            if context != expected:
                issues.append(f"Context has altered or future paragraphs: {task['task_id']} {stage}")
            if sha256(context.encode()) != selection["context_sha256"]:
                issues.append(f"Context hash mismatch: {task['task_id']} {stage}")
            if context.lstrip().startswith("#") or FIRST_PERSON_RE.search(context):
                issues.append(f"Context is not third-person narrative: {task['task_id']} {stage}")
            if SUMMARY_RE.search(context):
                issues.append(f"Context has a summary phrase: {task['task_id']} {stage}")
        times = [selection["cutoff_time"] for selection in selections[task["task_id"]]]
        if times != sorted(times):
            issues.append(f"Cutoff times out of order: {task['task_id']}")
        for stage in {q.stage_id for q in rows}:
            pair = [q for q in rows if q.stage_id == stage]
            if len(pair) != 2 or pair[0].question == pair[1].question:
                issues.append(f"Ability pair invalid: {task['task_id']} {stage}")
    labels = Counter(q.ground_truth for q in all_questions)
    output.mkdir(parents=True, exist_ok=True)
    (output / "questions.jsonl").write_text("".join(q.model_dump_json() + "\n" for q in all_questions), encoding="utf-8")
    (output / "question_review.md").write_text(review_markdown(all_questions, selections), encoding="utf-8")
    manifest = {"batch": "A", "generation_mode": "curated_deterministic_no_api",
                "prompt_version": PROMPT_VERSION, "generated_at": datetime.now(timezone.utc).isoformat(),
                "config": {"stage_count_per_task": stage_count, "seed": seed, "resume": resume,
                           "context_policy": "supplied narrative prefix, title removed; two early Chengdu forward references removed until their events"},
                "tasks": task_rows, "total_stages": 6 * stage_count,
                "total_questions": len(all_questions), "label_distribution": dict(labels),
                "all_questions_need_review": True}
    write_json(output / "benchmark_manifest.json", manifest)
    validation_lines = ["# Batch A Validation", "",
                        f"Tasks: {len(task_rows)}; Stages: {6 * stage_count}; Questions: {len(all_questions)}.",
                        f"Yes: {labels['Yes']}; No: {labels['No']}.",
                        "All evidence quotes were checked against the exact Stage Context and their character offsets.",
                        "Contexts are supplied narrative prefixes; no future paragraph is included. Two explicit forward references in early Chengdu text are removed until the corresponding intermediary events.",
                        "Each Search item has at least one evidence quote before its cutoff paragraph.",
                        f"Automatic structural issues: {len(issues)}.", ""]
    validation_lines += [f"- {issue}" for issue in issues] if issues else ["- None."]
    validation_lines += ["", "## Human review", "",
                         f"All {len(all_questions)} samples are marked `needs_review`: exact truth support, negative entailment, and ability classification have not been independently adjudicated.",
                         "The supplied Markdown files are narrative drafts, not full SQL/email source conversions.",
                         "The Chengdu task's original `task.toml` category is `rental` although the supplied archive stores it under litigation; source name variants remain in its text.",
                         "Office Stage 3 stops after the July 14 recheck material and before the evening request; same-day minutes are unspecified in the supplied narrative.",
                         "Apartment Stage 4 includes an afternoon report and a 15:00 request on June 22; the report's exact minute is unspecified.", ""]
    (output / "validation_report.md").write_text("\n".join(validation_lines), encoding="utf-8")
    if issues:
        raise ValueError(f"Batch A structural validation failed: {issues[:3]}")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    project = Path(__file__).resolve().parents[2]
    parser.add_argument("--scope", type=Path, default=project / "inputs" / "active_task_scope.json")
    parser.add_argument("--output", type=Path, default=project / "data" / "benchmark")
    parser.add_argument("--stages", type=int, default=4, help="curated stage count per task (1–4)")
    parser.add_argument("--seed", type=int, default=20261201)
    parser.add_argument("--no-resume", action="store_true")
    args = parser.parse_args()
    manifest = run(project, args.output, args.scope, args.stages, args.seed, not args.no_resume)
    print(json.dumps({"tasks": len(manifest["tasks"]), "stages": manifest["total_stages"],
                      "questions": manifest["total_questions"], "labels": manifest["label_distribution"],
                      "output": str(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
