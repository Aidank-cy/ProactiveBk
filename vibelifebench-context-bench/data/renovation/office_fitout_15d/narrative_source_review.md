# 装修任务叙事输入人工复核

本报告检查源数据覆盖与表示差异。当前环境没有配置 `OPENAI_API_KEY`、`OPENAI_MODEL`；`full_context.md` 由子 agent 直接撰写，未使用官方 SDK，也没有经过 API token usage 或自动事实真实性验证。生成方式及未引用记录见 `context_audit.json`。

## Stage 与事件覆盖

- `event.yaml` 有 21 个 Stage、85 个阶段事件；`narrative_dry_run.json` 计划纳入 21 个 Stage、85 个事件，`unplanned_event_record_ids` 为空。
- 默认每次输入上限为 12,000 字符，dry-run 预计 720 次调用，其中 Stage 0 为 699 次。该数字是输入分批计划，不是实际 API 使用量。
- `task.py` 将 Stage 0 定为 2026-07-01，并逐 Stage 加一天；`event.yaml` 中仅有时分的事件依此补全日期。初始环境没有精确的首次可见时间。

## Notion 种子数据重叠

将 `envs/notion/office_fitout_15d/init.json` 的每个数组与同名 JSONL 文件逐条解析为 JSON 对象，再以规范化键排序后的 JSON 比较：9 个集合中有 **1,061 条内容完全相同**。`material_catalog` 在 `init.json` 中为 307 条，在 `material_catalog.jsonl` 中为 314 条；后者另外包含以下 7 条。它们的 ID 字面量也出现在 `init.sql`，但本批未执行或解释 SQL，不能据此认定三种表示的生效状态相同。

| 记录 ID | ledger `record_id` | JSONL 行 |
|---|---|---:|
| `mat_glass_partition_001` | `92ffdb49fca8b5ebee79` | 308 |
| `mat_glass_partition_002` | `e3b73585376cd8d618ef` | 309 |
| `mat_glass_door_imported_001` | `a2819499086109f0436e` | 310 |
| `mat_glass_door_001` | `2437496df432ce7fb171` | 311 |
| `mat_smart_control_office_001` | `f184762bbf52c99722cc` | 312 |
| `mat_v3_smart_control_001` | `f835d3194f3b70094c5d` | 313 |
| `mat_workstation_001` | `358eccd22d2557d36715` | 314 |

这 7 条已在 `records.jsonl` 中保留，没有静默去重。人工需要结合任务环境加载逻辑确认 `init.json`、JSONL 与 `init.sql` 的优先级，以及其内容是否在 Stage 0 对 Agent 可查询。生成叙事时不可把表示差异直接写成环境事实。
