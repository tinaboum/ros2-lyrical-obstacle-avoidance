import math
import unittest
from learned_policy import train_policy, features, ACTIONS
from model import scan_distances, step_pose

class LearnedPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree, cls.accuracy, _, _ = train_policy()

    def test_held_out_expert_agreement(self):
        self.assertGreaterEqual(self.accuracy, 0.95)

    def test_simulated_rollout(self):
        pose, previous, distance = (1.0,2.5,0.0), 0, 0.0
        for _ in range(2000):
            previous = self.tree.predict(features(scan_distances(*pose),previous))
            v,w,_ = ACTIONS[previous]
            next_pose = step_pose(pose,v,w,0.1)
            delta = math.hypot(next_pose[0]-pose[0],next_pose[1]-pose[1])
            if v:
                self.assertGreater(delta,0)
            distance += delta
            pose = next_pose
        self.assertGreater(distance,30)

if __name__ == "__main__":
    unittest.main()
