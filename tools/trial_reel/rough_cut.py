"""Print a transcript as numbered words and point out what to cut.
Usage: python3 rough_cut.py <words.json> [...]      run after transcribe.py and align.py
Lists fillers, stutters, pauses over 0.5 s, and lines said more than once (retakes), then a suggested "keep"
list with fillers and stutters removed. Retakes are only listed: read both and keep the better one."""
import json, re, sys
FILL = {"uh", "uhh", "um", "umm", "erm", "er", "ah", "hmm", "lah"}
N = 4     # a line counts as repeated when this many words in a row match

for path in sys.argv[1:]:
    W = json.load(open(path)); tok = [re.sub(r"[^\w']", "", w[2].lower()) for w in W]
    print(f"== {path}"); line = []
    for i, w in enumerate(W):
        line.append(f"{i}:{w[2]}")
        gap = W[i + 1][0] - w[1] if i + 1 < len(W) else 9
        if gap > 0.5 or w[2][-1:] in ".?!":
            print(f"[{W[i - len(line) + 1][0]:.2f}-{w[1]:.2f}] " + " ".join(line) + (f"   <pause {gap:.1f}s>" if 0.5 < gap < 9 else "")); line = []
    if line: print(" ".join(line))
    drop = {i for i, t in enumerate(tok) if t in FILL} | {i for i in range(len(tok) - 1) if tok[i] and tok[i] == tok[i + 1]}
    print("fillers/stutters:", ", ".join(f"{i}:{tok[i]}" for i in sorted(drop)) or "none")
    i, found = 0, False
    while i < len(tok) - N:
        best = None
        for j in range(i + N, len(tok) - N + 1):
            if W[j][0] - W[i][0] > 90: break
            k = 0
            while j + k < len(tok) and i + k < j and tok[i + k] == tok[j + k]: k += 1
            if k >= N and (not best or k > best[1]): best = (j, k)
        if best:
            j, k = best; found = True
            print(f"said twice: words {i}-{i + k - 1} ({W[i][0]:.1f}s) and {j}-{j + k - 1} ({W[j][0]:.1f}s): \"{' '.join(w[2] for w in W[i:i + k])}\"")
        i += best[1] if best else 1
    if not found: print("said twice: none")
    keep, a = [], None
    for i in range(len(W) + 1):
        if i < len(W) and i not in drop: a = i if a is None else a
        elif a is not None: keep.append([a, i - 1]); a = None
    print("keep:", json.dumps(keep), "\n")
