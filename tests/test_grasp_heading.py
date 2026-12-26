"""Where the simulated jaw closes: across the item, beside it, and clear of the other arm."""

from __future__ import annotations

import math
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

try:
    import mujoco
except ImportError:  # the planning tests run without the simulator
    mujoco = None

from trashdrop.station import (
    ARMS,
    FIXED_JAW_CLEARANCE,
    GRASP_Z,
    HOME_POSE,
    IK_JOINTS,
    JAW_APPROACH,
    JAW_CLOSED,
    JAW_OPEN,
    OBJECT_HALF_SIZE,
    PICK_ZONE,
    find_arm_model,
)


def model_present() -> bool:
    try:
        return find_arm_model().is_dir()
    except FileNotFoundError:
        return False


@unittest.skipUnless(mujoco is not None and model_present(), "needs MuJoCo and the arm model")
class GraspHeadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from trashdrop.simulator import SortingCell

        cls.cell = SortingCell(record=False)

    def solve(self, arm, x: float, y: float, yaw_degrees: float):
        pose, error = arm.solve_ik(np.array([x, y, GRASP_Z]), math.radians(yaw_degrees))
        self.assertLess(error, 0.002)
        return arm.closing_direction(arm.ik_data)

    def test_the_jaw_closes_along_the_asked_heading_anywhere_in_the_zone(self) -> None:
        for mount in ARMS:
            arm = self.cell.arms[mount.name]
            for x in (-0.07, 0.0, 0.07):
                for y in (PICK_ZONE.center_y - 0.04, PICK_ZONE.center_y + 0.04):
                    for yaw in (-75, -40, 0, 40, 75):
                        n = self.solve(arm, x, y, yaw)
                        got = math.degrees(math.atan2(n[1], n[0]))
                        off = (got - (yaw - 90) + 90) % 180 - 90  # half a turn holds the same way
                        self.assertLess(abs(off), 12, f"{mount.name} at ({x}, {y}), yaw {yaw}")

    def test_the_fixed_finger_stays_on_the_side_of_the_arm(self) -> None:
        for mount in ARMS:
            arm = self.cell.arms[mount.name]
            for yaw in range(-90, 91, 15):
                n = self.solve(arm, 0.05, PICK_ZONE.center_y, yaw)
                away = np.array([0.05 - mount.pose.x, PICK_ZONE.center_y - mount.pose.y])
                self.assertGreater(float(n @ away) / np.linalg.norm(away), -0.3, f"{mount.name}, yaw {yaw}")

    def test_the_detected_angle_is_the_angle_on_the_table(self) -> None:
        from trashdrop.scene_builder import SceneObject
        from trashdrop.simulator import SortingCell

        for degrees in (-60.0, -25.0, 0.0, 35.0, 80.0):
            cell = SortingCell((SceneObject("one", "metal", 0.03, -0.20, degrees),), record=False)
            (found,) = cell.look()
            # The box is long along its own x axis, so the jaw closes along yaw - 90 degrees.
            off = (math.degrees(found.yaw) - degrees + 90) % 180 - 90
            self.assertLess(abs(off), 3, f"item at {degrees} degrees")

    def test_the_fixed_finger_comes_down_beside_the_item(self) -> None:
        from trashdrop.planning import ArmAssignment, DetectedItem
        from trashdrop.scene_builder import SceneObject
        from trashdrop.simulator import SortingCell

        class AboutToClose(Exception):
            pass

        move_jaw = SortingCell.set_jaw

        def stop_before_closing(cell, arm_name: str, value: float, duration: float = 0.35) -> None:
            if value == JAW_CLOSED:
                raise AboutToClose
            move_jaw(cell, arm_name, value, duration)

        width = 2 * 0.6 * OBJECT_HALF_SIZE  # the short side of the simulated box
        for name, x, y, yaw in (("front", 0.03, -0.24, 40.0), ("back", -0.03, -0.18, -60.0)):
            cell = SortingCell((SceneObject("one", "metal", x, y, yaw),), record=False)
            arm = cell.arms[name]
            item = DetectedItem("one", "metal", x, y, math.radians(yaw))
            with patch.object(SortingCell, "set_jaw", stop_before_closing), self.assertRaises(AboutToClose):
                cell.execute(ArmAssignment(name, item, "metal", "metal", 0.0, 0.0, True), SimpleNamespace(width=width))
            beside = float((np.array([x, y]) - arm.tcp()[:2]) @ arm.closing_direction())
            self.assertAlmostEqual(beside, width / 2 + FIXED_JAW_CLEARANCE, delta=0.004, msg=name)

    def test_the_approaching_jaw_clears_the_stowed_arm(self) -> None:
        def touches_the_other_arm(jaw: float) -> bool:
            from trashdrop.simulator import SortingCell

            cell = SortingCell(record=False)
            arm, m, d = cell.arms["front"], cell.model, cell.data
            pose, _ = arm.solve_ik(np.array([0.076, -0.268, 0.10]), math.radians(-30))
            cell._apply_pose(arm, HOME_POSE, command_only=False)
            for joint in (*IK_JOINTS, "Wrist_Roll"):
                d.qpos[arm.qadr[joint]] = pose[joint]
            d.qpos[arm.qadr["Jaw"]] = jaw
            mujoco.mj_forward(m, d)
            names = [{m.body(m.geom_bodyid[g]).name.split("/")[0] for g in d.contact[k].geom} for k in range(d.ncon)]
            return {"front", "back"} in names

        self.assertTrue(touches_the_other_arm(JAW_OPEN))
        self.assertFalse(touches_the_other_arm(JAW_APPROACH))


if __name__ == "__main__":
    unittest.main()
