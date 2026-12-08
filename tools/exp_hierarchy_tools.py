import bpy
import traceback
from bpy.props import IntProperty


def log(*parts):
    print("EXP_", *parts, flush=True)


def trace():
    for line in traceback.format_exc().splitlines():
        log(line)


def draw_collection(layout, collection, seen, depth=0):
    if len(seen) >= 60:
        return
    row = layout.row(align=True)
    row.label(text=("  " * depth) + collection.name,
              icon="OUTLINER_COLLECTION")
    for ob in sorted(collection.objects, key=lambda x: x.name.casefold()):
        if ob.name not in bpy.context.scene.objects:
            continue
        pointer = ob.as_pointer()
        if pointer in seen or len(seen) >= 60:
            continue
        seen.add(pointer)
        row = layout.row(align=True)
        row.label(text=("  " * (depth + 1)) + ob.name,
                  icon="OBJECT_DATA")
    for child in sorted(collection.children,
                        key=lambda x: x.name.casefold()):
        draw_collection(layout, child, seen, depth + 1)


class EXP_PT_hierarchy(bpy.types.Panel):
    bl_label = "Hierarchy"
    bl_idname = "EXP_PT_HIERARCHY"
    bl_space_type = "VIEW_3D"
    bl_region_type = "TOOLS"
    bl_context = "objectmode"


    def draw(self, context):
        layout = self.layout
        scene = context.scene
        layout.label(text="Scene Objects", icon="OUTLINER")
        layout.template_list(
            "UI_UL_list",
            "EXP_SCENE_OBJECTS",
            scene,
            "objects",
            scene,
            "exp_active_object_index",
            rows=6,
        )
        layout.separator()
        layout.label(text="Collection Tree",
                     icon="OUTLINER_COLLECTION")
        seen = set()
        draw_collection(layout, scene.collection, seen)
        if len(seen) >= 60:
            layout.label(text="List limited to 60 objects")
def inspect_regions():
    try:
        for window in bpy.context.window_manager.windows:
            log("WINDOW", window.workspace.name)
            for area in window.screen.areas:
                if area.type != "VIEW_3D":
                    continue
                log("VIEW3D_AREA", area.width, area.height)
                for region in area.regions:
                    log("REGION", region.type,
                        region.width, region.height)
                    if region.type == "TOOLS":
                        try:
                            region.width = 220
                            log("WIDTH_SET", region.width)
                        except Exception as exc:
                            log("WIDTH_SET_FAILED", repr(exc))
    except Exception as exc:
        log("INSPECT_FAILED", repr(exc))
        trace()


def shutdown():
    log("SHUTDOWN_BEGIN")
    try:
        bpy.ops.wm.quit_blender()
    except Exception as exc:
        log("QUIT_FAILED", repr(exc))
        trace()
    return None


log("BLENDER_VERSION", bpy.app.version_string)
log("BACKGROUND", bpy.app.background)


try:
    bpy.types.Scene.exp_active_object_index = IntProperty(
        name="Active hierarchy row", default=0, min=0
    )
    bpy.utils.register_class(EXP_PT_hierarchy)
    log("PANEL_REGISTERED", "Hierarchy")
except Exception as exc:
    log("PANEL_REGISTER_FAILED", repr(exc))
    trace()


inspect_regions()
log("WAITING_FOR_GUI_CAPTURE", 25)
bpy.app.timers.register(shutdown, first_interval=25.0)
