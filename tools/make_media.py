"""Draw the moving pictures and photo sheets of the README: 1995 windows with sharp footage inside.

    python tools/make_media.py --films FILMS --photos PHOTOS [--cell cell.mp4] [name ...]

FILMS holds the full films of the event (glasses.mp4, arms.mp4, humanoid_garden.mp4, humanoid_close.mp4),
PHOTOS the photos named in ``PHOTO``. The film of the simulated cell comes from tools/film_cell.py. ffmpeg has to
be on the PATH, and Pillow, NumPy and Matplotlib installed. Without names every picture is drawn.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "style")]

import okna as o  # noqa: E402
from okna import Box, Screen  # noqa: E402
from ostre import Ostry, kadr, klip, zapisz  # noqa: E402

OUT = ROOT / "docs" / "assets"
FPS = 8
GLASSES_EQ = "contrast=1.25:brightness=0.09:saturation=1.7:gamma=1.45"  # the glasses record a dark picture
TASKS = [("robot", "trashdrop"), ("camera", "glasses.avi"), ("robot", "arms.avi")]
PHOTO = {
    "table": "table.webp",
    "b601": "b601.webp",
    "unpacking": "unpacking.webp",
    "wiring": "wiring.webp",
    "team_humanoid": "team_humanoid.webp",
    "touch": "touch.webp",
    "flags": "flags.webp",
    "team": "team.webp",
}


def clock(seconds: float) -> str:
    return f"{int(seconds) // 60:02d}:{int(seconds) % 60:02d}"


class Studio:
    def __init__(self, films: Path, photos: Path, cell: Path | None) -> None:
        self.films, self.photos, self.cell = films, photos, cell

    def glasses(self, t0: float, seconds: float, w: int, h: int, **crop) -> list[Image.Image]:
        return klip(self.films / "glasses.mp4", t0, seconds, FPS, w, h, eq=GLASSES_EQ, **crop)

    def arms(self, t0: float, seconds: float, w: int, h: int, **crop) -> list[Image.Image]:
        return klip(self.films / "arms.mp4", t0, seconds, FPS, w, h, **crop)

    # moving pictures ------------------------------------------------------------------------------------------------

    def banner(self) -> None:
        """Name, the view from the glasses, and the arms on the table."""

        seconds = 9.0
        pw, ph = Screen.picture_size(304, 238)
        eyes = self.glasses(0.3, seconds, pw, ph, cx=.455, cy=.63, zoom=1.60)
        aw, ah = Screen.picture_size(262, 230)
        outside = self.arms(1.5, 3.4, aw, ah, cx=.62, cy=.40) + self.arms(6.9, 5.8, aw, ah, cx=.5, cy=.50)
        base = Ostry(840, 280)
        c = base.window(8, 8, 254, 238, "trashdrop", "robot", menu=["File", "View", "Help"],
                        status=["Alien Bazaar 2026", "4th of 20 teams"])
        base.text(c.x + 10, c.y + 4, "TrashDrop", "h1", o.NAVY)
        base.lines(c.x + 11, c.y + 50, ["Pinch the air, and a robot", "arm follows your hand."], "lead", step=19)
        for i, (icon, text) in enumerate([("camera", "Snap Spectacles, hand tracking"),
                                          ("robot", "six-axis arm on a CAN bus"),
                                          ("chart", "two more arms sort the trash")]):
            base.icon(icon, c.x + 11, c.b - 62 + i * 20, 16)
            base.text(c.x + 34, c.b - 60 + i * 20, text, "ui")
        frames, n = [], min(len(eyes), len(outside))
        for i in range(n):
            s = base.copy()
            s.player(266, 8, 304, 238, "through_the_glasses.avi", "camera", eyes[i], i / (n - 1), clock(i / FPS))
            s.player(574, 14, 262, 230, "arms.avi", "robot", outside[i], i / (n - 1), clock(i / FPS), active=False)
            s.taskbar(TASKS, "27.09.2026", active=1)
            frames.append(s.gotowa())
        report(OUT / "banner.webp", zapisz(frames, OUT / "banner.webp", 1000 // FPS, 84))

    def glasses_film(self) -> None:
        """The strongest film, large: the hand, and above it the camera picture in which the arm follows."""

        w, h = 620, 470
        pw, ph = Screen.picture_size(w, h)
        shots = self.glasses(0.3, 11.0, pw, ph, cx=.46, cy=.62, zoom=1.42)
        frames = []
        for i, shot in enumerate(shots):
            s = Ostry(w + 16, h + 16)
            s.player(8, 8, w, h, "through_the_glasses.avi", "camera", shot, i / (len(shots) - 1), clock(i / FPS))
            frames.append(s.gotowa())
        report(OUT / "glasses.webp", zapisz(frames, OUT / "glasses.webp", 1000 // FPS, 80))

    def arms_film(self) -> None:
        """Three cuts of one film: the operator, the gripper beside a box, both arms."""

        w, h = 272, 410
        pw, ph = Screen.picture_size(w, h)
        cuts = [("operator.avi", "camera", self.arms(1.4, 4.5, pw, ph, cx=.60, cy=.42)),
                ("gripper.avi", "robot", self.arms(7.0, 4.5, pw, ph, cx=.5, cy=.5)),
                ("two_arms.avi", "robot", self.arms(12.6, 4.5, pw, ph, cx=.55, cy=.44))]
        n = min(len(c[2]) for c in cuts)
        frames = []
        for i in range(n):
            s = Ostry(840, h + 16)
            for k, (title, icon, shots) in enumerate(cuts):
                s.player(8 + k * (w + 4), 8, w, h, title, icon, shots[i], i / (n - 1), clock(i / FPS), active=k == 0)
            frames.append(s.gotowa())
        report(OUT / "arms.webp", zapisz(frames, OUT / "arms.webp", 1000 // FPS, 80))

    def humanoid(self) -> None:
        """Robots of others at the event. They are not ours, and the windows say so."""

        w, h = 412, 330
        pw, ph = Screen.picture_size(w, h)
        # Only the seconds with the robots alone in the picture, played forwards and backwards.
        garden = klip(self.films / "humanoid_garden.mp4", 1.1, 1.65, FPS, pw, ph, cx=.5, cy=.43)
        close = klip(self.films / "humanoid_close.mp4", 1.5, 1.65, FPS, pw, ph, ostrosc=.25)
        n = min(len(garden), len(close))
        garden, close = (shots[:n] + shots[n - 2 : 0 : -1] for shots in (garden, close))
        n = len(garden)
        frames = []
        for i in range(n):
            s = Ostry(840, h + 16)
            s.player(8, 8, w, h, "not_ours_1.avi", "humanoid", garden[i], i / (n - 1), clock(i / FPS))
            s.player(12 + w, 8, w, h, "not_ours_2.avi", "humanoid", close[i], i / (n - 1), clock(i / FPS),
                     active=False)
            frames.append(s.gotowa())
        report(OUT / "humanoid.webp", zapisz(frames, OUT / "humanoid.webp", 1000 // FPS, 80))

    def cell_film(self) -> None:
        """The MuJoCo cell, faster than real time: the operator's view and the overhead camera's detections."""

        if self.cell is None:
            sys.exit("--cell is needed: python tools/film_cell.py OUT writes it")
        w, h, speed = 412, 330, 3
        pw, ph = Screen.picture_size(w, h)
        film = self.cell
        half = "hqdn3d=0:0:0:0,crop=iw/2:ih:{}:0"
        views = [half_film(film, half.format(side), pw, ph, speed) for side in ("0", "iw/2")]
        n = min(map(len, views))
        frames = []
        for i in range(n):
            s = Ostry(840, h + 16)
            seconds = clock(i * speed / FPS)
            s.player(8, 8, w, h, "cell.xml, MuJoCo", "robot", views[0][i], i / (n - 1), seconds)
            s.player(12 + w, 8, w, h, "overhead camera, detections", "camera", views[1][i], i / (n - 1), seconds,
                     active=False)
            frames.append(s.gotowa())
        report(OUT / "cell.webp", zapisz(frames, OUT / "cell.webp", 1000 // FPS, 72))

    # photos ---------------------------------------------------------------------------------------------------------

    def sheet(self, name: str, size: tuple[int, int], windows) -> None:
        s = Ostry(*size)
        for k, (photo, title, icon, x, y, w, h, crop) in enumerate(windows):
            c = s.window(x, y, w, h, title, icon, active=k == 0)
            box = Box(c.x + 1, c.y + 1, c.w - 2, c.h - 2)
            with Image.open(self.photos / PHOTO[photo]) as im:
                s.foto(box, kadr(im, box.w, box.h, *crop))
        path = OUT / f"{name}.webp"
        Image.fromarray(s.gotowa()).save(path, quality=84, method=6)
        report(path, path.stat().st_size)

    def build_sheet(self) -> None:
        self.sheet("build", (840, 660), [
            ("table", "table.jpg", "robot", 8, 8, 500, 400, (.60, .86, 1.12)),
            ("b601", "rebot_b601.jpg", "robot", 512, 8, 320, 400, (.52, .62, 1.0)),
            ("unpacking", "unpacking.jpg", "camera_photo", 8, 412, 410, 240, (.5, .25, 1.0)),
            ("wiring", "wiring_48v.jpg", "plug", 422, 412, 410, 240, (.5, .42, 1.0)),
        ])

    def people_sheet(self) -> None:
        self.sheet("people", (840, 640), [
            ("team_humanoid", "team_and_the_neighbours_robot.jpg", "humanoid", 8, 8, 430, 400, (.5, .52, 1.0)),
            ("touch", "touch.jpg", "camera_photo", 442, 8, 390, 400, (.55, .52, 1.0)),
            ("flags", "all_teams.jpg", "photos", 8, 412, 500, 220, (.5, .55, 1.0)),
            ("team", "team.jpg", "camera_photo", 512, 412, 320, 220, (.5, .44, 1.0)),
        ])


def bunches() -> None:
    """Where the control loop believes the hand is: the newest message against the played back one."""

    from measure import replay
    from wykres import GOLD, GRAY, NAVY, okno, plt

    data = replay(3)
    part = (data["t"] >= 2.0) & (data["t"] < 4.0)
    t = data["t"][part] - 2.0
    fig, ax = plt.subplots(figsize=(8.4, 3.7))
    ax.plot(t, data["hand"][part], color=GRAY, lw=1.2, label="the hand itself")
    ax.step(t, data["newest"][part], where="post", color=GOLD, lw=1.8, label="newest message, read 50 times a second")
    ax.plot(t, data["played"][part], color=NAVY, lw=2.0, label="played back by the clock of the glasses")
    ax.set(xlabel="seconds", ylabel="sideways, cm", xlim=(0, 2), ylim=(-24, 20),
           title="Three hand messages arrive together every 100 ms")
    ax.legend(loc="lower left", ncols=3, fontsize=8)
    path = OUT / "bunches.png"
    okno(fig, path, "jitter_buffer.plt", "chart")
    report(path, path.stat().st_size)


def half_film(film: Path, view: str, w: int, h: int, speed: int) -> list[Image.Image]:
    """One half of the film of the cell, played ``speed`` times faster."""

    import subprocess

    import numpy as np

    size = f"{2 * w}:{2 * h}"
    fit = f"scale={size}:force_original_aspect_ratio=increase:flags=lanczos,crop={size}"
    k = f"{view},setpts=PTS/{speed},fps={FPS},{fit}"
    command = ["ffmpeg", "-v", "error", "-i", str(film), "-vf", k, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(command, capture_output=True, check=True).stdout
    return [Image.fromarray(a) for a in np.frombuffer(raw, np.uint8).reshape(-1, 2 * h, 2 * w, 3)]


def report(path: Path, size: int) -> None:
    print(f"{path.relative_to(ROOT)}: {size / 1e6:.2f} MB", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--films", type=Path, required=True)
    parser.add_argument("--photos", type=Path, required=True)
    parser.add_argument("--cell", type=Path)
    pictures = ("banner", "glasses_film", "arms_film", "humanoid", "cell_film", "build_sheet", "people_sheet",
                "bunches")
    parser.add_argument("names", nargs="*", help=", ".join(pictures))
    args = parser.parse_args()
    studio = Studio(args.films, args.photos, args.cell)
    for name in args.names or pictures:
        if name not in pictures:
            sys.exit(f"no picture {name}: {', '.join(pictures)}")
        bunches() if name == "bunches" else getattr(studio, name)()
    return 0


if __name__ == "__main__":
    sys.exit(main())
