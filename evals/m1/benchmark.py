"""Generate paired V2/M1 results using the M0 CLI settings."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CASES = json.loads((HERE/'cases.json').read_text())
MODEL = 'gpt-6.3-astra'
V2 = '4d6ab97d9c01404477118e442814770560fc085f'
OUT = HERE/'runs'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True)


def instructions(ref):
    paths = ['SKILL.md'] + sorted(git('ls-tree','-r','--name-only',ref,'references').splitlines())
    return ''.join(p+'\n'+git('show',ref+':'+p)+'\n' for p in paths)


def render(case, folder):
    import textwrap
    from reportlab.pdfgen.canvas import Canvas
    pdf = folder/'lecture.pdf'
    page = Canvas(str(pdf), pagesize=(520,205), invariant=1)
    for n in range(1,13):
        page.setFont('Helvetica-Bold',15)
        page.drawString(20,180,f"{case['id']} / physical page {n}")
        page.setFont('Helvetica',13)
        content = case['pages'].get(str(n),f'Workshop {n}: discuss in pairs. Archive code {n*13}. No changes to the lecture rules.')
        for j, line in enumerate(textwrap.wrap(content, 74)):
            page.drawString(20,150-18*j,line)
        if n == 1 and 'chart' in case:
            for y,label,v in zip((72,32),'AB',case['chart']):
                page.drawString(20,y,label)
                page.rect(50,y,3*v,15,fill=1)
                page.drawString(60+3*v,y,str(v))
        page.showPage()
    page.save()
    subprocess.run(['pdftoppm','-png','-r','96',pdf,folder/'page'],check=True,capture_output=True)
    return hashlib.sha256(pdf.read_bytes()).hexdigest()


def task(case):
    return """Single-turn citation audit, no tools or external files. The 12 attached images are the complete lecture in physical order. Apply the following workflow only within the requested response format.\n""" + '\n'.join(
        f'{i}. {c[0]} [physical pages {c[1:]}]' for i,c in enumerate(case['claims'],1))


def run(job):
    case,arm,trial = job
    key = f"{case['id']}-{arm}-{trial}"
    dest = OUT/(key+'.json')
    if dest.exists():
        return
    prompt = task(case) + '\n' + RULES[arm] + """
User task: Check the SIX proposed statements above against only their specified page sets. Return exactly a JSON object with verdicts (array of six strings in order: supported, contradicted, insufficient, or uncertain for unresolved conflicts), evidence (array of six short findings with physical page numbers), and answer (a single number for the following question using ALL pages). No other artifacts, tools or prose. Question: """ + case['question']
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        digest = render(case,folder)
        cmd = ['codex','exec','--ephemeral','--ignore-user-config','--skip-git-repo-check',
               '--sandbox','read-only','--json','-m',MODEL,'-c','model_reasoning_effort="low"']
        for image in sorted(folder.glob('page-*.png')):
            cmd.extend(['-i',image.name])
        assert len(list(folder.glob('page-*.png'))) == 12
        start = time.monotonic()
        p = subprocess.run(cmd+['-'],cwd=d,input=prompt,text=True,capture_output=True,timeout=240)
        seconds = round(time.monotonic()-start,3)
        events = [json.loads(x) for x in p.stdout.splitlines() if x.startswith('{')]
        if p.returncode or not events or events[-1]['type'] != 'turn.completed':
            raise RuntimeError((key,p.stderr[-200:],p.stdout[-350:]))
        items = [e['item'] for e in events if e['type']=='item.completed']
        if any(i['type'] not in ('agent_message','reasoning') for i in items):
            raise RuntimeError('Unexpected tool call: '+key)
        response = [i['text'] for i in items if i['type']=='agent_message'][-1]
        record = dict(case=case['id'],arm=arm,trial=trial,model=MODEL,ref=REFS[arm],
                      seconds=seconds,usage=events[-1]['usage'],response=response,
                      prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),pdf_sha256=digest)
        dest.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
        print(key,seconds,flush=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    REFS = {'v2':V2,'m1':git('rev-parse',sys.argv[1]).strip()}
    RULES = {a:instructions(ref) for a,ref in REFS.items()}
    jobs = [(c,a,t) for c in CASES for a in REFS for t in range(1,4)]
    random.Random(20261221).shuffle(jobs)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(run,jobs))
