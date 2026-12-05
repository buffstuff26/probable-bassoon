"""Make trial-reel variations of an already-finished reel (no raw footage available).

Usage: python3 remix.py <remix.json> <work_dir> <out_dir> [variant numbers...]

remix.json:
  name, source (finished mp4), title_until (seconds the old on-screen hook stays up, source time),
  cover_box [x0, y0, x1, y1] on a 1080x1920 frame (where the old hook text sits),
  variants: {n: {start, sp, zoom, eq, hook, cta, acc, font}}
Each variation: trims the start, changes speed, crop and colour, puts a new hook banner over the
old hook text, and adds a CTA box at 64% of the runtime. Never mirrored: burned-in text would flip.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

C = json.load(open(sys.argv[1])); WORK, OUT = sys.argv[2], sys.argv[3]
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def fit_font(draw, lines, maxw, size):
    while size > 30:
        f = ImageFont.truetype(FS, size)
        if max(draw.textbbox((0, 0), l, font=f)[2] for l in lines) <= maxw: return f
        size -= 2
    return ImageFont.truetype(FS, size)


def banner(path, text, acc, box):
    x0, y0, x1, y1 = box
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 10), 34, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 34, fill=(255, 255, 255, 250))
    d.rounded_rectangle((x0, y0, x0 + 18, y1), 9, fill=acc + (255,))
    lines = text.split("\n")
    f = fit_font(d, lines, x1 - x0 - 110, 72)
    lh = f.size + 12; ty = y0 + ((y1 - y0) - lh * len(lines)) // 2
    for i, l in enumerate(lines):
        w = d.textbbox((0, 0), l, font=f)[2]
        d.text((x0 + 30 + (x1 - x0 - 30 - w) // 2, ty + i * lh), l, font=f, fill=(20, 22, 28, 255))
    im.save(path)


def ass_t(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def build(n):
    v = C["variants"][str(n)]; d = f"{WORK}/v{n}"; os.makedirs(d, exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", C["source"]],
                               capture_output=True, text=True).stdout)
    total = (dur - v["start"]) / v["sp"]
    acc = tuple(int(v["acc"][i:i + 2], 16) for i in (0, 2, 4))
    banner(f"{d}/hook.png", v["hook"].replace("\\N", "\n"), acc, C["cover_box"])
    hook_end = max(3.5, (C["title_until"] - v["start"]) / v["sp"])
    hl = "&H00" + v["acc"][4:6] + v["acc"][2:4] + v["acc"][0:2]
    c0 = total * 0.64; c1 = min(total - 2, c0 + 5.5)
    open(f"{d}/cta.ass", "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: CTA,{v['font']},50,&H00FFFFFF,&H000000FF,{hl},&H00000000,-1,0,0,0,100,100,0,0,3,18,0,2,60,60,540,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
Dialogue: 4,{ass_t(c0)},{ass_t(c1)},CTA,,0,0,0,,{{\\fad(200,250)\\t(0,250,\\fscx104\\fscy104)\\t(250,450,\\fscx100\\fscy100)}}{v['cta']}
""")
    z = v["zoom"]
    vf = (f"[0:v]setpts=PTS/{v['sp']},scale=1080:1920:flags=lanczos,setsar=1"
          + (f",crop=1080/{z}:1920/{z}:(iw-ow)/2:(ih-oh)/2,scale=1080:1920" if z > 1 else "")
          + f",{v['eq']},format=yuv420p[b0];"
          f"[1:v]format=rgba,fade=t=out:st={hook_end - 0.3:.2f}:d=0.3:alpha=1[h];"
          f"[b0][h]overlay=0:0:shortest=1[b1];[b1]ass={d}/cta.ass[ov]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{v['start']:.2f}", "-i", C["source"],
                    "-loop", "1", "-framerate", "30", "-i", f"{d}/hook.png",
                    "-filter_complex", vf, "-map", "[ov]", "-map", "0:a:0", "-af", f"atempo={v['sp']}",
                    "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-r", "30",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-map_metadata", "-1",
                    f"{OUT}/{C['name']}_v{n}.mp4"], check=True)
    print(f"v{n}: {total:.1f}s, CTA at {c0:.1f}s ({c0 / total:.0%})", flush=True)


for n in (sys.argv[4:] or C["variants"].keys()):
    build(int(n))
