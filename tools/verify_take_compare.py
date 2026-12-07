import bpy,math
import fork_take_compare as c
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.object.armature_add();rig=bpy.context.object;p=rig.pose.bones[0];p.rotation_mode='XYZ'
for frame,x in [(1,0),(9,8)]:p.location.x=x;p.keyframe_insert('location',frame=frame)
a=rig.animation_data.action;a.name='Take A'
for f in a.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
b=a.copy();b.name='Take B';curve=b.fcurves.find(p.path_from_id('location'),index=0)
for k in curve.keyframe_points:k.co.y+=2
curve.update();sc=bpy.context.scene;sc.frame_set(5,subframe=.25);bpy.context.view_layer.update()
rig.animation_data.action_influence=.6;rig.animation_data.action_blend_type='ADD'
sc.frame_set(5,subframe=.25);bpy.context.view_layer.update()
source=rig.animation_data.action;matrix=p.matrix_basis.copy();fake=(a.use_fake_user,b.use_fake_user);before=len(bpy.data.actions)
rows=c._compare(bpy.context,a,b,1,9,4)
assert len(rows)==3 and all(abs(r[2]-2)<1e-5 and abs(r[3])<.01 and abs(r[4])<1e-5 for r in rows),rows
assert rig.animation_data.action==source and sc.frame_current==5 and abs(sc.frame_subframe-.25)<1e-5 and p.matrix_basis==matrix
assert abs(rig.animation_data.action_influence-.6)<1e-5 and rig.animation_data.action_blend_type=='ADD'
assert (a.use_fake_user,b.use_fake_user)==fake and len(bpy.data.actions)==before
# Reject unsupported curves before touching the active Action/frame/pose.
f=b.fcurves.new('location',index=0);f.keyframe_points.insert(1,3)
try:c._compare(bpy.context,a,b,1,9,1);assert False
except ValueError:pass
assert rig.animation_data.action==source and p.matrix_basis==matrix and sc.frame_current==5
b.fcurves.remove(f)
# Same baseline for unkeyed channels across takes, and no initial animation data leakage.
rig.animation_data.action=None;rig.animation_data_clear();p.location=(3,4,5);baseline=p.matrix_basis.copy()
rows=c._compare(bpy.context,a,b,1,9,4)
assert rig.animation_data is None and p.matrix_basis==baseline
print('NUMERICAL_TWO_TAKE_WORLD_TRANSFORM_DELTAS_ACTION_FRAME_POSE_FAKEUSER_RESTORED_GUARDS_OK',flush=True)
