import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from caption_check import check_cues, parse_srt


GOOD = """1
00:00:00,000 --> 00:00:02,000
Do not open that door.

2
00:00:02,200 --> 00:00:04,200
Something is waiting inside.
"""

BAD = """1
00:00:00,000 --> 00:00:00,500
This caption is far too long and much too fast to read comfortably

2
00:00:00,400 --> 00:00:01,000
Overlap
"""


class CaptionCheckTests(unittest.TestCase):
    def test_parse_srt(self):
        cues = parse_srt(GOOD)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0].text, "Do not open that door.")
        self.assertAlmostEqual(cues[1].start, 2.2)

    def test_good_captions_have_no_warnings(self):
        self.assertEqual(check_cues(parse_srt(GOOD)), [])

    def test_bad_captions_are_reported(self):
        warnings = check_cues(parse_srt(BAD))
        joined = "\n".join(warnings)
        self.assertIn("line has", joined)
        self.assertIn("reading speed", joined)
        self.assertIn("overlaps", joined)

    def test_invalid_timing_raises(self):
        with self.assertRaises(ValueError):
            parse_srt("1\nnot a timing line\nHello\n")


if __name__ == "__main__":
    unittest.main()
