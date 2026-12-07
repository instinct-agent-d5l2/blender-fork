import bpy,math,tempfile,os,subprocess
import fork_pose_library as p
bpy.ops.object.armature_add();rig=bpy.context.object
bpy.ops.object.mode_set(mode='EDIT');rig.data.edit_bones.remove(rig.data.edit_bones[0])
for name,x in (('Arm.L',1),('Arm.R',-1)):
 b=rig.data.edit_bones.new(name);b.head=(x,0,0);b.tail=(x,0,1)
bpy.ops.object.mode_set(mode='POSE')
left=rig.pose.bones['Arm.L'];right=rig.pose.bones['Arm.R']
for b in rig.data.bones:b.select=True
rig.data.bones.active=rig.data.bones['Arm.L']
left.location=(.2,0,.1);left.rotation_mode='XYZ';left.rotation_euler.z=.4
right.rotation_mode='QUATERNION';right.rotation_quaternion=(1,0,0,0)
bpy.context.view_layer.update()
assert p._save(bpy.context,'Arms')==2
try:p._save(bpy.context,'Arms');raise AssertionError('Unapproved overwrite accepted')
except ValueError:pass
left.location=(.5,0,.1);bpy.context.view_layer.update();row=next(r for r in p._compare(bpy.context,'Arms') if r[0]=='Arm.L');assert abs(row[1]-.3)<.00001
assert p._apply(bpy.context,'Arms')==2;assert abs(left.location.x-.2)<.00001
# Native flipped copy-paste mirrors .L/.R bones.
for b in rig.data.bones:b.select=b.name=='Arm.L'
bpy.ops.fork.pose_mirror();bpy.context.view_layer.update();assert abs(right.location.x+.2)<.00001,(right.location[:],right.rotation_quaternion[:])
# A missing bone rejects whole application before changing any existing bone.
rig.data.bones['Arm.R'].name='Wrong';left.location.x=.8
try:p._apply(bpy.context,'Arms');raise AssertionError('Missing-bone pose accepted')
except ValueError:pass
assert abs(left.location.x-.8)<.00001
# Persistence of project-local pose data, not a process-global dictionary.
path=os.path.join(tempfile.mkdtemp(),'Pose library.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;assert 'Arms' in bpy.context.scene['fork_pose_bank'];assert len(bpy.context.scene['fork_pose_bank']['Arms'])==2"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('PROJECT_POSE_SAVE_COMPARE_APPLY_MIRROR_MISSING_BONE_GUARD_PERSISTENCE_OK',flush=True)
