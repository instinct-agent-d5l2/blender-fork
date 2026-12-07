import bpy,math,tempfile,os,subprocess
from mathutils import Vector
import fork_camera_transition as t
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene
parent=bpy.data.objects.new('Moving parent',None);sc.collection.objects.link(parent)
a=bpy.data.objects.new('Source',bpy.data.cameras.new('Source lens'));sc.collection.objects.link(a);a.parent=parent
a.location=(-2,-8,3);a.rotation_euler=(math.radians(75),0,0)
b=bpy.data.objects.new('Target',bpy.data.cameras.new('Target lens'));sc.collection.objects.link(b);b.location=(2,-8,3);b.rotation_euler=(math.radians(75),0,math.radians(20))
for f,x in ((1,0),(9,2)):
 parent.location.x=x;parent.keyframe_insert('location',frame=f)
for fc in parent.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
a.data.lens=35;b.data.lens=70;a.data.dof.use_dof=b.data.dof.use_dof=True;a.data.dof.focus_distance=4;b.data.dof.focus_distance=8
for camera,lens,focus in ((a,35,4),(b,70,8)):
 for f,delta in ((1,0),(9,8)):
  camera.data.lens=lens+delta;camera.data.keyframe_insert('lens',frame=f)
  camera.data.dof.focus_distance=focus+delta/4;camera.data.keyframe_insert('dof.focus_distance',frame=f)
 for fc in camera.data.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
source_data_actions=[camera.data.animation_data.action for camera in (a,b)]
source_data_keys=[[tuple(k.co) for fc in ac.fcurves for k in fc.keyframe_points] for ac in source_data_actions]
sc.camera=a;sc.frame_set(4,subframe=.25)
old=(sc.frame_current,sc.frame_subframe);sourcekeys=[tuple(k.co) for fc in parent.animation_data.action.fcurves for k in fc.keyframe_points]
camera_count=len(bpy.data.cameras)
n=t.bake(bpy.context,a,b,1,9)
assert (sc.frame_current,sc.frame_subframe)==old
assert len(sc.timeline_markers)==3 and len(bpy.data.cameras)==camera_count+1
for f,factor in ((1,0),(5,.5),(9,1)):
 sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();ea=a.evaluated_get(dg);eb=b.evaluated_get(dg);en=n.evaluated_get(dg)
 p=ea.matrix_world.translation.lerp(eb.matrix_world.translation,factor)
 q=ea.matrix_world.to_quaternion().slerp(eb.matrix_world.to_quaternion(),factor)
 assert (en.matrix_world.translation-p).length<1e-5
 assert en.matrix_world.to_quaternion().rotation_difference(q).angle<1e-5
 assert abs(en.data.lens-((35+f-1)*(1-factor)+(70+f-1)*factor))<1e-5
 assert abs(en.data.dof.focus_distance-((4+(f-1)/4)*(1-factor)+(8+(f-1)/4)*factor))<1e-5
 assert sc.camera==n
sc.frame_set(0);assert sc.camera==a
sc.frame_set(10);assert sc.camera==b
assert source_data_actions==[camera.data.animation_data.action for camera in (a,b)]
assert source_data_keys==[[tuple(k.co) for fc in ac.fcurves for k in fc.keyframe_points] for ac in source_data_actions]
assert a.parent==parent and a.animation_data is None and b.animation_data is None
assert sourcekeys==[tuple(k.co) for fc in parent.animation_data.action.fcurves for k in fc.keyframe_points]
# Occupied camera marker range fails without creating data.
counts=lambda:(len(bpy.data.objects),len(bpy.data.cameras),len(bpy.data.actions),len(sc.timeline_markers))
before=counts()
try:t.bake(bpy.context,a,b,1,9);assert False
except ValueError:pass
assert before==counts()
# Projection mismatch and focus-object refusals restore frame/camera exactly.
for m in list(sc.timeline_markers):sc.timeline_markers.remove(m)
for problem in ('projection','focus','scale'):
 b.data.type='ORTHO' if problem=='projection' else 'PERSP';b.data.dof.focus_object=parent if problem=='focus' else None;b.scale=(2,1,1) if problem=='scale' else (1,1,1)
 sc.frame_set(17,subframe=.5);sc.camera=a;before=counts()
 try:t.bake(bpy.context,a,b,1,9);assert False
 except ValueError:pass
 assert counts()==before and sc.frame_current==17 and sc.frame_subframe==.5 and sc.camera==a
b.scale=(1,1,1);b.data.dof.focus_object=None
m=sc.timeline_markers.new('Ordinary event',frame=5)
n2=t.bake(bpy.context,a,b,1,9);assert m.camera is None
root=tempfile.mkdtemp();path=os.path.join(root,'CameraTransition.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;sc=bpy.context.scene;sc.frame_set(5);c=sc.camera;assert c.get('fork_transition_target')=='Target';assert abs(c.data.lens-56.5)<1e-5;sc.frame_set(10);assert sc.camera.name=='Target';assert bpy.data.objects['Source'].parent.name=='Moving parent'"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('SPATIAL_CAMERA_BLEND_EVALUATED_WORLD_PARENT_ROTATION_LENS_FOCUS_MARKERS_SOURCE_PRESERVATION_GUARDS_REOPEN_OK',flush=True)
