import unittest

from src.report import download


class DownloadTest(unittest.TestCase):
    def test_csv_utf8_without_bom(self):
        body, content_type = download([["name"], ["José"]])
        self.assertEqual(content_type, "text/csv; charset=utf-8")
        self.assertFalse(body.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(body.decode("utf-8"), "name\r\nJosé\r\n")
