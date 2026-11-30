import unittest
import numpy as np
from projective_controls import fit,project
class ProjectiveTests(unittest.TestCase):
 def test_exact_transform_on_unused_checks(self):
  src=np.array([[x,y] for x in [10.,30.] for y in [20.,40.,60.,80.]])
  x,y=src.T;den=.001*x+.002*y+1
  dst=np.c_[(2*x+.3*y+50)/den,(-.2*x+1.5*y+30)/den]
  ctl=[0,2,3,4,6,7];chk=[1,5];H=fit(src[ctl],dst[ctl])
  np.testing.assert_allclose(project(H,src[chk]),dst[chk],atol=1e-9)
 def test_collinear_rejected(self):
  p=[[0,0],[1,1],[2,2],[3,3]]
  with self.assertRaises(ValueError):fit(p,p)
 def test_coincident_rejected(self):
  with self.assertRaises(ValueError):fit([[1,1]]*4,[[1,1]]*4)
 def test_nonfinite_rejected(self):
  with self.assertRaises(ValueError):fit([[0,0],[1,0],[1,1],[0,float('nan')]],[[0,0],[1,0],[1,1],[0,1]])
 def test_point_at_infinity_rejected(self):
  with self.assertRaises(ValueError):project([[1,0,0],[0,1,0],[0,0,0]],[[1,2]])
 def test_too_few_correspondences_rejected(self):
  with self.assertRaises(ValueError):fit([[0,0],[1,0],[0,1]],[[0,0],[1,0],[0,1]])
if __name__=='__main__':unittest.main()
