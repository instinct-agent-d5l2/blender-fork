import bpy,tempfile,os,subprocess
sc=bpy.context.scene
ob=bpy.data.objects.new('Bake probe',None);sc.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob
for item in list(bpy.context.selected_objects):item.select_set(False)
ob.select_set(True)
for f,x in ((1,0),(9,4)):
 ob.location.x=x;ob.keyframe_insert('location',frame=f,index=0)
source=ob.animation_data.action;source.name='Retained bake source'
keys=[tuple(k.co) for fc in source.fcurves for k in fc.keyframe_points]
sc.frame_set(4,subframe=.5);camera=sc.camera
assert bpy.ops.fork.bake_motion(start=1,end=9,step=1)=={'FINISHED'}
assert ob.animation_data.action!=source and source.use_fake_user
assert keys==[tuple(k.co) for fc in source.fcurves for k in fc.keyframe_points]
assert sc.frame_current==4 and sc.frame_subframe==.5 and sc.camera==camera
for frame in (1,5,9):
 sc.frame_set(frame);assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-source.fcurves[0].evaluate(frame))<1e-5
path=os.path.join(tempfile.mkdtemp(),'Source retained.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;a=bpy.data.actions.get('Retained bake source');assert a and a.use_fake_user;assert len(a.fcurves[0].keyframe_points)==2;assert bpy.context.object.animation_data.action!=a"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
print('NATIVE_BAKE_SOURCE_ACTION_RETAINED_KEYS_EVALUATED_MOTION_TIME_CAMERA_REOPEN_OK',flush=True)
# Pose-mode baking must retain the original bone Action too.
bpy.ops.object.armature_add();rig=bpy.context.object
bpy.ops.object.mode_set(mode='POSE');bone=rig.pose.bones[0]
rig.data.bones.active=rig.data.bones[0];rig.data.bones[0].select=True
for f,x in ((1,0),(9,2)):
 bone.location.x=x;bone.keyframe_insert('location',frame=f,index=0)
a=rig.animation_data.action;points=[tuple(k.co) for fc in a.fcurves for k in fc.keyframe_points]
sc.frame_set(3,subframe=.75)
assert bpy.ops.fork.bake_motion(start=1,end=9,step=1)=={'FINISHED'}
assert a.use_fake_user and rig.animation_data.action!=a
assert points==[tuple(k.co) for fc in a.fcurves for k in fc.keyframe_points]
assert sc.frame_current==3 and sc.frame_subframe==.75
print('NATIVE_POSE_BAKE_RETAINS_SOURCE_AND_EXACT_SAMPLE_TIME_OK',flush=True)
