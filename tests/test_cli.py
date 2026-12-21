import unittest, io, contextlib, tempfile, os
from ecommerce_search.cli import main
def run(args):
    out=io.StringIO()
    with contextlib.redirect_stdout(out): code=main(args)
    return code,out.getvalue()
class TestCLI(unittest.TestCase):
    def test_search(self):
        code,out=run(["search","wireless","headphones"]); self.assertEqual(code,0); self.assertIn("Headphones",out)
    def test_search_json(self):
        code,out=run(["search","wireless","--json"]); self.assertIn('"total"',out)
    def test_list(self):
        code,out=run(["list"]); self.assertIn("SKU-0001",out)
    def test_stats(self):
        code,out=run(["stats"]); self.assertIn('"products": 30',out)
    def test_autocomplete(self):
        code,out=run(["autocomplete","wire"]); self.assertIn("wireless",out)
    def test_report(self):
        code,out=run(["report"]); self.assertIn("Report",out)
    def test_recommend(self):
        code,out=run(["recommend","--limit","3"]); self.assertEqual(len(out.strip().splitlines()),3)
    def test_init_demo_and_load(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"demo.json"); run(["init-demo",path]); self.assertTrue(os.path.exists(path))
            code,out=run(["--data",path,"search","keyboard"]); self.assertIn("Keyboard",out)
