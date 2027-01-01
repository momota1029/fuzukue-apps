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
