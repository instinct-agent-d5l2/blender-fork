"""Shot Manager must not present ordinary events as editable shots. Explicit shots without cameras and native camera cuts remain visible; drawing never mutates markers."""
import bpy
import fork_features as f
from types import SimpleNamespace
sc=bpy.context.scene;sc.timeline_markers.clear()
e=sc.timeline_markers.new('EVENT_KEEP_NONSHOT',frame=4)
s=sc.timeline_markers.new('EXPLICIT_MISSING_CAMERA',frame=10);s['fork_shot']=True
n=sc.timeline_markers.new('NATIVE_CAMERA_CUT',frame=30);n.camera=sc.camera
before=[(m.name,m.frame,m.camera,dict(m.items())) for m in sc.timeline_markers]
class Layout:
 def __init__(self):self.ops=[]
 def operator(self,op,**kw):
  val=SimpleNamespace();self.ops.append((op,val));return val
 def row(self,**kw):return self
 def box(self):return self
 def label(self,**kw):pass
layout=Layout();f.FORK_PT_shot_manager.draw(SimpleNamespace(layout=layout),bpy.context)
assert [v.marker for op,v in layout.ops if op=='fork.shot_jump']==['EXPLICIT_MISSING_CAMERA','NATIVE_CAMERA_CUT']
assert before==[(m.name,m.frame,m.camera,dict(m.items())) for m in sc.timeline_markers]
print('SHOT_MANAGER_EXCLUDES_EVENTS_RETAINS_EXPLICIT_MISSING_CAMERA_AND_NATIVE_CUTS_NO_MUTATION_OK',flush=True)
