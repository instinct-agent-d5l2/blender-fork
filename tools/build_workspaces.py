import bpy, os, time

LOG = open('/tmp/fork/build.log2', 'w', buffering=1)
def log(*a):
    msg = ' '.join(str(x) for x in a)
    LOG.write(msg + '\n'); print('FORKBUILD:', msg, flush=True)

STATE = '/tmp/fork/state.txt'
CMD = '/tmp/fork/cmd.txt'
PHASE = {'n': 0}

def win():
    return bpy.context.window_manager.windows[0]

def areas():
    return list(win().screen.areas)

def wregion(area):
    return next(r for r in area.regions if r.type == 'WINDOW')

def ageo(a):
    return (a.type, a.x, a.y, a.width, a.height)

# --- script-context only (never from timer): redraw_timer pumps events ---
def redraw(n=2):
    for _ in range(n):
        try:
            scr = win().screen
            with bpy.context.temp_override(window=win(), screen=scr, area=scr.areas[0], region=wregion(scr.areas[0])):
                bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
        except Exception:
            pass
    time.sleep(0.15)

def split_area(area, direction, factor, flush=True):
    before = set(areas())
    with bpy.context.temp_override(window=win(), screen=win().screen, area=area, region=wregion(area)):
        bpy.ops.screen.area_split(direction=direction, factor=factor)
    new = [a for a in areas() if a not in before]
    if flush:
        redraw()
    log('split', direction, factor, 'new', len(new), 'on', win().workspace.name)
    return new[0] if new else None

def close_area(area):
    with bpy.context.temp_override(window=win(), screen=win().screen, area=area, region=wregion(area)):
        bpy.ops.screen.area_close()

def install_addon():
    try:
        bpy.ops.preferences.addon_install(filepath='/tmp/fork/fork_ui_addon.py', overwrite=True)
        bpy.ops.preferences.addon_enable(module='fork_ui_addon')
        log('addon enabled')
    except Exception as e:
        log('addon install/enable failed:', e)
        raise RuntimeError('Required fork UI add-on could not be installed and enabled') from e

def collapse(flush=True):
    ars = areas()
    # FORK: keep the TOPBAR (the fork SAVE button draws there) and STATUSBAR.
    chrome = [a for a in ars if a.type in ('TOPBAR', 'STATUSBAR')]
    rest = [a for a in ars if a not in chrome]
    main = max(rest, key=lambda a: a.width * a.height)
    for a in rest:
        if a is not main:
            try:
                close_area(a)
                if flush: redraw()
            except Exception as e:
                log('close failed', e)
    main.type = 'VIEW_3D'
    if flush: redraw()
    log('kept chrome:', [ageo(a) for a in chrome])
    return main

# state carried across timer ticks
B = {}

def build_animation_scriptctx():
    main = collapse(flush=True)
    bottom = split_area(main, 'HORIZONTAL', 0.24)
    if bottom and bottom.y > main.y: main, bottom = bottom, main
    bottom.type = 'DOPESHEET_EDITOR'
    redraw(); bottom.spaces.active.ui_mode = 'DOPESHEET'
    leftcol = split_area(main, 'VERTICAL', 0.17)
    if leftcol and leftcol.x > main.x: main, leftcol = leftcol, main
    leftcol.type = 'OUTLINER'
    redraw(); leftcol.spaces.active.display_mode = 'VIEW_LAYER'
    rcol = split_area(main, 'VERTICAL', 0.76)
    if rcol and rcol.x < main.x: main, rcol = rcol, main
    rcol.type = 'PROPERTIES'
    redraw()
    log('animation built:', [ageo(a) for a in areas()])

def script_setup():
    install_addon()
    allws = list(bpy.data.workspaces)
    ws_keep = next((w for w in allws if w.name == 'Layout'), allws[0])
    try:
        bpy.data.batch_remove([w for w in allws if w is not ws_keep])
    except Exception as e:
        log('batch_remove failed:', e)
    ws_keep.name = 'Animation'
    build_animation_scriptctx()
    before = set(bpy.data.workspaces)
    with bpy.context.temp_override(window=win(), screen=win().screen, area=areas()[0], region=wregion(areas()[0])):
        bpy.ops.workspace.duplicate()
    copies = [w for w in bpy.data.workspaces if w not in before]
    copies[0].name = 'Cinematics'
    log('workspaces:', [w.name for w in bpy.data.workspaces], 'active:', win().workspace.name)

def timer_tick():
    n = PHASE['n']
    try:
        if n == 1:  # switch to Cinematics (event loop swaps screen between ticks)
            ws = bpy.data.workspaces.get('Cinematics')
            win().workspace = ws
            log('tick1 set ws ->', win().workspace.name)
        elif n == 2:  # verify swap happened, then collapse cinematics screen
            log('tick2 active:', win().workspace.name, [a.type for a in win().screen.areas])
            B['main'] = collapse(flush=False)
        elif n == 3:
            main = B['main']
            bottom = split_area(main, 'HORIZONTAL', 0.24, flush=False)
            B['main'] = main; B['bottom'] = bottom
        elif n == 4:
            B['bottom'].type = 'SEQUENCE_EDITOR'
            main = B['main']
            leftcol = split_area(main, 'VERTICAL', 0.17, flush=False)
            B['main'] = main; B['leftcol'] = leftcol
        elif n == 5:
            B['leftcol'].type = 'OUTLINER'
            main = B['main']
            rcol = split_area(main, 'VERTICAL', 0.76, flush=False)
            B['main'] = main; B['rcol'] = rcol
        elif n == 6:
            B['rcol'].type = 'PROPERTIES'
            log('cinematics built:', [ageo(a) for a in win().screen.areas])
            win().workspace = bpy.data.workspaces.get('Animation')
        elif n == 7:  # settle, verify, save
            for w in bpy.data.workspaces:
                win().workspace = w
                log('verify', w.name, [a.type for a in win().screen.areas])
            win().workspace = bpy.data.workspaces.get('Animation')
        elif n == 8:
            # Validate the required add-on before writing preferences/homefile;
            # never persist a workspace setup with the fork Save UI missing.
            import fork_ui_addon
            fork_ui_addon._STATE['dirty'] = False
            fork_ui_addon._STATE['failed'] = False
            bpy.ops.wm.save_userpref()
            bpy.ops.wm.save_homefile()
            log('saved')
            open(STATE, 'w').write('ready')
        else:
            if os.path.exists(CMD):
                try:
                    cmd = open(CMD).read().strip(); os.remove(CMD)
                except Exception:
                    cmd = ''
                if cmd in ('cinematics', 'animation'):
                    ws = bpy.data.workspaces.get(cmd.capitalize())
                    if ws: win().workspace = ws
                    log('watcher set ->', cmd)
                    open(STATE, 'w').write(cmd + '_set')
                elif cmd == 'quit':
                    bpy.ops.wm.quit_blender()
                    return None
            return 0.35
    except Exception as e:
        import traceback; traceback.print_exc()
        log('tick', n, 'failed:', e)
        open(STATE, 'w').write('error')
        return None
    PHASE['n'] = n + 1
    return 0.45

script_setup()
PHASE['n'] = 1
bpy.app.timers.register(timer_tick, first_interval=1.2)
open(STATE, 'w').write('building')
