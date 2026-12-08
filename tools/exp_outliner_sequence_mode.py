import bpy
import traceback


def log(*args):
    print("EXP_", *args, flush=True)


def inspect_and_switch():
    log("SWITCH_BEGIN")
    try:
        windows = bpy.context.window_manager.windows
        for window in windows:
            log("WINDOW", window.workspace.name)
            for area in window.screen.areas:
                if area.type != "OUTLINER":
                    continue
                space = area.spaces.active
                log("OUTLINER_BEFORE", area.width, area.height,
                    space.display_mode)
                try:
                    space.display_mode = "SEQUENCE"
                    log("OUTLINER_AFTER", space.display_mode)
                except Exception as exc:
                    log("MODE_SET_FAILED", repr(exc))
    except Exception:
        for line in traceback.format_exc().splitlines():
            log(line)
    return None


def shutdown():
    log("SHUTDOWN_BEGIN")
    try:
        bpy.ops.wm.quit_blender()
    except Exception as exc:
        log("QUIT_FAILED", repr(exc))
    return None


log("BLENDER_VERSION", bpy.app.version_string)
log("BACKGROUND", bpy.app.background)
bpy.app.timers.register(inspect_and_switch, first_interval=5.0)
bpy.app.timers.register(shutdown, first_interval=25.0)
log("TIMERS_SET")
