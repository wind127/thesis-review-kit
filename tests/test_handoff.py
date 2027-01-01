from contextlib import redirect_stdout, redirect_stderr
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import handoff


class HandoffTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.run_dir = self.base / "run"
        self.out = self.base / "out"
        self.run_dir.mkdir()
        self.record = self.base / "record.json"
        self.record.write_bytes((ROOT / "examples/handoff.json").read_bytes())
        manifest = self.run_dir / "manifest.json"
        manifest.write_bytes(b'{"assets":[{"path":"examples/worked-review.md"}]}')
        self.review = dict(manifest_sha256=sha256(manifest.read_bytes()).hexdigest(), review_mode="not_started",
                           scope_note="", issues=[], decisions=[
                               dict(rule_id=rule, status=status, evidence=[], reason="", issue_ids=[])
                               for rule, status in [("R13-04","PENDING"), ("R07-02","BLOCKED"), ("R01-01","PENDING")]])
        self.save_review()

    def test_pending_note_is_not_a_blank_ledger(self):
        self.review["decisions"][0]["reason"] = "Existing reviewer note"
        self.save_review()
        with self.assertRaises(handoff.HandoffError):
            handoff.build(self.run_dir, self.record)

    def test_malformed_unused_decisions_stop_preview(self):
        original = (self.run_dir / "review.json").read_bytes()
        for field, values in (("scope_note", (False, [], None)),
                              ("evidence", (False, {}, None)),
                              ("issue_ids", (0, "", None)),
                              ("rule_id", ([], "R99-99", None)),
                              ("reason", (0, [], None))):
            for value in values:
                with self.subTest(field=field, value=value):
                    draft = json.loads(original)
                    row = draft["decisions"][-1]
                    if field == "scope_note":
                        draft[field] = value
                    else:
                        row[field] = value
                        if field == "reason":
                            row["status"] = "BLOCKED"
                    self.review = draft
                    self.save_review()
                    with self.assertRaises(handoff.HandoffError):
                        handoff.build(self.run_dir, self.record)
                    self.assertFalse(self.out.exists())

    def test_same_rule_keeps_individual_citations_and_first_seen_order(self):
        data = json.loads(self.record.read_bytes())
        issue, gap = data["records"]
        first, second = issue["evidence"]
        extra = dict(second, locator="另一页")
        shared = dict(reversed(list(second.items())))
        another = dict(issue, manual_id="R3", issue=dict(issue["issue"], id="I-002"),
                       evidence=[shared, extra, first])
        gap["rule_id"] = "R01-01"
        gap["evidence"] = [first]
        self.review["decisions"][1]["reason"] = "Missing input categories: experiment"
        self.save_review()
        data["records"].append(another)
        self.record.write_text(json.dumps(data), encoding="utf-8")
        summary, files = handoff.build(self.run_dir, self.record)
        review = json.loads(files["review.json"])
        self.assertEqual(summary["issues"], 2)
        self.assertEqual(review["decisions"][0]["issue_ids"], ["I-001", "I-002"])
        self.assertEqual(review["decisions"][0]["evidence"], [first, second, extra])
        self.assertEqual(review["decisions"][2]["evidence"], [first])
        self.assertEqual(review["issues"][0]["evidence"], [first, second])
        self.assertEqual(review["issues"][1]["evidence"], [second, extra, first])
        self.assertEqual(review["decisions"][1]["reason"], "Missing input categories: experiment")

    def save_review(self):
        (self.run_dir / "review.json").write_text(json.dumps(self.review), encoding="utf-8")

    def execute(self, *args):
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = handoff.main(["--record", str(self.record), "--run", str(self.run_dir), *args])
        self.assertNotIn("整批", stdout.getvalue() + stderr.getvalue())
        return status, json.loads(stdout.getvalue()) if not status else None

    def test_preview_then_export_without_mutating_baseline(self):
        before = (self.run_dir / "review.json").read_bytes()
        status, result = self.execute()
        self.assertEqual(status, 0)
        self.assertFalse(result["written"])
        self.assertFalse(self.out.exists())
        args = ["--out", str(self.out), "--confirm", result["fingerprint"]]
        self.assertEqual(self.execute(*args)[0], 0)
        self.assertNotEqual(self.execute(*args)[0], 0)
        self.assertEqual((self.run_dir / "review.json").read_bytes(), before)
        self.assertEqual((self.out / "manifest.json").read_bytes(), (self.run_dir / "manifest.json").read_bytes())
        output = json.loads((self.out / "review.json").read_text(encoding="utf-8"))
        self.assertEqual([entry["status"] for entry in output["decisions"]], ["ISSUE","BLOCKED","PENDING"])
        self.assertEqual(output["decisions"][0]["issue_ids"], ["I-001"])
        self.assertEqual(output["decisions"][1]["issue_ids"], [])
        self.assertEqual(output["issues"][0]["state"], "OPEN")
        self.assertIn("| R1 | R13-04 | I-001 |", (self.out / "recheck.md").read_text(encoding="utf-8"))

    def test_checklist_carries_retest_and_material_gap_without_raw_quotes(self):
        data = json.loads(self.record.read_bytes())
        issue, gap = data["records"]
        issue["issue"]["retest"] = "复查 | 分母\n第2行 <br>"
        self.record.write_text(json.dumps(data), encoding="utf-8")
        result, files = handoff.build(self.run_dir, self.record)
        rendered = files["recheck.md"].decode()
        self.assertEqual(result["by_severity"], {issue["issue"]["severity"]: 1})
        self.assertIn("复查 &#124; 分母 第2行 &lt;br&gt;", rendered)
        self.assertIn(gap["reason"], rendered)
        self.assertIn("待补证", rendered)
        self.assertIn(handoff.table_text(issue["evidence"][0]["locator"]), rendered)
        self.assertNotIn(issue["evidence"][0]["excerpt"], rendered)

    def test_review_round_trip_preserves_nested_unicode_and_escaping(self):
        data = {"scope_note": "甲\n乙", "decisions": [{"reason": '含 " 引号'}, {"evidence": ["页码\\段落"]}],
                "issues": [], "extra": {"key": None, "flag": True}}
        self.assertEqual(json.loads(handoff.render_review(data)), data)
        with self.assertRaises(ValueError):
            handoff.render_review({"issues": [{"invalid": float("nan")}]})

    def test_duplicate_citations_do_not_inflate_evidence(self):
        data = json.loads(self.record.read_bytes())
        evidence = data["records"][0]["evidence"]
        evidence.append(evidence[0])
        self.record.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.execute()[0], 1)

    def test_conflicting_metadata_for_one_file_cannot_be_handed_off(self):
        path = self.run_dir / "manifest.json"
        assets = [dict(path="examples/worked-review.md", sha256=char*64) for char in ("a", "b")]
        path.write_text(json.dumps(dict(assets=assets)), encoding="utf-8")
        self.review["manifest_sha256"] = sha256(path.read_bytes()).hexdigest()
        self.save_review()
        self.assertEqual(self.execute()[0], 1)
        self.assertFalse(self.out.exists())

    def test_reject_changes_after_preview(self):
        fingerprint = self.execute()[1]["fingerprint"]
        self.record.write_bytes(self.record.read_bytes() + b" ")
        self.assertEqual(self.execute("--out", str(self.out), "--confirm", fingerprint)[0], 1)
        self.assertFalse(self.out.exists())

    def test_reject_existing_decisions_or_hash_mismatch(self):
        for field, value in [("review_mode", "single-agent"), ("manifest_sha256", "bad")]:
            old = self.review[field]
            self.review[field] = value
            self.save_review()
            self.assertEqual(self.execute()[0], 1)
            self.review[field] = old

    def test_reject_invented_rules_duplicate_references_and_missing_evidence(self):
        original = self.record.read_bytes()
        for changes in [{"manual_id":"R2"}, {"rule_id":"R99-99"}, {"rule_id":"R07-02"},
                        {"evidence":[]}, {"evidence_status":"现有材料不足"},
                        {"evidence":[dict(path="../other",kind="text",locator="x",excerpt="y")]}]:
            data = json.loads(original)
            data["records"][0].update(changes)
            self.record.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(self.execute()[0], 1)

    @unittest.skipUnless(os.getenv("THESIS_REVIEW_CLI"), "set THESIS_REVIEW_CLI for cross-project checks")
    def test_cli_integration(self):
        def cli(command, *args, success=True):
            result = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", os.environ["THESIS_REVIEW_CLI"],
                                     command, "--project", str(ROOT), *map(str,args)], timeout=30,
                                    capture_output=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0 if success else 1, result.stderr + result.stdout[:400])
            return json.loads(result.stdout)

        self.run_dir = self.base / "frozen"
        cli("prepare", "--config", ROOT / "examples/project.json", "--out", self.run_dir)
        token = self.execute()[1]["fingerprint"]
        self.assertEqual(self.execute("--confirm", token, "--out", str(self.out))[0], 0)
        checked = cli("validate", "--run", self.out)
        self.assertTrue(checked["machine_valid"])
        self.assertEqual(checked["coverage"]["ISSUE"], 1)
        self.assertGreater(checked["coverage"]["BLOCKED"], 0)
        cli("report", "--run", self.out)
        draft = self.out / "review.json"
        data = json.loads(draft.read_text(encoding="utf-8"))
        data["issues"][0]["evidence"][0]["excerpt"] = "虚构引文，必须被拒绝。"
        draft.write_text(json.dumps(data), encoding="utf-8")
        self.assertFalse(cli("validate", "--run", self.out, success=False)["machine_valid"])
