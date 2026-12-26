"""The numbers in the README come from tools/measure.py: keep the tool and results.json honest."""

from __future__ import annotations

import json
import math
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import measure  # noqa: E402

from trashdrop.station import PICK_ZONE  # noqa: E402


class MeasureTests(unittest.TestCase):
    def test_random_layouts_fit_the_pick_zone_and_keep_their_distance(self) -> None:
        rng = np.random.default_rng(1)
        for _ in range(200):
            items = measure.random_layout(rng)
            self.assertEqual(sorted(i.category for i in items), ["metal", "paper", "plastic"])
            for i, a in enumerate(items):
                self.assertTrue(PICK_ZONE.contains(a.x, a.y, margin=-0.019))
                for b in items[i + 1:]:
                    self.assertGreaterEqual(math.hypot(a.x - b.x, a.y - b.y), measure.SPACING)

    def test_the_delay_of_a_shifted_signal_is_found(self) -> None:
        t = np.arange(400) / measure.LOOP_HZ
        path = np.array([measure.hand_path(x) for x in t])
        self.assertEqual(measure.delay_ms(path[5:], path[:-5]), 100)

    def test_without_bunching_the_playout_adds_little(self) -> None:
        data = measure.replay(1)
        self.assertLessEqual(measure.delay_ms(data["hand"], data["played"]), 80)

    def test_the_stored_playout_numbers_are_the_ones_the_code_gives(self) -> None:
        stored = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))["playout"]
        self.assertEqual(stored, measure.playout())

    def test_the_stored_sorting_numbers_add_up(self) -> None:
        results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
        for name in ("sorting", "sorting_before_the_correction"):
            stored = results[name]
            with self.subTest(name):
                self.assertEqual(stored["seed"], measure.SEED)
                self.assertEqual(stored["items"], 3 * stored["layouts"])
                lost = sum(len(f["misplaced"]) for f in stored["failures"])
                self.assertEqual(stored["items_in_the_right_bin"], stored["items"] - lost)
                self.assertEqual(stored["layouts_fully_sorted"], stored["layouts"] - len(stored["failures"]))
                self.assertEqual(stored["missed_grasps"], sum(f["missed"] for f in stored["failures"]))


if __name__ == "__main__":
    unittest.main()
