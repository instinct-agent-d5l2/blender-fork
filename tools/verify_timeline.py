import bpy
import fork_timeline
sc=bpy.context.scene
sc.frame_set(17)
ob=bpy.context.object
selection=[o.as_pointer() for o in bpy.context.selected_objects]
area=next(a for a in bpy.context.window.screen.areas if a.type in {'DOPESHEET_EDITOR','SEQUENCE_EDITOR','GRAPH_EDITOR','NLA_EDITOR'})
# Seed a real animation-editor filter even if startup uses the Sequencer.
area.type='DOPESHEET_EDITOR'
area.spaces.active.dopesheet.show_only_selected=False
for editor in ('GRAPH','NLA','SEQUENCER','TIMELINE','DOPESHEET'):
    with bpy.context.temp_override(area=area):
        assert bpy.ops.fork.timeline_editor(editor=editor)=={'FINISHED'}
    assert sc==bpy.context.scene and sc.frame_current==17
    assert ob==bpy.context.object
    assert selection==[o.as_pointer() for o in bpy.context.selected_objects]
    expected={'GRAPH':'GRAPH_EDITOR','NLA':'NLA_EDITOR','SEQUENCER':'SEQUENCE_EDITOR','TIMELINE':'DOPESHEET_EDITOR','DOPESHEET':'DOPESHEET_EDITOR'}[editor]
    assert area.type==expected
    if hasattr(area.spaces.active,'dopesheet'):
        assert area.spaces.active.dopesheet.show_only_selected==False
    if editor in {'TIMELINE','DOPESHEET'}:assert area.spaces.active.mode==editor
print('TIMELINE_NATIVE_EDITORS_FRAME_SELECTION_SCENE_PRESERVED',flush=True)
