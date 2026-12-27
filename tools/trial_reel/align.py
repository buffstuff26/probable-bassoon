"""Snap Whisper word times to the audio (forced alignment, the step WhisperX adds on top of Whisper).
Usage: python3 align.py <job_dir> name=video_path [...]      run after transcribe.py
Rewrites <job_dir>/<name>.json in place (same [[start, end, word], ...] list, same indices) and keeps the
original as <name>.whisper.json. English only. The model (95 MB) downloads once to ~/.cache/trial_reel."""
import json, os, re, shutil, subprocess, sys, urllib.request
import numpy as np
import onnxruntime as ort

URL = "https://huggingface.co/Xenova/wav2vec2-base-960h/resolve/main/onnx/model_quantized.onnx"
CACHE = os.path.expanduser("~/.cache/trial_reel"); MODEL = f"{CACHE}/wav2vec2-base-960h-q8.onnx"
VOCAB = {c: i for i, c in enumerate("|ETAONIHSRDLUMWCFGYPBVK'XJQZ", 4)}
SR, STEP = 16000, 320            # model emits one frame per 20 ms
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()


def say(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + (ONES[n % 10] if n % 10 else "")
    if n < 1000: return ONES[n // 100] + "hundred" + (say(n % 100) if n % 100 else "")
    return say(n // 1000) + "thousand" + (say(n % 1000) if n % 1000 else "") if n < 1000000 else ""


def letters(w):
    w = re.sub(r"kgs?\b", "kilos", w.lower().replace("%", "percent").replace("’", "'"))
    w = re.sub(r"\d+", lambda m: say(int(m.group())), re.sub(r"(?<=\d),(?=\d)", "", w))
    return [VOCAB[c] for c in w.upper() if c in VOCAB and c != "|"]


def viterbi(lp, toks):
    """Best monotonic CTC path; returns [first, last] frame of each token."""
    T, S = len(lp), 2 * len(toks) + 1
    lab = np.zeros(S, int); lab[1::2] = toks
    if T < len(toks) + 2: return None
    sc = np.full(S, -np.inf); sc[0], sc[1] = lp[0, 0], lp[0, lab[1]]
    bp = np.zeros((T, S), np.int8)
    skip = np.zeros(S, bool); skip[3::2] = lab[3::2] != lab[1:-2:2]
    for t in range(1, T):
        a = np.stack([sc, np.r_[-np.inf, sc[:-1]], np.where(skip, np.r_[-np.inf, -np.inf, sc[:-2]], -np.inf)])
        bp[t] = a.argmax(0); sc = a.max(0) + lp[t, lab]
    s = S - 1 if sc[-1] > sc[-2] else S - 2
    if not np.isfinite(sc[s]): return None
    sp = [[None, None] for _ in toks]
    for t in range(T - 1, -1, -1):
        if s % 2: k = s // 2; sp[k][0] = t; sp[k][1] = t if sp[k][1] is None else sp[k][1]
        s -= int(bp[t, s])
    return sp


def main():
    if not os.path.exists(MODEL):
        os.makedirs(CACHE, exist_ok=True); urllib.request.urlretrieve(URL, MODEL + ".part"); os.replace(MODEL + ".part", MODEL)
    net = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    job = sys.argv[1]
    for arg in sys.argv[2:]:
        name, path = arg.split("=", 1); p = f"{job}/{name}.json"; orig = f"{job}/{name}.whisper.json"
        if not os.path.exists(orig): shutil.copy(p, orig)
        words = json.load(open(orig))
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        # group words into chunks of up to ~20 s, split at the widest pauses
        groups, cur = [], []
        for k, w in enumerate(words):
            if cur and (w[0] - words[cur[-1]][1] > 0.8 or w[1] - words[cur[0]][0] > 20): groups.append(cur); cur = []
            cur.append(k)
        if cur: groups.append(cur)
        out, bad = [list(w) for w in words], 0
        for gi, g in enumerate(groups):
            lo = max(0, words[g[0]][0] - 0.4, (words[groups[gi - 1][-1]][1] - 0.1) if gi else 0)
            hi = min(len(a) / SR, words[g[-1]][1] + 0.4, words[groups[gi + 1][0]][0] + 0.1 if gi + 1 < len(groups) else 1e9)
            x = a[int(lo * SR):int(hi * SR)]
            toks, own = [], []
            for k in g:
                t = letters(words[k][2])
                if t: toks += t + [VOCAB["|"]]; own += [k] * len(t) + [-1]
            toks, own = toks[:-1], own[:-1]
            sp = None
            if toks and len(x) > 800:
                x = (x - x.mean()) / (x.std() + 1e-7)
                lg = net.run(None, {net.get_inputs()[0].name: x[None]})[0][0]
                lp = lg - np.log(np.exp(lg - lg.max(1, keepdims=True)).sum(1, keepdims=True)) - lg.max(1, keepdims=True)
                sp = viterbi(lp, toks)
            if sp is None: bad += len(g); continue
            for k in g:
                fr = [sp[i] for i, o in enumerate(own) if o == k]
                if fr: out[k][0], out[k][1] = round(lo + fr[0][0] * STEP / SR, 2), round(lo + (fr[-1][1] + 1) * STEP / SR + 0.02, 2)
        for k, w in enumerate(words): out[k][1] = max(out[k][1], min(w[1], out[k][1] + 0.25))   # the model marks letters, not their fade-out
        for k in range(1, len(out)):      # keep times ordered
            out[k][0] = max(out[k][0], out[k - 1][0]); out[k][1] = max(out[k][1], out[k][0] + 0.02)
            out[k - 1][1] = max(out[k - 1][0] + 0.02, min(out[k - 1][1], out[k][0]))
        json.dump(out, open(p, "w"))
        mv = [abs(o[0] - w[0]) for o, w in zip(out, words)]
        print(f"{name}: {len(words)} words, starts moved by {np.median(mv):.2f}s median / {max(mv):.2f}s max, {bad} left as-is", flush=True)


main()
