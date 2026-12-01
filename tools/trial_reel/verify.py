"""Transcribe rendered reels and flag fillers, repeats and long gaps.
Usage: python3 verify.py video.mp4 [...]"""
import sys, re, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
FILLERS = re.compile(r"\b(uh+|um+|erm|basically|okay|lah|and then)\b", re.I)
for path in sys.argv[1:]:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    ws = [w for s in m.transcribe(a, language="en", word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
    text = " ".join(w.word.strip() for w in ws)
    toks = [re.sub(r"\W", "", w.word.lower()) for w in ws]
    reps = [f"{toks[i]}@{ws[i].start:.1f}" for i in range(1, len(toks)) if toks[i] and toks[i] == toks[i - 1]]
    gaps = [f"{ws[i-1].end:.1f}-{ws[i].start:.1f}" for i in range(1, len(ws)) if ws[i].start - ws[i - 1].end > 0.6]
    sos = [f"{ws[i].start:.1f}" for i in range(len(ws)) if toks[i] == "so" and (i == 0 or ws[i-1].word.strip()[-1:] in ".?!")]
    print(f"== {path} ({len(a)/16000:.1f}s)\n{text}\nfillers: {FILLERS.findall(text)} | repeats: {reps} | sentence-initial so: {sos} | gaps>0.6s: {gaps}\n", flush=True)
