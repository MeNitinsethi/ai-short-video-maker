
# Script -> scenes -> timed captions (SRT) -> storyboard frames -> ffmpeg plan.
# Fully offline: frames are generated PPM/SVG files, no external media needed.
import os, re
import numpy as np

def split_sentences(script):
    parts = re.split(r"(?<=[.!?])\s+", script.strip())
    return [p.strip() for p in parts if p.strip()]

def split_scenes(script, max_words=14):
    scenes = []
    for sent in split_sentences(script):
        words = sent.split()
        if len(words) <= max_words:
            scenes.append(sent)
        else:
            for i in range(0, len(words), max_words):
                scenes.append(" ".join(words[i:i + max_words]))
    return scenes

def estimate_seconds(text, words_per_minute=150):
    return max(1.2, len(text.split()) / words_per_minute * 60.0)

def time_scenes(scenes, words_per_minute=150, gap=0.25):
    timed, t = [], 0.0
    for i, text in enumerate(scenes):
        dur = estimate_seconds(text, words_per_minute)
        timed.append({"index": i + 1, "text": text, "start": round(t, 3),
                      "end": round(t + dur, 3), "duration": round(dur, 3)})
        t += dur + gap
    return timed

def format_srt_time(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def make_srt(timed):
    blocks = []
    for sc in timed:
        blocks.append(f"{sc['index']}\n{format_srt_time(sc['start'])} --> "
                      f"{format_srt_time(sc['end'])}\n{sc['text']}\n")
    return "\n".join(blocks)

def scene_colour(index):
    hue = (index * 137.508) % 360
    c = 0.65; x = c * (1 - abs((hue / 60) % 2 - 1)); m = 0.25
    table = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)]
    r, g, b = table[int(hue // 60) % 6]
    return tuple(int((v + m) * 255) for v in (r, g, b))

def write_ppm(path, index, width=270, height=480):
    base = np.array(scene_colour(index), dtype=float)
    grad = np.linspace(0.55, 1.15, height)[:, None, None]
    img = np.clip(base[None, None, :] * grad, 0, 255).astype(np.uint8)
    img = np.repeat(img, width, axis=1)
    bar = int(width * min(1.0, index / 10.0))
    img[-18:, :bar] = (255, 255, 255)
    with open(path, "wb") as f:
        f.write(f"P6\n{width} {height}\n255\n".encode())
        f.write(img.tobytes())
    return path

def _wrap(text, width=24):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > width:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return lines

def write_svg(path, scene, width=270, height=480):
    r, g, b = scene_colour(scene["index"])
    tspans = "".join(
        f'<tspan x="{width//2}" dy="26">{line}</tspan>' for line in _wrap(scene["text"]))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
           f'<rect width="100%" height="100%" fill="rgb({r},{g},{b})"/>'
           f'<text x="{width//2}" y="60" font-family="sans-serif" font-size="20" '
           f'fill="white" text-anchor="middle">Scene {scene["index"]}</text>'
           f'<text x="{width//2}" y="200" font-family="sans-serif" font-size="19" '
           f'fill="white" text-anchor="middle">{tspans}</text></svg>')
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    return path

def ffmpeg_plan(timed, captions="captions.srt", output="short.mp4", fps=30):
    total = timed[-1]["end"] if timed else 0.0
    concat = []
    for sc in timed:
        concat.append(f"file 'frame_{sc['index']:03d}.ppm'")
        concat.append(f"duration {sc['duration']:.3f}")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "frames.txt",
           "-vf", f"fps={fps},scale=1080:1920,subtitles={captions}",
           "-t", f"{total:.3f}", "-pix_fmt", "yuv420p", output]
    return {"command": cmd, "command_line": " ".join(cmd),
            "concat_list": "\n".join(concat) + "\n", "total_seconds": round(total, 3)}

def build_package(script, outdir, words_per_minute=150):
    os.makedirs(outdir, exist_ok=True)
    timed = time_scenes(split_scenes(script), words_per_minute)
    with open(os.path.join(outdir, "captions.srt"), "w", encoding="utf-8") as f:
        f.write(make_srt(timed))
    for sc in timed:
        write_ppm(os.path.join(outdir, f"frame_{sc['index']:03d}.ppm"), sc["index"])
        write_svg(os.path.join(outdir, f"frame_{sc['index']:03d}.svg"), sc)
    plan = ffmpeg_plan(timed)
    with open(os.path.join(outdir, "frames.txt"), "w", encoding="utf-8") as f:
        f.write(plan["concat_list"])
    with open(os.path.join(outdir, "ffmpeg_plan.txt"), "w", encoding="utf-8") as f:
        f.write(plan["command_line"] + "\n")
    return {"scenes": timed, "plan": plan, "outdir": outdir}
