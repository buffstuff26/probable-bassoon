"""Duplicate-footage check for a batch of trial reels (2027 rules: keep shared footage under 30%).

Usage: python3 overlap.py <a.mp4> <b.mp4> [c.mp4 ...]

Samples 2 frames/s, hashes each one (difference hash, mirror-proof), and for every pair
reports the share of the shorter video's frames that also appear in the other one.
Small speed/zoom/colour changes, mirroring and new captions do NOT make a frame "new"
here, the same as Instagram's whole-video scan. Only different takes, cutaways
and a different block order or subset do.
Also warns on length: under 15 s passes best, over 30 s gets flagged more.
"""
import subprocess, sys
import numpy as np

FPS, W, H, MATCH_BITS, LIMIT = 2, 17, 16, 40, 0.30


def frames(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf",
                          f"fps={FPS},crop=iw*0.8:ih*0.8,scale={W}:{H}:flags=area,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)
    h = (a[:, :, 1:] > a[:, :, :-1]).reshape(len(a), -1)            # dHash, 256 bits
    hm = (a[:, :, ::-1][:, :, 1:] > a[:, :, ::-1][:, :, :-1]).reshape(len(a), -1)  # mirrored
    return h, hm


def shared(A, B):
    """Share of B's frames that match some frame of A (mirror-proof)."""
    ah, am = A; bh, _ = B
    d = np.minimum((bh[:, None, :] != ah[None]).sum(2), (bh[:, None, :] != am[None]).sum(2))
    return float((d.min(1) <= MATCH_BITS).mean())


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


paths = sys.argv[1:]
F = {p: frames(p) for p in paths}
bad = 0
for p in paths:
    d = dur(p)
    print(f"{p}: {d:.1f}s" + ("  <- over 30s, cut it shorter" if d > 30 else "  (over 15s)" if d > 15 else ""))
for i, a in enumerate(paths):
    for b in paths[i + 1:]:
        s = max(shared(F[a], F[b]), shared(F[b], F[a]))
        flag = s > LIMIT; bad += flag
        print(f"{s:5.0%}  {a}  vs  {b}" + ("   FLAG: over 30% shared" if flag else ""))
print(f"\n{bad} pair(s) over {LIMIT:.0%} shared footage" if bad else "\nAll pairs under 30% shared footage")
sys.exit(1 if bad else 0)
