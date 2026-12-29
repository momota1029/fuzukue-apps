"""Run the inspection actions against the local desk-v3 VM, without a server."""

import json
import os
import subprocess
import unittest
from pathlib import Path
from threading import Timer

ROOT = Path(__file__).resolve().parents[1]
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
        payload = "\n〔点検欄・v3〕\n".join([
            f"Fuzukue-v3\t{OTHER}\t{'a' * 64}\tcomplete\t0",
            "完了", "", "", "", "〔点検ここまで・v3〕",
        ])
        with self.assertRaisesRegex(ValueError, "原稿のパス"):
            self.call("apply_inspection", text=payload)
        self.call("edit_next", text="")
        self.assertEqual(self.frame["state"], saved)

    def exercise(self, name):
        source = (ROOT / (name + ".yu")).read_text(encoding="utf-8")
        self.send("resume", source=source, state=[])
        self.scan(SOURCE)
        self.send("resume", source=source, state=self.frame["state"])
        self.reject_other_source()
        self.report(SOURCE)
        self.reject_other_source()
        self.assertIn("entry:first", self.value("used-here"))
        if name == "book":
            self.assertIn("最初の定義", self.value("math-detail"))
        self.scan(SOURCE, revision="2", body=BODY.replace("first", "second"))
        self.assertIn("entry:second", self.value("local-scan"))

        self.send("resume", source=source, state=[])
        self.report(SOURCE)
        self.reject_other_source()
        self.scan(SOURCE)
        self.assertIn("entry:first", self.value("local-scan"))

    def test_same_manuscript(self):
        binary = os.environ.get("FUZUKUE_YUMARK_APP", "yumark-app")
        for name in ("studio", "reading", "research", "book"):
            with self.subTest(app=name), subprocess.Popen(
                [binary, "desk-v3"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                text=True, encoding="utf-8",
            ) as self.vm:
                timer = Timer(45, self.vm.kill)
                timer.start()
                try:
                    self.exercise(name)
                finally:
                    self.vm.stdin.close()
                    timer.cancel()


if __name__ == "__main__":
    unittest.main()
