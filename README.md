<div align="center">

**English** | [Polski](README.pl.md)

<img src="docs/assets/banner.webp" alt="TrashDrop: a hand seen through Snap Spectacles, and the robot arms that follow it" width="840">

[![CI](https://github.com/hapole0n/trashdrop/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/trashdrop/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-7F3E99?style=flat-square&logo=python&logoColor=white&labelColor=111111)
![Snap Spectacles](https://img.shields.io/badge/Snap%20Spectacles-2024-7F3E99?style=flat-square&logo=snapchat&logoColor=white&labelColor=111111)
![MuJoCo](https://img.shields.io/badge/sim-MuJoCo-7F3E99?style=flat-square&labelColor=111111)

</div>

**Pinch the air, and a robot arm follows your hand.** You wear Snap Spectacles, close thumb and index finger, and move
the hand: the gripper of the arm moves with it. The same program drove two small SO-101 arms and then a bigger six-axis
reBot B601-RS. The two small arms can also work without a person: a camera finds the trash, a classifier names the
material, and the arms sort it, plastic and metal to the left, paper to the right.

Five of us built it for the Alien Bazaar hackathon in Warsaw (25 to 27 September 2026) and took **4th place of 20 teams**.

## Through the glasses

<div align="center">
<img src="docs/assets/glasses.webp" alt="View from inside the glasses: the hand pinches, and the arm in the floating camera picture moves" width="636">
</div>

This is what the person in the glasses sees. The bright rectangle on top is our overhead camera, shown in the glasses as
a floating window, so the hand and the arm are in the same picture at the same moment. Yellow light between the fingers
means a pinch. The label at the wrist says what the arm is doing: `FREE`, `DRAGGING`, or `BLOCKED` with the reason, for
example the table or the other arm.

<div align="center">
<img src="docs/assets/arms.webp" alt="A teammate in Spectacles, the gripper of an SO-101 next to a box, and both arms on the table" width="840">
</div>

The same day from the outside: a teammate in the glasses, the gripper next to a box, both SO-101 arms.

<div align="center">
<img src="docs/assets/build.webp" alt="The table with three arms and the glasses, the reBot B601, unpacking it, wiring its 48 V supply" width="840">
</div>

Our table: the reBot with its 48 V supply, two SO-101 arms, the glasses on the laptop, and the marker sheet that
calibrates the camera. Below, the reBot comes out of its box and gets its power.

## Gestures

Either hand can drive. When you let go, the arm holds where it is.

| Gesture | What the reBot does |
|---|---|
| **Thumb + index**, then move the hand | The gripper follows in 3D from where it was when the pinch began. Pinch again anywhere to go further. |
| **Thumb + middle**, then move sideways | The gripper turns about the vertical, 5° per cm |
| **Thumb + ring**, then move sideways | The gripper tilts between level and straight down, 5° per cm |
| **Thumb + pinky**, then move sideways | Right closes the gripper, left opens it, a tenth of its travel per cm |
| **Palm up** | A menu opens: switch the arm on, park it, leave |

There is no calibration step. "Forward" is the direction you look in when you pinch.

## Results

| What | Result | Where from |
|---|---|---|
| Hackathon | 4th of 20 teams | Alien Bazaar 2026 |
| Simulated sorting, 30 random layouts | 90 of 90 items in the right bin | `tools/measure.py` |
| Largest jump of the hand between two control steps, 50 times a second | 5.3 cm without the playback buffer, 1.1 cm with it | `tools/measure.py` |
| Price of the buffer | 80 ms behind the hand becomes 120 ms | `tools/measure.py` |
| Material from a photo, 17 objects the model had not seen | 98 % correct per object, 74 % of the frames sorted with no wrong bin | our photos, September 2026 |
| Automated tests | 486 | `pytest` |

The rows from `tools/measure.py` are stored in [results.json](results.json). The classifier row is the
team's evaluation from 24 September: the threshold was chosen on the same 17 objects, so new trash will do worse. The
photos are not in the repository, therefore it was not repeated here.

## How it works

```mermaid
flowchart LR
    glasses["Snap Spectacles<br/>hand tracking, palm menu<br/>floating camera window"]
    webcam["Overhead webcam"]
    subgraph mac["Mac, trashdrop web"]
        bridge["Hand bridge<br/>playback buffer, gestures"]
        stream["Camera stream"]
        ctl["Arm control, 30 Hz<br/>IK, 20°/s, load limit, gravity"]
        page["Web page, port 8000"]
    end
    arm["reBot B601-RS<br/>7 RobStride motors, 48 V"]

    glasses <-->|"hands and status<br/>WebSocket over USB"| bridge
    glasses <-->|"camera picture"| stream
    webcam --> stream
    stream --> page
    bridge --> ctl
    ctl -->|"CAN 1 Mbit/s"| arm
```

- **Grab and let go.** The pinch takes hold of the gripper, which then moves as far as the hand has moved since. You can
  let go, bring the hand back and pinch again, so only the reach of the arm limits you.
- **Position before angle.** Inverse kinematics is damped least squares on the vendor's model. The angle of the gripper
  uses only the freedom that the position leaves, so a hard angle never pulls the gripper off its path.
- **Two limits.** No joint turns faster than 20° per second, and the whole step is scaled together, so the path stays
  straight. A gravity model predicts the torque of every joint, and a step that would load joints 1 to 3 above 9 Nm is
  refused or bent along the limit.
- **A fault holds the arm.** A late CAN reply or a joint that lags stops the motion, but the motors stay on. Only parking
  or a second Ctrl+C switches them off.

### The part that made it smooth

The glasses send the hands 30 times a second, but the messages reached the Mac three at a time, every 100 ms. An arm
that goes to the newest message jumps, waits, and jumps again. So the program keeps the last messages, reads the time
that the glasses wrote into them, and plays them back about 100 ms late, interpolated between two neighbours. When the
messages come on time, the delay shrinks to one frame by itself.

<div align="center">
<img src="docs/assets/bunches.png" alt="Chart: the newest message moves in steps, the played back hand follows a smooth curve" width="760">
</div>

The chart feeds the same hand path to the real class `Hands` from [trashdrop/spectacles.py](trashdrop/spectacles.py),
once read by the newest message, once played back. The path is computed, the bunching copies what we recorded.

## The sorting cell

<div align="center">
<img src="docs/assets/cell.webp" alt="MuJoCo model of the cell: two arms take three items from the middle and drop them into bins" width="840">
</div>

A MuJoCo model of the cell, three times faster than real time. Left, the two arms; right, the overhead camera with the
items it found. An item is released where the gripper really is, and physics decides where it lands. Then the score is
read from its final position.

The simulation proves that the arms reach every bin, that only one arm at a time works in the shared zone, and that the
score is read from physics. It does **not** prove grasping, because a caught item is attached to the gripper, and it does not
prove recognition, because the simulated items are told apart by colour. On the real table a grasp
counts only when the camera sees an empty zone afterwards.

Other teams' robots could deliver trash through an [open HTTP interface](docs/API.md) that needs nothing but Python.

## What went wrong and what we changed

Taken from the commit messages of September 2026. The numbers of the reBot rows come from its control logs of
27 September, the others from the commit messages.

| What we saw | Why | What we changed |
|---|---|---|
| The reBot fell on the table (27.09, 14:55) | One position read timed out, and the fault handler switched all seven motors off | A fault holds the arm, no reading waits for an answer |
| It fell again 25 minutes later | Stretched 60 cm out, joint 2 held 10 to 13 Nm for 205 seconds, and its own protection let go. The motor is rated for 11 Nm | A load limit from the gravity model; motor temperatures are logged |
| "It moves, but very crooked" | 77 % of the control steps while dragging ended in a refusal, only 14 % moved the arm | One small step towards the hand in every tick. On the same recording the arm moves in 96 % of them |
| "It is somehow jerky" | Messages came three at a time | The playback buffer above |
| The arm leaned back instead of reaching forward | A pinching hand points slightly up, and the tilt of the gripper copied it | Tilt got its own gesture, position comes first |
| The gripper closed beside a cigarette pack | One pixel of the mask was 4 mm, and two ragged pixels looked like a bottle cap | The outline is found again at 1.4 mm per pixel before planning |
| A squashed item was carried back still in the gripper | A nearly closed gripper was read as "nothing caught" | Always open at the drop place, then look at the zone with the camera |
| A standing bottle slid instead of falling over | Below 11 to 16 cm a push moves it, and the fingers reach 9 cm | The push was removed the same day |
| The first bottle landed between the arms | The sign of the turning joint was the other way round | Fixed, and the test checks the side on the model, not the sign |
| An afternoon of camera settings did nothing | They went to the webcam while the picture came from the laptop | The program zooms the webcam for a moment and takes the stream that zooms |
| The glasses lost the Mac | The Mac had moved to another Wi-Fi network | The socket goes over the USB cable |
| The simulation scored 5 of 5, always | Items were moved into the bin by the program | They fall from where the gripper is |

Found while preparing this version: I ran the simulated cell on 30 random layouts, and it missed 15 grasps and left 4 of
90 items on the table. One fixed layout had always worked, so nobody saw it. The angle of an item was read from the
picture with the wrong sign, the wrist turned with the shoulder instead of against it, and the fully open gripper hit the
other arm. The fixed finger also came down on the item instead of beside it. I corrected that for the geometry, not for the
score: with only this error left in, two layouts that had failed before (10 and 22) were sorted without a miss. After all
four corrections: 0 missed grasps, 90 of 90 items in the right bin. Both runs are in [results.json](results.json). The
real arms use other code and were not affected.

## Run it

No hardware is needed for the simulation. Install [uv](https://docs.astral.sh/uv/), then:

```bash
git clone https://github.com/hapole0n/trashdrop && cd trashdrop
uv sync --extra simulation --group dev
uv run python scripts/bootstrap_model.py    # model of the SO-ARM100 from MuJoCo Menagerie, about 7 MB
uv run trashdrop sim                        # two arms sort three items, writes a film to out/
uv run python -m pytest tests/ -q           # the test suite
uv run python tools/measure.py --only playout
```

On a Linux machine without a screen put `MUJOCO_GL=egl` in front of the commands. Without a graphics card the film took
about 4 minutes of processor time and over 2 GB of memory, `uv run trashdrop sim --no-video` is the quick way. The page of
the cell runs without arms and camera only when `out/` holds saved pictures, see [docs/COMMANDS.md](docs/COMMANDS.md).

<details>
<summary><b>With the glasses and the real reBot</b></summary>

You need Snap Spectacles (2024) on a USB cable with `adb` on the `PATH`, [Lens Studio 5.15.4](https://ar.snap.com/lens-studio)
with the project `spectacles/spectacles/` open, and for the live arm Seeed's
[reBot SDK](https://github.com/Seeed-Projects/reBotArm_control_py) in its own Python 3.11 environment. On macOS the CAN
adapter needs the MacCAN PCBUSB library. Set `TRASHDROP_B601_SDK` and `TRASHDROP_B601_PCBUSB` if they are not in the
default places from `trashdrop/b601_motor.py`.

```bash
uv sync --inexact --extra rig                 # camera, web page, glasses bridge
uv run trashdrop web --b601 --dry-run --open  # glasses and video only, the arm never moves
uv run trashdrop web --b601 --open            # live arm
```

Press **Preview Lens** in Lens Studio, **Enter Spectacles UI** on the web page, turn a palm up and press **B601**.

> [!WARNING]
> Stand next to the 48 V switch the first time. The arm has no collision detection and no fence, only the operator keeps
> it off the table. **NEUTRAL** drives it slowly to its rest pose and switches the motors off. The first Ctrl+C holds the
> arm, the second one switches the motors off: support the arm before you press it.

</details>

Commands for the two real SO-101 arms, the cameras, the classifier and the dataset are in
[docs/COMMANDS.md](docs/COMMANDS.md).

## Structure

| Path | What is there |
|---|---|
| `trashdrop/b601*.py` | reBot: gestures to motion, motor driver with the limits, bridge to the glasses |
| `trashdrop/spectacles.py` | hand messages, playback buffer, control of the two SO-101 arms |
| `spectacles/spectacles/` | the program in the glasses, Lens Studio project in TypeScript |
| `trashdrop/web/` | the page of the cell, camera stream, automatic sorting |
| `trashdrop/perception/`, `training/` | finding items, planning the grasp, classifier (CLIP and a small head, ONNX) |
| `trashdrop/simulator.py`, `station.py` | the MuJoCo cell and all its dimensions |
| `tools/` | measurements and the pictures of this page |

More to read: [design and invariants](docs/DESIGN.md), [the glasses in full](docs/SPECTACLES.md),
[grasping](docs/GRASPING.md), [calibration](docs/CALIBRATION.md), [camera](docs/CAMERA.md), [dataset](docs/DATASET.md),
[why no learned policy](docs/APPROACH.md), [layout and frames](docs/ARCHITECTURE.md).

## Limitations

- The control of the reBot was tried on one arm, on one afternoon, by us. How precisely it follows the hand was not measured.
- There is no collision detection. The load limit protects the motors, not the table and not the people.
- The live arm was run only on macOS. CI checks the simulation and the logic on Linux, without any hardware.
- Real sorting was tuned to one table and one camera. No success rate was recorded.

## Team

<div align="center">
<img src="docs/assets/people.webp" alt="The team with the humanoid of another team, all teams with flags, the team at its table" width="840">
</div>

Oleh Kropyva (captain), Dmytro Verheles, Ihor Paukov, Valerii Prykhodzhenko, Vladyslav Mytrofanov. A friend from the
team Calm Angels helped us at the event.

**Who did what.** Almost all commits are by Dmytro Verheles (`dtecx`): 120 of the 126 before this version. The other six
are mine, from December 2026: documentation, films and CI. My part at the event was the Spectacles glasses, putting the
arms together and tuning them. This repository is a copy of [dtecx/trashdrop](https://github.com/dtecx/trashdrop) with
its history, and Dmytro agreed to it.

<div align="center">
<img src="docs/assets/humanoid.webp" alt="Two humanoid robots of others at the event: one in the garden, a white one indoors" width="840">
<br><sub>Not ours: the humanoid of another team in the garden (27 September) and a white one of X-kom (26 September).</sub>
</div>

## Licence and thanks

No licence has been chosen for the code, so ask the team before you reuse it: `mail@kropyva.com`. Photos and films: the
team, all rights reserved. The fonts in `tools/style/fonts` are under the SIL Open Font License.

Thanks to [Seeed Studio](https://wiki.seeedstudio.com/rebot_b601_rs_getting_started/) for the reBot and its SDK,
[TheRobotStudio](https://github.com/TheRobotStudio/SO-ARM100) for the SO-101,
[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) for its model,
[pinocchio](https://github.com/stack-of-tasks/pinocchio) for the kinematics, and Snap for the Interaction Kit.
