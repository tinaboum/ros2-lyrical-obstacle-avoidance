import unittest
from model import scan_distances, decide, step_pose, OBSTACLES, RADIUS
import math

class ModelTests(unittest.TestCase):
    def test_clear(self):
        self.assertEqual(decide([4.0]*61)[:3],(0.4,0.0,0))
    def test_obstacle(self):
        a=[2.0]*61
        a[30]=0.4
        self.assertEqual(decide(a)[:3],(0.,1.1,1))
    def test_ray(self):
        self.assertAlmostEqual(scan_distances(1.,2.5,0.)[30],3.1-1.-0.52)
    def test_run(self):
        pose=(1.,2.5,0.)
        turn=0
        turns=0
        for i in range(800):
            v,w,turn,_=decide(scan_distances(*pose),turn)
            turns+=bool(turn)
            pose=step_pose(pose,v,w,0.1)
            self.assertTrue(all(math.hypot(pose[0]-x,pose[1]-y)>r+RADIUS for x,y,r in OBSTACLES))
        self.assertGreater(turns,0)
        self.assertGreater(math.hypot(pose[0]-1.,pose[1]-2.5),0.5)

if __name__=='__main__':unittest.main()
