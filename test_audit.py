import unittest
from pathlib import Path
from audit import audit

HTML = Path(__file__).with_name("example.html").read_text(encoding="utf-8")
URL = "https://example.org/en/ct-50/"


class Checks(unittest.TestCase):
    def test_fixture(self):
        report = audit(HTML, URL)
        self.assertEqual([k for k, v in report.items() if v["status"] == "review"], ["robots_meta"])

    def test_wrong_url(self):
        report = audit(HTML, "https://example.org/old/")
        for key in ["canonical", "hreflang"]:
            self.assertEqual(report[key]["status"], "review")

    def test_invalid_or_missing(self):
        report = audit('<script type="application/ld+json">{</script><h1></h1>')
        self.assertEqual(report["json_ld"]["evidence"]["invalid"], [1])
        self.assertEqual(report["h1"]["status"], "review")

    def test_hidden_examples(self):
        report = audit('<script>let msg="quote 45 mm"</script><style>/* RFQ */</style>')
        for key in ["specification", "inquiry"]:
            self.assertEqual(report[key]["status"], "review")

    def test_tw(self):
        report = audit("<h1>輸送機</h1> 寬 350 公釐，請聯絡我們詢價")
        for key in ["specification", "inquiry"]:
            self.assertEqual(report[key]["status"], "ok")

    def test_duplicate(self):
        report = audit(HTML + "<title>Duplicate</title>")
        self.assertEqual(report["title"]["status"], "review")
