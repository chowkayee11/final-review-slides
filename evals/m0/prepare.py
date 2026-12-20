"""Export blind model inputs, without labels or reference answers."""
import sys
from pathlib import Path

from run import CASES, deck

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    for case in CASES:
        folder = out / case['id']
        folder.mkdir()
        deck(case, folder / (case['id'] + '.pdf'))
        prompt = (
            'Use only the accompanying two-page lecture. Produce a concise English '
            'study note covering all distinct facts in page order. Cite each fact '
            'with a physical page number. Include one application question and put '
            'its answer and evidence in a separate section. Return the note as Markdown only. '
            'Do not search the web.\n'
        )
        (folder / 'prompt.txt').write_text(prompt, encoding='utf-8')
