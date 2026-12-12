#!/usr/bin/env python3
"""Validate page mp3s. Truncation can only make a page SHORTER than its text,
so the rule flags a page whose audio is much shorter than expected; slow,
pause-heavy pages (footnotes) are longer and are fine.
Format must be mono / 24 kHz / 48 kbps."""
import json, os, subprocess, sys, statistics, re

book_dir = '/downloads/audio/wahy-alqalam'
pages_txt = '/downloads/wa3y-pages'
pages_dir = os.path.join(book_dir, 'pages')
MIN_RATIO = float(os.environ.get('MIN_RATIO', '0.75'))   # actual/expected below this = truncated
DIVIDER = 1578

def probe(p):
    j = json.loads(subprocess.run(['ffprobe','-v','error','-print_format','json',
        '-show_entries','format=duration,size:stream=channels,sample_rate,bit_rate',p],
        capture_output=True,text=True).stdout)
    st, fm = j['streams'][0], j['format']
    return float(fm['duration']), int(fm['size']), st.get('channels'), int(st.get('sample_rate',0)), int(st.get('bit_rate',0) or 0)

def chars_of(n):
    p = os.path.join(pages_txt, f'page-{n:04d}.txt')
    return len(open(p, encoding='utf-8').read().strip()) if os.path.exists(p) else None

rows = []
for f in sorted(os.listdir(pages_dir)):
    m = re.fullmatch(r'page-(\d{4})\.mp3', f)
    if not m: continue
    n = int(m.group(1)); dur, size, ch, sr, br = probe(os.path.join(pages_dir, f))
    rows.append(dict(page=n, dur=dur, size=size, ch=ch, sr=sr, br=br, chars=chars_of(n)))

norm = [r for r in rows if r['page'] != DIVIDER and r['chars']]
rate = statistics.median(r['chars'] / r['dur'] for r in norm) if norm else 9.2
bad = []
for r in rows:
    flags = []
    if r['ch'] != 1: flags.append(f"channels={r['ch']}")
    if r['sr'] != 24000: flags.append(f"sr={r['sr']}")
    if r['br'] and not (40000 <= r['br'] <= 56000): flags.append(f"br={r['br']}")
    if r['page'] != DIVIDER:
        if r['dur'] <= 0.5: flags.append('silent')
        if r['chars']:
            exp = r['chars'] / rate
            r['expected'] = round(exp, 1); r['ratio'] = round(r['dur'] / exp, 2)
            if r['dur'] < MIN_RATIO * exp: flags.append(f"SHORT {r['dur']:.0f}s vs expected ~{exp:.0f}s (ratio {r['dur']/exp:.2f})")
    if flags: bad.append((r['page'], flags))

print(json.dumps({'pages': len(rows), 'chars_per_sec': round(rate, 2),
                  'audio_min': round(sum(r['dur'] for r in rows)/60, 1),
                  'MB': round(sum(r['size'] for r in rows)/1048576, 1),
                  'flagged': len(bad)}, ensure_ascii=False))
for p, f in bad: print(p, f)
sys.exit(1 if bad else 0)
