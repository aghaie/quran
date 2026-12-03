"""posts.jsonl → kb/chunks/NN.txt پیوسته، برش فقط پیش از پستی که سرآغاز مقاله است (جلسه/مبحث/باور/ذکر چیست) و پست قبلی‌اش بریده‌شده (≥3800) نیست."""
import json, re
from pathlib import Path
r = [json.loads(l) for l in open('posts.jsonl')][::-1]
HEAD = re.compile(r'^\W*(جلسه|مبحث|💣?باور|ذکر چیست|هدف)')
chunks, cur, size = [], [], 0
for i, x in enumerate(r):
    start = HEAD.match(x['text'].strip()) and (i == 0 or len(r[i-1]['text']) < 3800) and ('(بخش' not in x['text'][:60] or '(بخش اول' in x['text'][:60])
    if start and size > 110_000:
        chunks.append(cur); cur, size = [], 0
    cur.append(x); size += len(x['text'])
chunks.append(cur)
for n, c in enumerate(chunks, 1):
    Path(f'kb/chunks/{n:02}.txt').write_text(''.join(f"===== #{x['id']} | {x['date'][:10]} =====\n{x['text']}\n\n" for x in c))
    print(n, c[0]['id'], c[-1]['id'], len(c), sum(len(x['text']) for x in c))
