import tempfile
import unittest
from pathlib import Path
from video import crop_left, rank_windows, WIDTH, CROP
from demo import run

class VideoTests(unittest.TestCase):
    def test_rank(self):
        scores=[0.0]*24+[1.0]*24+[0.0]*24
        self.assertEqual(rank_windows(scores)[0]["start_frame"],24)
    def test_crop_bounds(self):
        self.assertEqual(crop_left(-100),0)
        self.assertEqual(crop_left(10000),WIDTH-CROP)
    def test_actual_render(self):
        with tempfile.TemporaryDirectory() as directory:
            report=run(Path(directory))
            self.assertTrue(report["output"]["full_decode"])
            self.assertEqual((report["output"]["width"],report["output"]["height"]),(360,640))
            self.assertGreater(max(report["tracking_centers"])-min(report["tracking_centers"]),200)

if __name__=="__main__":
    unittest.main()
