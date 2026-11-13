"""SI dimension registry: source facts stay separate from model observations."""
import json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class DimensionLibrary:
 def __init__(self):
  self.document=json.loads((ROOT/'References/Dimensions/library.json').read_text(encoding='utf-8'))
  self.records={}
  for r in self.document['records']:
   assert r['key'] not in self.records, 'Duplicate dimension: '+r['key']
   assert r['unit'] in ['m','m2','count','ratio'] and r['value']>0 and math.isfinite(r['value']),r
   assert r['source'] and r['status'] and r['applies_to'],r
   self.records[r['key']]=r
 def value(self,key,unit='m'):
  r=self.records[key]
  if r['unit']!=unit:raise ValueError('Unit mismatch for '+key)
  return r['value']
 def compare(self,key,actual,tolerance=.01):
  r=self.records[key];value=r['value']
  return {'key':key,'expected':value,'actual':actual,'unit':r['unit'],'difference':actual-value,
          'relative_difference':(actual-value)/value,'model_matches_library':abs(actual-value)<=tolerance,
          'source_status':r['status'],'physical_accuracy_proven':False}
 def ratio(self,numerator,denominator):
  a,b=self.records[numerator],self.records[denominator]
  if a['unit']!=b['unit']:raise ValueError('Ratios require matching units')
  return {'ratio':a['value']/b['value'],'numerator':numerator,'denominator':denominator,
          'source_statuses':[a['status'],b['status']],'status':'derived_from_library'}
 def estimate_from_pixels(self,reference_key,reference_pixels,target_pixels,*,rectified_or_same_plane=False):
  if not rectified_or_same_plane:raise ValueError('Perspective/depth must be accounted for before using a pixel ratio')
  if reference_pixels<=0 or target_pixels<=0:raise ValueError('Pixel spans must be positive')
  r=self.records[reference_key]
  return {'value':r['value']*target_pixels/reference_pixels,'unit':r['unit'],
          'reference':reference_key,'source_status':r['status'],'status':'derived_photo_estimate',
          'limits':'Inherits reference uncertainty; not an independent physical measurement.'}
 def report(self):
  v=self.value;pitch=(v('house4.height')-v('house4.ground_floor_height')-v('house4.parapet_allowance'))/(v('house4.floors','count')-1)
  warnings=[]
  if pitch<v('house4.reported_ceiling'):
   warnings.append('Estimated floor pitch is below reported ceiling clearance. House height and CIAN ceiling data require reconciliation; neither is a surveyed fact.')
  return {'records':len(self.records),'units_valid':True,'derived_ratios':{'residential_floor_pitch_m':pitch,'door_transom_to_leaf':v('door.transom_height')/v('door.leaf_height'),'swing_basket_to_door_width':v('swing.basket_diameter')/v('door.width')},'warnings':warnings}
if __name__=='__main__':
 lib=DimensionLibrary();report=lib.report();out=ROOT/'Evidence/DistrictFidelity/dimension-library-check.json';out.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
