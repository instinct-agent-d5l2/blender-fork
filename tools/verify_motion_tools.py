"""Actual motion path positions, deterministic procedural modifier, curve decimation."""
import bpy,math
sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=11
bpy.ops.object.armature_add();rig=bpy.context.object
bpy.ops.object.mode_set(mode='POSE');bone=rig.pose.bones[0]
rig.data.bones.active=rig.data.bones[0];rig.data.bones[0].select=True
bone.location=(0,0,0);bone.keyframe_insert(data_path='location',frame=1)
bone.location=(2,0,0);bone.keyframe_insert(data_path='location',frame=11)
for f in rig.animation_data.action.fcurves:
 for key in f.keyframe_points:key.interpolation='LINEAR'
assert bpy.ops.pose.paths_calculate(display_type='RANGE',range='SCENE',bake_location='HEADS')=={'FINISHED'}
path=bone.motion_path;assert path and len(path.points)>=10,(path,len(path.points) if path else 0)
assert abs(path.points[0].co.x)<1e-4 and abs(path.points[5].co.x-1)<1e-4,[(x.co[:]) for x in path.points]
assert bpy.ops.pose.paths_clear(only_selected=True)=={'FINISHED'};assert bone.motion_path is None
bpy.ops.object.mode_set(mode='OBJECT')
# Deterministic procedural generator actually changes evaluated object motion.
ob=bpy.data.objects.new('Procedural target',None);sc.collection.objects.link(ob)
for o in sc.objects:o.select_set(False)
ob.select_set(True);bpy.context.view_layer.objects.active=ob
ob.keyframe_insert(data_path='location',frame=1)
f=ob.animation_data.action.fcurves.find('location',index=0)
g=f.modifiers.new('GENERATOR');g.mode='POLYNOMIAL';g.poly_order=1;g.coefficients=(1,2)
sc.frame_set(4);bpy.context.view_layer.update();assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-9)<1e-4
f.modifiers.remove(g)
# Native Graph Editor decimation removes redundant linear keys while preserving samples.
f.keyframe_points.clear()
for frame in range(1,12):
 k=f.keyframe_points.insert(frame,float(frame));k.interpolation='BEZIER';k.handle_left_type='VECTOR';k.handle_right_type='VECTOR'
f.update();before=[f.evaluate(t) for t in (1,3.5,6,8.5,11)]
a=next(a for a in bpy.context.window.screen.areas if a.type in {'DOPESHEET_EDITOR','GRAPH_EDITOR','SEQUENCE_EDITOR','NLA_EDITOR'});a.type='GRAPH_EDITOR';a.spaces.active.dopesheet.show_only_selected=False
for c in ob.animation_data.action.fcurves:
 c.select=c==f
 for k in c.keyframe_points:k.select_control_point=c==f
oldlen=len(f.keyframe_points)
with bpy.context.temp_override(area=a,region=next(r for r in a.regions if r.type=='WINDOW')):
 assert bpy.ops.graph.decimate(mode='ERROR',remove_error_margin=.0001)=={'FINISHED'}
assert len(f.keyframe_points)<oldlen,(len(f.keyframe_points),oldlen)
after=[f.evaluate(t) for t in (1,3.5,6,8.5,11)];assert max(abs(x-y) for x,y in zip(before,after))<.0001,(before,after)
print('MOTION_PATH_REAL_BONE_POSITIONS_PROCEDURAL_EVALUATION_CURVE_DECIMATION_OK',flush=True)
