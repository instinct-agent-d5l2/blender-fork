"""Real Rain action-library and pose persistence test, without embedded scripts.
Run with --disable-autoexec and Rain v3.2.blend from the official CC-BY4.0 download.
Rain Rig (CC) Blender Foundation | studio.blender.org
Source: https://studio.blender.org/characters/rain/v3/
"""
import bpy, os, json, subprocess, tempfile
from mathutils import Vector
import fork_action_library as lib
import fork_pose_library as poses
root=os.environ.get('FORK_RAIN_EVIDENCE') or tempfile.mkdtemp(prefix='rain-library-')
os.makedirs(root,exist_ok=True)
rig=bpy.data.objects['RIG-rain'];head=bpy.data.objects['GEO-rain-head'];sc=bpy.context.scene
for ob in bpy.context.selected_objects:ob.select_set(False)
rig.hide_set(False);rig.hide_select=False;rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='POSE')
controls=['FK-Head','MSTR-Jaw','TGT-Eyes']
for b in rig.data.bones:b.select=b.name in controls
rig.data.bones.active=rig.data.bones['FK-Head']
rig.animation_data_create()
original=rig.animation_data.action
if original:original.use_fake_user=True
rig.animation_data.action=bpy.data.actions.new('Rain local acceptance motion')
for frame,head_z,jaw_x,eye_x in [(1,0,0,0),(9,.2,.14,.025),(17,0,0,0)]:
 for name,value in [('FK-Head',head_z),('MSTR-Jaw',jaw_x)]:
  b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler=(0,0,value) if name=='FK-Head' else (value,0,0)
  b.keyframe_insert('rotation_euler',frame=frame,group=name)
 b=rig.pose.bones['TGT-Eyes'];b.location=(eye_x,0,0);b.keyframe_insert('location',frame=frame,group=b.name)
source=rig.animation_data.action
for curve in source.fcurves:
 for point in curve.keyframe_points:point.interpolation='LINEAR'
def verts(frame):
 sc.frame_set(frame);bpy.context.view_layer.update();obj=head.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return [list(obj.matrix_world@v.co) for v in obj.data.vertices]
frames=[1,5,9,13,17];reference={str(f):verts(f) for f in frames}
moved=max((Vector(a)-Vector(b)).length for a,b in zip(reference['1'],reference['9']))
assert moved>.001,'Real rig motion had no visible geometric effect'
sc.frame_set(9);poses._save(bpy.context,'Rain middle reference')
library=os.path.join(root,'rain-action-only.blend');lib._export_action(lib._active_action(bpy.context,'OBJECT'),library)
objects=set(o.as_pointer() for o in bpy.data.objects);scenes=set(s.as_pointer() for s in bpy.data.scenes)
imported=lib._import_actions(library)
assert len(imported)==1 and imported[0]!=source
assert objects==set(o.as_pointer() for o in bpy.data.objects) and scenes==set(s.as_pointer() for s in bpy.data.scenes)
rig.animation_data.action=imported[0]
errors={str(f):max((Vector(a)-Vector(b)).length for a,b in zip(reference[str(f)],verts(f))) for f in frames}
assert max(errors.values())<1e-6,errors
# Persist the real rig, imported Action, and project-local named pose; reopen without script execution.
project=os.path.join(root,'rain-acceptance.blend');bpy.ops.wm.save_as_mainfile(filepath=project)
reference_path=os.path.join(root,'rain-motion-reference.json')
with open(reference_path,'w') as f:json.dump(reference,f)
code="""import bpy,json
from mathutils import Vector
import fork_pose_library as poses
rig=bpy.data.objects['RIG-rain'];head=bpy.data.objects['GEO-rain-head'];sc=bpy.context.scene
bpy.context.view_layer.objects.active=rig
with open(REFERENCE) as f:ref=json.load(f)
assert rig.animation_data.action.use_fake_user
errors={}
for frame,points in ref.items():
 sc.frame_set(int(frame));bpy.context.view_layer.update();ob=head.evaluated_get(bpy.context.evaluated_depsgraph_get())
 errors[frame]=max((Vector(a)-(ob.matrix_world@v.co)).length for a,v in zip(points,ob.data.vertices))
assert max(errors.values())<1e-6,errors
# Remove the active Action only in this disposable child, then restore the saved pose.
rig.animation_data.action=None
sc.frame_set(1)
if rig.mode!='POSE':bpy.ops.object.mode_set(mode='POSE')
rig.pose.bones['FK-Head'].rotation_euler.z=-.3
poses._apply(bpy.context,'Rain middle reference');bpy.context.view_layer.update()
ob=head.evaluated_get(bpy.context.evaluated_depsgraph_get())
err=max((Vector(a)-(ob.matrix_world@v.co)).length for a,v in zip(ref['9'],ob.data.vertices))
assert err<1e-6,err
print('REAL_RAIN_REOPEN_ACTION_AND_PROJECT_POSE_OK',errors,err,flush=True)
""".replace('REFERENCE',repr(reference_path))
r=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',project,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=90)
with open(os.path.join(root,'reopen.log'),'w') as f:f.write(r.stdout+r.stderr)
assert r.returncode==0,r.stdout+r.stderr
result={'frames':frames,'max_motion_world_units':moved,'library_roundtrip_vertex_errors':errors,'imported_objects':0,'imported_scenes':0,'reopen_child_pass':True}
with open(os.path.join(root,'rain-library-evidence.json'),'w') as f:json.dump(result,f,indent=2)
print('REAL_RAIN_ACTION_ONLY_LIBRARY_ROUNDTRIP_AND_REOPEN_POSE_OK',json.dumps(result),flush=True)
