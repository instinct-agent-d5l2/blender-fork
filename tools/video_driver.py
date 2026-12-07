import bpy

STEP = 3.0
state = {"i": 0}

def tick():
    names = [w.name for w in bpy.data.workspaces]
    print("VIDEO_DRIVER workspaces:", names, flush=True)
    if names:
        ws = bpy.data.workspaces[state["i"] % len(names)]
        try:
            bpy.context.window.workspace = ws
            print("VIDEO_DRIVER switched to", ws.name, flush=True)
        except Exception as e:
            print("VIDEO_DRIVER switch failed", e, flush=True)
    state["i"] += 1
    return STEP if state["i"] < 8 else None

bpy.app.timers.register(tick, first_interval=4.0)
