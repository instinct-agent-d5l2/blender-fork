import bpy,tempfile,os,subprocess
import fork_foot_lock as l
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
arm=bpy.data.armatures.new('Contact rig');rig=bpy.data.objects.new('Contact rig',arm);bpy.context.scene.collection.objects.link(rig);rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
root=arm.edit_bones.new('Root');root.head=(0,0,0);root.tail=(0,0,1)
foot=arm.edit_bones.new('Foot control');foot.head=(0,0,1);foot.tail=(0,1,1);foot.parent=root
hand=arm.edit_bones.new('Other motion');hand.head=(0,0,2);hand.tail=(0,1,2)
bpy.ops.object.mode_set(mode='POSE');rig.location=(2,3,0);rig.rotation_euler.z=.3
for frame,x in [(1,0),(5,1),(9,2)]:
 rig.pose.bones['Root'].location.x=x;rig.pose.bones['Root'].keyframe_insert('location',frame=frame)
 rig.pose.bones['Other motion'].location.y=x;rig.pose.bones['Other motion'].keyframe_insert('location',frame=frame)
source=rig.animation_data.action;source_keys=[tuple(k.co) for f in source.fcurves for k in f.keyframe_points]
sc=bpy.context.scene;sc.frame_set(1);bpy.context.view_layer.update();e=rig.evaluated_get(bpy.context.evaluated_depsgraph_get());position=e.matrix_world@e.pose.bones['Foot control'].head
expected={}
for frame in (1,5,9):
 sc.frame_set(frame);bpy.context.view_layer.update();e=rig.evaluated_get(bpy.context.evaluated_depsgraph_get());expected[frame]=(e.matrix_world@e.pose.bones['Other motion'].head).copy()
for b in arm.bones:b.select=False
arm.bones['Foot control'].select=True;arm.bones.active=arm.bones['Foot control'];sc.frame_set(5)
# A custom pose property would be dropped by native transform-only bake: refuse it.
custom=source.fcurves.new(rig.pose.bones['Root'].path_from_id()+ '["custom"]');custom.keyframe_points.insert(1,3)
before_actions=len(bpy.data.actions);before_objects=len(bpy.data.objects)
try:l._lock(bpy.context,1,9);assert False
except ValueError:pass
assert rig.animation_data.action==source and len(bpy.data.actions)==before_actions and len(bpy.data.objects)==before_objects
source.fcurves.remove(custom)
count=len(bpy.data.objects);baked=l._lock(bpy.context,1,9)
assert baked!=source and source.use_fake_user and len(bpy.data.objects)==count and sc.frame_current==5 and rig.mode=='POSE'
assert [tuple(k.co) for f in source.fcurves for k in f.keyframe_points]==source_keys and not any(b.constraints for b in rig.pose.bones)
for frame in (1,5,9):
 sc.frame_set(frame);bpy.context.view_layer.update();e=rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
 assert ((e.matrix_world@e.pose.bones['Foot control'].head)-position).length<.0001
 assert ((e.matrix_world@e.pose.bones['Other motion'].head)-expected[frame]).length<.0001
path=os.path.join(tempfile.mkdtemp(),'Locked.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;s=bpy.context.scene;r=bpy.data.objects['Contact rig'];v=[];[(s.frame_set(f),bpy.context.view_layer.update(),v.append((r.matrix_world@r.pose.bones['Foot control'].head).copy())) for f in (1,5,9)];assert (v[2]-v[0]).length<.0001;assert not any(b.constraints for b in r.pose.bones)"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('EXPLICIT_BONE_CONTACT_WORLD_POSITION_LOCK_OTHER_MOTION_SOURCE_KEYS_PRESERVED_CLEANUP_REOPEN_OK',flush=True)
