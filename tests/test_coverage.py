import csv, json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
class Coverage(unittest.TestCase):
    def test_matrix(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/'m').write_text(json.dumps(dict(sources=dict(L=dict(pages=3,visual_required=[2]),Q=dict(pages=1,visual_required=[])))))
            rows = [[s,s,str(i),'topic','c','A','covered','sec','deep','checked','p'+str(i),'axes'] for s,i in [('L',1),('L',2),('L',3),('Q',1)]]
            def check(data, expected=1):
                with (p/'c').open('w',newline='') as f:
                    w=csv.writer(f)
                    w.writerow('source_id lecture_id page_or_slide topic concept_id importance disposition summary_location explanation_depth visual_check citation notes'.split())
                    w.writerows(data)
                r=subprocess.run([sys.executable,ROOT/'scripts/validate_coverage.py','c','--manifest','m'],cwd=p,capture_output=True)
                self.assertEqual(r.returncode,expected,r.stdout)
                self.assertFalse(r.stderr,r.stderr)
            check(rows,0)
            check(rows[:1]+rows[2:])
            check(rows[:-1])
            check(rows+rows[:1])
            for index,value in [(9,''),(9,'not_required'),(2,'4'),(5,'Z'),(8,'x'),(11,''),(6,'uncertain')]:
                data=[r[:] for r in rows]
                data[1][index]=value
                check(data)
