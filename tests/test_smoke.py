"""Tests de fumée des deux pipelines, sur des images synthétiques."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "examples"))

import make_samples  # noqa: E402
from reserve_localization import (  # noqa: E402
    _read_image,
    detect_red_annotation_regions,
    localize_plenum_openings,
)


class PipelineSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        make_samples.OUT = ROOT / "examples"
        make_samples.make_rosace_sample(make_samples.OUT / "sample_rosace.png")
        make_samples.make_plenum_sample(make_samples.OUT / "sample_plenum.png")

    def test_rosace_pipeline_returns_a_box(self) -> None:
        image = _read_image(ROOT / "examples" / "sample_rosace.png")
        _, boxes = detect_red_annotation_regions(image)
        self.assertEqual(len(boxes), 1)
        x, y, w, h = boxes[0]
        self.assertGreater(w, 50)
        self.assertGreater(h, 50)

    def test_plenum_pipeline_returns_a_box(self) -> None:
        image = _read_image(ROOT / "examples" / "sample_plenum.png")
        result = localize_plenum_openings(image, debug=True)
        self.assertEqual(len(result["boxes"]), 1)
        x, y, w, h = result["boxes"][0]
        self.assertGreater(w, 120)
        self.assertGreater(w / h, 6.0)


if __name__ == "__main__":
    unittest.main()
