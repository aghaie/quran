#!/bin/bash
# دریافتِ قرائت‌ها (جدا از tafsir/ تا novelty.py آن‌ها را تفسیر نشمارد) از spa5k/tafsir_api (MIT) به‌صورتِ یک JSONL برای هر تفسیر: {"s","a","text"}
cd "$(dirname "$0")"
B=https://raw.githubusercontent.com/spa5k/tafsir_api/main/tafsir
for slug in "$@"; do
  [ -s "$slug.jsonl" ] && continue
  python3 - "$slug" "$B" <<'PY'
import sys, json, urllib.request, concurrent.futures as cf
slug, B = sys.argv[1], sys.argv[2]
Q = [tuple(map(int, l.split('|')[:2])) for l in open('../../fix/quran.txt')]
def get(k):
    s, a = k
    for _ in range(3):
        try:
            with urllib.request.urlopen(f'{B}/{slug}/{s}/{a}.json', timeout=30) as r: return s, a, json.load(r).get('text', '')
        except Exception as e: err = e
    return s, a, None
out, miss = [], 0
with cf.ThreadPoolExecutor(24) as ex:
    for s, a, t in ex.map(get, Q):
        if t is None: miss += 1
        out.append({'s': s, 'a': a, 'text': t or ''})
with open(slug + '.jsonl', 'w') as f:
    for x in out: f.write(json.dumps(x, ensure_ascii=False) + '\n')
print(slug, len(out), 'کسری', miss, flush=True)
PY
done
