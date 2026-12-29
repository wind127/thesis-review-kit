"""Copy explicitly recorded manual findings into a new thesis-review-logic draft."""
import argparse
from collections import Counter
import html
from hashlib import sha256
import json
from pathlib import Path
import re
import stat
import sys
import unicodedata


class HandoffError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise HandoffError(message)


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "JSON 有重复字段。")
    return result


def load(path):
    limit = 8 * 1024 * 1024
    try:
        info = path.lstat()
    except OSError as error:
        raise HandoffError("请选择可读取的本地 JSON 文件。") from error
    require(stat.S_ISREG(info.st_mode) and info.st_size <= limit,
            "请选择 8 MiB 以内的本地 JSON 文件。")
    with path.open("rb") as stream:
        # Only allocate the measured size for ordinary small review forms.
        raw = stream.read(info.st_size + 1)
    require(len(raw) == info.st_size, "读取时文件大小变化，请重新冻结后再试。")
    try:
        value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_fields)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise HandoffError("请检查 JSON 编码或结构。") from None
    require(isinstance(value, dict), "需要 JSON 对象。")
    return raw, value


def text(value):
    return isinstance(value, str) and any(
        not ch.isspace() and unicodedata.category(ch) not in ("Cf", "Cc") for ch in value)


def table_text(value):
    # Keep manual notes in one cell, including pipes, markup and line breaks.
    value = html.escape(" ".join(value.split()), quote=False)
    return re.sub(r"[\\|\[\]`*_~]", lambda match: f"&#{ord(match[0])};", value)


def render_review(review):
    """One JSON row per decision or issue, with all nested values encoded by json."""
    def encode(value):
        return json.dumps(value, ensure_ascii=False, allow_nan=False)

    fields = []
    for key, value in review.items():
        if key in ("decisions", "issues") and isinstance(value, list) and value:
            body = "[\n    " + ",\n    ".join(map(encode, value)) + "\n  ]"
        else:
            body = encode(value)
        fields.append("  " + encode(key) + ": " + body)
    return ("{\n" + ",\n".join(fields) + "\n}\n").encode("utf-8")


def build(run, record):
    manifest_bytes, manifest = load(run / "manifest.json")
    review_bytes, review = load(run / "review.json")
    record_bytes, form = load(record)
    digest = sha256(manifest_bytes).hexdigest()
    require(review["manifest_sha256"] == digest, "冻结清单与台账不匹配。")
    require(review["review_mode"] == "not_started" and review["issues"] == [] and not review["scope_note"],
            "请使用 prepare 生成的未评审台账，已有意见不能覆盖。")
    rules = {item["rule_id"]: item for item in review["decisions"]}
    require(len(rules) == len(review["decisions"]) and all(
        row["status"] in ("PENDING", "BLOCKED") and not row["issue_ids"] and not row["evidence"]
        and (row["status"] == "BLOCKED" or row["reason"] == "")
        for row in rules.values()), "原始台账含重复规则或已有判断。")
    require(set(form) == {"format", "scope_note", "review_mode", "records"}
            and form["format"] == "thesis-review-kit.v1" and text(form["scope_note"])
            and form["review_mode"] == "human-assisted", "需要手工评审范围和实际评审方式。")
    require(isinstance(form["records"], list) and 1 <= len(form["records"]) <= 200, "需要 1 至 200 项记录。")
    assets = set()
    for asset in manifest["assets"]:
        path = asset["path"]
        require(text(path) and path not in assets, "冻结清单文件路径为空或重复，请重新准备清单。")
        assets.add(path)
    review.update(scope_note=form["scope_note"], review_mode=form["review_mode"])
    issue_ids, manual_ids, grouped, links = set(), set(), {}, []
    for item in form["records"]:
        manual = item["manual_id"]
        rule = item["rule_id"]
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9-]{0,39}", manual) and manual not in manual_ids,
                "手工编号重复或格式不符。")
        manual_ids.add(manual)
        require(rule in rules and re.fullmatch(r"R[0-9]{2}-[0-9]{2}", rule), "规则编号不在本次台账内。")
        level = item["evidence_status"]
        require(level in ("已对照原始记录", "仅核对论文内部", "现有材料不足") and text(item["reason"]),
                "请填写模板中的证据状态和具体理由。")
        blocked = level == "现有材料不足"
        status = "BLOCKED" if blocked else "ISSUE"
        require(grouped.setdefault(rule, status) == status, "同一规则同时包含问题和补证，需人工合并判断。")
        decision = rules[rule]
        require(blocked or decision["status"] != "BLOCKED", "缺少必要材料的规则不能直接转为问题。")
        evidence = item["evidence"]
        require(isinstance(evidence, list) and (blocked or evidence), "提出问题须提供证据。")
        seen = set()
        for source in evidence:
            require(set(source) == {"path", "kind", "locator", "excerpt"} and source["path"] in assets
                    and source["kind"] in ("text", "artifact") and text(source["locator"]) and text(source["excerpt"]),
                    "证据必须指向清单中的文件，含定位和原文或实物观察。")
            citation = tuple(source[name].strip() for name in ("path", "kind", "locator", "excerpt"))
            require(citation not in seen, "同一手工记录中有重复证据。")
            seen.add(citation)
        required = {"manual_id", "rule_id", "evidence_status", "reason", "evidence"}
        require(set(item) == (required if blocked else required | {"issue"}), "待补证项不得包含缺陷，其他项须填写 issue。")
        issue_id = "—"
        if not blocked:
            issue = item["issue"]
            fields = {"title", "location", "description", "impact", "recommendation", "retest"}
            require(set(issue) == fields | {"id", "severity"} and all(text(issue[key]) for key in fields),
                    "问题需包含位置、影响、修改建议与复查办法。")
            issue_id = issue["id"]
            require(re.fullmatch(r"I-[0-9]{3,}", issue_id) and issue_id not in issue_ids and
                    issue["severity"] in ("S0", "S1", "S2", "S3", "S4"), "检查问题编号、唯一性和严重程度。")
            issue_ids.add(issue_id)
            review["issues"].append(dict(issue, rule_id=rule, evidence=evidence, state="OPEN"))
            decision["issue_ids"].append(issue_id)
        decision["status"] = status
        decision["reason"] = (decision["reason"] + "\n" + manual + " · " + level + " · " + item["reason"]).strip()
        decision["evidence"].extend(source for source in evidence if source not in decision["evidence"])
        links.append((manual, rule, issue_id, status))
    fingerprint = sha256(manifest_bytes + b"\0" + review_bytes + b"\0" + record_bytes).hexdigest()
    lines = ["# 第五轮复查表", "", f"冻结清单 \u0060{digest}\u0060", "", f"交接指纹 \u0060{fingerprint}\u0060", "",
             "按问题编号回查 review.json。补证项保留材料缺口。请另行核实修改，不自动关闭。", "",
             "| 手工编号 | 规则 | 问题 | 状态 | 级别 | 复查办法或材料缺口 | 复查版本与位置 | 复核证据 | 结论及下一步 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for (manual, rule, issue, status), item in zip(links, form["records"]):
        detail = item.get("issue", {})
        action = table_text(detail.get("retest", item["reason"]))
        if status == "BLOCKED":
            action = "待补证 · " + action
        for source in item["evidence"]:
            action += " · " + table_text(source["path"] + " @ " + source["locator"])
        lines.append(f"| {manual} | {rule} | {issue} | {status} | {detail.get('severity', '—')} | {action} | | | |")
    severity = Counter(issue["severity"] for issue in review["issues"])
    summary = dict(fingerprint=fingerprint, issues=len(issue_ids), by_severity=dict(sorted(severity.items())),
                   blocked_rules=list(sorted(
        key for key, value in grouped.items() if value == "BLOCKED")), mappings=links)
    return summary, {"manifest.json": manifest_bytes, "review.json": render_review(review),
                     "recheck.md": ("\n".join(lines) + "\n").encode()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--confirm", help="预览返回的交接指纹")
    args = parser.parse_args(argv)
    try:
        summary, files = build(args.run, args.record)
        if args.out is not None or args.confirm is not None:
            require(args.out is not None and args.confirm == summary["fingerprint"], "请先预览并确认当前指纹和新目录。")
            require(not args.out.resolve().is_relative_to(args.run.resolve()), "请在原台账目录之外生成草稿。")
            args.out.mkdir(mode=0o700, exist_ok=False)
            for name, data in files.items():
                with (args.out / name).open("xb") as stream:
                    stream.write(data)
        print(json.dumps(dict(summary, written=args.out is not None), ensure_ascii=False))
        return 0
    except HandoffError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, KeyError, TypeError, AttributeError, ValueError, RecursionError):
        print("交接失败，请检查文件、字段和新目录。", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
