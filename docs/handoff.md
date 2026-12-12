# 手工评审与命令行台账交接

此流程适用于已经完成手工核对、希望保留问题编号与证据位置的评审。它读取你指定的结构化记录及一次全新准备的台账。脚本不解析私有论文、不联网，也不会把手工笔记里的猜测自动变成结论。

## 用合成示例试跑

将两个仓库放在同一目录，打开它们的父目录，在 PowerShell 中运行。这里使用 [票据识别案例](../examples/worked-review.md) 的 A 稿节选演练，不需要真实论文。每次演练使用独立临时目录。

~~~powershell
$cli = (Resolve-Path .\thesis-review-logic\scripts\review.py).Path
$kit = (Resolve-Path .\thesis-review-kit).Path
$bridge = Join-Path $kit 'scripts\handoff.py'
$config = Join-Path $kit 'examples\project.json'
$record = Join-Path $kit 'examples\handoff.json'
$work = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
$run = Join-Path $work 'prepared'
$out = Join-Path $work 'draft'
python -I -B -X utf8 $cli prepare --project $kit --config $config --out $run
$summary = python -I -B -X utf8 $bridge --run $run --record $record | ConvertFrom-Json
$summary | ConvertTo-Json -Depth 5
~~~

预览中 `written` 为 `false`。预期出现以下两行映射。

| 手工编号 | 规则 | 问题编号 | 台账状态 | 依据 |
|---|---|---|---|---|
| R1 | R13-04 | I-001 | ISSUE | 整批为 9/12，87.5% 仅是清晰组结果 |
| R2 | R07-02 | — | BLOCKED | 未提供原始票据与数据集合的对应表，无法判断泄漏 |

核对预览后再执行下一组命令。指纹绑定冻结清单、初始台账和手工记录的原始字节。任一输入改变都需要重新预览。

~~~powershell
python -I -B -X utf8 $bridge --run $run --record $record --confirm $summary.fingerprint --out $out
if ($LASTEXITCODE -ne 0) { throw '未生成草稿，请检查输入和新目录' }
python -I -B -X utf8 $cli validate --project $kit --run $out
if ($LASTEXITCODE -eq 0) { python -I -B -X utf8 $cli report --project $kit --run $out }
Get-ChildItem -LiteralPath $out
~~~

`manifest.json` 是原清单的逐字节副本，`review.json` 记录本轮开放问题与阻断项，`recheck.md` 供第五轮复查。配套 CLI 校验通过后可生成 `report.md` 等报告。校验检查输入哈希及文本引文是否存在。它无法证明推理正确，也无法核实 PDF 的视觉内容。人工复核前，严重问题仍须回查原文和原始证据。

## 接入自己的记录

1. 在仓库之外的私有目录准备稿件、配置及手工记录。按配套 CLI 的使用说明用实际材料运行 `prepare`。两次调用使用相同的项目根目录。请勿把私有稿件或台账提交到公开仓库。
2. 参考 [handoff.json](../examples/handoff.json) 的结构重新填写。删除示例意见及引文。只使用实际手工核对的 `human-assisted` 记录，`scope_note` 说明版本、已核页段和未覆盖范围。每个 `manual_id` 在一批内唯一，`rule_id` 必须存在于这次准备的台账。一次交接 1 至 200 项。
3. `evidence_status` 为“已对照原始记录”或“仅核对论文内部”时，填写有依据的问题、独立的 `I-001` 类编号、严重性 S0–S4、影响、最小修改与复查方法。文本证据使用 `text` 和精确引文，图表等用 `artifact` 和实际观察，均须有清单内相对路径与定位。脚本只接受开放问题，不能导入自动通过、结案或评分。
4. 选择“现有材料不足”时，不填 `issue`，说明缺哪份材料、如何补核。若暂无可引证记录，`evidence` 填空数组。原台账因缺材料而阻断的规则不能直接判定为问题。同一规则包含互相冲突的判断时，应先在手工记录中复核。
5. 对修订稿另建新一轮台账。用复查表对照版本、原问题、改后证据和仍需补核的位置。工具不会覆盖原目录、关闭旧问题或修改论文。

## 分配复核工作

预览中的 `by_severity` 按严重程度汇总开放问题，不含补证项。确认后，`recheck.md` 会逐行给出问题级别和复查办法，缺材料的记录改列补证理由。同一记录内的重复证据需合并后重新预览。复查表不自动复制引文，复查办法与理由仍可能含私有信息，请只在获准范围内保存。

## 复现自动测试

~~~powershell
$env:THESIS_REVIEW_CLI = (Resolve-Path .\thesis-review-logic\scripts\review.py).Path
python -I -B -X utf8 -m unittest discover -s .\thesis-review-kit\tests -v
~~~

测试只使用合成文件。未指定可信的本地 CLI 路径时，独立测试照常执行，跨项目用例跳过。
