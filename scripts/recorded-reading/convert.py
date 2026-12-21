"""MP3 chapters -> Opus (WebM), mono, 16 kbps, speech mode: opus/<bookId>/<ch>.webm.
  python convert.py SITE_DATA_DIR MP3_DIR OUT_DIR"""
import glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
data_dir, mp3_dir, out_dir = sys.argv[1:4]
by_num = {b['bookNumber']: b['id'] for b in json.load(open(os.path.join(data_dir, 'bible/books.json'), encoding='utf-8'))}

def one(f):
    m = re.match(r'BSB_(\d\d)_\w+?_(\d{3})\.mp3$', os.path.basename(f))
    out = os.path.join(out_dir, by_num[int(m.group(1))], str(int(m.group(2))) + '.webm')
    if os.path.exists(out): return 'skip'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + '.tmp.webm'
    r = subprocess.run([FF, '-v', 'error', '-y', '-i', f, '-ac', '1', '-c:a', 'libopus', '-b:a', '16k',
                        '-application', 'voip', '-map_metadata', '-1', tmp], capture_output=True, text=True)
    if r.returncode: return 'FAIL ' + f + ' ' + r.stderr[-200:]
    os.replace(tmp, out)
    return 'ok'

res = list(ThreadPoolExecutor(3).map(one, sorted(glob.glob(os.path.join(mp3_dir, 'BSB_*.mp3')))))
print(len(res), 'files;', res.count('ok'), 'converted;', res.count('skip'), 'skipped;', [r for r in res if r.startswith('FAIL')][:5])
