"""Run the inspection actions against the local desk-v3 VM, without a server."""

import json
import os
import subprocess
import unittest
from contextlib import contextmanager
from pathlib import Path
from threading import Timer

ROOT = Path(__file__).resolve().parents[1]
APPS = ("studio", "reading", "research", "book")
SOURCE = "原稿/A.yu　別稿.yu"
OTHER = "原稿/A.yu"
BODY = r"""// book-route:yu
#:ch 例
// book-card:one|-|資料A
\definition:card_one {\strong[最初の定義]}
// book-end:card_one
// entry: first
本文
"""


class Inspection(unittest.TestCase):
    @contextmanager
    def session(self, name):
        binary = os.environ.get("FUZUKUE_YUMARK_APP", "yumark-app")
        self.source = (ROOT / (name + ".yu")).read_text(encoding="utf-8")
        with subprocess.Popen(
            [binary, "desk-v3"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, encoding="utf-8",
        ) as self.vm:
            timer = Timer(120, self.vm.kill)
            timer.start()
            try:
                self.send("resume", source=self.source, state=[])
                yield
            finally:
                self.vm.stdin.close()
                timer.cancel()

    def send(self, op, **args):
        self.vm.stdin.write(json.dumps(dict(op=op, **args)) + "\n")
        self.vm.stdin.flush()
        frame = json.loads(self.vm.stdout.readline())
        if "error" in frame:
            raise ValueError(frame["error"])
        self.frame = frame

    def call(self, name, **args):
        self.send("call", revision=self.frame["revision"], name=name, arguments=args)

    def scan(self, source, revision="1", body=BODY):
        self.call("scan_saved", source=source, revision=revision, body=body, inputs="")

    def report(self, source):
        self.call(
            "report_resume", source=source, revision="1", complete=True,
            findings="確認済み", refs="entry:first\tv1\t7行",
        )

    def value(self, key):
        for panel in self.frame["screen"]:
            for node in panel["children"]:
                if node.get("id") == key:
                    return node["value"]
        self.fail(key)

    def buttons(self):
        def walk(nodes):
            for node in nodes:
                if node["kind"] == "button":
                    yield node["id"], node["title"]
                yield from walk(node.get("children", []))
        return dict(walk(self.frame["screen"]))

    def click(self, key):
        self.assertIn(key, self.buttons())
        self.send("click", revision=self.frame["revision"], id=key)

    def reopen(self):
        self.send("resume", source=self.source, state=self.frame["state"])

    def reject_other_source(self):
        # Read back from the live VM after the rejected commands. No state
        # should have changed, even if a scan would have cleared the index.
        saved = self.frame["state"]
        with self.assertRaisesRegex(ValueError, "原稿のパス"):
            self.scan(OTHER, body="別の原稿")
        with self.assertRaisesRegex(ValueError, "原稿のパス"):
            self.report(OTHER)
        with self.assertRaisesRegex(ValueError, "原稿名"):
            self.report(" " + SOURCE)
        payload = "\n〔点検欄・v3〕\n".join([
            f"Fuzukue-v3\t{OTHER}\t{'a' * 64}\tcomplete\t0",
            "完了", "", "", "", "〔点検ここまで・v3〕",
        ])
        with self.assertRaisesRegex(ValueError, "原稿のパス"):
            self.call("apply_inspection", text=payload)
        self.call("edit_next", text="")
        self.assertEqual(self.frame["state"], saved)

    def exercise(self, name):
        self.scan(SOURCE)
        self.send("resume", source=self.source, state=self.frame["state"])
        self.reject_other_source()
        self.report(SOURCE)
        self.reject_other_source()
        self.assertIn("entry:first", self.value("used-here"))
        if name == "book":
            self.assertIn("最初の定義", self.value("math-detail"))
        self.scan(SOURCE, revision="2", body=BODY.replace("first", "second"))
        self.assertIn("entry:second", self.value("local-scan"))

        self.send("resume", source=self.source, state=[])
        self.report(SOURCE)
        self.reject_other_source()
        self.scan(SOURCE)
        self.assertIn("entry:first", self.value("local-scan"))

    def test_same_manuscript(self):
        for name in APPS:
            with self.subTest(app=name), self.session(name):
                self.exercise(name)

    def test_step_impact(self):
        for name in APPS:
            with self.subTest(app=name), self.session(name):
                for step in ("A", "C", "B"):
                    self.call("math_id", text=step)
                    self.call("math_command", text="追加")
                    if step == "C":
                        self.call("math_candidate", text="A")
                self.call("math_used", text="A")
                self.scan(SOURCE, body="// step: A\n本文")
                self.report(SOURCE)
                self.call("compare_refs", action="比較元")
                self.call(
                    "report_resume", source=SOURCE, revision="2", complete=True,
                    findings="再点検", refs="step:A\tv2\t2行\nentry:C\tv2\t3行",
                )
                self.assertIn("点検版 v2　2行", self.value("math-usage"))
                tasks = ["証明を再読　A", "証明を再読　B"]
                self.assertEqual(self.value("math-diff").splitlines(), tasks)
                self.call("compare_refs", action="再読")
                self.send("resume", source=self.source, state=self.frame["state"])
                self.assertEqual(self.value("queue").splitlines()[-2:], tasks)
                self.assertEqual(self.value("math-used"), "A")

    def writing_map(self):
        rev = "a" * 64
        return (
            f"Writing-1\t{SOURCE}\t{rev}\tB\tB A\tA B\n"
            "A\t1-2\t補題\t-\t有限\t-\t-\t-\t-\n"
            f"B\t3-4\t応用\tA\t有限\t再計算\tcalc.py:2-3@{rev}\tcheck.txt:1-1@{rev}\t例"
        )

    def test_writing_map_appends_and_reopens(self):
        with self.session("studio"):
            self.call("edit_next", text="見直す")
            self.call("math_id", text="X")
            self.call("math_command", text="追加")
            self.call("math_proof", text="下書き")
            # An unregistered ID in a draft order must not override the table.
            self.call("math_order", text="B X")
            self.call("math_schedule", text="A X")
            self.scan(SOURCE, revision="a" * 64, body="// step: A\n\n// step: B\n")
            self.send(
                "edit", revision=self.frame["revision"], id="writing-map",
                value=(self.writing_map() + "\n").replace("\n", "\r\n"),
            )
            self.reopen()
            self.assertIn("選択　B", self.value("math-status"))
            self.assertEqual(self.value("math-used"), "A")
            self.assertEqual(self.value("math-writing-order"), "X B A")
            self.assertEqual(self.value("math-reading-order"), "X A B")
            self.assertEqual(self.value("math-revision"), "a" * 64)
            self.assertIn("calc.py", self.value("math-usage"))
            self.assertIn("check.txt", self.value("math-usage"))
            self.assertEqual(self.value("next-task"), "見直す")
            self.click("math-dependency-0")
            self.assertIn("コードは任意", self.value("math-state"))
            self.assertIn("証明を再読　B", self.value("math-impact"))
            self.click("proof-prev")
            self.assertIn("選択　X", self.value("math-status"))
            self.assertIn("X　下書き", self.value("math-list"))

    def test_writing_map_dependency_chain(self):
        with self.session("studio"):
            ids = [f"A{i}" for i in range(200)]
            order = " ".join(ids)
            rows = [
                f"{key}\t1-1\t補題\t{ids[i-1] if i else '-'}\t-\t-\t-\t-\t-"
                for i, key in enumerate(ids)
            ]
            head = f"Writing-1\t{SOURCE}\t{'a' * 64}\tA0\t{order}\t{order}"
            self.call("math_import", text="\n".join([head, *rows]))
            self.reopen()
            tasks = self.value("math-impact").splitlines()
            self.assertEqual(len(tasks), len(ids))
            self.assertIn("証明を再読　A199　", tasks[-1])

    def test_writing_map_rejects_whole_batch(self):
        with self.session("studio"):
            data = self.writing_map()
            self.report(SOURCE)
            with self.assertRaisesRegex(ValueError, "版と異なります"):
                self.call("math_import", text=data)
            self.send("resume", source=self.source, state=[])
            self.scan(SOURCE, revision="a" * 64)
            saved = self.frame["state"]
            for old, new in (
                ("Writing-1", "Writing-2"), ("例", "例\t"), ("A B", "B"),
                (SOURCE, OTHER), ("a" * 64, "b" * 64), ("B A", "B B"),
                ("3-4", "4-3"), ("calc.py", "../calc.py"), ("check.txt", "/check.txt"),
                ("応用\tA", "応用\tC"), ("応用\tA", "応用\tB"), ("\nB\t", "\nA\t"),
                ("補題\t-", "補題\tB"), ("補題", "-"), ("応用\tA", "応用\tA A"),
                ("例", "例\r"), ("計算", "計\r算"),
            ):
                with self.subTest(field=old):
                    with self.assertRaises(ValueError):
                        self.call("math_import", text=data.replace(old, new, 1))
                    self.call("edit_next", text="")
                    self.assertEqual(self.frame["state"], saved)
            self.call("math_import", text=data)
            saved = self.frame["state"]
            with self.assertRaisesRegex(ValueError, "登録済み"):
                self.call("math_import", text=data)
            self.call("edit_next", text="")
            self.assertEqual(self.frame["state"], saved)

    def test_proof_return_preserves_forward_path(self):
        for name in APPS:
            with self.subTest(app=name), self.session(name):
                self.assertNotIn("proof-next", self.buttons())
                for step in ("A", "B", "C", "D"):
                    self.call("math_id", text=step)
                    self.call("math_command", text="追加")
                    self.call("math_position", text="位置" + step)
                self.assertNotIn("proof-next", self.buttons())
                self.assertIn("位置C", self.buttons()["proof-prev"])
                self.click("math-back")
                self.assertIn("位置A", self.buttons()["proof-return-1"])
                self.click("proof-return-1")
                self.assertNotIn("math-back", self.buttons())
                self.assertNotIn("proof-prev", self.buttons())
                self.assertIn("位置A", self.value("math-status"))
                self.reopen()
                for step in ("B", "C", "D"):
                    self.assertIn("位置" + step, self.buttons()["resume-forward"])
                    self.click("resume-forward")
                    self.assertIn("位置" + step, self.value("math-status"))
                self.assertNotIn("math-forward", self.buttons())
                self.click("math-back")
                self.click("proof-prev")
                self.assertNotIn("resume-forward", self.buttons())
                self.assertIn("位置B", self.value("math-status"))

    def test_next_relation_and_reread(self):
        with self.session("reading"):
            self.assertNotIn("edge-next", self.buttons())
            for i in (1, 2):
                self.call("edit_start", text=f"左{i}")
                self.call("edit_finish", text=f"右{i}")
                self.call("edit_ground", text=f"根拠{i}")
                self.call("connect", kind="条件差")
            self.assertNotIn("edge-prev", self.buttons())
            title = self.buttons()["edge-next"]
            self.click("edge-next")
            self.assertNotIn("edge-next", self.buttons())
            self.reopen()
            self.assertIn("2 ／ 2 件", self.value("home-links"))
            self.click("route-original-a")
            self.click("route-original-b")
            queued = self.value("queue").splitlines()
            self.assertEqual(len(queued), 2)
            for item in queued:
                self.assertIn(item, title)
            self.click("edge-prev")
            self.assertIn("1 ／ 2 件", self.value("home-links"))

    def test_reference_and_difference_pages_have_separate_destinations(self):
        with self.session("studio"):
            for rev in ("1", "2"):
                self.call(
                    "report_resume", source=SOURCE, revision=rev, complete=True,
                    findings="点検", refs="\n".join(
                        f"entry:{i}\tv{rev}\t{i}行" for i in range(1, 26)
                    ),
                )
                if rev == "1":
                    self.call("compare_refs", action="比較元")
            self.assertIn("25–25", self.buttons()["ref-after"])
            self.click("ref-after")
            self.assertNotIn("ref-after", self.buttons())
            self.assertIn("1–24", self.buttons()["ref-before"])
            self.assertIn("25–25", self.buttons()["diff-after"])
            self.click("diff-after")
            self.reopen()
            self.assertIn("25–25", self.value("used-here"))
            self.assertIn("25–25", self.value("diff"))
            self.click("ref-before")
            self.assertIn("1–24", self.value("used-here"))
            self.assertIn("25–25", self.value("diff"))
            self.call("ref_search", text="entry:25")
            self.assertIn("1 ／ 1 件", self.value("used-here"))
            self.assertFalse({"ref-before", "ref-after", "diff-before", "diff-after"}
                             & self.buttons().keys())

    def test_book_study_position_survives_detour(self):
        with self.session("book"):
            self.scan(SOURCE, body=BODY + r"""// book-card:two|one|資料B
\definition:card_two {\strong[次の定義]}
// book-end:card_two
""")
            self.assertNotIn("study-prev", self.buttons())
            self.assertIn("次の定義", self.buttons()["study-next"])
            self.click("study-next")
            self.assertNotIn("study-next", self.buttons())
            self.click("study-need")
            self.reopen()
            self.assertIn("次の定義", self.value("study-current"))
            self.assertIn("最初の定義", self.value("home-tree"))
            self.assertEqual(self.value("queue"), "")
            self.click("study-review")
            self.click("study-return")
            self.assertIn("次の定義", self.value("home-tree"))
            self.assertIn("最初の定義", self.value("queue"))

    def test_undo_moves_requeued_item_to_front(self):
        with self.session("studio"):
            self.call("queue_checks", rows="A\nB\nAA")
            self.call("read_one", undo=False)
            self.call("queue_checks", rows="A")
            self.call("read_one", undo=True)
            self.assertEqual(self.value("queue"), "A\nB\nAA")
            self.assertEqual(self.value("read-log"), "")

    def test_inquiry_belongs_to_one_relation(self):
        with self.session("reading"):
            self.call("edit_inquiry", text="対象は同じか")
            self.call("connect", kind="条件差")
            self.assertEqual(self.value("inquiry"), "対象は同じか")
            for i in (1, 2):
                self.call("edit_start", text=f"A{i}")
                self.call("edit_finish", text=f"B{i}")
                self.call("edit_ground", text=f"条件{i}\n\n根拠{i}")
                self.call("connect", kind="条件差")
                self.assertEqual(self.value("inquiry"), "")
            self.call("desk_search", text="対象は同じか")
            self.assertIn("根拠1", self.value("home-links"))
            self.assertIn("1 ／ 1 件", self.value("home-links"))
            self.assertIn("根拠2", self.value("chart"))

    def test_book_source_is_not_a_card_role(self):
        with self.session("book"):
            self.scan(SOURCE, body=BODY.replace("資料A", "A5"))
            self.assertIn("最初の定義", self.value("math-detail"))
            self.assertIn("出典　A5", self.value("math-detail"))


if __name__ == "__main__":
    unittest.main()
