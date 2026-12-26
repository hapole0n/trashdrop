"""Film the simulated cell: the operator's view and what the overhead camera detects.

    MUJOCO_GL=egl uv run python tools/film_cell.py OUT_DIR

Writes OUT_DIR/cell.mp4 (H.264, 25 frames per second of simulated time) and OUT_DIR/cell.json with the score.
It is the same run as ``trashdrop sim``, rendered larger. ffmpeg has to be on the PATH.
"""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SIZE = (960, 720)  # each of the two views, width and height


def main(out: Path) -> int:
    import cv2
    import mujoco

    from trashdrop.simulator import SortingCell

    out.mkdir(parents=True, exist_ok=True)
    width, height = SIZE
    cell = SortingCell(record=False)
    cell.model.vis.global_.offwidth, cell.model.vis.global_.offheight = width, height
    cell.model.vis.quality.shadowsize = 4096
    view = mujoco.Renderer(cell.model, height, width)
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{2 * width}x{height}",
               "-r", "25", "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
               "-map_metadata", "-1", str(out / "cell.mp4")]
    film = subprocess.Popen(command, stdin=subprocess.PIPE)

    def capture() -> None:
        view.update_scene(cell.data, camera="operator")
        left = view.render()
        seen = cell.overlay
        if seen is None:
            view.update_scene(cell.data, camera="topdown")
            right = view.render()
        else:
            right = cv2.resize(cv2.cvtColor(seen, cv2.COLOR_BGR2RGB), SIZE, interpolation=cv2.INTER_CUBIC)
        film.stdin.write(np.hstack([left, right]).tobytes())

    cell._capture = capture
    cell.frames = []  # switches the capturing in step() on
    report = cell.run()
    film.stdin.close()
    film.wait()
    (out / "cell.json").write_text(json.dumps(asdict(report), indent=2) + "\n", encoding="utf-8")
    return 0 if report.success else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
