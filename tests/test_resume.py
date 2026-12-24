import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.resume import process


class Resume(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.meta = dict(sha256='version1',pages=2,visual_required=[2])
        self.settings = ['zh','deep','learn']
        self.manifest = self.root/'source-manifest.json'
        self.sources = {'L':self.meta}
        self.save()
        for n in (1,2):
            (self.root/f'{n}.md').write_text(f'concept {n}')
            (self.root/f'{n}.csv').write_text(
                'source_id,page_or_slide,concept_id,disposition,visual_check,notes,citation,summary_location\n'
                f'L,{n},C{n},covered,checked,axis,p{n},sec{n}\n')
        self.record(1)

    def save(self):
        self.manifest.write_text(json.dumps(dict(sources=self.sources)))

    def record(self,n):
        return process(self.root,self.settings,dict(source='L',first=n,last=n,
                       ledger=f'{n}.csv',files=[f'{n}.md']))

    def plan(self):
        return process(self.root,self.settings)['sources']['L']

    def test_gap_and_index(self):
        self.assertEqual(self.plan()['next_page'],2)
        self.record(2)
        self.assertEqual(self.plan(),dict(next_page=None,reused=2,index=[{'C1':[1]},{'C2':[2]}]))
        (self.root/'1.md').write_text('changed')
        self.assertEqual(self.plan()['next_page'],1)

    def test_replacement_and_settings(self):
        self.settings[0]='en'
        self.assertEqual(self.plan()['reused'],0)
        self.settings[0]='zh'
        self.meta['sha256']='version2'
        self.save()
        self.assertEqual(self.plan()['reused'],0)

    def test_add_remove(self):
        self.sources['Revision']=self.meta
        self.save()
        plan=process(self.root,self.settings)
        self.assertEqual(plan['sources']['Revision']['reused'],0)
        self.assertEqual(plan['sources']['L']['reused'],1)
        self.assertTrue(plan['recompute_global'])
        del self.sources['L']
        self.save()
        self.assertEqual(process(self.root,self.settings)['absent'],['L'])

    def test_interruption(self):
        with patch.object(Path,'replace',side_effect=OSError), self.assertRaises(OSError):
            self.record(2)
        self.assertEqual(self.plan()['next_page'],2)

    def test_bad_batch(self):
        (self.root/'2.csv').write_text((self.root/'1.csv').read_text())
        with self.assertRaises(ValueError):
            self.record(2)
        self.assertEqual(self.plan()['reused'],1)

    def test_missing_file(self):
        self.record(2)
        (self.root/'2.md').unlink()
        self.assertEqual(self.plan()['next_page'],2)

    def test_workload_after_invalidation(self):
        def counts():
            return process(self.root,self.settings)['workload']
        self.assertEqual(counts(),dict(files=1,pages=2,visual_pages=1,
                                      verified_pages=1,complete_files=0))
        self.record(2)
        self.assertEqual(counts()['complete_files'],1)
        self.settings[1]='auto'
        self.assertEqual(counts()['verified_pages'],0)
        self.record(1)
        self.assertEqual(counts()['verified_pages'],1)
        self.meta['sha256']='changed'
        self.save()
        self.assertEqual(counts()['verified_pages'],0)
