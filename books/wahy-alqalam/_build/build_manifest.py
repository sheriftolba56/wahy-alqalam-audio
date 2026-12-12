#!/usr/bin/env python3
"""Build manifest.json for a book audio folder by probing the mp3s."""
import json, os, subprocess, sys

book_dir = sys.argv[1] if len(sys.argv) > 1 else '/downloads/audio/wahy-alqalam'
slug = os.path.basename(book_dir.rstrip('/'))
pages_dir = os.path.join(book_dir, 'pages')

meta = {}
mpath = os.path.join(book_dir, '_build', 'meta.json')
if os.path.exists(mpath):
    meta = json.load(open(mpath, encoding='utf-8'))

files = sorted(f for f in os.listdir(pages_dir) if f.endswith('.mp3'))
entries = []
for f in files:
    n = int(f.split('-')[1].split('.')[0])
    p = os.path.join(pages_dir, f)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())
    entries.append({
        'page': n,
        'file': f'pages/{f}',
        'duration_sec': round(dur, 2),
        'duration': f'{int(dur // 60)}:{dur % 60:05.2f}',
        'bytes': os.path.getsize(p),
    })

manifest = {
    'book': meta.get('book', slug),
    'author': meta.get('author', ''),
    'slug': slug,
    'language': 'ar',
    'voice': meta.get('voice', 'Algieba'),
    'style': meta.get('style', ''),
    'format': 'mp3 mono 48kbps',
    'total_pages': meta.get('total_pages', len(entries)),
    'recorded_pages': len(entries),
    'missing_pages': [n for n in range(1, meta.get('total_pages', len(entries)) + 1)
                      if n not in {e['page'] for e in entries}],
    'total_duration_sec': round(sum(e['duration_sec'] for e in entries), 2),
    'total_bytes': sum(e['bytes'] for e in entries),
    'pages': entries,
}
out = os.path.join(book_dir, 'manifest.json')
json.dump(manifest, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps({k: (f'{len(v)} pages' if k == 'missing_pages' else v) for k, v in manifest.items() if k != 'pages'}, ensure_ascii=False))
print('entries:', len(entries), '->', out)
