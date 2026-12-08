import bpy
import os
import time
import shutil

# Paths are relative to this script's repository.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(ROOT, 'fork-assets')
TEMPLATE_DIR = os.path.join(ASSET_DIR, 'layout-templates')
ARTIFACT_DIR = os.path.join(ROOT, 'out')
STARTUP_BLEND = os.path.join(ASSET_DIR, 'startup.blend')

LOG = open('/tmp/fork/build.log2', 'w', buffering=1)


def log(*a):
    msg = ' '.join(str(x) for x in a)
    LOG.write(msg + '\n')
    print('FORKBUILD:', msg, flush=True)


STATE = '/tmp/fork/state.txt'
CMD = '/tmp/fork/cmd.txt'

PHASE = {'n': 0}
BOOT = {
    'started': None,
    'attempts': 0,
}

B = {}

# A wider left Outliner than the previous 17% split.
LEFT_SPLIT_FACTOR = 0.24

# Wait up to 60 seconds for the GUI window and screen.
BOOT_POLL_INTERVAL = 0.5
BOOT_TIMEOUT = 60.0


def win():
    return bpy.context.window_manager.windows[0]


def areas():
    return list(win().screen.areas)


def wregion(area):
    return next(r for r in area.regions if r.type == 'WINDOW')


def ageo(a):
    return (a.type, a.x, a.y, a.width, a.height)


# --- Script-context only (never from timer): redraw_timer pumps events. ---
def redraw(n=2):
    for _ in range(n):
        try:
            scr = win().screen
            with bpy.context.temp_override(
                window=win(),
                screen=scr,
                area=scr.areas[0],
                region=wregion(scr.areas[0]),
            ):
                bpy.ops.wm.redraw_timer(
                    type='DRAW_WIN_SWAP',
                    iterations=1,
                )
        except Exception:
            pass

    time.sleep(0.15)


def split_area(area, direction, factor, flush=True):
    before = set(areas())

    with bpy.context.temp_override(
        window=win(),
        screen=win().screen,
        area=area,
        region=wregion(area),
    ):
        bpy.ops.screen.area_split(
            direction=direction,
            factor=factor,
        )

    new = [a for a in areas() if a not in before]

    if flush:
        redraw()

    log(
        'split',
        direction,
        factor,
        'new',
        len(new),
        'on',
        win().workspace.name,
    )

    return new[0] if new else None


def close_area(area):
    with bpy.context.temp_override(
        window=win(),
        screen=win().screen,
        area=area,
        region=wregion(area),
    ):
        bpy.ops.screen.area_close()


def install_addon():
    try:
        bpy.ops.preferences.addon_install(
            filepath='/tmp/fork/fork_ui_addon.py',
            overwrite=True,
        )
        bpy.ops.preferences.addon_enable(module='fork_ui_addon')
        log('addon enabled')

    except Exception as e:
        log('addon install/enable failed:', e)
        raise RuntimeError(
            'Required fork UI add-on could not be installed and enabled'
        ) from e


def collapse(flush=True):
    ars = areas()

    # Keep TOPBAR (the fork SAVE button draws there) and STATUSBAR.
    chrome = [
        a for a in ars
        if a.type in ('TOPBAR', 'STATUSBAR')
    ]

    rest = [a for a in ars if a not in chrome]
    main = max(rest, key=lambda a: a.width * a.height)

    for a in rest:
        if a is not main:
            try:
                close_area(a)

                if flush:
                    redraw()

            except Exception as e:
                log('close failed', e)

    main.type = 'VIEW_3D'

    if flush:
        redraw()

    log('kept chrome:', [ageo(a) for a in chrome])
    return main


def build_animation_scriptctx():
    main = collapse(flush=True)

    bottom = split_area(main, 'HORIZONTAL', 0.24)

    if bottom and bottom.y > main.y:
        main, bottom = bottom, main

    bottom.type = 'DOPESHEET_EDITOR'
    redraw()
    bottom.spaces.active.ui_mode = 'DOPESHEET'

    leftcol = split_area(
        main,
        'VERTICAL',
        LEFT_SPLIT_FACTOR,
    )

    if leftcol and leftcol.x > main.x:
        main, leftcol = leftcol, main

    leftcol.type = 'OUTLINER'
    redraw()
    leftcol.spaces.active.display_mode = 'UNIFIED'

    rcol = split_area(main, 'VERTICAL', 0.76)

    if rcol and rcol.x < main.x:
        main, rcol = rcol, main

    rcol.type = 'PROPERTIES'
    redraw()

    log('animation built:', [ageo(a) for a in areas()])


def script_setup():
    install_addon()

    allws = list(bpy.data.workspaces)

    ws_keep = next(
        (w for w in allws if w.name == 'Layout'),
        allws[0],
    )

    try:
        bpy.data.batch_remove([
            w for w in allws
            if w is not ws_keep
        ])

    except Exception as e:
        log('batch_remove failed:', e)

    ws_keep.name = 'Animation'
    build_animation_scriptctx()

    before = set(bpy.data.workspaces)

    with bpy.context.temp_override(
        window=win(),
        screen=win().screen,
        area=areas()[0],
        region=wregion(areas()[0]),
    ):
        bpy.ops.workspace.duplicate()

    copies = [
        w for w in bpy.data.workspaces
        if w not in before
    ]

    if not copies:
        raise RuntimeError('Workspace duplication produced no new workspace')

    copies[0].name = 'Cinematics'

    log(
        'workspaces:',
        [w.name for w in bpy.data.workspaces],
        'active:',
        win().workspace.name,
    )


def save_outputs():
    """Write the startup file and standalone workspace templates."""
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    os.makedirs(ARTIFACT_DIR, exist_ok=True)

    # The active workspace is Animation when this function is called.
    bpy.ops.wm.save_userpref()
    bpy.ops.wm.save_homefile(filepath=STARTUP_BLEND)

    # Write each workspace and its referenced screen data.
    for workspace_name in ('Animation', 'Cinematics'):
        workspace = bpy.data.workspaces.get(workspace_name)

        if workspace is None:
            raise RuntimeError(
                'Missing workspace while saving template: ' +
                workspace_name
            )

        template_path = os.path.join(
            TEMPLATE_DIR,
            workspace_name + '.blend',
        )

        bpy.data.libraries.write(
            template_path,
            {workspace},
            fake_user=True,
            compress=True,
        )

        log('wrote template:', template_path)

    # Copy generated assets into out/ for the CI artifact.
    artifact_asset_dir = os.path.join(
        ARTIFACT_DIR,
        'fork-assets',
    )

    artifact_template_dir = os.path.join(
        artifact_asset_dir,
        'layout-templates',
    )

    os.makedirs(artifact_template_dir, exist_ok=True)

    shutil.copy2(
        STARTUP_BLEND,
        os.path.join(artifact_asset_dir, 'startup.blend'),
    )

    for workspace_name in ('Animation', 'Cinematics'):
        filename = workspace_name + '.blend'

        shutil.copy2(
            os.path.join(TEMPLATE_DIR, filename),
            os.path.join(artifact_template_dir, filename),
        )

    log('all startup and workspace files saved')


def timer_tick():
    n = PHASE['n']

    try:
        if n == 1:
            # Switch to Cinematics; event loop swaps screens between ticks.
            ws = bpy.data.workspaces.get('Cinematics')

            if ws is None:
                raise RuntimeError('Cinematics workspace not found')

            win().workspace = ws
            log('tick1 set ws ->', win().workspace.name)

        elif n == 2:
            log(
                'tick2 active:',
                win().workspace.name,
                [a.type for a in win().screen.areas],
            )

            B['main'] = collapse(flush=False)

        elif n == 3:
            main = B['main']

            bottom = split_area(
                main,
                'HORIZONTAL',
                0.24,
                flush=False,
            )

            B['main'] = main
            B['bottom'] = bottom

            if bottom is None:
                raise RuntimeError('Could not create Cinematics bottom area')

        elif n == 4:
            B['bottom'].type = 'SEQUENCE_EDITOR'

            main = B['main']

            leftcol = split_area(
                main,
                'VERTICAL',
                LEFT_SPLIT_FACTOR,
                flush=False,
            )

            B['main'] = main
            B['leftcol'] = leftcol

            if leftcol is None:
                raise RuntimeError('Could not create Cinematics Outliner area')

        elif n == 5:
            B['leftcol'].type = 'OUTLINER'
            B['leftcol'].spaces.active.display_mode = 'UNIFIED'

            main = B['main']

            rcol = split_area(
                main,
                'VERTICAL',
                0.76,
                flush=False,
            )

            B['main'] = main
            B['rcol'] = rcol

            if rcol is None:
                raise RuntimeError('Could not create Cinematics Properties area')

        elif n == 6:
            B['rcol'].type = 'PROPERTIES'

            log(
                'cinematics built:',
                [ageo(a) for a in win().screen.areas],
            )

            win().workspace = bpy.data.workspaces.get('Animation')

        elif n == 7:
            # Settle and verify both workspace screens before saving.
            for w in bpy.data.workspaces:
                win().workspace = w

                log(
                    'verify',
                    w.name,
                    [a.type for a in win().screen.areas],
                )

            win().workspace = bpy.data.workspaces.get('Animation')

        elif n == 8:
            # Validate the required add-on before writing preferences/homefile.
            # Never persist a workspace setup with the fork Save UI missing.
            import fork_ui_addon

            fork_ui_addon._STATE['dirty'] = False
            fork_ui_addon._STATE['failed'] = False

            save_outputs()

            # This is the final successful build state.
            open(STATE, 'w').write('ready')
            log('saved; state=ready; Blender will quit shortly')

        elif n == 9:
            log('quitting Blender after successful save')
            bpy.ops.wm.quit_blender()
            return None

        else:
            # Retain the workspace watcher behavior while the build is active.
            if os.path.exists(CMD):
                try:
                    cmd = open(CMD).read().strip()
                    os.remove(CMD)

                except Exception:
                    cmd = ''

                if cmd in ('cinematics', 'animation'):
                    ws = bpy.data.workspaces.get(cmd.capitalize())

                    if ws:
                        win().workspace = ws

                    log('watcher set ->', cmd)
                    open(STATE, 'w').write(cmd + '_set')

                elif cmd == 'quit':
                    bpy.ops.wm.quit_blender()
                    return None

            return 0.35

    except Exception as e:
        import traceback
        traceback.print_exc()

        log('tick', n, 'failed:', e)
        open(STATE, 'w').write('error')
        return None

    PHASE['n'] = n + 1

    # After writing ready, wait 1.5 seconds before the quit phase.
    if n == 8:
        return 1.5

    return 0.45


def startup_tick():
    """
    Wait for Blender's GUI window and screen before running any setup.

    This timer is registered immediately, but does not access screen areas
    or invoke the build until a usable GUI window exists.
    """
    if BOOT['started'] is None:
        BOOT['started'] = time.monotonic()
        log('waiting for GUI window and screen')

    BOOT['attempts'] += 1

    try:
        wm = bpy.context.window_manager
        windows = list(wm.windows) if wm is not None else []

        if windows and windows[0].screen is not None:
            log(
                'GUI ready after',
                BOOT['attempts'],
                'polls; window=',
                windows[0],
                'screen=',
                windows[0].screen,
            )

            # Setup and the entire build begin only after the GUI is ready.
            script_setup()

            PHASE['n'] = 1
            open(STATE, 'w').write('building')

            bpy.app.timers.register(
                timer_tick,
                first_interval=1.2,
            )

            log('build timer registered')
            return None

    except Exception as e:
        import traceback
        traceback.print_exc()

        log('GUI readiness poll failed:', e)

    elapsed = time.monotonic() - BOOT['started']

    if elapsed >= BOOT_TIMEOUT:
        log(
            'ERROR: GUI window/screen did not become available within',
            BOOT_TIMEOUT,
            'seconds; attempts=',
            BOOT['attempts'],
        )

        open(STATE, 'w').write('error:gui_timeout')
        return None

    return BOOT_POLL_INTERVAL


# Do not call script_setup() here.
# The first timer waits for a valid GUI window and screen.
open(STATE, 'w').write('waiting_for_gui')

bpy.app.timers.register(
    startup_tick,
    first_interval=BOOT_POLL_INTERVAL,
)
