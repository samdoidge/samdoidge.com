"""Draw every run of a benchmark as a dot: one row a task, high above max, on a log scale.
usage: tools/dots.py   (reads assets/data/deepseek-flash-high-vs-max.csv, writes the include)
HTML and not SVG, so the text stays its real size on a phone and the colours follow dark mode."""
import csv, math, os
from statistics import mean

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(root + '/assets/data/deepseek-flash-high-vs-max.csv')))
LO, HI = 1, 4  # 10 to 10,000 tokens

def left(v):
    p = (math.log10(v) - LO) / (HI - LO) * 100
    assert 0 <= p <= 100, v
    return f'{p:.1f}%'

out = ['''<figure class="dots">
<figcaption><strong>Reasoning tokens, every run</strong> <span class="key"><i class="high"></i>High <i class="max"></i>Max</span></figcaption>
<div role="img" aria-label="Dot plot of reasoning tokens for all 126 runs, three per task at each effort. High and max overlap on most tasks. The averages are in the tables below.">''']
for key, name in (('hard', 'Hard tasks'), ('core', 'Core tasks')):
    out.append(f'<p>{name}</p>')
    tasks = {}
    for r in rows:
        if r['set'] == key:
            tasks.setdefault(r['task'], []).append(r)
    for task, runs in sorted(tasks.items(), key=lambda t: -mean(int(r['reasoning_tokens']) for r in t[1])):
        dots = ''.join(
            f'<i class="{r["effort"]}" style="left:{left(int(r["reasoning_tokens"]))}" title="{r["effort"].capitalize()}, run {r["run"]}: {int(r["reasoning_tokens"]):,} tokens"></i>'
            for r in runs)
        out.append(f'<div><span>{task}</span><span class="strip">{dots}</span></div>')
    out.append('<div class="axis"><span></span><span class="strip"><b>10</b><b>100</b><b>1k</b><b>10k</b></span></div>')
out.append('''</div>
</figure>''')
open(root + '/_includes/charts/deepseek-flash-high-vs-max.html', 'w').write('\n'.join(out) + '\n')
