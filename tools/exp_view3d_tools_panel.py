import bpy
import traceback


EXP_CLASSES = []
EXP_RESULTS = []


def exp_log(*parts):
    print("EXP_", *parts, flush=True)


def exp_trace():
    for line in traceback.format_exc().splitlines():
        exp_log(line)


def exp_test(label, bl_context=None):
    try:
        attrs = {
            "__module__": __name__,
            "bl_label": label,
            "bl_idname": "EXP_PT_" + label.replace(" ", "_").upper(),
            "bl_space_type": "VIEW_3D",
            "bl_region_type": "TOOLS",
            "draw": lambda self, context: self.layout.label(
                text=label, icon="INFO"
            ),
        }


        if bl_context is not None:
            attrs["bl_context"] = bl_context


        panel_class = type(
            "EXP_" + label.replace(" ", "_"),
            (bpy.types.Panel,),
            attrs,
        )
        bpy.utils.register_class(panel_class)
        EXP_CLASSES.append(panel_class)
        EXP_RESULTS.append((label, "REGISTERED"))
        exp_log("REGISTERED", label)


    except Exception as exc:
        EXP_RESULTS.append((label, "FAILED", repr(exc)))
        exp_log("REGISTER_FAILED", label, repr(exc))
        exp_trace()


def exp_inspect():
    try:
        for window in bpy.context.window_manager.windows:
            exp_log("WINDOW", window.workspace.name)
            for area in window.screen.areas:
                if area.type != "VIEW_3D":
                    continue


                exp_log(
                    "VIEW3D_AREA",
                    area.x, area.y, area.width, area.height
                )


                for region in area.regions:
                    exp_log(
                        "VIEW3D_REGION",
                        region.type,
                        region.x, region.y,
                        region.width, region.height
                    )
                space = area.spaces.active


                if hasattr(space, "show_region_toolbar"):
                    space.show_region_toolbar = True
                    exp_log("TOOLBAR_ENABLED", True)
                else:
                    exp_log("TOOLBAR_PROPERTY_MISSING")


    except Exception as exc:
        exp_log("INSPECT_FAILED", repr(exc))
        exp_trace()


def exp_shutdown():
    exp_log("SHUTDOWN_BEGIN")


    for label, result, *details in EXP_RESULTS:
        exp_log("RESULT", label, result, *details)
    try:
        bpy.ops.wm.quit_blender()
    except Exception as exc:
        exp_log("QUIT_FAILED", repr(exc))
        exp_trace()


    return None


exp_log("BLENDER_VERSION", bpy.app.version_string)
exp_log("BACKGROUND", bpy.app.background)


exp_test("Tools Default Context")
exp_test("Tools Object Mode Context", "objectmode")


exp_inspect()


exp_log("WAITING_FOR_GUI_CAPTURE", 25)
bpy.app.timers.register(exp_shutdown, first_interval=25.0)
