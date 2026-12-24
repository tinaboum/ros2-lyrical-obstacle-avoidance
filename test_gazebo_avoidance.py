import math
import unittest

from gazebo_avoidance import (
    AvoidanceController, FORWARD_SPEED, TURN_SPEED, MAX_TURN_TIME
)
from model import scan_distances, step_pose, OBSTACLES, RADIUS


class GazeboAvoidanceTests(unittest.TestCase):
    def test_clear(self):
        self.assertEqual(AvoidanceController().update([2.0] * 61, 0)[:2],
                         (FORWARD_SPEED, 0.0))

    def test_turn_and_resume(self):
        controller = AvoidanceController()
        scan = [2.0] * 61
        scan[30] = 0.4
        self.assertEqual(controller.update(scan, 0)[:2], (0.0, TURN_SPEED))
        scan[30] = 0.60
        self.assertEqual(controller.update(scan, 1)[:2], (0.0, TURN_SPEED))
        scan[30] = 0.75
        self.assertEqual(controller.update(scan, 2)[:2], (FORWARD_SPEED, 0.0))

    def test_choose_clearer_side(self):
        controller = AvoidanceController()
        scan = [3.0] * 61
        scan[30] = 0.4
        scan[40:] = [0.5] * 21
        self.assertEqual(controller.update(scan, 0)[:2], (0.0, -TURN_SPEED))

    def test_blocked_turn_stops_and_does_not_restart(self):
        controller = AvoidanceController()
        scan = [0.4] * 61
        self.assertEqual(controller.update(scan, 0)[:2], (0.0, TURN_SPEED))
        self.assertEqual(controller.update(scan, MAX_TURN_TIME)[:2], (0.0, 0.0))
        self.assertEqual(controller.update(scan, 100)[:2], (0.0, 0.0))
        self.assertEqual(controller.update([1.0] * 61, 101)[:2], (FORWARD_SPEED, 0.0))

    def test_invalid_scan_stops(self):
        controller = AvoidanceController()
        for scan in ([], [math.nan] * 61, [0.0] * 61):
            self.assertEqual(controller.update(scan, 0)[:2], (0.0, 0.0))

    def test_model_rollout(self):
        # Exercise the same controller with geometric LiDAR; this is NOT a
        # Gazebo physics integration test.
        controller = AvoidanceController()
        pose = (1.0, 2.5, 0.0)
        travelled = 0.0
        turns = 0
        for i in range(2400):
            v, w, _, mode = controller.update(scan_distances(*pose), i * 0.1)
            self.assertFalse(mode.startswith("Blocked"))
            turns += bool(w)
            next_pose = step_pose(pose, v, w, 0.1)
            travelled += math.dist(pose[:2], next_pose[:2])
            pose = next_pose
            self.assertTrue(all(math.hypot(pose[0]-x, pose[1]-y)>r+RADIUS
                                for x,y,r in OBSTACLES))
        self.assertGreater(turns, 0)
        self.assertGreater(travelled, 20.0)


if __name__ == "__main__":
    unittest.main()
