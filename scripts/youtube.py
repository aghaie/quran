"""همهٔ ویدئوهای کانال یوتیوب Marvelous Quran (videos + shorts + streams) → زیرنویس متنی.
خروجی: youtube/videos.jsonl (فهرست و وضعیت) و youtube/transcripts/<id>.txt (متن با نشانهٔ زمان هر ~۳۰ ثانیه).
از سر گرفتنی: ویدئویی که متنش ذخیره شده دوباره گرفته نمی‌شود. اجرا: .venv/bin/python youtube.py
"""
import os, json, sys, time, urllib.request
from pathlib import Path
import yt_dlp

CH = 'https://www.youtube.com/@MarvelousQuran/'
OUT = Path(__file__).resolve().parent.parent / 'youtube'
TX = OUT / 'transcripts'
TX.mkdir(parents=True, exist_ok=True)
INDEX = OUT / 'videos.jsonl'


def listing():
    vids = {}
    with yt_dlp.YoutubeDL({'extract_flat': True, 'quiet': True}) as y:
        for tab in ('videos', 'shorts', 'streams'):
            for e in y.extract_info(CH + tab, download=False)['entries']:
                vids.setdefault(e['id'], {'id': e['id'], 'tab': tab, 'title': e.get('title')})
    return vids


def pick(info):
    """زیرنویس دستی، وگرنه خودکارِ زبان اصلی (-orig)، وگرنه en."""
    manual = {k: v for k, v in (info.get('subtitles') or {}).items() if k != 'live_chat'}
    auto = info.get('automatic_captions') or {}
    tries = [(manual, k, True) for k in manual if k.startswith('en')] + [(manual, k, True) for k in manual] \
        + [(auto, k, False) for k in auto if k.endswith('-orig')] + [(auto, 'en', False)]
    for pool, k, is_manual in tries:
        for f in pool.get(k, []):
            if f.get('ext') == 'json3':
                return k, f['url'], is_manual
    return None


def to_text(j):
    lines, cur, mark = [], [], -30_000
    for ev in j.get('events', []):
        t = ''.join(s.get('utf8', '') for s in ev.get('segs', []) or []).replace('\n', ' ').strip()
        if not t:
            continue
        if ev.get('tStartMs', 0) - mark >= 30_000:
            if cur: lines.append(' '.join(cur))
            mark = ev.get('tStartMs', 0); s = mark // 1000
            cur = [f'[{s // 3600}:{s // 60 % 60:02}:{s % 60:02}]']
        cur.append(t)
    if cur: lines.append(' '.join(cur))
    return '\n'.join(lines) + '\n'


def main():
    old = {r['id']: r for r in map(json.loads, INDEX.read_text().splitlines())} if INDEX.exists() else {}
    vids = listing()
    print(f'فهرست: {len(vids)} ویدئو', {t: sum(v["tab"] == t for v in vids.values()) for t in ("videos", "shorts", "streams")}, flush=True)
    rows = {**{k: v for k, v in old.items()}, **{k: {**old.get(k, {}), **v} for k, v in vids.items()}}
    y = yt_dlp.YoutubeDL({'quiet': True, 'skip_download': True, 'ignore_no_formats_error': True, 'no_warnings': True, **({'cookiefile': os.environ['YT_COOKIEFILE']} if os.environ.get('YT_COOKIEFILE') else {})})
    for n, (vid, r) in enumerate(rows.items(), 1):
        if (TX / f'{vid}.txt').exists() or r.get('status') in ('no-subs', 'unavailable'):
            continue
        for attempt in range(4):
            try:
                info = y.extract_info('https://www.youtube.com/watch?v=' + vid, download=False)
                r.update(title=info.get('title'), date=info.get('upload_date'), duration=info.get('duration'),
                         description=info.get('description'), url=info.get('webpage_url'))
                p = pick(info)
                if not p:
                    r['status'] = 'no-subs'; break
                lang, url, manual = p
                j = json.loads(urllib.request.urlopen(url, timeout=60).read())
                (TX / f'{vid}.txt').write_text(f"# {r['title']}\n# {r['url']} | {r['date']} | {r['tab']} | زیرنویس: {lang}{' دستی' if manual else ' خودکار'}\n\n" + to_text(j), encoding='utf-8')
                r.update(status='ok', lang=lang, manual=manual); break
            except yt_dlp.utils.DownloadError as e:
                if 'unavailable' in str(e).lower() or 'private' in str(e).lower() or 'members' in str(e).lower():
                    r.update(status='unavailable', error=str(e)[:200]); break
                r.update(status='error', error=str(e)[:200]); time.sleep(20 * (attempt + 1))
            except Exception as e:  # شبکه، 429
                r.update(status='error', error=repr(e)[:200]); time.sleep(20 * (attempt + 1))
        print(n, vid, r.get('status'), (r.get('title') or '')[:60], flush=True)
        INDEX.write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rows.values()), encoding='utf-8')
        time.sleep(2)  # ponytail: مکث ثابت؛ اگر 429 زیاد شد بیشترش کن
    INDEX.write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rows.values()), encoding='utf-8')
    st = {}
    for x in rows.values(): st[x.get('status')] = st.get(x.get('status'), 0) + 1
    print('پایان:', st)
    index(rows.values())


def index(rows):
    """youtube/index.md: همهٔ ویدئوها به ترتیب تاریخ انتشار (قدیم ← جدید)، با شمارهٔ ترتیبی."""
    rows = sorted(rows, key=lambda x: (x.get('date') or '99999999', x['id']))
    out = ['# ویدئوهای Marvelous Quran به ترتیب تاریخ\n', '| # | تاریخ | نوع | مدت | عنوان | متن |', '|---|---|---|---|---|---|']
    for n, x in enumerate(rows, 1):
        d = x.get('date') or '?'; d = f'{d[:4]}-{d[4:6]}-{d[6:]}' if len(d) == 8 else d
        m = f"{(x.get('duration') or 0) // 60}′"
        t = f"[متن](transcripts/{x['id']}.txt)" if x.get('status') == 'ok' else x.get('status', '?')
        out.append(f"| {n} | {d} | {x['tab']} | {m} | [{(x.get('title') or '').replace('|', '/')}](https://youtu.be/{x['id']}) | {t} |")
    (OUT / 'index.md').write_text('\n'.join(out) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
