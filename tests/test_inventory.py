import json, tempfile, unittest, zipfile
from pathlib import Path
from scripts.build_manifest import update


class Inventory(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"课件.pptx"
            m = Path(d)/"m.json"
            def write(n):
                with zipfile.ZipFile(p,"w") as z:
                    z.writestr("ppt/presentation.xml","<presentation><sldIdLst>"+"<sldId/>"*n+"</sldIdLst></presentation>")
                update(m,[p])
            write(2)
            data=json.loads(m.read_text(encoding="utf8"))
            data["sources"][p.name]["visual_required"]=[2]
            m.write_text(json.dumps(data),encoding="utf8")
            update(m,[p])
            self.assertEqual(json.loads(m.read_text(encoding="utf8")),data)
            write(3)
            self.assertEqual(json.loads(m.read_text(encoding="utf8"))["sources"][p.name]["visual_required"],[1,2,3])
