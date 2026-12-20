"""Replay V2 inventory and ledger checks on original, synthetic course material."""
import csv
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import reportlab
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = '4d6ab97d9c01404477118e442814770560fc085f'
CASES = json.loads((HERE / 'cases.json').read_text(encoding='utf-8'))
FIELDS = 'source_id lecture_id page_or_slide topic concept_id importance disposition summary_location explanation_depth visual_check citation notes'.split()


def deck(case, path):
    pdf = Canvas(str(path), pagesize=(540, 300), invariant=1, pageCompression=0)
    for i, facts in enumerate(case['pages'], 1):
        pdf.setFont('Helvetica-Bold', 18)
        pdf.drawString(32, 260, f"{case['id'].title()}  /  {i}")
        pdf.setFont('Helvetica', 14)
        if i == 1 and 'bars' in case:
            pdf.drawString(32, 225, case['unit'])
            for y, label, value in zip((150, 80), 'AB', case['bars']):
                pdf.drawString(32, y, label)
                pdf.rect(60, y, value * 12, 22, fill=1)
                pdf.drawString(70 + value * 12, y, str(value))
        else:
            for j, fact in enumerate(facts):
                pdf.drawString(32, 200 - j * 45, fact)
        pdf.showPage()
    pdf.save()


def run(script, *args):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)


def evaluate(case, tmp):
    source = case['id'] + '.pdf'
    path = tmp / source
    deck(case, path)
    manifest = tmp / 'manifest.json'
    cold = run(tmp/'build_manifest.py', manifest, path)
    cold.check_returncode()
    initial = manifest.read_bytes()
    warm = run(tmp/'build_manifest.py', manifest, path)
    warm.check_returncode()
    meta = json.loads(initial)['sources'][source]
    if (meta['pages'] != 2 or initial != manifest.read_bytes()
            or warm.stdout.strip() != 'unchanged ' + source
            or meta['sha256'] != hashlib.sha256(path.read_bytes()).hexdigest()):
        raise ValueError('Inventory mismatch: ' + source)
    rows = [dict(zip(FIELDS, [source, case['id'], i, case['kind'], f'c{i}', 'A',
            'covered', f'notes.md#p{i}', 'comprehensive', 'checked', f'{source} p.{i}',
            ' '.join(facts)])) for i, facts in enumerate(case['pages'], 1)]
    results = []
    for name, expected in [('control', None), ('missing_first', 'missing page'),
                           ('missing_last', 'missing page'), ('duplicate', 'duplicate ledger key'),
                           ('visual_skipped', 'invalid or missing visual check'),
                           ('wrong_page', None), ('false_claim', None), ('omitted_concept', None)]:
        sample = [row.copy() for row in rows]
        if name == 'missing_first':
            sample.pop(0)
        elif name == 'missing_last':
            sample.pop()
        elif name == 'duplicate':
            sample.append(rows[0])
        elif name == 'visual_skipped':
            sample[0]['visual_check'] = 'not_required'
        elif name == 'wrong_page':
            sample[0]['citation'] = rows[1]['citation']
        elif name == 'false_claim':
            sample[0]['notes'] = case['false_claim']
        elif name == 'omitted_concept':
            sample[0]['notes'] = case['pages'][0][0]
        ledger = tmp / 'coverage.csv'
        with ledger.open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(sample)
        result = run(tmp/'validate_coverage.py', ledger, '--manifest', manifest)
        if result.returncode != int(expected is not None) or (expected or 'PASS rows=') not in result.stdout:
            raise RuntimeError((source, name, result.stdout, result.stderr))
        results.append(dict(test=name, exit_code=result.returncode, stdout=result.stdout.strip()))
    return dict(id=case['id'], sha256=meta['sha256'], cold=cold.stdout.strip(),
                warm=warm.stdout.strip(), checks=results)


def main():
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        for script in ('build_manifest.py', 'validate_coverage.py'):
            content = subprocess.check_output(['git', 'show', f'{BASE}:scripts/{script}'], cwd=ROOT)
            (tmp/script).write_bytes(content)
        records = [evaluate(case, tmp) for case in CASES]
    totals = {}
    for record in records:
        for check in record['checks']:
            counts = totals.setdefault(check['test'], {'accepted': 0, 'rejected': 0})
            counts['rejected' if check['exit_code'] else 'accepted'] += 1
    print(json.dumps(dict(base=BASE, python=platform.python_version(), reportlab=reportlab.Version,
                          cases_sha256=hashlib.sha256((HERE/'cases.json').read_bytes()).hexdigest(),
                          totals=totals, records=records), indent=2))


if __name__ == '__main__':
    main()
