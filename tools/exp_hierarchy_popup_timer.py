import bpy
import traceback
from bpy.props import StringProperty


def log(*parts):
    print("EXP_", *parts, flush=True)


def trace():
    for line in traceback.format_exc().splitlines():
        log(line)


def draw_tree(layout, collection, scene, seen, depth=0):
    col = layout.column(align=True)
    col.label(text=("    " * depth) + collection.name,
              icon="OUTLINER_COLLECTION")
    for ob in sorted(collection.objects, key=lambda x: x.name.casefold()):
        if ob.name not in scene.objects:
            continue
        if ob.as_pointer() in seen:
            continue
        seen.add(ob.as_pointer())
        row = col.row(align=True)
        op = row.operator(
            "exp.select_hierarchy_object",
            text=ob.name,
            icon="OBJECT_DATA",
            emboss=False,
        )
        op.name = ob.name


    for child in sorted(collection.children,
                        key=lambda x: x.name.casefold()):
        draw_tree(layout, child, scene, seen, depth + 1)


class EXP_OT_select_object(bpy.types.Operator):
    bl_idname = "exp.select_hierarchy_object"
    bl_label = "Select Hierarchy Object"
    bl_options = {"INTERNAL"}
    name: StringProperty()
    def execute(self, context):
        ob = context.view_layer.objects.get(self.name)
        if ob is None:
            self.report({"WARNING"}, "Object not in view layer")
            return {"CANCELLED"}
        if ob.hide_get() or ob.hide_select:
            self.report({"WARNING"}, "Object is hidden or locked")
            return {"CANCELLED"}
        if context.object and context.object.mode != "OBJECT":
            self.report({"WARNING"}, "Return to Object Mode")
            return {"CANCELLED"}
        for current in context.selected_objects:
            current.select_set(False)
        ob.select_set(True)
        context.view_layer.objects.active = ob
        return {"FINISHED"}
class EXP_OT_hierarchy_popup(bpy.types.Operator):
    bl_idname = "exp.hierarchy_popup"
    bl_label = "Scene Hierarchy"
    bl_options = {"INTERNAL"}


    def invoke(self, context, event):
        return context.window_manager.invoke_popup(self, width=420)


    def draw(self, context):
        scene = context.scene
        layout = self.layout
        layout.label(text=scene.name, icon="SCENE_DATA")
        layout.separator()
        seen = set()
        draw_tree(layout, scene.collection, scene, seen)
        layout.separator()
        layout.label(text=f"{len(seen)} objects listed")
def trigger_popup():
    log("TIMER_POPUP_BEGIN")
    try:
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type != "VIEW_3D":
                    continue
                region = next(
                    (r for r in area.regions if r.type == "WINDOW"),
                    None
                )
                if region is None:
                    continue
                with bpy.context.temp_override(
                    window=window, area=area, region=region
                ):
                    result = bpy.ops.exp.hierarchy_popup(
                        "INVOKE_DEFAULT"
                    )
                log("POPUP_INVOKE_RESULT", result)
                return None
    except Exception as exc:
        log("POPUP_INVOKE_FAILED", repr(exc))
        trace()
    return None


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


for cls in (EXP_OT_select_object, EXP_OT_hierarchy_popup):
    try:
        bpy.utils.register_class(cls)
        log("REGISTERED", cls.__name__)
    except Exception as exc:
        log("REGISTER_FAILED", cls.__name__, repr(exc))
        trace()


bpy.app.timers.register(trigger_popup, first_interval=10.0)
log("POPUP_TIMER_SET", 10)
bpy.app.timers.register(shutdown, first_interval=25.0)
log("SHUTDOWN_TIMER_SET", 25)
