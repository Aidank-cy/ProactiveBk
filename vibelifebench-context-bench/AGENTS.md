# Project rules

- Full Context 只能包含第三人称、按时间顺序发展的事实叙事。
- 尽量保留全部与任务有关的世界信息。
- 不添加总结段落、主观评论或未经来源支持的事实。
- 不得提前泄露未来 Stage 信息。
- Stage Context 可以针对能力进行改写，但不得改变原始事实和正确答案。
- Perception 与 Search 均采用 Yes/No 问题。
- Search 指长上下文内部信息检索，不使用外部搜索工具。
- 所有题目必须具有可追溯的 Ground Truth。
- 生成模型与被评测模型分离，Ground Truth 不得进入被评测模型的输入。
- 严格遵守分批开发，不实现当前批次之外的功能。
- 当前批次 Batch A 仅维护基于六份用户提供 Full Context 的 Stage-based Perception/Search Yes/No 题目、证据与验证；不执行被评测模型 API 调用。
- SQL 注释、源 README 和评分文件不能直接当作环境事实；保留来源与可见性不确定标记。
