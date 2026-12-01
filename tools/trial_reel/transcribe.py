"""Word-level transcription. Usage: python3 transcribe.py out_dir name=video_path [name=video_path ...]
Writes <out_dir>/<name>.json as [[start, end, word], ...] (large-v3-turbo, CPU)."""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
out = sys.argv[1]
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
for arg in sys.argv[2:]:
    name, path = arg.split("=", 1)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    words = []
    for s in m.transcribe(a, language="en", word_timestamps=True, condition_on_previous_text=False, beam_size=5,
                          initial_prompt="Uh, um, so, and then, okay, lah. Deadlift, slack, wedging.")[0]:
        words += [[round(w.start, 2), round(w.end, 2), w.word.strip()] for w in s.words]
    json.dump(words, open(f"{out}/{name}.json", "w"))
    print(name, len(words), "words", flush=True)
