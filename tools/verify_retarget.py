"""Explicit retarget bake, source-state preservation, unsafe-source refusal and fresh-process persistence.
Run on Blender 4.2.23 with NLA bake support.
"""
import bpy,math,tempfile,os,sys,traceback
from mathutils import Vector
import fork_retarget as r

def _report_unhandled(exc_type, exc_value, tb):
    traceback.print_exception(exc_type, exc_value, tb)
    print('RESULT passes=0 fails=1', flush=True)

sys.excepthook = _report_unhandled
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def rig(name,length):
 arm=bpy.data.armatures.new(name);ob=bpy.data.objects.new(name,arm);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT');root=arm.edit_bones.new(name+'Root');root.head=(0,0,0);root.tail=(0,0,1)
 bone=arm.edit_bones.new(name+'Arm');bone.head=(0,0,1);bone.tail=(0,length,1);bone.parent=root
 bpy.ops.object.mode_set(mode='OBJECT');return ob
source=rig('Source',1);target=rig('Target',2)
for b in source.pose.bones:b.rotation_mode='XYZ'
for frame,angle,x in [(1,0,0),(5,.5,1),(9,1,2)]:
 source.pose.bones['SourceArm'].rotation_euler.x=angle;source.pose.bones['SourceArm'].keyframe_insert('rotation_euler',frame=frame)
 source.pose.bones['SourceRoot'].location.x=x;source.pose.bones['SourceRoot'].keyframe_insert('location',frame=frame)
pairs=[('SourceRoot','TargetRoot'),('SourceArm','TargetArm')];sc=bpy.context.scene;sc.frame_set(5);action=source.animation_data.action
expected={}
for frame in (1,5,9):
 sc.frame_set(frame);bpy.context.view_layer.update();e=source.evaluated_get(bpy.context.evaluated_depsgraph_get());expected[frame]=[(e.matrix_world@e.pose.bones[a].matrix).to_quaternion().copy() for a,b in pairs]
sc.frame_set(5);target.rotation_euler.z=.3
for ob in sc.objects:ob.select_set(False)
target.select_set(True);bpy.context.view_layer.objects.active=target
baked=r._bake(bpy.context,source,target,pairs,1,9,True)
assert target.mode=='OBJECT' and sc.frame_current==5 and source.animation_data.action==action
assert not any(b.constraints for b in target.pose.bones) and len(baked.fcurves)>0
for frame in (1,5,9):
 sc.frame_set(frame);bpy.context.view_layer.update();e=target.evaluated_get(bpy.context.evaluated_depsgraph_get())
 for (a,b),q in zip(pairs,expected[frame]):assert abs((e.matrix_world@e.pose.bones[b].matrix).to_quaternion().rotation_difference(q).angle)<.001
 assert abs((e.matrix_world@e.pose.bones['TargetRoot'].head).x-(frame-1)/4)<.001
assert abs(target.data.bones['TargetArm'].length-2)<1e-6
before=len(bpy.data.actions)
try:r._bake(bpy.context,source,target,pairs,1,9);assert False
except ValueError:pass
assert len(bpy.data.actions)==before and target.animation_data.action==baked
# An armature datablock can exist in bpy.data.objects without belonging to the
# active view layer. Refuse it before constraints/actions are created.
unlinked_data=bpy.data.armatures.new('Unlinked source data')
unlinked_source=bpy.data.objects.new('Unlinked source',unlinked_data)
try:r._bake(bpy.context,unlinked_source,target,pairs,1,9);assert False
except ValueError as error:assert 'current view layer' in str(error)
assert target.animation_data.action==baked and not any(b.constraints for b in target.pose.bones)
bpy.data.objects.remove(unlinked_source,do_unlink=True);bpy.data.armatures.remove(unlinked_data)
path=os.path.join(tempfile.mkdtemp(),'mapping.csv')
with open(path,'w') as f:f.write('source,target\nSourceArm,Missing\n')
try:r._map(path,source,target);assert False
except ValueError:pass
print('EXPLICIT_DIFFERENT_LENGTH_RIG_WORLD_ROTATION_ROOT_LOCATION_BAKE_SOURCE_PRESERVED_GUARDS_OK',flush=True)
# Persistence: baked target works without temporary constraints after file reopen.
import subprocess
out=os.path.join(os.path.dirname(path),'Retarget.blend');bpy.ops.wm.save_as_mainfile(filepath=out)
code="import bpy;s=bpy.context.scene;s.frame_set(9);t=bpy.data.objects['Target'];q=bpy.data.objects['Source'];assert not any(b.constraints for b in t.pose.bones);a=(t.matrix_world@t.pose.bones['TargetArm'].matrix).to_quaternion();b=(q.matrix_world@q.pose.bones['SourceArm'].matrix).to_quaternion();assert abs(a.rotation_difference(b).angle)<.001"
p=subprocess.run([bpy.app.binary_path,'-b',out,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert p.returncode==0,p.stdout+p.stderr
print('EXPLICIT_RETARGET_REOPEN_BAKED_WORLD_ROTATION_OK',flush=True)
print('RESULT passes=1 fails=0',flush=True)
