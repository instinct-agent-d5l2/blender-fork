import bpy


def report():
    wm = bpy.context.window_manager
    for w in wm.windows:
        print("EXP_ WINDOW", w.width, w.height, w.workspace.name, flush=True)
        for a in w.screen.areas:
            mode = a.spaces.active.display_mode if a.type == "OUTLINER" else ""
            print("EXP_ AREA", a.type, a.x, a.y, a.width, a.height, mode, flush=True)
    for s in bpy.data.scenes:
        print("EXP_ SCENE", s.name, "strips",
              len(s.sequence_editor.sequences_all) if s.sequence_editor else 0,
              flush=True)
    return None


def shutdown():
    bpy.ops.wm.quit_blender()
    return None


bpy.app.timers.register(report, first_interval=8.0)
bpy.app.timers.register(shutdown, first_interval=28.0)
