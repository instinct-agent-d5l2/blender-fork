# tools/exp_outliner_panel.py
#
# Disposable GUI experiment. Does not modify production files.
# Launch:
# blender.exe --python tools/exp_outliner_panel.py

import bpy
import traceback

PREFIX = "EXP_"
TEST_CLASSES = []


def log(*args):
    print(PREFIX + " ".join(str(x) for x in args), flush=True)


def test_panel(space_type, region_type, category, label):
    """Register one disposable panel and report its actual draw result."""

    class ExperimentPanel(bpy.types.Panel):
        bl_label = label
        bl_idname = "EXP_PT_" + label.replace(" ", "_").upper()
        bl_space_type = space_type
        bl_region_type = region_type
        bl_category = category

        @classmethod
        def poll(cls, context):
            return True

        def draw(self, context):
            self.layout.label(text="EXP_PANEL_VISIBLE: " + label)
            self.layout.operator("wm.save_as_mainfile", text="Test Button")

    try:
        bpy.utils.register_class(ExperimentPanel)
        TEST_CLASSES.append(ExperimentPanel)
        log("REGISTER_PASS", label, space_type, region_type)

        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == space_type:
                    log(
                        "AREA_FOUND",
                        label,
                        "screen=" + screen.name,
                        "area=" + str(area.as_pointer()),
                        "dimensions=" + str((area.width, area.height)),
                    )

                    try:
                        area.spaces.active.show_region_ui = True
                        area.tag_redraw()
                        log("REGION_UI_ENABLED", label)
                    except Exception as exc:
                        log("REGION_UI_FAILED", label, repr(exc))

                    try:
                        regions = [(r.type, r.width, r.height) for r in area.regions]
                        log("REGIONS", label, regions)
                    except Exception as exc:
                        log("REGIONS_FAILED", label, repr(exc))

    except Exception as exc:
        log("REGISTER_FAILED", label, repr(exc))
        log(traceback.format_exc())


def run_experiments():
    log("BLENDER_VERSION", bpy.app.version_string)
    log("BACKGROUND", bpy.app.background)

    # Variant 1: Outliner UI sidebar.
    test_panel(
        "OUTLINER",
        "UI",
        "Hierarchy",
        "Outliner UI Experiment",
    )

    # Variant 2: Outliner TOOLS region.
    test_panel(
        "OUTLINER",
        "TOOLS",
        "Hierarchy",
        "Outliner Tools Experiment",
    )

    # Variant 3: Viewport left toolbar.
    test_panel(
        "VIEW_3D",
        "TOOLS",
        "Hierarchy",
        "Viewport Tools Experiment",
    )

    # Report current GUI areas after registration.
    for window in bpy.context.window_manager.windows:
        log("WINDOW", window.workspace.name)
        for area in window.screen.areas:
            log(
                "VISIBLE_AREA",
                area.type,
                area.x,
                area.y,
                area.width,
                area.height,
                [(r.type, r.width, r.height) for r in area.regions],
            )

    log("EXPERIMENTS_REGISTERED", len(TEST_CLASSES))
    log("WAITING_FOR_GUI_CAPTURE", "25 seconds")


def shutdown():
    log("SHUTDOWN_BEGIN")
    try:
        bpy.ops.wm.quit_blender()
    except Exception as exc:
        log("QUIT_FAILED", repr(exc))
    return None


def main():
    run_experiments()
    bpy.app.timers.register(shutdown, first_interval=25.0)


main()
