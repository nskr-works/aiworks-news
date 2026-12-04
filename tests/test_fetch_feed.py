"""fetch_feed（収集先1つの取得）のテスト。

実行方法：python -m unittest discover -s tests
"""
import http.client
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import fetch_news  # noqa: E402


class FetchFeedTest(unittest.TestCase):
    def test_接続が切れても止まらず空のリストを返す(self):
        feed = {"name": "テスト用の収集先", "url": "https://example.com/feed.xml"}
        err = http.client.RemoteDisconnected("Remote end closed connection without response")
        with mock.patch.object(fetch_news.feedparser, "parse", side_effect=err):
            self.assertEqual(fetch_news.fetch_feed(feed), [])


if __name__ == "__main__":
    unittest.main()
