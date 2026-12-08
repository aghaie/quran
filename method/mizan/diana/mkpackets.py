"""بسته‌های DIANA: برای هر لِمِ ناشناخته‌ای که ریشه‌اش در DIANA هست، آیه‌ها + سطرِ «بیرون از قرآن» کنونی + مدخل‌های DIANA.
  python3 method/mizan/diana/mkpackets.py   → pack-0..3.md"""
import json, sys, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / 'scripts')); import kitabe, swords as S
V = [json.loads(l) for l in open(R / 'method/mizan/verdicts.jsonl')]
items = []
for i, v in enumerate(V):
    if not str(v.get('dossier', '')).startswith('ext-') or v['label'] != 'بیرون از قرآن' or v.get('scope') == 'کهنه' or not v['root']: continue
    E, t = kitabe.lex(v['root'])
    if not E: continue
    ayat = [f'{s}:{a}' for s, a in sorted({x for l in v['lem'] if l in S.LEM for x in S.LEM[l]['verses']})][:6]
    txt = subprocess.run(['python3', 'scripts/qtool.py', 'v'] + ayat, cwd=R, capture_output=True, text=True).stdout.strip() if ayat else ''
    d = '\n\n'.join(f'[{h}]\n{b}' for h, b in E); d = d if len(d) < 3500 else d[:3500] + ' …(بریده)'
    items.append(f'### {i} · {v["word"]} · ریشه {v["root"]} ({t}) · لِم {"، ".join(v["lem"])}\n**آیه‌ها:**\n{txt}\n**سطرِ کنونی:** {v["reading"]}\n**DIANA:**\n{d}\n')
n = 4
for k in range(n):
    (Path(__file__).parent / f'pack-{k}.md').write_text('\n'.join(items[k::n]), encoding='utf-8')
print(len(items), 'لِم در', n, 'بسته')
