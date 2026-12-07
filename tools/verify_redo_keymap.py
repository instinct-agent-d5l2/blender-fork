"""Verify actual shipped default keymap data, retaining legacy Redo and catalog precedence.
Native keyboard UI trace separately proves move -> Ctrl+Z -> Ctrl+Y at X=1/0/1.
"""
import bpy,os,importlib.util
path=os.path.join(bpy.utils.system_resource('SCRIPTS'),'presets','keyconfig','keymap_data','blender_default.py')
spec=importlib.util.spec_from_file_location('fork_keymap_probe',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
name,options,data=m.km_screen(m.Params());items=data['items']
def key(op,kind,shift=False):
 return [(i,event) for i,(identifier,event,props) in enumerate(items) if identifier==op and event.get('type')==kind and event.get('ctrl') and bool(event.get('shift'))==shift]
assert key('ed.undo','Z') and key('ed.redo','Y') and key('ed.redo','Z',True)
assert key('asset.catalog_redo','Y')[0][0]<key('ed.redo','Y')[0][0]
assert key('asset.catalog_undo','Z')[0][0]<key('ed.undo','Z')[0][0]
assert len(key('ed.redo','Y'))==1
print('SHIPPED_CTRL_Z_UNDO_CTRL_Y_REDO_LEGACY_REDO_CATALOG_PRIORITY_KEYMAP_OK',flush=True)
# Run the mapped operator pair against actual undo state, not only declarations.
bpy.context.preferences.edit.use_global_undo=True
bpy.ops.mesh.primitive_cube_add();bpy.context.object.name='ShortcutUndoProbe'
bpy.ops.ed.undo_push(message='Shortcut before')
bpy.context.object.location.x=1;bpy.ops.ed.undo_push(message='Shortcut after')
assert bpy.ops.ed.undo()=={'FINISHED'} and bpy.data.objects['ShortcutUndoProbe'].location.x==0
assert bpy.ops.ed.redo()=={'FINISHED'} and bpy.data.objects['ShortcutUndoProbe'].location.x==1
print('ACTUAL_OBJECT_EDIT_UNDO_REDO_VALUES_1_0_1_OK',flush=True)
