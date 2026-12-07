import bpy
import fork_features as f
sc=bpy.context.scene;ob=bpy.context.object
ob.location.x=0;ob.keyframe_insert('location',frame=1,index=0);ob.location.x=10;ob.keyframe_insert('location',frame=11,index=0)
for fc in ob.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
sc.frame_set(3,subframe=.5);camera=sc.camera
f._sample_motion(bpy.context,1,9,0,.1,.1,.1)
assert sc.frame_current==3 and sc.frame_subframe==.5 and sc.camera==camera
assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-2.5)<1e-5
# Render failure must not strand another camera or lose fractional time.
other=bpy.data.objects.new('Marker camera',bpy.data.cameras.new('Marker camera'));sc.collection.objects.link(other)
m=sc.timeline_markers.new('Thumbnail restore',frame=1);m.camera=other
sc.frame_set(3,subframe=.5);sc.camera=camera
old=(sc.frame_current,sc.frame_subframe,sc.camera,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath)
g=type(bpy.ops.render.render).__call__.__globals__;call=g['_op_call']
def fail(name,*args,**kwargs):
 if name=='render.render':raise RuntimeError('Controlled render failure')
 return call(name,*args,**kwargs)
g['_op_call']=fail
try:
 try:bpy.ops.fork.shot_thumbnail(marker=m.name)
 except RuntimeError as e:assert 'Controlled render failure' in str(e)
finally:g['_op_call']=call
assert old==(sc.frame_current,sc.frame_subframe,sc.camera,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath)
print('DIAGNOSTICS_AND_THUMBNAIL_FAILURE_RESTORE_FRACTIONAL_TIME_CAMERA_EVALUATION_OK',flush=True)
