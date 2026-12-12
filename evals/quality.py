"""Run fixed offline probes. Only synthetic case IDs and decisions are emitted."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
from hashlib import sha256
from tempfile import TemporaryDirectory

sys.path.insert(0, str(ROOT / "scripts"))
import handoff

CASES = [
    ("mixed", True, "mixed"),
    ("issue", True, "issue"),
    ("blocked", True, "blocked"),
    ("several-sources", True, "several"),
    ("distinct-locators", True, "locator"),
    ("ambiguous-asset", False, "duplicate"),
    ("unknown-rule", False, "rule"),
    ("unsupported-claim", False, "claim"),
    ("already-started", False, "used"),
    ("missing-asset", False, "missing"),
]


def probe(mode):
    form = json.loads((ROOT / "examples/handoff.json").read_text(encoding="utf-8"))
    issue, gap = form["records"]
    assets = [{"path": "examples/worked-review.md"}]
    if mode == "issue":
        form["records"] = [issue]
    elif mode == "blocked":
        form["records"] = [gap]
    elif mode == "several":
        assets.append({"path": "table.csv"})
        issue["evidence"][0]["path"] = "table.csv"
    elif mode == "locator":
        issue["evidence"].append(dict(issue["evidence"][0], locator="附录三"))
    elif mode == "duplicate":
        assets.append(dict(assets[0]))
    elif mode == "rule":
        issue["rule_id"] = "R99-99"
    elif mode == "claim":
        gap["issue"] = issue["issue"]
    elif mode == "missing":
        assets.clear()
    manifest = json.dumps(dict(assets=assets)).encode()
    decisions = [dict(rule_id=k, status="PENDING", evidence=[], reason="", issue_ids=[])
                 for k in ("R13-04", "R07-02")]
    review = dict(manifest_sha256=sha256(manifest).hexdigest(), review_mode="not_started",
                  decisions=decisions, issues=[], scope_note="edited" if mode == "used" else "")
    with TemporaryDirectory() as folder:
        run = Path(folder)
        (run / "manifest.json").write_bytes(manifest)
        (run / "review.json").write_text(json.dumps(review), encoding="utf-8")
        record = run / "manual.json"
        record.write_text(json.dumps(form), encoding="utf-8")
        try:
            summary, files = handoff.build(run, record)
        except handoff.HandoffError:
            return False
    if summary["issues"] != int(mode != "blocked") or len(summary["blocked_rules"]) != int(mode != "issue"):
        raise AssertionError("Wrong issue or material gap count")
    if files["manifest.json"] != manifest or any(i["state"] != "OPEN" for i in json.loads(files["review.json"])["issues"]):
        raise AssertionError("Manifest changed or issue closed")
    return True


def main():
    rows = []
    for name, expected, *args in CASES:
        row = dict(id=name, expected=expected)
        try:
            observed = probe(*args)
            if type(observed) is not bool:
                raise TypeError("Expected a binary decision")
            row["actual"] = observed
        except Exception as error:
            row.update(actual=None, error=type(error).__name__)
        rows.append(row)
    failures = [row["id"] for row in rows if row["actual"] != row["expected"]]
    print(json.dumps(dict(suite="thesis-review-kit", version=1, cases=rows, failures=failures), indent=2))
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
