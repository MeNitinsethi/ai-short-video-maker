
import os
from src.video_maker import build_package, make_srt

SCRIPT = ("Most people think neural networks are magic. They are not. "
          "A neuron simply multiplies numbers, adds them up, and decides. "
          "Stack thousands of those tiny decisions and the network learns patterns. "
          "That is the whole secret, and now you know it too.")

def main():
    outdir = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "output"))
    result = build_package(SCRIPT, outdir)
    print(f"Scenes: {len(result['scenes'])}")
    for sc in result["scenes"]:
        print(f"  {sc['index']}. [{sc['start']:.2f}s-{sc['end']:.2f}s] {sc['text']}")
    print(f"Total duration: {result['plan']['total_seconds']}s")
    print("Files written: captions.srt, frame_*.ppm, frame_*.svg, frames.txt, ffmpeg_plan.txt")
    print("ffmpeg plan:", result["plan"]["command_line"])
    print("\nFirst caption block:\n" + make_srt(result["scenes"]).split("\n\n")[0])

if __name__ == "__main__":
    main()
