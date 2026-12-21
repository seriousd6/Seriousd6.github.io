"""Spot-check verse start times: decode ~2.5 s of audio at each sampled verse start and check
that the verse's first words are heard there.
  python verify.py SITE_DATA_DIR TIMES_DIR MP3_DIR [N]"""
import glob, json, os, random, re, subprocess, sys
import numpy as np, torch, imageio_ffmpeg
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
FF = imageio_ffmpeg.get_ffmpeg_exe()
data_dir, times_dir, mp3_dir = sys.argv[1:4]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 150
books = {b['id']: b for b in json.load(open(os.path.join(data_dir, 'bible/books.json'), encoding='utf-8'))}
proc = Wav2Vec2Processor.from_pretrained('facebook/wav2vec2-base-960h')
model = Wav2Vec2ForCTC.from_pretrained('facebook/wav2vec2-base-960h').eval()

def norm(s): return re.sub(r"[^A-Z' ]+", ' ', s.upper().replace('’', "'")).split()

random.seed(7)
pairs = []
for tf in glob.glob(os.path.join(times_dir, '*', '*.json')):
    book = os.path.basename(os.path.dirname(tf)); ch = os.path.basename(tf)[:-5]
    t = json.load(open(tf))
    for v in t['v']:
        pairs.append((book, ch, v, t['v'][v]))
sample = random.sample(pairs, min(N, len(pairs)))
ok = bad = 0
for book, ch, v, st in sample:
    b = books[book]
    mp3 = glob.glob(os.path.join(mp3_dir, f"BSB_{b['bookNumber']:02d}_*_{int(ch):03d}.mp3"))[0]
    raw = subprocess.run([FF, '-v', 'error', '-ss', str(st), '-t', '2.5', '-i', mp3, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    with torch.inference_mode():
        heard = proc.decode(model(torch.from_numpy(a.copy())[None]).logits[0].argmax(-1)).split()
    text = json.load(open(os.path.join(data_dir, 'bible/BSB', book + '.json'), encoding='utf-8'))['chapters'][ch][v]
    want = norm(text)[:3]
    hit = sum(1 for w in want if w in heard[:6])
    if hit >= min(2, len(want)): ok += 1
    else:
        bad += 1
        print(f'MISS {book} {ch}:{v} at {st}s: want {" ".join(want)} | heard {" ".join(heard[:8])}')
print(f'{ok} of {ok + bad} verse starts heard right ({100 * ok / max(1, ok + bad):.1f}%)')
