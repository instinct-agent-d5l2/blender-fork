import bpy
import traceback
from bpy.props import StringProperty


def log(*parts):
    print("EXP_", *parts, flush=True)


def trace():
    for line in traceback.format_exc().splitlines():
        log(line)


def draw_collection(layout, collection, scene, seen, depth=0):
    col = layout.column(align=True)
    col.label(
        text=("    " * depth) + collection.name,
        icon="OUTLINER_COLLECTION"
    )
    objects = sorted(collection.objects, key=lambda ob: ob.name.casefold())
    for ob in objects:
        if ob.name not in scene.objects:
            continue
        pointer = ob.as_pointer()
        if pointer in seen:
            continue
        seen.add(pointer)
        row = col.row(align=True)
        op = row.operator(
            "exp.select_hierarchy_object",
            text=ob.name,
            icon="OBJECT_DATA",
            emboss=False,
        )
        op.name = ob.name


    children = sorted(
        collection.children,
        key=lambda child: child.name.casefold()
    )
    for child in children:
        draw_collection(layout, child, scene, seen, depth + 1)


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
        layout = self.layout
        scene = context.scene
        layout.label(text=scene.name, icon="SCENE_DATA")
        layout.separator()
        seen = set()
        draw_collection(layout, scene.collection, scene, seen)
        layout.separator()
        layout.label(
            text=f"{len(seen)} objects listed",
            icon="OBJECT_DATA"
        )
class EXP_PT_hierarchy_button(bpy.types.Panel):
    bl_label = "Hierarchy"
    bl_idname = "EXP_PT_HIERARCHY_BUTTON"
    bl_space_type = "VIEW_3D"
    bl_region_type = "TOOLS"
    bl_context = "objectmode"


    def draw(self, context):
        self.layout.operator(
            "exp.hierarchy_popup",
            text="",
            icon="OUTLINER",
        )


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
    bpy.utils.register_class(EXP_OT_select_object)
    log("REGISTERED", "Object selector")
    bpy.utils.register_class(EXP_OT_hierarchy_popup)
    log("REGISTERED", "Hierarchy popup")
    bpy.utils.register_class(EXP_PT_hierarchy_button)
    log("REGISTERED", "Toolbar button")
except Exception as exc:
    log("REGISTER_FAILED", repr(exc))
    trace()


log("WAITING_FOR_GUI_CAPTURE", 25)
bpy.app.timers.register(shutdown, first_interval=25.0)
