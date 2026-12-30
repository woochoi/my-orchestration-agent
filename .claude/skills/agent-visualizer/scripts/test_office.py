import importlib.util, json, tempfile, unittest
from urllib.request import urlopen
from agent_visualizer import Office
from demo import run

class Tests(unittest.TestCase):
    def check_run(self, graph):
        with tempfile.TemporaryDirectory() as d:
            office=Office(d,open_browser=False)
            try:
                result=run(office,graph,speed=50)
                with urlopen(office.url+"events",timeout=3) as response:
                    rows=list(map(json.loads,response))
                self.assertEqual(len(result["drafts"]),5)
                self.assertEqual([e["t"] for e in rows],sorted(e["t"] for e in rows))
                self.assertEqual(len({e["agent"] for e in rows if e["kind"]=="deliver"}),5)
                self.assertEqual(rows[-1]["chars"],sum(map(len,result["drafts"])))
            finally: office.close()
    def test_threads(self): self.check_run(False)
    @unittest.skipUnless(importlib.util.find_spec("langgraph"),"LangGraph 미설치")
    def test_graph(self): self.check_run(True)
    def test_error(self):
        with tempfile.TemporaryDirectory() as d:
            o=Office(d,live=False)
            with self.assertRaises(ValueError):
                with o.task("R1","test"):
                    raise ValueError("secret-value")
            s=o.path.read_text(encoding="utf8")
            self.assertNotIn("secret-value",s)
            self.assertEqual(json.loads(s.splitlines()[-1])["kind"],"error")

if __name__=="__main__": unittest.main(verbosity=2)
