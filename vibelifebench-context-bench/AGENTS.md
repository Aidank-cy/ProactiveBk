# Project rules

- Full Context 只能包含第三人称、按时间顺序发展的事实叙事。
- 尽量保留全部与任务有关的世界信息。
- 不添加总结段落、主观评论或未经来源支持的事实。
- 不得提前泄露未来 Stage 信息。
- Stage Context 可以针对能力进行改写，但不得改变原始事实和正确答案。
- Perception 与 Search 均采用 Yes/No 问题。
- Search 指长上下文内部信息检索，不使用外部搜索工具。
- 当前问题生成阶段只保存问题和对应 Context，不生成 Ground Truth、参考解释、证据引用或正确性分数。
- 后续模型回答采集不得向被测模型提供参考答案；不进行正确性判断。
- 严格遵守分批开发，不实现当前批次之外的功能。
- 当前批次只修改基于六份用户提供 Full Context 的 Stage-based Perception/Search Yes/No 问题结构；暂不调用任何模型 API。
- SQL 注释、源 README 和评分文件不能直接当作环境事实；保留来源与可见性不确定标记。
