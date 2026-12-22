"""Verse start times for the Souer BSB chapter recordings, by CTC forced alignment.

  python align.py SITE_DATA_DIR MP3_DIR OUT_DIR [FILE_GLOB]

For each BSB_NN_Abc_CCC.mp3: wav2vec2 (English, characters) gives per-frame letter
probabilities; the chapter's BSB text is aligned to them with a Viterbi pass over the CTC
states. A free "other speech" state sits before verse 1 (Souer says "Genesis chapter one")
and between verses (for any heading read aloud), so extra words do not drag the verses.
Writes OUT_DIR/<bookId>/<ch>.json: {"dur": s, "v": {"1": start_s, ...}, "score": mean
log-prob per text frame}. Skips chapters already done. Runs on the processor only.
"""
import glob, json, os, re, subprocess, sys, time, unicodedata
import numpy as np, torch, imageio_ffmpeg
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

FF = imageio_ffmpeg.get_ffmpeg_exe()
MODEL = 'facebook/wav2vec2-base-960h'
SR, HOP = 16000, 320            # 20 ms frames
WIN = 20 * SR                   # 20 s windows
G_PENALTY = 1.0                 # cost per frame of "other speech"

data_dir, mp3_dir, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
pattern = sys.argv[4] if len(sys.argv) > 4 else 'BSB_*.mp3'
books = json.load(open(os.path.join(data_dir, 'bible/books.json'), encoding='utf-8'))
by_num = {b['bookNumber']: b for b in books}

torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))
proc = Wav2Vec2Processor.from_pretrained(MODEL)
model = Wav2Vec2ForCTC.from_pretrained(MODEL).eval()
if os.environ.get('ALIGN_Q8') == '1':
    model = torch.ao.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
vocab = proc.tokenizer.get_vocab()
BLANK = vocab['<pad>']
SPACE = vocab['|']

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def words(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + words(n % 100))
    if n < 1000000: return words(n // 1000) + ' thousand' + ('' if n % 1000 == 0 else ' ' + words(n % 1000))
    return words(n // 1000000) + ' million' + ('' if n % 1000000 == 0 else ' ' + words(n % 1000000))

def tokens(text):
    t = unicodedata.normalize('NFKD', text)
    t = re.sub(r'\d[\d,]*', lambda m: ' ' + words(int(m.group().replace(',', ''))) + ' ', t)
    t = t.upper().replace('’', "'").replace('‘', "'")
    t = re.sub(r"[^A-Z' ]+", ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return [vocab[c] if c != ' ' else SPACE for c in t if (c in vocab or c == ' ')]

def load(path):
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def emissions(audio):
    """log-probs [T, V] and the start time of each frame."""
    outs, times = [], []
    for s in range(0, len(audio), WIN):
        seg = audio[s:s + WIN]
        if len(seg) < 800: break
        with torch.inference_mode():
            lp = torch.log_softmax(model(torch.from_numpy(seg.copy())[None]).logits[0].float(), -1).numpy()
        outs.append(lp)
        times.append(s / SR + np.arange(len(lp)) * HOP / SR)
    return np.concatenate(outs), np.concatenate(times)

def align(lp, verse_toks):
    """Viterbi over states. Returns {verse_index: first frame} and mean text log-prob."""
    # State list: kind 0 = blank, 1 = token, 2 = other speech (G).
    lab, kind, vstart = [], [], {}
    def add(k, l=BLANK): kind.append(k); lab.append(l)
    add(2)                                   # G before verse 1
    for vi, toks in enumerate(verse_toks):
        if not toks: continue
        add(0)
        vstart[vi] = len(lab)
        for i, tk in enumerate(toks):
            add(1, tk); add(0)
        add(2)                               # G after the verse
    lab = np.array(lab); kind = np.array(kind)
    S, T = len(lab), len(lp)
    gscore = lp.max(1) - G_PENALTY
    # Allowed jump of 2 (skip one state): into a token from token-2 when labels differ,
    # into a token from G (G, blank, token is s-2), from blank over G into blank.
    skip2 = np.zeros(S, bool)
    for s in range(2, S):
        if kind[s] == 1 and (kind[s - 2] == 2 or (kind[s - 2] == 1 and lab[s - 2] != lab[s])): skip2[s] = True
        if kind[s] == 0 and kind[s - 1] == 2 and kind[s - 2] == 0: skip2[s] = True
    W = S if S * T <= 4e8 else int(max(1500, 0.12 * S))
    NEG = -1e30
    score = np.full(S, NEG); score[0] = gscore[0]
    score[1] = lp[0, BLANK]
    if S > 2: score[2] = lp[0, lab[2]] if kind[2] == 1 else NEG
    lo_hist = np.zeros(T, np.int64); width = min(S, 2 * W + 1)
    back = np.zeros((T, width), np.int8)
    for t in range(1, T):
        c = int(round(t * (S - 1) / max(1, T - 1)))
        lo = max(0, min(S - width, c - W)); hi = lo + width
        lo_hist[t] = lo
        pp = np.concatenate(([NEG, NEG], score))
        p0 = pp[lo + 2:hi + 2]; p1 = pp[lo + 1:hi + 1]
        p2 = np.where(skip2[lo:hi], pp[lo:hi], NEG)
        stack = np.stack([p0, p1, p2])
        ch = stack.argmax(0)
        best = stack[ch, np.arange(width)]
        em = np.where(kind[lo:hi] == 2, gscore[t], lp[t, lab[lo:hi]])
        new = np.full(S, NEG)
        new[lo:hi] = best + em
        back[t] = ch
        score = new
    # End in the last G, the blank before it, or the last token.
    ends = [S - 1, S - 2, S - 3]
    s = max(ends, key=lambda e: score[e])
    path = np.empty(T, np.int64)
    for t in range(T - 1, -1, -1):
        path[t] = s
        if t == 0: break
        j = s - lo_hist[t]
        s = s - int(back[t, j])
    first = {}
    for t in range(T):
        st = path[t]
        if st not in first: first[st] = t
    starts = {vi: first.get(s0, None) for vi, s0 in vstart.items()}
    text = kind[path] != 2
    tl = lp[np.arange(T), lab[path]]
    return starts, float(tl[text & (kind[path] == 1)].mean())

files = sorted(glob.glob(os.path.join(mp3_dir, pattern)))
done = 0
for f in files:
    m = re.match(r'BSB_(\d\d)_\w+?_(\d{3})\.mp3$', os.path.basename(f))
    if not m: continue
    book = by_num[int(m.group(1))]; ch = str(int(m.group(2)))
    out = os.path.join(out_dir, book['id'], ch + '.json')
    if os.path.exists(out): continue
    t0 = time.time()
    verses = json.load(open(os.path.join(data_dir, 'bible/BSB', book['id'] + '.json'), encoding='utf-8'))['chapters'][ch]
    keys = sorted(verses, key=int)
    audio = load(f)
    lp, times = emissions(audio)
    starts, sc = align(lp, [tokens(verses[k]) for k in keys])
    v = {}
    nxt = round(len(audio) / SR, 2)
    for i in range(len(keys) - 1, -1, -1):          # an empty verse takes the next one's start
        fr = starts.get(i)
        val = max(0.0, round(float(times[fr]) - 0.12, 2)) if fr is not None else nxt
        v[keys[i]] = val; nxt = val
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out + '.tmp', 'w') as fh:              # a killed run leaves no half-written file
        json.dump({'dur': round(len(audio) / SR, 2), 'v': v, 'score': round(sc, 3)}, fh)
    os.replace(out + '.tmp', out)
    done += 1
    print(f"{book['id']} {ch}: {len(audio)/SR:.0f}s audio in {time.time()-t0:.0f}s, score {sc:.2f}", flush=True)
print('done', done)
