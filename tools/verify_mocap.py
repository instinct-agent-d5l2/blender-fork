"""Real BVH source -> animated armature -> exported BVH -> reimport motion."""
import bpy,os,tempfile,math
bpy.ops.preferences.addon_enable(module='io_anim_bvh')
root=tempfile.mkdtemp(prefix='bvh-motion-');path=os.path.join(root,'known-motion.bvh')
with open(path,'w') as f:f.write('''HIERARCHY
ROOT Hips
{
 OFFSET 0 0 0
 CHANNELS 6 Xposition Yposition Zposition Zrotation Xrotation Yrotation
 JOINT Arm
 {
  OFFSET 0 0 1
  CHANNELS 3 Zrotation Xrotation Yrotation
  End Site
  {
   OFFSET 0 0 1
  }
 }
}
MOTION
Frames: 3
Frame Time: 0.0416666666667
0 0 0 0 0 0 0 0 0
0.5 0 0 0 0 0 0 45 0
1 0 0 0 0 0 0 90 0
''')
assert bpy.ops.import_anim.bvh(filepath=path,target='ARMATURE',frame_start=1,use_fps_scale=False,axis_forward='Y',axis_up='Z')=={'FINISHED'}
rig=bpy.context.object;assert rig.type=='ARMATURE' and rig.animation_data.action
sc=bpy.context.scene;points=[];tips=[]
for frame in (1,2,3):
 sc.frame_set(frame);bpy.context.view_layer.update();e=rig.evaluated_get(bpy.context.evaluated_depsgraph_get());points.append((e.matrix_world@e.pose.bones['Hips'].head).copy());tips.append((e.matrix_world@e.pose.bones['Arm'].tail).copy())
assert abs((points[2]-points[0]).length-1)<1e-4
assert (tips[2]-tips[0]).length>1
output=os.path.join(root,'roundtrip.bvh')
assert bpy.ops.export_anim.bvh(filepath=output,check_existing=False,frame_start=1,frame_end=3,rotate_mode='XYZ',root_transform_only=False)=={'FINISHED'}
assert os.path.getsize(output)>200
assert bpy.ops.import_anim.bvh(filepath=output,target='ARMATURE',frame_start=1,use_fps_scale=False,axis_forward='Y',axis_up='Z')=={'FINISHED'}
copy=bpy.context.object;assert copy!=rig
for frame,head,tail in zip((1,2,3),points,tips):
 sc.frame_set(frame);bpy.context.view_layer.update();e=copy.evaluated_get(bpy.context.evaluated_depsgraph_get())
 assert (e.matrix_world@e.pose.bones['Hips'].head-head).length<.001
 assert (e.matrix_world@e.pose.bones['Arm'].tail-tail).length<.001
print('BVH_ACTUAL_IMPORT_ROOT_TRANSLATION_JOINT_ROTATION_EXPORT_REIMPORT_MOTION_OK',flush=True)
