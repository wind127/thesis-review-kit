# Thesis Review Kit

**English** · [简体中文](README.zh-CN.md) · [Check all 12 receipts](examples/worked-review.md) · [Copy the review template](templates/review-record.md) · [Use the first-pass prompt](prompts/first-review.md) · [Read the five-pass method](docs/review-method.md)

**The abstract says 87.5%. The table agrees. Four receipts are missing from the calculation.**

Reviewing a Chinese STEM master’s thesis? Use a five-pass Markdown template to trace a claim back to its evidence and record every page that needs a correction, even if all you have is a PDF.

[![Receipt recognition audit. The model got 7 of 8 clear receipts and 2 of 4 creased receipts right, for 9 of 12 overall or 75.0% accuracy.](docs/images/receipt-audit.svg)](examples/worked-review.md)

**Check the denominator.** Clear receipts scored 7/8. Creased receipts scored 2/4. The full batch scored **9/12 = 75.0%**. [Verify all 12 rows](examples/worked-review.md).

<a id="create-a-private-review-folder"></a>

## Quick start

**Give this prompt to an assistant with access to GitHub and local files.**

```text
From https://github.com/wind127/thesis-review-kit, save the two raw Markdown files in a new private folder without opening any manuscripts, verify the five blank tables and the first-pass prompt, then return both paths.
```

**By hand** · Create a private folder named `my-checklist` outside the repository. Open each **Raw** link below and save the plain text as UTF-8 with the exact `.md` filename. Check that your browser didn't append `.txt` or `.html`. A Markdown editor is enough.

1. [Review record](templates/review-record.md) · [Raw](https://raw.githubusercontent.com/wind127/thesis-review-kit/main/templates/review-record.md) → `review-record.md`. Look for five blank tables, one per review pass.
2. [First-pass prompt](prompts/first-review.md) · [Raw](https://raw.githubusercontent.com/wind127/thesis-review-kit/main/prompts/first-review.md) → `first-review.md`. Open it and check for the heading **首轮评审提示词**.

If the folder exists, choose a new name. Setup needs no Python, API key, skill installation or manuscript. Only provide a thesis when you [start an authorized review](#start-a-review).

### Optional practice

Open the [receipt example](examples/worked-review.md) and compare the labels and predictions across all 12 rows. Notice how these two findings call for different actions.

| Record | What the evidence establishes | Next step |
| --- | --- | --- |
| **R1 · Revise the draft** | The 87.5% figure covers only clear receipts. The full batch scored 9/12, or 75.0%. | Add a total to Table 3. Recheck PDF pages 2, 7 and 9, including the abstract and conclusion. |
| **R2 · Request evidence** | The available output cannot show whether any original receipt appears in both training and test sets. | Ask the author for the original receipt IDs and split lists, then revisit page 6. |

## Start a review

1. Prepare the PDF and record its version and date. With the PDF alone, start by checking internal consistency.
2. In your own `review-record.md`, enter the manuscript version and both PDF and printed page numbers. Pick one main contribution. Record the exact claim from the abstract, the supporting table or paragraph and the comparison conditions.
3. Review by hand or give the [first-pass prompt](prompts/first-review.md) and thesis to an assistant authorized to read them. For experimental results, include the corresponding configuration, logs or statistics if available.
4. Apply the [five-pass method](docs/review-method.md) to the full manuscript. After revision, use the same record to check new page numbers, figures and tables. Document why each resolved issue can be closed.

| Pass | Questions to answer |
| --- | --- |
| Overall argument | Where does the thesis answer the question from the introduction? Do the abstract, methods and conclusion describe the same contribution? |
| Methods and evidence | Which samples, metrics and conditions went into the comparison? What materials let a reader verify the values? |
| Writing | Does each paragraph do its part in the argument? Does the text use the information in its figures, tables and equations? |
| Page by page | Can readers locate claims, figures, tables, equations and citations in the final layout and check them against each other? |
| Revisions | What's resolved? What still needs evidence? Did the same correction reach the abstract and conclusion? |

Label each finding `已对照原始记录` (checked against original records), `仅核对论文内部` (checked within the thesis only) or `现有材料不足` (insufficient material). The CLI requires these exact Chinese values in `evidence_status`. Use your institution's current documents for formatting and degree requirements.

## Optional command-line handoff

Markdown alone is enough for all five passes. To send verified findings to [thesis-review-logic](https://github.com/wind127/thesis-review-logic), complete a structured record using the [handoff guide](docs/handoff.md). By default, the tool shows IDs, status, the issue count, counts by severity and a fingerprint. After confirmation it creates a review draft and a fifth-pass checklist in a fresh directory. Items with insufficient evidence stay open for more information.

Try the [receipt example](examples/worked-review.md) and [matching record](examples/handoff.json). The CLI requires Python 3.10 or later and uses only the standard library.

In the `recheck.md` generated by `scripts/handoff.py`, look up each manual ID for its verification steps and “file @ location.” Items awaiting evidence appear in a separate **待补证** section without an issue ID. The table omits source excerpts. Return to the frozen material to verify it before recording the evidence and conclusion. A location, rationale or verification method containing only invisible characters will be rejected.

The [offline evaluation and replay guide](evals/QUALITY.md) checks the handoff with synthetic records.

## Method sources

The five passes are adapted from *Implementation Plan for Reviewing Master's Theses* (《硕士学位论文评审实施方案》). The checks for structure and writing quality, and comparisons of paragraphs serving the same purpose, draw on *Implementation Plan for Distilling and Transferring Thesis Writing Logic V2.0* (《学位论文写作逻辑蒸馏与迁移实施方案 V2.0》). This repository provides self-contained instructions and fictional practice material.

## Optional tools

Choose tools for the parts of the review where they help.

- [Codex Thesis Review Skills](https://github.com/YeyeQian/codex-thesis-review-skills) for the main argument and links between chapters.
- [K-Dense Peer Review](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/peer-review/SKILL.md) for methods, evidence and statistics.
- [ARIS Paper Claim Audit](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/paper-claim-audit/SKILL.md) for comparing a LaTeX manuscript with experimental outputs.
- [Thesis Audit Reviewer](https://github.com/TashanGKD/tashan-research-skills/blob/main/skills/thesis-audit-reviewer/SKILL.md) for page-specific review.
- [RefChecker](https://github.com/markrussinovich/refchecker) for reference metadata. Check important citations against the original works.

The [MIT license](LICENSE) covers the original documentation, prompts and templates in this repository. Linked projects retain their own licenses.

---

![privacy](https://img.shields.io/badge/privacy-local--first-007f72?style=flat-square) ![format](https://img.shields.io/badge/format-5--Pass%20Templates-3265bc?style=flat-square) [![license](https://img.shields.io/badge/license-MIT-536579?style=flat-square)](LICENSE) [![Quality](https://github.com/wind127/thesis-review-kit/actions/workflows/quality.yml/badge.svg)](https://github.com/wind127/thesis-review-kit/actions/workflows/quality.yml)
