# 硕士学位论文评审工具包 · Thesis Review Kit

面向中文理工科硕士论文的送审前自查。作者、同门或 AI 助手可以从一份 PDF 开始，沿着“论文提出了什么贡献、哪里给出了证据、结论适用于哪些条件”整理出可逐页核对的修改意见。手工流程使用 Markdown，可直接阅读或复制，无需安装依赖。

[离线评测与复跑方法](evals/QUALITY.md)覆盖手工评审可交接，使用合成样例。

## 交接后按位置复查

在 `scripts/handoff.py` 生成的 `recheck.md` 中，按手工编号找到复查办法和「文件 @ 位置」。材料不足的条目单列「待补证」，不生成问题编号。表格不复制原文摘录。请回到冻结材料核实，再填写复核证据和结论。仅含不可见字符的定位、理由或复查办法无法提交。

## 从一次评审开始

1. 准备待评 PDF，记下版本和日期。先看[完整示例](examples/worked-review.md)，了解什么样的意见可以复核。
2. 复制一份[评审记录模板](templates/review-record.md)，填入稿件版本、PDF 页码与印刷页码。选择一项主要贡献，记录摘要原句、支撑它的表或段，以及比较条件。
3. 手工评阅或把[首轮评审提示词](prompts/first-review.md)和论文交给能够读取 PDF 的助手。涉及实验数值时，可再提供对应配置、日志或统计结果。
4. 按[五轮实施方案](docs/review-method.md)扩展到全文。修订后，用同一条记录回查新页码和相关图表，记录关闭意见的依据。

| 轮次 | 要回答的问题 |
|---|---|
| 全文主线 | 绪论提出的问题在哪里得到回答？摘要、方法章和总结对贡献的表述是否一致？ |
| 方法与实验证据 | 这项比较用了哪些样本、指标和条件？读者可以依据什么材料核验数值？ |
| 写作复核 | 段落有没有完成其论证任务？图表和公式是否提供了后文确实用到的信息？ |
| 逐页检查 | 结论、图表、公式、引文能否在最终排版中定位并相互核对？ |
| 修改复审 | 哪些意见已解决？哪些需要补材料？同一处更正是否同步到了摘要和总结？ |

只有 PDF 时也能检查论文内部是否一致。将每项发现分别标注为“已对照原始记录”“仅核对论文内部”或“现有材料不足”。具体格式和学位标准请按本校当期文件填写。

## 可选的命令行交接

继续使用 Markdown 即可完成五轮手工评审。需要把已核对的问题转交 [thesis-review-logic](https://github.com/wind127/thesis-review-logic) 时，可按[交接说明](docs/handoff.md)填写结构化记录。工具默认只显示编号、状态和指纹，确认后在新目录生成复核草稿和第五轮复查表。材料不足的记录保留为待补证，不自动判定为缺陷。

可用[票据示例](examples/worked-review.md)与[对应记录](examples/handoff.json)试跑。命令行部分需要 Python 3.10 或更高版本，仅用标准库。

## 方法来源

五轮流程整理自《硕士学位论文评审实施方案》。其中的构成检查、写作质量检查和同功能段落对读借鉴了《学位论文写作逻辑蒸馏与迁移实施方案 V2.0》。本仓库提供独立可用的操作说明与虚构练习材料。

## 可选工具

这些项目可以辅助其中一轮，使用本工具包时可以自由选择。

- [Codex Thesis Review Skills](https://github.com/YeyeQian/codex-thesis-review-skills) 用于全文主线与章间衔接。
- [K-Dense Peer Review](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/peer-review/SKILL.md) 用于研究方法、证据与统计评审。
- [ARIS Paper Claim Audit](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/paper-claim-audit/SKILL.md) 用于已有 LaTeX 稿件与实验输出的对照。
- [Thesis Audit Reviewer](https://github.com/TashanGKD/tashan-research-skills/blob/main/skills/thesis-audit-reviewer/SKILL.md) 用于定位到页的审阅。
- [RefChecker](https://github.com/markrussinovich/refchecker) 用于核对参考文献元数据，重要引文仍需对照被引原文。

本项目原创文档、提示词和模板采用 [MIT 许可证](LICENSE)。链接项目各自按上游许可证分发。
