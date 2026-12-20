"""Run one fresh read-only Codex CLI generation per benchmark cell."""
import concurrent.futures
import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from run import BASE, CASES, ROOT

MODEL = 'gpt-6.3-astra'
OUT = Path(__file__).resolve().parent / 'generation'
HOST = ('Single-turn benchmark. Page images attached in physical order (1, 2) are the complete PDF. '
        'Use no tools, external files, installed skills or web. Apply only the workflow supplied below. '
        'Only the requested Markdown response is in scope; no separate artifacts or process commentary.\n')
SKILL = 'Use the following final-review-slides V2 instructions and references for the requested scope.\n'
for path in ['SKILL.md'] + sorted(subprocess.check_output(
        ['git','ls-tree','-r','--name-only',BASE,'references'], cwd=ROOT, text=True).splitlines()):
    SKILL += path + '\n' + subprocess.check_output(['git','show',f'{BASE}:{path}'],cwd=ROOT,text=True) + '\n'


def generate(job):
    case, arm, trial = job
    key = f'{case}-{arm}-{trial}'
    target = OUT / (key + '.json')
    if target.exists():
        return
    folder = Path(sys.argv[1]).resolve() / case
    source = folder / (case + '.pdf')
    prompt = HOST + (SKILL if arm == 'v2' else '') + '\nTask:\n' + (folder/'prompt.txt').read_text()
    with TemporaryDirectory() as tmp:
        subprocess.run(['pdftoppm','-r','110','-png',source,Path(tmp)/'page'], check=True)
        cmd = ['codex','exec','--ephemeral','--ignore-user-config','--skip-git-repo-check',
               '--sandbox','read-only','--json','-m',MODEL,'-c','model_reasoning_effort="low"',
               '-i','page-1.png','-i','page-2.png','-']
        start = time.monotonic()
        proc = subprocess.run(cmd, input=prompt, text=True, cwd=tmp, capture_output=True, timeout=180)
        elapsed = round(time.monotonic()-start,3)
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith('{')]
        if proc.returncode or not events or events[-1]['type'] != 'turn.completed':
            raise RuntimeError((key, proc.stderr[-350:],proc.stdout[-400:]))
        items = [e['item'] for e in events if e['type']=='item.completed']
        if any(i['type'] not in ('agent_message','reasoning') for i in items):
            raise RuntimeError((key,[i['type'] for i in items]))
        note = [i['text'] for i in items if i['type']=='agent_message'][-1]
        data = dict(case=case, arm=arm, trial=trial, model=MODEL, seconds=elapsed,
                    usage=events[-1]['usage'], prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                    pdf_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), note=note)
        target.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
        print(key,elapsed,data['usage'],flush=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    jobs = [(c['id'],a,t) for c in CASES for a in ('native','v2') for t in range(1,4)]
    random.Random(20261220).shuffle(jobs)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(generate,jobs[:int(sys.argv[2])]))
