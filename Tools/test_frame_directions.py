import unittest,math
from frame_directions import angle,endpoint_interval,vp_direction,fit_vp
class DirectionTests(unittest.TestCase):
 def test_reversed_edge_same_undirected_angle(self):
  self.assertAlmostEqual(angle([0,0],[10,2]),angle([10,2],[0,0]))
 def test_uncertainty_contains_horizontal_and_excludes_opposite_steep_direction(self):
  lo,hi=endpoint_interval([0,0],[50,4],2)
  self.assertLessEqual(lo,0);self.assertGreater(hi,0);self.assertGreater(lo,-10)
 def test_vanishing_point_at_infinity_direction(self):
  self.assertAlmostEqual(vp_direction([1,0,0],[100,200]),0)
 def test_ambiguous_and_nonfinite_rejected(self):
  with self.assertRaises(ValueError):endpoint_interval([1,1],[1,50],2)
  with self.assertRaises(ValueError):angle([0,float('nan')],[2,3])
 def test_known_line_intersection_from_independent_points(self):
  vp,_=fit_vp([([0,0],[50,25]),([0,100],[50,75]),([50,0],[75,25])],[50,50],100)
  self.assertAlmostEqual(vp[0]/vp[2],100,places=8);self.assertAlmostEqual(vp[1]/vp[2],50,places=8)
if __name__=='__main__':unittest.main()
