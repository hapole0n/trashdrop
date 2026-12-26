"""Measure what the README claims and write it to results.json.

    MUJOCO_GL=egl uv run python tools/measure.py            # everything, about ten minutes on two cores
    uv run python tools/measure.py --only playout           # no MuJoCo needed

Two things are measured, both without hardware:

* ``sorting``: the simulated cell on random layouts of the pick zone. Every layout holds one plastic,
  one paper and one metal item at a random place and angle. An item counts when physics leaves it in its bin.
* ``playout``: the jitter buffer for the hands. The same hand path reaches the program three messages at a
  time every 100 ms, as the glasses' recordings showed, and the program is read 50 times a second.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SEED = 2026
SPACING = 0.055  # metres between item centres, so that the open jaw fits between them
EDGE = 0.02  # metres kept free along the edge of the pick zone
LENS_HZ, LOOP_HZ, BUNCH = 30, 50, 3


def random_layout(rng: np.random.Generator):
    """One item of every material at a random place and angle in the pick zone."""

    from trashdrop.scene_builder import SceneObject
    from trashdrop.station import PICK_ZONE

    places: list[tuple[float, float]] = []
    while len(places) < 3:
        x = PICK_ZONE.center_x + rng.uniform(-1, 1) * (PICK_ZONE.half_x - EDGE)
        y = PICK_ZONE.center_y + rng.uniform(-1, 1) * (PICK_ZONE.half_y - EDGE)
        if all(math.hypot(x - a, y - b) >= SPACING for a, b in places):
            places.append((x, y))
    return tuple(
        SceneObject(f"item_{m}", m, float(x), float(y), float(rng.uniform(-90, 90)))
        for m, (x, y) in zip(("plastic", "paper", "metal"), places)
    )


def sorting(layouts: int) -> dict:
    from trashdrop.simulator import SortingCell

    rng = np.random.default_rng(SEED)
    placed = total = picks = misses = perfect = 0
    errors: list[float] = []
    failures = []
    for index in range(layouts):
        start = time.perf_counter()
        report = SortingCell(random_layout(rng), record=False).run(verbose=False)
        placed += report.placed
        total += report.total_objects
        picks += report.picked
        misses += report.missed
        perfect += report.success
        errors += [c.tcp_error_mm for c in report.cycles if c.grasped]
        if not report.success:
            failures.append({"layout": index, "misplaced": report.misplaced, "missed": report.missed})
        took = time.perf_counter() - start
        print(f"layout {index}: {report.placed}/{report.total_objects}, {took:.0f} s", flush=True)
    return {
        "seed": SEED,
        "layouts": layouts,
        "layouts_fully_sorted": perfect,
        "items": total,
        "items_in_the_right_bin": placed,
        "picks": picks,
        "missed_grasps": misses,
        "tcp_error_above_bin_mm": {"median": round(float(np.median(errors)), 1), "max": round(max(errors), 1)},
        "failures": failures,
    }


def hand_path(t: float) -> float:
    """Centimetres sideways: a slow sweep of the hand with a quicker one on top, up to about 50 cm/s."""

    return 14 * math.sin(2 * math.pi * 0.35 * t) + 4 * math.sin(2 * math.pi * 0.9 * t + 0.6)


def replay(bunch: int, seconds: float = 20.0) -> dict[str, np.ndarray]:
    """The hand as the control loop reads it: the newest message, and the evened out playback."""

    from trashdrop.spectacles import Hands

    now = [0.0]
    hands = Hands(clock=lambda: now[0])
    sent = [k / LENS_HZ for k in range(int(seconds * LENS_HZ))]
    # Message k arrives with the last one of its bunch, 20 ms after that one was sent.
    arrive = [(bunch * (k // bunch) + bunch - 1) / LENS_HZ + 0.02 + 0.001 * (k % bunch) for k in range(len(sent))]
    out: dict[str, list[float]] = {"t": [], "hand": [], "newest": [], "played": []}
    k = 0
    for tick in range(int((seconds - 0.5) * LOOP_HZ)):
        t = tick / LOOP_HZ
        while k < len(sent) and arrive[k] <= t:
            now[0] = arrive[k]
            wrist = [hand_path(sent[k]), -20.0, -35.0]
            hand = {"tracked": True, **{name: wrist for name in ("wrist", "thumb", "index", "middle", "ring", "pinky")}}
            hands.put({"t": sent[k], "left": hand, "right": {"tracked": False}})
            k += 1
        now[0] = t
        if t < 1.0:
            continue
        out["t"].append(t)
        out["hand"].append(hand_path(t))
        out["newest"].append(hands.latest()[0]["left"]["wrist"][0])
        out["played"].append(hands.playout()[0]["left"]["wrist"][0])
    return {name: np.array(values) for name, values in out.items()}


def roughness(x: np.ndarray) -> dict:
    return {
        "p95_acceleration_cm_s2": round(float(np.percentile(np.abs(np.diff(x, 2)) * LOOP_HZ**2, 95))),
        "largest_step_cm": round(float(np.max(np.abs(np.diff(x)))), 2),
    }


def delay_ms(hand: np.ndarray, seen: np.ndarray) -> int:
    """The shift, in whole ticks, at which what the loop saw fits the true path best."""

    shifts = range(0, 16)
    errors = [np.mean((hand[: len(hand) - s] - seen[s:]) ** 2) for s in shifts]
    return round(1000 * int(np.argmin(errors)) / LOOP_HZ)


def playout() -> dict:
    data = replay(BUNCH)
    return {
        "messages_in_a_bunch": BUNCH,
        "true_hand": roughness(data["hand"]),
        "newest_message": {**roughness(data["newest"]), "delay_ms": delay_ms(data["hand"], data["newest"])},
        "playout": {**roughness(data["played"]), "delay_ms": delay_ms(data["hand"], data["played"])},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", choices=("sorting", "playout"))
    parser.add_argument("--layouts", type=int, default=30)
    parser.add_argument("--out", type=Path, default=ROOT / "results.json")
    args = parser.parse_args()

    results = json.loads(args.out.read_text(encoding="utf-8")) if args.out.exists() else {}
    if args.only != "sorting":
        results["playout"] = playout()
    if args.only != "playout":
        results["sorting"] = sorting(args.layouts)
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: {a: b for a, b in v.items() if a != "failures"} for k, v in results.items()}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
