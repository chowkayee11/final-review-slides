import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.study_state import run, schedule


class Study(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root/'learner-state.json'
        self.manifest = self.root/'source-manifest.json'
        self.manifest.write_text('{"sources":{"L":{"sha256":"v1"}}}')

    def call(self, action='status', **args):
        return run(self.root,'course',dict(action=action,**args))

    def ask(self,q):
        return self.call('ask',question_id=q,concept_id='K',source_ids=['L'],
                         prompt='Question',rubric='Private key')

    def grade(self,q,result='correct',aid=None):
        self.ask(q)
        return self.call('answer',question_id=q,result=result,attempt_id=aid or q)

    def test_hint(self):
        self.grade('1')
        self.ask('2')
        self.call('hint',question_id='2')
        self.call('answer',question_id='2',attempt_id='2',result='correct')
        self.assertEqual(self.grade('3')['levels']['K'],'retest')

    def test_repeat_and_regression(self):
        self.grade('1')
        self.assertEqual(self.grade('1',aid='2')['levels']['K'],'retest')
        self.assertEqual(self.grade('3')['levels']['K'],'provisional')
        self.assertEqual(self.grade('4','wrong')['levels']['K'],'reinforce')

    def test_correction(self):
        self.grade('1')
        self.grade('2','wrong')
        self.grade('3','skip')
        self.grade('4','unclear')
        r=self.call('correct',attempt_id='2',replacement_id='5',result='correct')
        self.assertEqual(r['levels']['K'],'provisional')

    def test_duplicate(self):
        self.grade('1')
        self.call('answer',question_id='1',attempt_id='1',result='correct')
        self.assertEqual(len(json.loads(self.file.read_text())['events']),1)
        with self.assertRaises(ValueError):
            self.call('answer',question_id='1',attempt_id='1',result='wrong')

    def test_pending(self):
        self.ask('1')
        self.assertEqual(self.call()['pending']['question_id'],'1')
        self.assertNotIn('Private key',str(self.call()))
        with self.assertRaises(ValueError):
            self.ask('2')

    def test_stale(self):
        self.grade('1')
        self.ask('2')
        for data in ['{"sources":{"L":{"sha256":"v2"}}}','{"sources":{}}']:
            self.manifest.write_text(data)
            r=self.call()
            self.assertTrue(r['stale_pending'])
            self.assertIsNone(r['pending'])
            self.assertEqual(r['levels'],{})

    def test_isolation_and_reset(self):
        self.call()
        self.assertFalse(self.file.exists())
        self.grade('1')
        with self.assertRaises(ValueError):
            run(self.root,'other',{'action':'reset'})
        self.assertEqual(self.call('reset')['levels'],{})

    def test_corrupt(self):
        self.file.write_text('{')
        with self.assertRaises(ValueError):
            self.ask('1')
        self.assertEqual(self.file.read_text(),'{')

    def test_interrupted_save(self):
        self.grade('1')
        before=self.file.read_bytes()
        with patch.object(Path,'replace',side_effect=OSError), self.assertRaises(OSError):
            self.ask('2')
        self.assertEqual(self.file.read_bytes(),before)
        self.assertFalse(list(self.root.glob('.learner-state-*')))

    def test_budget_and_prerequisite(self):
        topics=[dict(id='x',importance='A',minutes=9),
                dict(id='y',importance='A',minutes=6,requires=['z']),
                dict(id='z',importance='B',minutes=4)]
        r=schedule(topics,{'x':'reinforce'},10)
        self.assertEqual(list(r['tasks']),['z','y'])
        self.assertEqual(r['remaining'],0)
        self.assertEqual(r['deferred'],['x'])
        self.assertEqual(schedule(topics,{},0)['tasks'],{})
        self.assertIsNone(schedule(topics,{})['remaining'])
        topics[2]['requires']=['y']
        with self.assertRaises(ValueError):
            schedule(topics,{})
