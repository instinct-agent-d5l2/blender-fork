"""Evaluate native curve/NLA editing and bake results, not just operator presence."""
import bpy,math
sc=bpy.context.scene
ob=bpy.data.objects.new('Curve target',None);sc.collection.objects.link(ob)
for o in sc.objects:o.select_set(False)
ob.select_set(True);bpy.context.view_layer.objects.active=ob
ob.location.x=0;ob.keyframe_insert(data_path='location',frame=1)
ob.location.x=10;ob.keyframe_insert(data_path='location',frame=11)
a=ob.animation_data.action
curve=a.fcurves.find('location',index=0)
for key in curve.keyframe_points:key.interpolation='LINEAR'
assert abs(curve.evaluate(6)-5)<1e-5
# Actual interpolation/easing result differs from linear as expected.
curve.keyframe_points[0].interpolation='QUAD';curve.keyframe_points[0].easing='EASE_IN'
assert abs(curve.evaluate(6)-2.5)<1e-4
curve.keyframe_points[0].interpolation='LINEAR'
mod=curve.modifiers.new('CYCLES');mod.mode_after='REPEAT_OFFSET'
assert abs(curve.evaluate(21)-20)<1e-4
curve.modifiers.remove(mod)
# Two non-destructive NLA action layers actually add to the transform.
ob.animation_data.action=None
track=ob.animation_data.nla_tracks.new();track.name='Primary motion';strip=track.strips.new('Move',1,a)
strip.extrapolation='NOTHING';strip.blend_type='REPLACE'
add=bpy.data.actions.new('Add two');f=add.fcurves.new('location',index=0);f.keyframe_points.insert(1,2);f.keyframe_points.insert(11,2)
t=ob.animation_data.nla_tracks.new();t.name='Additive layer';st=t.strips.new('Offset',1,add);st.blend_type='ADD';st.extrapolation='NOTHING'
sc.frame_set(6);bpy.context.view_layer.update()
assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-7)<1e-4
# Muting a layer changes the actual evaluated value, not only metadata.
t.mute=True;sc.frame_set(6);bpy.context.view_layer.update();assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-5)<1e-4
# Clip retiming and reverse use the same native Action, without duplicating it.
strip.scale=2
sc.frame_set(11);bpy.context.view_layer.update();assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-5)<1e-4
strip.use_reverse=True
sc.frame_set(6);bpy.context.view_layer.update();assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-7.5)<1e-4
# Bake evaluated NLA into a separate action, retaining source strip data.
original=a
samples={}
for frame in (1,6,11):
 sc.frame_set(frame);samples[frame]=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation.x
bpy.ops.nla.bake(frame_start=1,frame_end=11,step=1,only_selected=True,visual_keying=True,clear_constraints=False,clear_parents=False,use_current_action=False,clean_curves=False,bake_types={'OBJECT'})
baked=ob.animation_data.action
assert baked is not None and baked!=original and strip.action==original
# Native bake can keep NLA active; isolate baked output for the acceptance read.
ob.animation_data.use_nla=False
for frame,expected in samples.items():
 sc.frame_set(frame);bpy.context.view_layer.update();assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation.x-expected)<1e-4
print('NATIVE_CURVE_EASING_CYCLE_NLA_BLEND_MUTE_RETIME_REVERSE_AND_BAKE_OK',flush=True)
