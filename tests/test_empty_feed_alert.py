"""見張り（取得0件の収集先が半分を超えたら失敗にする）のテスト。

実行方法：python -m unittest discover -s tests
"""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import fetch_news  # noqa: E402


def stats(*counts):
    """取得件数の並びから、main() が作るのと同じ形（名前, 取得件数, 新着件数）の一覧を作る。"""
    return [(f"収集先{i}", n, 0) for i, n in enumerate(counts)]


class TooManyEmptyTest(unittest.TestCase):
    def test_半分を超えたら失敗(self):
        self.assertTrue(fetch_news.too_many_empty(stats(0, 0, 5)))
        self.assertTrue(fetch_news.too_many_empty(stats(0, 0, 0, 0)))

    def test_ちょうど半分や半分未満なら失敗にしない(self):
        self.assertFalse(fetch_news.too_many_empty(stats(0, 0, 3, 4)))
        self.assertFalse(fetch_news.too_many_empty(stats(0, 2, 3)))

    def test_収集先が少ない実行は判定しない(self):
        # --hourly は PR TIMES 1つだけ。新着が無くて0件になることはよくあるので失敗にしない
        self.assertFalse(fetch_news.too_many_empty(stats(0)))
        self.assertFalse(fetch_news.too_many_empty(stats(0, 0)))
        self.assertFalse(fetch_news.too_many_empty([]))


class ReportEmptyFeedsTest(unittest.TestCase):
    def _run(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "github_output")
            open(out, "w").close()
            with mock.patch.dict(os.environ, {"GITHUB_OUTPUT": out}):
                result = fetch_news.report_empty_feeds(rows)
            with open(out, encoding="utf-8") as fp:
                return result, fp.read()

    def test_半分を超えたらワークフローに知らせる(self):
        self.assertEqual(self._run(stats(0, 0, 5)), (True, "feed_alert=true\n"))

    def test_問題なければ何も書かない(self):
        self.assertEqual(self._run(stats(1, 0, 5)), (False, ""))
        self.assertEqual(self._run(stats(0)), (False, ""))


if __name__ == "__main__":
    unittest.main()
