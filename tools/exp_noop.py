import bpy


def shutdown():
    bpy.ops.wm.quit_blender()
    return None


print("EXP_ noop start", flush=True)
bpy.app.timers.register(shutdown, first_interval=28.0)
