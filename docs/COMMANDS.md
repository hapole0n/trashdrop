# Commands

Everything that is needed only next to the hardware or for the dataset. The short way to try the project is in the
[README](../README.md).

## The web page of the cell

The browser version shows the overhead stream with the zone, the item and the grasp drawn
over it. It has a button for every step. Auto sort keeps taking whatever is tossed into the
zone until you press STOP (or Esc on the page). The arms' speeds and the pick's settings can
be changed there too:

```bash
uv run trashdrop web                     # then open http://localhost:8000 (a phone too, with --host)
uv run trashdrop web --demo              # no camera or arms: out/'s pictures and pretend arms
```

## Two SO-101 arms from the glasses

To drive the two SO-101 arms instead, run `uv run trashdrop web --open` and choose **MANUAL**
in the palm menu. Each hand drives the arm on its side. A thumb and index pinch drags that
arm's jaw, thumb and middle turn it, and thumb and pinky open or close it. The operator's
guide is [spectacles/README.md](../spectacles/README.md).

## The real arms and cameras, from the terminal

`rig.toml` says which USB device is which.

```bash
uv sync --inexact --extra rig --extra arm
uv run trashdrop rig identify            # move each joint of each arm by hand when asked
uv run trashdrop rig check               # every arm and camera answering, a snapshot each
uv run trashdrop rig touch left --tape   # the fixed fingertip on each taped corner it reaches
uv run trashdrop camera tape             # click the same corners in the overhead picture
uv run trashdrop rig roll left           # where the wrist roll's zero really is (jaw across, not along)
uv run trashdrop pick --dry-run          # find an item, plan, hover over it; drop --dry-run to grasp
uv run trashdrop pick                    # plastic and metal go left, paper right; unsure stays put
uv run trashdrop arm status              # both arms, every joint in degrees; moves nothing
uv run trashdrop arm save left rest      # pose the limp arm by hand, record it in poses.toml
uv run trashdrop arm go left rest        # play it back slowly (max_speed in rig.toml)
uv run trashdrop arm first --speed 12    # releases both for hand posing; Enter -> both together to organizers_first
uv run trashdrop arm together crab_start # both arms to one pose, grippers clamping what they hold between them
uv run trashdrop dance                   # crab rave with it: slow; --bpm 125 --rock 8 --sway 6 for the real thing
uv run trashdrop arm jog left wrist_flex 10
uv run trashdrop arm gripper left open   # or close, or a percent
uv run trashdrop arm relax left          # limp again -- hold it if it is in the air
```

## The material classifier and the dataset

Sorting by material needs the classifier, installed once per machine. The model is 350 MB
and is not in git; the training environment has CLIP's weights.

```bash
(cd training && uv run python export.py) # writes models/material/: CLIP as ONNX, and its head
uv sync --inexact --extra classifier     # onnxruntime for the cell
```

Shooting dataset photos needs no MuJoCo:

```bash
uv sync --extra dataset
uv run trashdrop capture --session 2026-09-20-kitchen --category plastic --object-id bottle_01
uv run trashdrop autolabel --session 2026-09-20-kitchen
uv run trashdrop review --session 2026-09-20-kitchen
```

Nothing heavy is installed by default. There is no ROS and no training stack, and `lerobot`
is installed only if you ask for it with `uv sync --extra teleop`. Models are trained
elsewhere, exported to ONNX, and loaded through `perception/classifier.py`.
