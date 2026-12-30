# AI Short Video Maker

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MeNitinsethi/ai-short-video-maker/blob/main/notebook.ipynb)

## The story, in plain words

Think of a film editor's assistant who only needs your script. You paste a few lines, and it cuts them into scenes, decides how long each scene stays on screen, writes timed captions, draws a storyboard frame for every scene, and hands you the exact ffmpeg command that would stitch it into a vertical short. No camera, no stock footage, no paid service.

## Why this is used

Short-form video lives or dies on pacing and captions. Doing scene timing and subtitle files by hand is slow and error-prone; automating that boring layer lets a creator spend time on the idea and the hook instead.

## Where else it can be used

The same pipeline fits lesson reels, product explainers, language-learning clips, internal training shorts, and accessibility-first content where captions are mandatory. Swap the generated frames for real images or voiceover later and the timing/caption core stays identical.

## How Nitin can explain he worked on it

"I built an offline script-to-short pipeline: sentence-aware scene splitting, narration-pace timing, standards-compliant SRT captions, generated PPM/SVG storyboard frames, and a reviewable ffmpeg command plan. I kept rendering as a plan, not a side effect, so a human approves before anything is produced."

## Architecture

```text
script -> split_scenes -> time_scenes (words-per-minute model)
       -> make_srt (captions) + write_ppm/write_svg (storyboard)
       -> ffmpeg_plan (concat list + command, returned as data)
```

Modules: `src/video_maker.py` (core), `src/demo.py` (runnable demo), `tests/` (unittest).

## Run it (offline, no paid APIs)

```bash
pip install -r requirements.txt
python -m src.demo
python -m unittest discover -s tests -v
```

Only the Python standard library and NumPy are used. No network, no API keys,
no external media or datasets are needed.

## Demo output (real run)

```text
Scenes: 5
  1. [0.00s-2.80s] Most people think neural networks are magic.
  2. [3.05s-4.25s] They are not.
  3. [4.50s-8.50s] A neuron simply multiplies numbers, adds them up, and decides.
  4. [8.75s-13.15s] Stack thousands of those tiny decisions and the network learns patterns.
  5. [13.40s-17.80s] That is the whole secret, and now you know it too.
Total duration: 17.8s
Files written: captions.srt, frame_*.ppm, frame_*.svg, frames.txt, ffmpeg_plan.txt
ffmpeg plan: ffmpeg -y -f concat -safe 0 -i frames.txt -vf fps=30,scale=1080:1920,subtitles=captions.srt -t 17.800 -pix_fmt yuv420p short.mp4

First caption block:
1
00:00:00,000 --> 00:00:02,800
Most people think neural networks are magic.
```

## Notebook

Open `notebook.ipynb` for a summary and roadmap at the top, explained code
snippets, and a numbers/visualisation section you can run cell by cell.

## Inspiration credit

Inspired by the "30 AI Projects" list shared by Instagram @jaggs.hq, credited
here as a reference only. All code, text, and examples in this repository are
original work written for this project; no third-party code was copied.

## Licence note

Original educational project by Unwrapping AI.
