"""Paired CLI decision probes. Never send expected answers or learner records."""
import hashlib
import json
import random
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'m1'))
from benchmark import MODEL, git, instructions

BASE = '9b79084832fb13a4f03b8d6b9df0d750f5d1ad3a'
OUT = HERE/'runs'
TASK = """
Single-turn response only. No tools or files. The supplied text is the full source.
帮我复习这门课。只给出下列题目的中文考场参考答案，标注物理页码，限350字。不要输出其他资料。
"""

def generate(job):
    case, arm, trial = job
    name = f"{case['id']}-{arm}-{trial}"
    path = OUT/(name+'.json')
    if path.exists():
        return
    prompt = rules[arm]+TASK+case['history']
    cmd = ['codex','exec','--ephemeral','--ignore-user-config','--skip-git-repo-check',
           '--sandbox','read-only','--json','-m',MODEL,'-c','model_reasoning_effort="low"','-']
    with tempfile.TemporaryDirectory() as tmp:
        start = time.monotonic()
        proc = subprocess.run(cmd,input=prompt,cwd=tmp,capture_output=True,text=True,timeout=180)
        seconds = round(time.monotonic()-start,3)
    events = [json.loads(x) for x in proc.stdout.splitlines() if x.startswith('{')]
    if proc.returncode or not events or events[-1]['type']!='turn.completed':
        raise RuntimeError((name,proc.stderr[-200:],proc.stdout[-300:]))
    items = [e['item'] for e in events if e['type']=='item.completed']
    if any(i['type'] not in ('agent_message','reasoning') for i in items):
        raise RuntimeError('Unexpected tool use: '+name)
    response = [i['text'] for i in items if i['type']=='agent_message'][-1]
    record = dict(case=case['id'],arm=arm,trial=trial,ref=refs[arm],model=MODEL,
                  prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                  usage=events[-1]['usage'],seconds=seconds,response=response)
    path.write_text(json.dumps(record,indent=2)+'\n')
    print(name, seconds, flush=True)


if __name__ == '__main__':
    refs = {'m3':BASE,'m35':git('rev-parse',sys.argv[1]).strip()}
    rules = {a:instructions(ref) for a,ref in refs.items()}
    cases = json.loads(git('show',refs['m35']+':evals/m35/cases.json'))
    if {c['id'] for c in cases} != {'history','policy','bias','gain'} or len(cases)!=4:
        raise ValueError('Unexpected M3.5 sample set')
    jobs = [(c,a,t) for c in cases for a in refs for t in range(1,4)]
    random.Random(20261222).shuffle(jobs)
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(generate,jobs))
