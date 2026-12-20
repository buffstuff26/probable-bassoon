"""Render 5 trial-reel variations from an edit decision list (EDL).

Usage: python3 render.py <edl.json> <work_dir> <out_dir> [variant numbers...]

EDL format (see reels/*/edl.json):
  sources:   {name: path_to_raw_video}
  words:     {name: path_to_words_json}          (from transcribe.py)
  fix:       {name: {word_index: "text" | ""}}   caption text fixes ("" hides the word)
  blocks:    ordered list of
               {"src": name, "keep": [[i, j], ...], "title": "TOP TITLE"}   speech, word-index ranges (inclusive)
               {"src": name, "t": [a, b], "silent": true, "card": "list"}   b-roll / demo, no captions
  cards:     {"list": {"tag": "...", "items": [...]}}
  hook_words / cta: per-variant text lives in "variants"
  variants:  {"1": {sp, mir, zoom, eq, font, cap_y, acc, hook, cta, cold:[a,b]|null, bpm, root,
                    use:[block indices]  (optional: this variant's body, subset/reorder of blocks)}, ...}
  caption_keywords: regex of words to upper-case + highlight
Cuts snap to the quietest 10 ms frame near each word edge and every internal pause
longer than 0.28 s is closed up, so no dead air is left between words.
"""
import json, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

EDL = json.load(open(sys.argv[1]))
WORK, OUT = sys.argv[2], sys.argv[3]
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
HOP = 0.01


def run(cmd):
    subprocess.run(cmd, check=True)


# ---------- audio envelopes for snapping cuts ----------
_env = {}
def envelope(src):
    if src not in _env:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", EDL["sources"][src], "-map", "0:a:0", "-f", "s16le",
                              "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
        a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        n = len(a) // 160
        rms = np.sqrt((a[:n * 160].reshape(n, 160) ** 2).mean(1) + 1e-10)
        db = 20 * np.log10(rms)
        floor, loud = np.percentile(db, 10), np.percentile(db, 95)
        _env[src] = (db, floor + 0.4 * (loud - floor))
    return _env[src]


def quietest(src, lo, hi):
    db, _ = envelope(src)
    i0, i1 = max(0, int(lo / HOP)), min(len(db) - 1, int(hi / HOP))
    if i1 <= i0: return lo
    return (i0 + int(np.argmin(db[i0:i1 + 1]))) * HOP


def pieces_for(src, a, b):
    """Split [a,b] at internal silences > 0.28 s, keeping 0.07 s of air at each edge."""
    db, thr = envelope(src)
    i0, i1 = int(a / HOP), int(b / HOP)
    voiced = db[i0:i1] > thr
    if not voiced.any(): return []
    first, last = int(np.argmax(voiced)), len(voiced) - 1 - int(np.argmax(voiced[::-1]))
    a, b = max(a, a + first * HOP - 0.07), min(b, a + last * HOP + 0.10)
    i0, i1 = int(a / HOP), int(b / HOP)
    voiced = db[i0:i1] > thr
    out, start, k = [], a, 0
    while k < len(voiced):
        if not voiced[k]:
            j = k
            while j < len(voiced) and not voiced[j]: j += 1
            if (j - k) * HOP > 0.28 and k > 0 and j < len(voiced):
                out.append((start, a + k * HOP + 0.07)); start = a + j * HOP - 0.07
            k = j
        else:
            k += 1
    out.append((start, b))
    return [(x, y) for x, y in out if y - x > 0.12]


def build_timeline(v):
    W = {s: json.load(open(p)) for s, p in EDL["words"].items()}
    tl = []      # (src, a, b, block_index, silent)
    caps = []    # (raw_src, ws, we, text, block_index)
    if v.get("cold"):
        tl.append((EDL["blocks"][[i for i, b in enumerate(EDL["blocks"]) if b.get("silent")][0]]["src"],
                   v["cold"][0], v["cold"][1], -1, True))
    # "use": this variant's own body: block indices in play order (subset and/or reordered).
    # Different bodies per variant keep shared footage under 30% (see overlap.py).
    for bi in v.get("use", range(len(EDL["blocks"]))):
        blk = EDL["blocks"][bi]; src = blk["src"]
        if blk.get("silent"):
            tl.append((src, blk["t"][0], blk["t"][1], bi, True)); continue
        if blk.get("t"):   # keep this stretch intact (no pause removal), captions from the words inside it
            t0, t1 = blk["t"]; fx = EDL.get("fix", {}).get(src, {})
            tl.append((src, t0, t1, bi, False))
            for k, (ws, we, wt) in enumerate(W[src]):
                if t0 <= ws < t1:
                    t = fx.get(str(k), wt)
                    if t: caps.append((src, ws, min(we, t1), t, bi))
            continue
        fx = EDL.get("fix", {}).get(src, {})
        tf = EDL.get("times", {}).get(src, {})
        for i, j in blk["keep"]:
            ws = tf.get(str(i), W[src][i])[0]; we = tf.get(str(j), W[src][j])[1]
            # an override in "times" is an exact, hand-checked cut point; otherwise snap to the quietest frame
            a = ws if str(i) in tf else quietest(src, ws - 0.08, ws + 0.03)
            b = we if str(j) in tf else quietest(src, we - 0.03, we + 0.10)
            for x, y in pieces_for(src, a, b):
                tl.append((src, x, y, bi, False))
            for k in range(i, j + 1):
                t = fx.get(str(k), W[src][k][2])
                wt = tf.get(str(k), W[src][k])
                if t: caps.append((src, wt[0], wt[1], t, bi))
    return tl, caps


# ---------- graphics ----------
def card_list(path, acc, tag, items):
    w, h = 820, 110 + 70 * len(items); P = 40
    im = Image.new('RGBA', (w + 2 * P, h + 2 * P), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((P, P + 10, P + w, P + h + 10), 30, fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((P, P, P + w, P + h), 30, fill=(255, 255, 255, 246))
    f = ImageFont.truetype(FS, 26); tw = d.textbbox((0, 0), tag, font=f)[2]
    d.rounded_rectangle((P + 40, P + 30, P + 40 + tw + 34, P + 76), 23, fill=acc + (255,))
    d.text((P + 57, P + 36), tag, font=f, fill=(255, 255, 255, 255))
    for n, t in enumerate(items):
        y = P + 100 + n * 70
        d.ellipse((P + 40, y, P + 92, y + 52), fill=acc + (255,))
        d.text((P + 58, y + 6), str(n + 1), font=ImageFont.truetype(FS, 32), fill=(255, 255, 255, 255))
        d.text((P + 112, y + 4), t, font=ImageFont.truetype(FS, 38), fill=(20, 22, 28, 255))
    im.save(path)


def music(path, dur, bpm, root, seed):
    sr = 44100; n = int(dur * sr); t = np.arange(n) / sr; rng = np.random.default_rng(seed)
    f0 = 440 * 2 ** ((root - 69) / 12); chords = [(0, 3, 7), (5, 8, 12), (3, 7, 10), (7, 10, 14)]
    beat = 60 / bpm; bar = beat * 4; y = np.zeros(n); ci = ((t // bar).astype(int)) % 4
    env = np.minimum(1, (t % bar) / 0.25) * np.minimum(1, (bar - (t % bar)) / 0.3)
    for k, ch in enumerate(chords):
        m = (ci == k)
        for s in ch:
            fr = f0 * 2 ** (s / 12)
            y += m * env * (np.sin(2 * np.pi * fr * t) + 0.4 * np.sin(2 * np.pi * fr * 2.003 * t)) * 0.05
    ph = t % beat; y += np.sin(2 * np.pi * (52 + 90 * np.exp(-ph * 28)) * ph) * np.exp(-ph * 9) * 0.55
    hp = (t + beat / 2) % beat; y += np.diff(rng.standard_normal(n) * np.exp(-hp * 60) * 0.1, prepend=0) * 0.8
    y = np.tanh(y * 1.2) * 0.6 * np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 2.0)
    pcm = (np.stack([y, np.roll(y, 60)], 1) * 32767).astype(np.int16)
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()


def ass_t(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def build(n):
    v = EDL["variants"][str(n)]; sp = v["sp"]
    d = f"{WORK}/v{n}"; os.makedirs(d, exist_ok=True)
    tl, caps = build_timeline(v)
    # ---- stage 1: cut pieces (punch-in zoom alternates per block to hide jump cuts)
    mp, out_t, lst = [], 0.0, []
    for k, (src, a, b, bi, silent) in enumerate(tl):
        z = 1.0 if (bi % 2 == 0 or silent) else 1.08
        vf = "scale=1080:1920,setsar=1"
        if z > 1: vf += f",crop=iw/{z}:ih/{z}:(iw-ow)/2:(ih-oh)*0.3,scale=1080:1920"
        # frame-exact length + PCM audio, so 30+ joins never drift out of sync
        nf = max(1, round((b - a) * 30)); du = nf / 30
        p = f"{d}/p{k:03d}.mkv"
        # a block may take its picture from another clip ("video": {"src", "start"}): voice-over on b-roll
        ov_v = EDL["blocks"][bi].get("video") if bi >= 0 else None
        if ov_v:
            first_a = min(x[1] for x in tl if x[3] == bi)
            vin = ["-ss", f"{ov_v['start'] + (a - first_a):.3f}", "-t", f"{du + 0.2:.3f}", "-i", EDL["sources"][ov_v["src"]],
                   "-ss", f"{a:.3f}", "-t", f"{du + 0.2:.3f}", "-i", EDL["sources"][src]]
            amap = "1:a:0"
        else:
            vin = ["-ss", f"{a:.3f}", "-t", f"{du + 0.2:.3f}", "-i", EDL["sources"][src]]
            amap = "0:a:0"
        run(["ffmpeg", "-v", "error", "-y"] + vin + [
             "-map", "0:v:0", "-map", amap, "-vf", vf + ",fps=30", "-frames:v", str(nf),
             "-af", f"aresample=48000,apad,atrim=0:{du:.4f},afade=t=in:d=0.008,afade=t=out:st={max(0, du - 0.012):.4f}:d=0.012",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "2", "-c:a", "pcm_s16le", p])
        mp.append((src, a, b, out_t, bi, silent)); out_t += du; lst.append(f"file '{p}'")
    open(f"{d}/list.txt", "w").write("\n".join(lst))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{d}/list.txt", "-c", "copy", f"{d}/joined.mkv"])
    total = out_t / sp

    def o(src, t):  # raw time -> output time
        for s, a, b, ot, bi, sil in mp:
            if s == src and not sil and a - 0.02 <= t <= b + 0.02: return (ot + min(max(t, a), b) - a) / sp
        return None

    def block_span(bi):
        xs = [(ot, ot + b - a) for s, a, b, ot, bb, sil in mp if bb == bi]
        return (xs[0][0] / sp, xs[-1][1] / sp) if xs else None

    # ---- ASS: hook, section titles, captions, CTA
    acc = v["acc"]; fn = v["font"]
    hl = "&H00" + acc[4:6] + acc[2:4] + acc[0:2] + "&"   # RGB hex -> ASS BGR
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,{fn},60,&H00FFFFFF,&H000000FF,&H64000000,&H64000000,-1,0,0,0,100,100,0,0,3,10,0,5,60,60,0,1
Style: Hook,{fn},74,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,7,3,8,70,70,250,1
Style: Title,{fn},50,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,5,2,8,70,70,270,1
Style: CTA,{fn},48,&H00FFFFFF,&H000000FF,{hl[:-1]},&H00000000,-1,0,0,0,100,100,0,0,3,18,0,2,60,60,330,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    hook_end = 3.4
    ev = [f"Dialogue: 3,{ass_t(0)},{ass_t(hook_end)},Hook,,0,0,0,,{{\\fad(100,250)\\t(0,200,\\fscx106\\fscy106)\\t(200,350,\\fscx100\\fscy100)}}{v['hook']}"]
    for bi, blk in enumerate(EDL["blocks"]):
        if not blk.get("title"): continue
        sp_ = block_span(bi)
        if not sp_: continue
        s, e = max(sp_[0], hook_end + 0.1), sp_[1]
        if e - s > 0.6:
            ev.append(f"Dialogue: 2,{ass_t(s)},{ass_t(e)},Title,,0,0,0,,{{\\fad(150,150)}}{blk['title']}")
    kw = re.compile(EDL["caption_keywords"], re.I)
    chunks, cur = [], []
    for c in caps:
        t = o(c[0], c[1])
        if t is None: continue
        if cur and (c[4] != cur[-1][3] or t - cur[-1][1] > 0.4):   # never bridge a block change or a pause
            chunks.append(cur); cur = []
        cur.append((t, o(c[0], c[2]) or t + 0.2, c[3], c[4]))
        if len(cur) >= 4 or c[3][-1] in ".?!,":
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for k, ch in enumerate(chunks):
        s, e = ch[0][0], ch[-1][1] + 0.1
        if k + 1 < len(chunks): e = min(e, chunks[k + 1][0][0] - 0.01)
        if e <= s: continue
        txt = " ".join(w for _, _, w, _ in ch).strip(" ,")
        txt = kw.sub(lambda m: "{\\c" + hl + "}" + m.group(0).upper() + "{\\c&HFFFFFF&}", txt)
        ev.append(f"Dialogue: 1,{ass_t(s)},{ass_t(e)},Cap,,0,0,0,,{{\\pos(540,{v['cap_y']})\\fad(30,30)}}{txt}")
    c0 = total * 0.64; c1 = min(total - 1.5, c0 + 5.5)
    ev.append(f"Dialogue: 4,{ass_t(c0)},{ass_t(c1)},CTA,,0,0,0,,{{\\fad(200,250)\\t(0,250,\\fscx104\\fscy104)\\t(250,450,\\fscx100\\fscy100)}}{v['cta']}")
    open(f"{d}/subs.ass", "w").write(hdr + "\n".join(ev) + "\n")
    # ---- overlay cards on silent demo blocks
    ov = []
    for bi, blk in enumerate(EDL["blocks"]):
        if blk.get("card") and block_span(bi):
            cd = EDL["cards"][blk["card"]]; png = f"{d}/card_{bi}.png"
            card_list(png, tuple(int(acc[i:i + 2], 16) for i in (0, 2, 4)), cd["tag"], cd["items"])
            s, e = block_span(bi); ov.append((png, s, e))
    music(f"{d}/music.wav", total + 0.5, v["bpm"], v["root"], n)
    # ---- stage 2
    j = f"{d}/joined.mkv"
    vd = subprocess.run(["ffmpeg", "-hide_banner", "-i", j, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    gain = -1.5 - float(re.search(r"max_volume: (-?[\d.]+) dB", vd).group(1))
    inp = ["-i", j, "-i", f"{d}/music.wav"]
    for p, s, e in ov: inp += ["-loop", "1", "-framerate", "30", "-i", p]
    f = [f"[0:v]setpts=PTS/{sp}" + (",hflip" if v["mir"] else "") +
         (f",crop=1080/{v['zoom']}:1920/{v['zoom']}:(iw-ow)/2:(ih-oh)*0.3,scale=1080:1920" if v["zoom"] > 1 else "") +
         f",{v['eq']},format=yuv420p[b0]"]
    last = "b0"
    for i, (p, s, e) in enumerate(ov):
        f.append(f"[{i + 2}:v]format=rgba,fade=t=in:st={s:.2f}:d=0.25:alpha=1,fade=t=out:st={e - 0.25:.2f}:d=0.25:alpha=1[g{i}]")
        f.append(f"[{last}][g{i}]overlay=100:330:shortest=1[b{i + 1}]"); last = f"b{i + 1}"
    f.append(f"[{last}]ass={d}/subs.ass[ov]")
    f.append(f"[0:a]atempo={sp},volume={gain:.2f}dB,alimiter=limit=0.9[sa]")
    f.append("[1:a]volume=0.28[ma]")
    f.append("[sa][ma]amix=inputs=2:duration=longest:normalize=0[oa]")
    run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(f), "-map", "[ov]", "-map", "[oa]",
         "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "3",
         "-c:a", "aac", "-b:a", "160k", "-r", "30", "-movflags", "+faststart", "-map_metadata", "-1", f"{OUT}/{EDL['name']}_v{n}.mp4"])
    print(f"v{n}: {total:.1f}s, CTA at {c0:.1f}s ({c0 / total:.0%}), {len(tl)} cuts", flush=True)


for n in (sys.argv[4:] or EDL["variants"].keys()):
    build(int(n))
