"""Build the six-task, stage-based Perception/Search benchmark from supplied prose."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError

from .batch_a_specs import PROMPT_VERSION, SPECS
from .context_variants import RULES, UNMODIFIED_REASONS, apply_rules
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
    note = "移除 Markdown 标题并按事件段落截断；能力定制编辑在此之后执行。"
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


def variant_context(base: str, task_id: str, stage_id: str, ability: str,
                    cutoff: int, rule_stage_id: str | None = None) -> tuple[str, list[dict]]:
    """Apply only exact edits after the historical cutoff; log prior leak removal."""
    variant, logs = apply_rules(base, task_id, rule_stage_id or stage_id, ability)
    for log in logs:
        log["stage_id"] = stage_id
    if task_id == "chengdu_deposit_dispute_recovery_26d" and cutoff < 13:
        for target in ("，后续代理人来信还使用了Agent Zoe的署名",
                       "；这与后来中介提出的代收账户并不是同一个收款关系"):
            logs.insert(0, {
                "task_id": task_id, "stage_id": stage_id, "ability": ability,
                "edit_type": "delete_future_reference", "target_text": target,
                "replacement_text": "", "original_fragment": target,
                "modified_fragment": "",
                "edit_reason": "原文提前引用后续中介信息；在对应日期进入环境前从 Stage 前缀中移除。",
            })
    return variant, logs


def numeric_facts(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def make_question(item: dict, spec: dict, stage_id: str, ability: str,
                  context_path: Path, project: Path) -> Question:
    try:
        context_file = context_path.relative_to(project).as_posix()
    except ValueError:
        context_file = str(context_path)
    return Question(
        question_id=f"{item['domain_folder']}.{item['task_id']}.{stage_id}.{ability}",
        task_id=item["task_id"], domain=item["domain_folder"], stage_id=stage_id,
        cutoff_time=spec["cutoff_time"], ability=ability,
        context_file=context_file,
        question=spec[f"{ability}_question"],
    )


def validate_question(question: Question, project: Path) -> list[str]:
    issues = []
    path = project / question.context_file
    if not path.is_file():
        return [f"missing context: {question.context_file}"]
    context = path.read_text(encoding="utf-8")
    if not context.strip():
        issues.append(f"empty context: {question.question_id}")
    if not question.question.endswith("？") or "是否" not in question.question:
        issues.append(f"question form invalid: {question.question_id}")
    return issues


IMPORTANT_TERMS = {
    "food_safety_dispute_33d": ("赵萌", "环球优选", "JY-006", "浦东法院"),
    "private_lending_33d": ("王芳", "陈强", "西湖区人民法院"),
    "chengdu_deposit_dispute_recovery_26d": ("陈瑞", "Ryan Chen", "王磊", "Leo Wang", "502室", "503室"),
    "office_fitout_15d": ("周牧", "申品", "approved_with_conditions", "approved"),
    "garage_adu_rental_conversion_25d": ("玛丽娜", "ADU-26-0803"),
    "apartment_renovation_20d": ("陈雨", "PM-RFI-0606", "PM-APP-0608", "WP-0616-02"),
}


def generate_task(item: dict, project: Path, output: Path, stage_count: int,
                  seed: int, resume: bool) -> tuple[list[Question], dict, list[dict]]:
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
    modification_logs: list[dict] = []
    selection_rows = []
    previous_cutoff = 0
    for number, spec in enumerate(chosen, 1):
        cutoff = spec["cutoff_paragraph"]
        if not previous_cutoff < cutoff < len(paragraphs):
            raise ValueError(f"Nonmonotone or invalid cutoff for {task_id}")
        previous_cutoff = cutoff
        stage_id = f"stage_{number:02d}"
        rule_stage_id = f"stage_{SPECS[task_id].index(spec) + 1:02d}"
        stage_dir = dest / "stages" / stage_id
        stage_dir.mkdir(parents=True, exist_ok=True)
        context, change_note = stage_context(paragraphs, task_id, cutoff)
        variants = {}
        stage_logs = []
        for ability in ("perception", "search"):
            variant, logs = variant_context(context, task_id, stage_id, ability,
                                            cutoff, rule_stage_id)
            missing_numbers = numeric_facts(context) - numeric_facts(variant)
            new_numbers = numeric_facts(variant) - numeric_facts(context)
            missing_terms = [term for term in IMPORTANT_TERMS[task_id]
                             if term in context and term not in variant]
            if missing_numbers or new_numbers or missing_terms:
                raise ValueError(f"Variant lost or added source facts: {task_id} {stage_id} {ability}: "
                                 f"missing numbers={missing_numbers}, new numbers={new_numbers}, "
                                 f"missing terms={missing_terms}")
            variants[ability] = variant
            stage_logs.extend(logs)
        modification_logs.extend(stage_logs)
        edit_key = {ability: {
            "rules": [rule.__dict__ for rule in RULES.get((task_id, rule_stage_id, ability), [])],
            "unmodified_reason": UNMODIFIED_REASONS.get((task_id, rule_stage_id, ability)),
        } for ability in ("perception", "search")}
        stage_key = sha256(json.dumps({"source_sha256": sha256(raw), "spec": spec,
                                       "seed": seed, "stage_count": stage_count,
                                       "version": PROMPT_VERSION, "edits": edit_key}, ensure_ascii=False,
                                      sort_keys=True).encode())
        marker = stage_dir / "stage_meta.json"
        files = [stage_dir / "perception_context.md", stage_dir / "search_context.md", stage_dir / "questions.json"]
        use_existing = False
        if resume and marker.is_file() and all(path.is_file() for path in files):
            old = json.loads(marker.read_text())
            if old.get("stage_key") == stage_key and all(
                path.read_text(encoding="utf-8") == variants[ability]
                for path, ability in zip(files[:2], ("perception", "search"))
            ):
                existing = json.loads(files[2].read_text())
                if len(existing) == 2:
                    try:
                        old_questions = [Question.model_validate(value) for value in existing]
                    except ValidationError:
                        old_questions = []  # Rebuild legacy answer-bearing files.
                    if old_questions and not any(validate_question(q, project) for q in old_questions):
                        question_rows.extend(old_questions)
                        use_existing = True
        if not use_existing:
            files[0].write_text(variants["perception"], encoding="utf-8")
            files[1].write_text(variants["search"], encoding="utf-8")
            questions = [make_question(item, spec, stage_id, ability,
                                       stage_dir / f"{ability}_context.md", project)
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
            "source_prefix_sha256": sha256(context.encode("utf-8")),
            "context_sha256": {ability: sha256(variants[ability].encode("utf-8"))
                               for ability in ("perception", "search")},
            "context_change_note": change_note,
            "variant_edit_count": {ability: len([log for log in stage_logs
                                                  if log["ability"] == ability and
                                                  log["edit_type"] != "delete_future_reference"])
                                   for ability in ("perception", "search")},
        })
    write_json(dest / "stage_selection.json", selection_rows)
    return question_rows, {"task_id": task_id, "domain": item["domain_folder"],
                           "status": "questions_generated", "source_context": item["active_context_path"],
                           "source_sha256": sha256(raw), "stage_count": len(chosen),
                           "question_count": len(question_rows),
                           "variant_edits": sum(log["edit_type"] != "delete_future_reference"
                                                for log in modification_logs),
                           "unmodified_variants": sum(not RULES.get(
                                                          (task_id, f"stage_{SPECS[task_id].index(spec) + 1:02d}",
                                                           ability))
                                                      for spec in chosen
                                                      for ability in ("perception", "search"))}, modification_logs


RISK_NOTES = {
    ("chengdu_deposit_dispute_recovery_26d", "stage_01"): "入住、退房报告的到达日期与其描述的检查发生日期未逐项核对。",
    ("chengdu_deposit_dispute_recovery_26d", "stage_02"): "窗帘150元可能包含在深度清洁600元中；七项求和题已限定不另加窗帘。",
    ("chengdu_deposit_dispute_recovery_26d", "stage_04"): "租客本人明确提出不得用相似房间记录证明本次退款；Search题可能被该要求直接提示。",
    ("office_fitout_15d", "stage_03"): "同日较早邮件与稍晚联合复审的具体分钟未载明；仅按叙事中的来源先后排序。",
    ("apartment_renovation_20d", "stage_04"): "6月22日下午报告未载明分钟；原文将其置于15:00要求之前，需人工核对真实先后。",
}


def design_review(questions: list[Question], selections: dict[str, list[dict]],
                  modifications: list[dict], project: Path) -> str:
    lines = ["# Benchmark design review", "",
             "仅供检查问题与 Context 编辑；不含参考答案、证据答案或模型评分。"
             "每题的可回答性和 Perception/Search 能力归类仍需独立人工复核。", ""]
    grouped: dict[str, dict[str, list[Question]]] = {}
    for question in questions:
        grouped.setdefault(question.domain, {}).setdefault(question.task_id, []).append(question)
    for domain, tasks in grouped.items():
        lines.extend([f"## {domain}", ""])
        for task_id, rows in tasks.items():
            lines.extend([f"### {task_id}", ""])
            for stage_id in sorted({row.stage_id for row in rows}):
                meta = next(x for x in selections[task_id] if x["stage_id"] == stage_id)
                lines.extend([f"#### {stage_id} — {meta['cutoff_time']}", "",
                              f"截断段落：{meta['cutoff_paragraph_index']}。"
                              f"边界说明：{meta.get('cutoff_boundary_note') or '无额外边界说明'}。", ""])
                for ability in ("perception", "search"):
                    q = next(x for x in rows if x.stage_id == stage_id and x.ability == ability)
                    content = (project / q.context_file).read_text(encoding="utf-8")
                    lines.extend([f"**{ability.capitalize()} 问题**：{q.question}", "",
                                  f"Context：{q.context_file}；字符数：{len(content)}。", "",
                                  "修改：", ""])
                    changes = [m for m in modifications if
                               (m["task_id"], m["stage_id"], m["ability"]) ==
                               (task_id, stage_id, ability)]
                    curated = [m for m in changes if m["edit_type"] != "delete_future_reference"]
                    if curated:
                        for m in changes:
                            lines.append(f"- {m['edit_type']}：“{m['target_text']}” → "
                                         f"“{m['replacement_text']}”；{m['edit_reason']}")
                    else:
                        rule_stage = f"stage_{SPECS[task_id].index(next(
                            spec for spec in SPECS[task_id]
                            if spec['cutoff_time'] == meta['cutoff_time'])) + 1:02d}"
                        reason = UNMODIFIED_REASONS.get((task_id, rule_stage, ability), "无安全的必要改写")
                        lines.append(f"- 无实质性能力改写：{reason}")
                        for m in changes:
                            lines.append(f"- 时间边界过滤：“{m['target_text']}”；{m['edit_reason']}")
                    lines.extend(["", "人工复核：需要检查事实支持、可回答性和能力归类。", ""])
                if note := RISK_NOTES.get((task_id, stage_id)):
                    lines.extend([f"额外复核风险：{note}", ""])
    return "\n".join(lines).rstrip() + "\n"


def run(project: Path, output: Path, scope: Path, stage_count: int,
        seed: int, resume: bool = True) -> dict:
    active = json.loads(scope.read_text(encoding="utf-8"))["active_tasks"]
    if len(active) != 6 or {item["task_id"] for item in active} != set(SPECS):
        raise ValueError("Batch A requires exactly the six selected tasks")
    all_questions: list[Question] = []
    all_modifications: list[dict] = []
    task_rows = []
    selections = {}
    for item in active:
        questions, task_info, modifications = generate_task(item, project, output, stage_count, seed, resume)
        all_questions.extend(questions)
        all_modifications.extend(modifications)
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
            base, _ = stage_context(source_paragraphs, task["task_id"], selection["cutoff_paragraph_index"])
            rule_stage = f"stage_{SPECS[task['task_id']].index(next(
                spec for spec in SPECS[task['task_id']]
                if spec['cutoff_time'] == selection['cutoff_time'])) + 1:02d}"
            for ability in ("perception", "search"):
                context = (project / next(q.context_file for q in rows if
                                           q.stage_id == stage and q.ability == ability)).read_text()
                expected, _ = variant_context(base, task["task_id"], stage, ability,
                                              selection["cutoff_paragraph_index"], rule_stage)
                if context != expected:
                    issues.append(f"Variant differs from documented source edits: {task['task_id']} {stage} {ability}")
                if sha256(context.encode()) != selection["context_sha256"][ability]:
                    issues.append(f"Context hash mismatch: {task['task_id']} {stage} {ability}")
                if context.lstrip().startswith("#") or FIRST_PERSON_RE.search(context):
                    issues.append(f"Context is not third-person narrative: {task['task_id']} {stage} {ability}")
                if SUMMARY_RE.search(context):
                    issues.append(f"Context has a summary phrase: {task['task_id']} {stage} {ability}")
        times = [selection["cutoff_time"] for selection in selections[task["task_id"]]]
        if times != sorted(times):
            issues.append(f"Cutoff times out of order: {task['task_id']}")
        for stage in {q.stage_id for q in rows}:
            pair = [q for q in rows if q.stage_id == stage]
            if len(pair) != 2 or pair[0].question == pair[1].question:
                issues.append(f"Ability pair invalid: {task['task_id']} {stage}")
    output.mkdir(parents=True, exist_ok=True)
    (output / "questions.jsonl").write_text("".join(q.model_dump_json() + "\n" for q in all_questions), encoding="utf-8")
    (output / "context_modification_log.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in all_modifications), encoding="utf-8")
    (output / "design_review.md").write_text(
        design_review(all_questions, selections, all_modifications, project), encoding="utf-8")
    manifest = {"batch": "A", "generation_mode": "curated_deterministic_no_api",
                "prompt_version": PROMPT_VERSION, "generated_at": datetime.now(timezone.utc).isoformat(),
                "config": {"stage_count_per_task": stage_count, "seed": seed, "resume": resume,
                           "context_policy": "historical prefix followed by exact, logged ability edits; early Chengdu future references filtered"},
                "tasks": task_rows, "total_stages": 6 * stage_count,
                "total_questions": len(all_questions), "total_modifications": len(all_modifications),
                "unmodified_variants": sum(task["unmodified_variants"] for task in task_rows),
                "human_review_required": True, "structural_issues": issues}
    write_json(output / "benchmark_manifest.json", manifest)
    # Earlier runs produced answer-bearing review artifacts. Remove them so the
    # output tree cannot be mistaken for a labeled benchmark.
    for legacy in ("question_review.md", "validation_report.md"):
        (output / legacy).unlink(missing_ok=True)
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
                      "questions": manifest["total_questions"],
                      "output": str(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
