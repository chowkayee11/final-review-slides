"""Check every source prompt and aggregate reviewed content checks and CLI usage."""
import json
import hashlib
from statistics import mean, median
from generate import BASE, OUT, TASK, MODEL, instructions, git, HERE

candidate = '962e517476f7d37c63e391dfec435049219bc89d'
cases = json.loads(git('show',candidate+':evals/m35/cases.json'))
reviews = json.loads((HERE/'reviews.json').read_text())
assert len(reviews)==len(list(OUT.glob('*.json')))==24
print('|版本|内容得分|含页码|输入|缓存命中|输出|总 Token|平均 Token|累计秒|平均秒|中位秒|')
print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for arm,ref in [('m3',BASE),('m35',candidate)]:
    rules = instructions(ref)
    times = []
    points = pages = inputs = cached = outputs = 0
    for case in cases:
        for trial in (1,2,3):
            key = f"{case['id']}-{arm}-{trial}"
            data = json.loads((OUT/(key+'.json')).read_text())
            assert (data['case'],data['arm'],data['trial'],data['ref'],data['model']) == (case['id'],arm,trial,ref,MODEL)
            assert data['prompt_sha256']==hashlib.sha256((rules+TASK+case['history']).encode()).hexdigest()
            marks = reviews[key]
            assert len(marks)==5 and set(marks)<=set('01')
            points += marks.count('1')
            pages += '页' in data['response']
            times.append(data['seconds'])
            u = data['usage']
            inputs += u['input_tokens']
            cached += u['cached_input_tokens']
            outputs += u['output_tokens']
    total = inputs+outputs
    print(f'|{arm}|{points}/60|{pages}/12|{inputs}|{cached}|{outputs}|{total}|{total/12:.1f}|{sum(times):.3f}|{mean(times):.2f}|{median(times):.2f}|')
