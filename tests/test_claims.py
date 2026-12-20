import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_claims import sample, validate


class ClaimTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root/'source-manifest.json').write_text(json.dumps(
            {'sources':{'L':{'pages':2,'visual_required':[2]}}}))
        (self.root/'coverage.csv').write_text(
            'source_id,page_or_slide,concept_id,importance,disposition\n'
            'L,1,C,A,covered\nL,2,C,A,covered\n')
        (self.root/'notes.md').write_text('Mean = 4. Positive n required.')
        self.inventory = [dict(concept_id='C',source_id='L',page=i,chapter='01',
                               importance='A',scope='published',revision=False) for i in (1,2)]
        self.claim = dict(claim_id='K',concept_id='C',artifact='notes.md',text='Mean = 4.',
                          pages=[['L',1],['L',2]],kind='formula',verdict='supported',
                          finding='Sum 12 divided by 3',visual_checked=True,history=[])
        self.claims = [self.claim]

    def check(self):
        for name, rows in [('concept-coverage',self.inventory),('claims',self.claims)]:
            (self.root/(name+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in rows))
        return validate(self.root)

    def test_many_to_many_and_omission(self):
        self.inventory.append(dict(self.inventory[0],concept_id='D'))
        self.assertEqual(self.check()['errors'],['missing concept D'])
        self.claims.append(dict(self.claim,concept_id='D',claim_id='J',
                                text='Positive n required.',pages=[['L',1]]))
        self.assertFalse(self.check()['errors'])

    def test_broken_evidence(self):
        for change in [dict(pages=[['L',3]]),dict(artifact='../private.md'),
                       dict(text='Mean = 6.'),dict(visual_checked=False),
                       dict(finding=''),dict(pages=[]),dict(verdict='pass')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.claims = [dict(self.claim,**change)]
                self.check()

    def test_explicit_failure_never_passes(self):
        for verdict in ['contradicted','uncertain','insufficient','unreviewed']:
            self.claim['verdict'] = verdict
            self.assertTrue(self.check()['errors'])

    def test_repair_history(self):
        old = dict(text='Mean = 6.',finding='Wrong value',pages=[['L',1]],verdict='contradicted')
        self.claim['history'] = [old,old]
        result = self.check()
        self.assertEqual(result['initial'],{'contradicted':1})
        self.assertEqual(result['final'],{'supported':1})
        self.claim['history'].append(old)
        with self.assertRaisesRegex(ValueError,'repair limit'):
            self.check()

    def test_sampling(self):
        ids = list(map(str,range(11)))
        chosen = sample({'x':ids,'y':['other']},42)
        self.assertEqual(len(chosen),3)
        self.assertIn('other',chosen)
        self.assertEqual(chosen,sample({'y':['other'],'x':ids[::-1]},42))

    def test_duplicate_and_inventory_drift(self):
        self.claims.append(self.claim)
        with self.assertRaisesRegex(ValueError,'duplicate claim'):
            self.check()
        self.claims.pop()
        self.inventory.pop()
        with self.assertRaisesRegex(ValueError,'unmapped ledger'):
            self.check()

    def test_high_risk_and_chapter_sample(self):
        for concept in self.inventory:
            concept['importance'] = 'B'
        ledger = self.root/'coverage.csv'
        ledger.write_text(ledger.read_text().replace(',A,',',B,'))
        self.claims = [dict(self.claim,claim_id=str(i),kind='fact',verdict='unreviewed')
                       for i in range(11)]
        self.claims.append(dict(self.claim,claim_id='solution',kind='solution',verdict='unreviewed'))
        result = self.check()
        self.assertEqual(len(result['required']),3)
        self.assertIn('solution',result['required'])
        self.assertEqual(len(result['errors']),3)
        for concept in self.inventory:
            concept['revision'] = True
        self.assertEqual(len(self.check()['errors']),12)

    def test_deferred_and_excluded(self):
        self.inventory.append(dict(self.inventory[0],concept_id='D',scope='internal',reason='cram'))
        self.assertEqual(self.check()['errors'],['missing concept D'])
        self.inventory[-1].update(scope='excluded',reason='explicit exclusion on page 1')
        self.assertFalse(self.check()['errors'])
        self.inventory[-1]['reason'] = ''
        with self.assertRaises(ValueError):
            self.check()
