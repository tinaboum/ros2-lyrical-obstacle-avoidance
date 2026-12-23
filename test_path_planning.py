import unittest
from path_planning import astar, segment_clear, START, GOAL, track, distance
from model import step_pose, OBSTACLES, RADIUS
import math

class PlannerTests(unittest.TestCase):
    def test_path(self):
        route=astar()
        self.assertEqual(route[0],START)
        self.assertEqual(route[-1],GOAL)
        self.assertGreater(len(route),2)
        for a,b in zip(route,route[1:]):
            self.assertTrue(segment_clear(a,b))
    def test_blocked_goal(self):
        with self.assertRaises(ValueError):
            astar(goal=OBSTACLES[0][:2])
    def test_reaches_goal(self):
        route=astar()
        pose=(*START,0.)
        index=1
        for i in range(1600):
            v,w,index=track(pose,route,index)
            pose=step_pose(pose,v,w,0.1)
            self.assertTrue(all(math.hypot(pose[0]-x,pose[1]-y)>r+RADIUS for x,y,r in OBSTACLES))
            if index>=len(route):break
        self.assertEqual(index,len(route))
        self.assertLess(distance(pose[:2],GOAL),0.10)

if __name__=='__main__':unittest.main()
