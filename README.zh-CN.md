# 硕士学位论文评审工具包 · Thesis Review Kit

[English](README.md) · **简体中文** · [逐条核算 12 张票据](examples/worked-review.md) · [复制评审模板](templates/review-record.md) · [使用首轮提示词](prompts/first-review.md) · [读五轮方案](docs/review-method.md)

**摘要写 87.5%，实验表也写 87.5%。还有四张票据算进去了吗？**

理工科硕士生自查或互审中文论文时，用五轮评审模板从一句结论追到原表。哪怕只有 PDF，也能标清改哪里、凭什么改、哪些材料还得补。

[![票据识别复算。清晰组 7 张正确，共 8 张。折痕组 2 张正确，共 4 张。整批 9 张正确，共 12 张，准确率为 75.0%。](docs/images/receipt-audit.svg)](examples/worked-review.md)

**先看分母。** 清晰组答对 7/8，折痕组答对 2/4。整批合起来是 **9/12 = 75.0%**。[逐条复核 12 张票据](examples/worked-review.md)

<a id="建立自己的评审目录"></a>

## 快速开始

**一键部署 Prompt**　复制给能访问 GitHub 和本地文件的 AI 助手。

```text
请从 https://github.com/wind127/thesis-review-kit 将两份 Markdown 原文保存到新建的私有目录，核验五轮空表和首轮提示词并返回两个文件路径，全程不读取论文。
```

**手动使用**　在仓库外新建私有目录 `my-checklist`。分别点下面的「原文」，按给出的文件名另存为 UTF-8 纯文本，确认 `.md` 后面没有多出 `.txt` 或 `.html`。用 Markdown 编辑器即可。

1. [评审记录模板](templates/review-record.md) · [原文](https://raw.githubusercontent.com/wind127/thesis-review-kit/main/templates/review-record.md) → `review-record.md`。确认五轮评审各有一张空表。
2. [首轮提示词](prompts/first-review.md) · [原文](https://raw.githubusercontent.com/wind127/thesis-review-kit/main/prompts/first-review.md) → `first-review.md`。打开文件，确认标题是「首轮评审提示词」。

遇到同名目录另选新路径，保留已有评审。部署无需 Python、密钥、技能或论文，等[开始评审](#从一次评审开始)时再指定获准使用的稿件。

### 可选练习

打开[票据示例](examples/worked-review.md)，对照 12 行标注和输出。核对结果时，分清下面两条意见。

| 记录 | 能确定什么 | 下一步 |
|---|---|---|
| **R1 · 需改稿** | 87.5% 只算了清晰组。整批答对 9/12，即 75.0%。 | 在表 3 补合计，连同摘要和总结复查 PDF 第 2、7、9 页。 |
| **R2 · 待补证** | 同一原始票据是否同时进入训练集和测试集，现有输出无法说明。 | 请作者提供原始票据编号与数据集划分清单，再回查第 6 页。 |

## 从一次评审开始

1. 准备待评 PDF，记下版本和日期。只有 PDF 时可先检查论文内部是否一致。
2. 在自己的 `review-record.md` 中填入稿件版本、PDF 页码与印刷页码。选择一项主要贡献，记录摘要原句、支撑它的表或段，以及比较条件。
3. 手工评阅或把[首轮评审提示词](prompts/first-review.md)和论文交给获准读取材料的助手。涉及实验数值时，可再提供对应配置、日志或统计结果。
4. 按[五轮实施方案](docs/review-method.md)扩展到全文。修订后，用同一条记录回查新页码和相关图表，记录关闭意见的依据。

| 轮次 | 要回答的问题 |
|---|---|
| 全文主线 | 绪论提出的问题在哪里得到回答？摘要、方法章和总结对贡献的表述是否一致？ |
| 方法与实验证据 | 这项比较用了哪些样本、指标和条件？读者可以依据什么材料核验数值？ |
| 写作复核 | 段落有没有完成其论证任务？图表和公式是否提供了后文确实用到的信息？ |
| 逐页检查 | 结论、图表、公式、引文能否在最终排版中定位并相互核对？ |
| 修改复审 | 哪些意见已解决？哪些需要补材料？同一处更正是否同步到了摘要和总结？ |

将每项发现分别标注为“已对照原始记录”“仅核对论文内部”或“现有材料不足”。具体格式和学位标准请按本校当期文件填写。

## 可选的命令行交接

继续使用 Markdown 即可完成五轮手工评审。需要把已核对的问题转交 [thesis-review-logic](https://github.com/wind127/thesis-review-logic) 时，可按[交接说明](docs/handoff.md)填写结构化记录。工具默认显示编号、状态、问题总数、按严重程度统计的数量和指纹，确认后在新目录生成复核草稿和第五轮复查表。材料不足的记录保留为待补证，不自动判定为缺陷。

可用[票据示例](examples/worked-review.md)与[对应记录](examples/handoff.json)试跑。命令行部分需要 Python 3.10 或更高版本，仅用标准库。

在 `scripts/handoff.py` 生成的 `recheck.md` 中，按手工编号找到复查办法和「文件 @ 位置」。材料不足的条目单列「待补证」，不生成问题编号。表格不复制原文摘录。请回到冻结材料核实，再填写复核证据和结论。仅含不可见字符的定位、理由或复查办法无法提交。

[离线评测与复跑方法](evals/QUALITY.md)使用合成记录检查交接结果。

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

---

![privacy](https://img.shields.io/badge/privacy-local--first-007f72?style=flat-square) ![format](https://img.shields.io/badge/format-5--Pass%20Templates-3265bc?style=flat-square) [![license](https://img.shields.io/badge/license-MIT-536579?style=flat-square)](LICENSE) [![Quality](https://github.com/wind127/thesis-review-kit/actions/workflows/quality.yml/badge.svg)](https://github.com/wind127/thesis-review-kit/actions/workflows/quality.yml)
