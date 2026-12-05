"""ویدئوهای بی‌زیرنویس → صدا → whisper.cpp (large-v3، دقیق‌ترین) → youtube/transcripts/<id>.txt
اجرا: nice -n 15 .venv/bin/python whisper.py ID [ID…]      (--test: فقط ۵ دقیقهٔ اول، چاپ سرعت)
از سر گرفتنی: ویدئویی که متنش هست رد می‌شود.
"""
import os
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
import yt_dlp, youtube

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'youtube/videos.jsonl'
TX = ROOT / 'youtube/transcripts'
MODEL = os.environ.get('WHISPER_MODEL', 'models/ggml-large-v3.bin')
WHISPER = '/opt/homebrew/bin/whisper-cli'
stamp = lambda ms: f'[{ms // 3600000}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}]'


def transcribe(vid, tmp, limit=None):
    with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True, 'format': 'bestaudio/best', 'outtmpl': f'{tmp}/a.%(ext)s', 'retries': 10, 'socket_timeout': 60,
                       # خطای «Sign in to confirm you're not a bot»: YT_BROWSER=chrome
                       # همراه با آن، حلِ چالشِ n با node (بدونش فقط تصویر می‌دهد)
                       **({'cookiesfrombrowser': (os.environ['YT_BROWSER'],), 'js_runtimes': {'node': {}},
                           'remote_components': ['ejs:github']} if os.environ.get('YT_BROWSER') else {})}) as y:
        src = y.prepare_filename(y.extract_info('https://www.youtube.com/watch?v=' + vid))
    wav = f'{tmp}/a.wav'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, *(['-t', str(limit)] if limit else []), '-ar', '16000', '-ac', '1', wav], check=True)
    t0 = time.time()
    subprocess.run([WHISPER, '-m', MODEL, '-l', 'en', '-np', '-mc', '0', '-oj', '-of', f'{tmp}/out', '-f', wav], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    took = time.time() - t0
    segs = json.loads(Path(f'{tmp}/out.json').read_text(errors='replace'))['transcription']
    lines, cur, mark = [], [], -30_000
    for s in segs:
        a = s['offsets']['from']
        if a - mark >= 30_000:
            if cur: lines.append(' '.join(cur))
            mark = a; cur = [stamp(a)]
        cur.append(s['text'].strip())
    if cur: lines.append(' '.join(cur))
    return '\n'.join(lines) + '\n', took


def main(args):
    test = '--test' in args
    ids = [a for a in args if not a.startswith('--')]
    rows = [json.loads(l) for l in INDEX.read_text().splitlines()]
    by = {r['id']: r for r in rows}
    for vid in ids:
        r = by[vid]
        if (TX / f'{vid}.txt').exists() and not test:
            continue
        try:
            with tempfile.TemporaryDirectory() as tmp:
                text, took = transcribe(vid, tmp, 300 if test else None)
        except Exception as e:
            print(vid, 'ناموفق:', str(e)[:120], flush=True); continue
        if test:
            print(f'۵ دقیقه صدا در {took:.0f} ثانیه → {300 / took:.1f}× سریع‌تر از زمان واقعی'); print(text[:700]); return
        lines = [l.split('] ', 1)[-1] for l in text.split('\n') if l.startswith('[')]
        run = best = 1
        for a, b in zip(lines, lines[1:]):
            run = run + 1 if a == b else 1; best = max(best, run)
        if best > 4:
            print(vid, 'حلقهٔ تکرار، متن ذخیره نشد', best, flush=True); r['error'] = f'whisper loop x{best}'; continue
        (TX / f'{vid}.txt').write_text(f"# {r['title']}\n# {r.get('url')} | {r.get('date')} | {r['tab']} | زیرنویس: whisper large-v3 (en)\n\n" + text, encoding='utf-8')
        r.update(status='ok', lang='whisper', manual=False, error=None)
        INDEX.write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rows), encoding='utf-8')
        print(vid, f"{(r.get('duration') or 0) / 60:.0f}′ صدا در {took / 60:.1f} دقیقه", flush=True)
    youtube.index(rows)


if __name__ == '__main__':
    main(sys.argv[1:])
