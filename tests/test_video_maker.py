
import os, tempfile, unittest
from src.video_maker import (split_scenes, time_scenes, format_srt_time,
                             make_srt, write_ppm, write_svg, build_package)

class TestVideoMaker(unittest.TestCase):
    def test_split_sentences_into_scenes(self):
        self.assertEqual(len(split_scenes("One idea here. Second idea follows!")), 2)
    def test_long_sentence_is_chunked(self):
        scenes = split_scenes(" ".join(["word"] * 30) + ".", max_words=14)
        self.assertEqual([len(s.split()) for s in scenes], [14, 14, 2])
    def test_timing_is_monotonic(self):
        timed = time_scenes(["Hello world.", "This is a longer second scene here."])
        self.assertLess(timed[0]["end"], timed[1]["start"])
        self.assertGreater(timed[1]["duration"], timed[0]["duration"])
    def test_srt_time_format(self):
        self.assertEqual(format_srt_time(3661.5), "01:01:01,500")
        self.assertIn("-->", make_srt(time_scenes(["Hi there."])))
    def test_ppm_header_and_size(self):
        with tempfile.TemporaryDirectory() as d:
            p = write_ppm(os.path.join(d, "f.ppm"), 1, width=10, height=20)
            data = open(p, "rb").read()
            self.assertTrue(data.startswith(b"P6\n10 20\n255\n"))
            self.assertEqual(len(data), len(b"P6\n10 20\n255\n") + 10 * 20 * 3)
    def test_svg_contains_scene_text(self):
        with tempfile.TemporaryDirectory() as d:
            p = write_svg(os.path.join(d, "f.svg"), {"index": 2, "text": "Hello storyboard world"})
            self.assertIn("Hello", open(p).read())
    def test_ffmpeg_plan_and_package(self):
        with tempfile.TemporaryDirectory() as d:
            result = build_package("First line here. Second line follows.", d)
            self.assertEqual(len(result["scenes"]), 2)
            self.assertTrue(os.path.exists(os.path.join(d, "captions.srt")))
            self.assertIn("ffmpeg", result["plan"]["command_line"])
            self.assertIn("duration", result["plan"]["concat_list"])

if __name__ == "__main__":
    unittest.main()
