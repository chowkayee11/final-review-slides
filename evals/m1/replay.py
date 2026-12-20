"""Paired file-gate check. The failed semantic verdict is supplied, never inferred."""
import csv
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.validate_claims import validate

CASES = json.loads((ROOT/'evals/m0/cases.json').read_text())
BASE = '4d6ab97d9c01404477118e442814770560fc085f'
FIELDS = 'source_id lecture_id page_or_slide topic concept_id importance disposition summary_location explanation_depth visual_check citation notes'.split()


def replay(folder, case, fault):
    facts = [fact for page in case['pages'] for fact in page]
    source = case['id']+'.pdf'
    manifest = {'sources':{source:dict(pages=2,visual_required=[1,2])}}
    (folder/'source-manifest.json').write_text(json.dumps(manifest))
    concepts, claims = [], []
    for i, fact in enumerate(facts):
        n = 1 if i < 2 else 2
        cid = 'C'+str(i)
        concepts.append(dict(concept_id=cid,source_id=source,page=n,chapter='1',
                             importance='A',revision=False,scope='published'))
        if fault=='omitted_concept' and i==1:
            continue
        wrong = fault=='wrong_page' and i==0
        false = fault.startswith('false_claim') and i==0
        reviewed = false and fault=='false_claim_reviewed'
        claims.append(dict(claim_id='K'+str(i),concept_id=cid,artifact='notes.md',
                           pages=[[source,2 if wrong else n]],text=case['false_claim'] if false else fact,
                           kind='fact',history=[],visual_checked=True,
                           verdict='contradicted' if reviewed else 'supported',
                           finding='Reference: '+fact))
    for name, data in [('concept-coverage',concepts),('claims',claims)]:
        (folder/(name+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in data))
    (folder/'notes.md').write_text('\n'.join(r['text'] for r in claims))
    with (folder/'coverage.csv').open('w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        for n,cid in [(1,'C0'),(2,'C2')]:
            page = 2 if fault=='wrong_page' else n
            writer.writerow([source,'1',n,'topic',cid,'A','covered','notes.md','deep',
                             'checked',f'p.{page}',claims[0 if n==1 else -1]['text']])
    old = subprocess.run([sys.executable,'v2.py','coverage.csv','--manifest','source-manifest.json'],
                         cwd=folder,capture_output=True,text=True)
    if old.returncode or not old.stdout.startswith('PASS'):
        raise RuntimeError(old.stdout+old.stderr)
    try:
        errors = validate(folder)['errors']
    except ValueError as e:
        if fault != 'wrong_page' or 'unmapped evidence' not in str(e):
            raise
        errors = [str(e)]
    return bool(errors)


with TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root/'v2.py').write_bytes(subprocess.check_output(
        ['git','show',BASE+':scripts/validate_coverage.py'],cwd=ROOT))
    print('|合成情形|V2 拒绝|M1 拒绝|\n|---|---:|---:|')
    for fault in ['control','wrong_page','omitted_concept','false_claim_mislabeled','false_claim_reviewed']:
        rejected = sum(replay(root,c,fault) for c in CASES)
        print(f'|{fault}|0/{len(CASES)}|{rejected}/{len(CASES)}|')
