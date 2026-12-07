bl_info = {
    "name": "Blender Fork UI (Animation + Cinematics)",
    "author": "Instinct",
    "version": (0, 1, 0),
    "blender": (4, 2, 0),
    "location": "Top bar",
    "description": "Simplified header: Save with state, Play, Stop. Route-A Python layer.",
    "category": "Interface",
}

import bpy
from bpy.app.handlers import persistent

# ---- save state tracking ------------------------------------------------
_STATE = {"dirty": False, "saving": False, "failed": False}

@persistent
def _mark_dirty(dummy):
    if not _STATE["saving"]:
        _STATE["dirty"] = True

@persistent
def _save_post(dummy):
    _STATE["dirty"] = False
    _STATE["saving"] = False

@persistent
def _load_post(dummy):
    _STATE["dirty"] = False
    _STATE["saving"] = False
    _STATE["failed"] = False

class FORKUI_OT_save(bpy.types.Operator):
    bl_idname = "forkui.save"
    bl_label = "Save"
    def execute(self, context):
        _STATE["saving"] = True
        _STATE["failed"] = False
        try:
            if bpy.data.filepath:
                bpy.ops.wm.save_mainfile()
            else:
                bpy.ops.wm.save_mainfile('INVOKE_DEFAULT')
            _STATE["dirty"] = False
        except Exception:
            _STATE["failed"] = True
        finally:
            _STATE["saving"] = False
        return {'FINISHED'}

class FORKUI_OT_play(bpy.types.Operator):
    bl_idname = "forkui.play"
    bl_label = "Play"
    def execute(self, context):
        if not context.screen.is_animation_playing:
            bpy.ops.screen.animation_play()
        return {'FINISHED'}

class FORKUI_OT_stop(bpy.types.Operator):
    bl_idname = "forkui.stop"
    bl_label = "Stop"
    def execute(self, context):
        if context.screen.is_animation_playing:
            bpy.ops.screen.animation_play()
        return {'FINISHED'}

def _topbar_draw(self, context):
    if context.region.alignment != 'RIGHT':
        return
    layout = self.layout
    row = layout.row(align=True)
    if _STATE["failed"]:
        row.alert = True
        row.operator("forkui.save", text="SAVE FAILED", icon='ERROR')
    elif _STATE["saving"]:
        row.operator("forkui.save", text="SAVING...", icon='FILE_TICK')
    elif _STATE["dirty"]:
        row.alert = True
        row.operator("forkui.save", text="SAVE *", icon='FILE_TICK')
    else:
        row.operator("forkui.save", text="SAVE", icon='FILE_TICK')
    row = layout.row(align=True)
    row.operator("forkui.play", text="", icon='PLAY')
    row.operator("forkui.stop", text="", icon='PAUSE')

_classes = (FORKUI_OT_save, FORKUI_OT_play, FORKUI_OT_stop)

def register():
    for c in _classes:
        bpy.utils.register_class(c)
    bpy.types.TOPBAR_HT_upper_bar.append(_topbar_draw)
    for h, fn in ((bpy.app.handlers.depsgraph_update_post, _mark_dirty),
                  (bpy.app.handlers.save_post, _save_post),
                  (bpy.app.handlers.load_post, _load_post)):
        if fn not in h:
            h.append(fn)

def unregister():
    bpy.types.TOPBAR_HT_upper_bar.remove(_topbar_draw)
    for h, fn in ((bpy.app.handlers.depsgraph_update_post, _mark_dirty),
                  (bpy.app.handlers.save_post, _save_post),
                  (bpy.app.handlers.load_post, _load_post)):
        if fn in h:
            h.remove(fn)
    for c in reversed(_classes):
        bpy.utils.unregister_class(c)
