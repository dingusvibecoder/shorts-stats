"""Shorts stats: free, no keys, public data only (YouTube's own RSS feeds). Python standard library, nothing to install.
  python tool.py run             fetch every channel in channels.txt, update data/history.json and REPORT.md
  python tool.py score "title"   score a title before you post it
"""
import json, re, statistics as st, sys, time, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path
ROOT = Path(__file__).parent; HIST = ROOT / 'data' / 'history.json'
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'm': 'http://search.yahoo.com/mrss/'}
STOP = set('the a an and or of to in on at is it its my your you i we this that for with when what why how who if are was be not no do does did just get gets from by into than then so but as up out they he she his her their our us me vs shorts short'.split())
HOOK = {'why', 'how', 'what', 'when', 'if', 'never', 'always', 'secret', 'only', 'worst', 'wrong', 'real', 'nobody', 'every'}

def fetch(cid):
    # UUSH + id = the channel's Shorts only; if that feed is missing, use the feed with everything
    err = None
    for q in ('playlist_id=UUSH' + cid[2:], 'channel_id=' + cid):
        req = urllib.request.Request('https://www.youtube.com/feeds/videos.xml?' + q, headers={'User-Agent': 'shorts-stats'})
        for k in range(3):
            try:
                got = parse(urllib.request.urlopen(req, timeout=20).read())
                if got: return got
                break
            except Exception as e: err = e; time.sleep(2 * (k + 1))
    print('skipped', cid, err); return []

def parse(xml):
    out = []
    for e in ET.fromstring(xml).findall('a:entry', NS):
        c = e.find('m:group/m:community', NS); s = c.find('m:statistics', NS) if c is not None else None; r = c.find('m:starRating', NS) if c is not None else None
        out.append(dict(id=e.findtext('yt:videoId', '', NS), title=e.findtext('a:title', '', NS), at=e.findtext('a:published', '', NS), short='/shorts/' in e.find('a:link', NS).get('href', ''), views=int(s.get('views', 0)) if s is not None else 0, likes=int(r.get('count', 0)) if r is not None else 0))
    return out

def score(title):
    """0-100 with reasons. Simple, visible rules: a checklist, not a promise of views."""
    t = title.strip(); words = re.findall(r"[A-Za-z0-9']+", t); low = [w.lower() for w in words]; p, why = 50, []
    def add(n, msg): nonlocal p; p += n; why.append(f'{n:+d} {msg}')
    n = len(t)
    if n <= 45: add(12, 'short enough to read in one look')
    elif n > 70: add(-15, f'{n} characters: gets cut off on phones')
    if any(w in ('you', 'your', "you're", 'u') for w in low): add(10, 'talks to the viewer')
    if any(w in HOOK for w in low): add(8, 'opens a question')
    if re.search(r'\d', t): add(6, 'has a number')
    caps = [w for w in words if len(w) > 2 and w.isupper()]
    if 1 <= len(caps) <= 2: add(6, 'one or two words stressed')
    elif len(caps) > 3: add(-10, 'too much shouting')
    emo = len(re.findall('[\U0001F000-\U0001FAFF\u2600-\u27BF]', t))
    if emo == 1: add(4, 'one emoji')
    elif emo > 2: add(-6, 'too many emojis')
    if '#' in t: add(-6, 'hashtags belong in the description')
    if len(words) < 3: add(-12, 'too vague')
    return max(0, min(100, p)), why

def when(s): return datetime.fromisoformat(s)
def num(n): return f'{n / 1e6:.1f}M' if n >= 1e6 else f'{n / 1e3:.1f}K' if n >= 1e4 else f'{n:,}'
def clean(s): return s.replace('|', '/').replace('<', '&lt;').replace('\n', ' ')
def cell(v): return f"[{clean(v['title'])}](https://www.youtube.com/watch?v={v['id']})"

def advice(v, x, age, vph):
    if age < 24: return 'too early, wait'
    if x >= 2: return '**make another like this**'
    if x < 0.4 and score(v['title'])[0] < 65: return 'try a new title'
    if x < 0.4: return 'weak first second, change the hook next time'
    return 'normal'

def run():
    now = datetime.now(timezone.utc); hist = json.loads(HIST.read_text('utf8')) if HIST.exists() else {}; chans = []
    for line in (ROOT / 'channels.txt').read_text('utf8').splitlines():
        line = line.split('#')[0].strip()
        if line: kind, cid, name = line.split(None, 2); chans.append((kind, cid, name))
    out = ['# Shorts report', '', f"Updated {now:%Y-%m-%d %H:%M} UTC. Public numbers only. **x** = views compared with that channel's usual video.", '']; hits = []; got = 0
    for kind, cid, name in chans:
        vids = fetch(cid); got += bool(vids)
        if not vids: continue
        for v in vids:
            h = hist.setdefault(v['id'], dict(title=v['title'], at=v['at'], ch=name, log=[])); h['title'] = v['title']; h['log'].append([int(now.timestamp()), v['views'], v['likes']]); h['log'] = h['log'][-240:]
        old = [v['views'] for v in vids if now - when(v['at']) > timedelta(hours=24)] or [v['views'] for v in vids]; base = max(1, st.median(old)); rows = []
        for v in vids:
            age = (now - when(v['at'])).total_seconds() / 3600; log = hist[v['id']]['log']; prev = next((q for q in reversed(log[:-1]) if log[-1][0] - q[0] > 3000), None)
            vph = (v['views'] - prev[1]) / ((log[-1][0] - prev[0]) / 3600) if prev else v['views'] / max(1, age); rows.append((v, v['views'] / base, age, vph))
        if kind == 'me':
            out += [f'## {name}', '', f'Usual video: **{num(int(base))} views**', '', '| Video | Views | x | Views/hour | Likes per 100 | Title score | What to do |', '|---|--:|--:|--:|--:|--:|---|']
            for v, x, age, vph in rows: out.append(f"| {cell(v)} | {num(v['views'])} | {x:.1f} | {vph:.0f} | {100 * v['likes'] / max(1, v['views']):.1f} | {score(v['title'])[0]} | {advice(v, x, age, vph)} |")
            slots = {}
            for v, x, age, _ in rows:
                if age > 24: slots.setdefault(when(v['at']).hour // 4 * 4, []).append(x)
            good = sorted(((st.median(q), len(q), h) for h, q in slots.items() if len(q) >= 2), reverse=True)
            if good: out += ['', '**Posting times (UTC):** ' + ', '.join(f'{h:02d}:00-{h + 4:02d}:00 = {m:.1f}x ({n} videos)' for m, n, h in good) + '. Few videos, so treat it as a hint.']
            out.append('')
        else: hits += [(x, name, v) for v, x, age, _ in rows if x >= 1.5 and age > 24]
    if hits:
        hits.sort(key=lambda q: -q[0]); out += ['## Breaking out on other channels', '', 'Use the idea behind these, never the video itself.', '', '| x | Channel | Video | Views |', '|--:|---|---|--:|'] + [f"| {x:.1f} | {n} | {cell(v)} | {num(v['views'])} |" for x, n, v in hits[:15]]
        words = {}
        for x, _, v in hits:
            for w in set(re.findall(r"[a-z']{3,}", v['title'].lower())) - STOP: words.setdefault(w, []).append(x)
        top = sorted(((len(q), w) for w, q in words.items() if len(q) > 1), reverse=True)[:12]
        if top: out += ['', '**Words that keep showing up:** ' + ', '.join(f'{w} ({n})' for n, w in top)]
    if not got: sys.exit('no channel could be read, keeping the last report')
    cut = now.timestamp() - 90 * 86400; hist = {k: h for k, h in hist.items() if h['log'][-1][0] > cut}
    HIST.parent.mkdir(exist_ok=True); HIST.write_text(json.dumps(hist, ensure_ascii=False, separators=(',', ':')), 'utf8'); (ROOT / 'REPORT.md').write_text('\n'.join(out) + '\n', 'utf8'); print(f'{got} of {len(chans)} channels read')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    if sys.argv[1:2] == ['run']: run()
    elif sys.argv[1:2] == ['score'] and len(sys.argv) > 2:
        n, why = score(' '.join(sys.argv[2:])); print(f'{n}/100'); print('\n'.join('  ' + w for w in why))
    else: print(__doc__)
