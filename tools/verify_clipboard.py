"""Native keyframe and strip clipboard acceptance, actual data and pixels."""
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add();ob=bpy.context.object;sc=bpy.context.scene
ob.location.x=1;ob.keyframe_insert('location',frame=1,index=0)
ob.location.x=9;ob.keyframe_insert('location',frame=9,index=0)
a=ob.animation_data.action;curve=a.fcurves[0]
for k in curve.keyframe_points:k.interpolation='LINEAR';k.select_control_point=True
area=bpy.context.window.screen.areas[0];area.type='DOPESHEET_EDITOR'
area.spaces.active.mode='DOPESHEET';sc.frame_set(1)
with bpy.context.temp_override(area=area,region=next(r for r in area.regions if r.type=='WINDOW')):
 assert bpy.ops.action.copy()=={'FINISHED'}
 sc.frame_set(21);assert bpy.ops.action.paste(offset='START',merge='MIX')=={'FINISHED'}
assert {round(k.co.x) for k in curve.keyframe_points}=={1,9,21,29}
sc.frame_set(25);assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-5)<1e-5
area.type='GRAPH_EDITOR'
for k in curve.keyframe_points:k.select_control_point=k.select_left_handle=k.select_right_handle=k.co.x<10
sc.frame_set(1)
with bpy.context.temp_override(area=area,region=next(r for r in area.regions if r.type=='WINDOW')):
 assert bpy.ops.graph.copy()=={'FINISHED'}
 sc.frame_set(41);assert bpy.ops.graph.paste(offset='START',merge='MIX')=={'FINISHED'}
assert {round(k.co.x) for k in curve.keyframe_points}=={1,9,21,29,41,49},[tuple(k.co) for k in curve.keyframe_points]
sc.frame_set(45);assert abs(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).location.x-5)<1e-5
# Native sequencer clipboard copies independently editable timing while retaining shared media identity.
area.type='SEQUENCE_EDITOR';area.spaces.active.view_type='SEQUENCER'
ed=sc.sequence_editor_create()
for old in list(ed.sequences):ed.sequences.remove(old)
strip=ed.sequences.new_effect('Red source',type='COLOR',channel=1,frame_start=1,frame_end=9);strip.color=(1,0,0);strip.select=True;ed.active_strip=strip
sc.frame_set(1)
with bpy.context.temp_override(area=area,region=next(r for r in area.regions if r.type=='WINDOW')):
 assert bpy.ops.sequencer.copy()=={'FINISHED'}
 sc.frame_set(21);assert bpy.ops.sequencer.paste(keep_offset=False)=={'FINISHED'}
assert len(ed.sequences)==2
copy=next(s for s in ed.sequences if s!=strip);assert copy.frame_final_start==21 and copy.frame_final_end==29 and tuple(copy.color)==(1,0,0)
copy.color=(0,1,0);assert tuple(strip.color)==(1,0,0)
# Copying and pasting does not change the original curve or strip bounds.
assert strip.frame_final_start==1 and strip.frame_final_end==9 and curve.evaluate(5)==5
print('NATIVE_DOPESHEET_GRAPH_KEYFRAME_SEQUENCE_CLIPBOARD_TIMING_EVALUATED_VALUES_SOURCE_PRESERVED_OK',flush=True)
