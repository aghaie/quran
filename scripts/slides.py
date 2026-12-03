"""ویدئو (۷۲۰p، فقط تصویر) → فریم هر ۱۰ ثانیه → OCR (Apple Vision، ocr) → youtube/slides/<id>.txt، سپس حذف ویدئو و فریم‌ها.
هر خط خروجی: «[h:mm:ss] متن» فقط وقتی متن نسبت به فریم قبل تازه است؛ خط‌هایی که در بیش از نیمی از فریم‌ها هستند (منوی Word و …) حذف می‌شوند.
اجرا: .venv/bin/python slides.py ID [ID…]   (از سر گرفتنی: اگر خروجی هست رد می‌شود)   |   چند کارگر: xargs -P3
"""
import collections, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import yt_dlp
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'youtube/slides'; OUT.mkdir(exist_ok=True)
stamp = lambda s: f'[{s // 3600}:{s // 60 % 60:02}:{s % 60:02}]'


def run(vid):
    out = OUT / f'{vid}.txt'
    if out.exists(): return
    with tempfile.TemporaryDirectory() as tmp:
        with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True, 'format': 'bv*[height<=720]/bv*/b', 'outtmpl': f'{tmp}/v.%(ext)s', 'retries': 10, 'socket_timeout': 60, 'js_runtimes': {'node': {}}, **({'external_downloader': 'ffmpeg'} if os.environ.get('SLIDES_FFMPEG') else {}), 'http_chunk_size': 10 * 1024 * 1024, **({'cookiesfrombrowser': (os.environ['SLIDES_COOKIES'],)} if os.environ.get('SLIDES_COOKIES') else {}), **({'cookiefile': os.environ['SLIDES_COOKIEFILE']} if os.environ.get('SLIDES_COOKIEFILE') else {})}) as y:
            src = y.prepare_filename(y.extract_info('https://www.youtube.com/watch?v=' + vid))
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', 'fps=1/10', f'{tmp}/f%05d.png'], check=True)
        allf = sorted(Path(tmp).glob('f*.png')); frames, idx, last = [], [], None
        for k, f in enumerate(allf):  # فریمی که با فریم OCRشدهٔ قبلی تقریباً یکی است رد می‌شود
            g = Image.open(f).convert('L').resize((96, 54))
            if last is None or sum(ImageChops.difference(g, last).getdata()) / 5184 > 2.5: frames.append(f); idx.append(k); last = g
        per = []
        for i in range(0, len(frames), 40):
            r = subprocess.run([str(ROOT / 'scripts/ocr'), *map(str, frames[i:i + 40])], capture_output=True, text=True, check=True).stdout
            cur = None
            for l in r.split('\n'):
                if l.startswith('=== ' + tmp): cur = []; per.append(cur)
                elif cur is not None and len(l.strip()) > 2: cur.append(l.strip())
    n = len(per); freq = collections.Counter(l for p in per for l in set(p))
    seen, lines = set(), []
    for k, p in enumerate(per):
        new = [l for l in p if freq[l] <= n * 0.5 and l not in seen]
        if new: lines.append(stamp(idx[k] * 10) + ' ' + ' | '.join(new))
        seen.update(new)
    out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(vid, n, 'از', len(allf), 'فریم', len(lines), 'سطر', flush=True)


if __name__ == '__main__':
    for v in sys.argv[1:]:
        try: run(v)
        except Exception as e: import traceback; print(v, 'ناموفق:', ' '.join(traceback.format_exception_only(type(e), e))[:400].replace('\n', ' '), flush=True)
