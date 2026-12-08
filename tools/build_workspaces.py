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
ADDON_WAIT = {
    'started': None,
    'attempts': 0,
}

B = {}

LEFT_SPLIT_FACTOR = 0.24

BOOT_POLL_INTERVAL = 0.5
BOOT_TIMEOUT = 60.0

ADDON_POLL_INTERVAL = 0.5
ADDON_TIMEOUT = 30.0


def log_windows(step):
    """Log every current window and its screen, without retaining either."""
    try:
        wm = bpy.context.window_manager
        windows = list(wm.windows) if wm is not None else []

        if not windows:
            log(step, 'windows: <none>')
            return

        for i, window in enumerate(windows):
            try:
                screen = window.screen
                screen_name = screen.name if screen is not None else '<None>'
            except Exception as e:
                screen_name = '<error: ' + str(e) + '>'

            log(
                step,
                'window',
                i,
                'screen=',
                screen_name,
            )

    except Exception as e:
        log(step, 'window enumeration failed:', e)


def win():
    """
    Resolve a usable window afresh on every call.

    Prefer the current context window when it belongs to the current window
    manager and has a screen. Otherwise use the first current window with
    a non-None screen. Never retain a window between calls.
    """
    wm = bpy.context.window_manager

    if wm is None:
        raise RuntimeError('Window manager is not available')

    windows = list(wm.windows)

    if not windows:
        raise RuntimeError('No Blender GUI windows are available')

    context_window = bpy.context.window

    if context_window is not None:
        for window in windows:
            if window == context_window:
                if window.screen is not None:
                    return window
                break

    for window in windows:
        if window.screen is not None:
            return window

    raise RuntimeError('No Blender GUI window currently has a screen')


def areas():
    window = win()
    screen = window.screen

    if screen is None:
        raise RuntimeError('Resolved window has no screen')

    return list(screen.areas)


def wregion(area):
    return next(r for r in area.regions if r.type == 'WINDOW')


def ageo(a):
    return (a.type, a.x, a.y, a.width, a.height)


# --- Script-context only: redraw_timer pumps events. ---
def redraw(n=2):
    for _ in range(n):
        try:
            window = win()
            screen = window.screen

            if screen is None:
                raise RuntimeError('No screen available for redraw')

            area = screen.areas[0]

            with bpy.context.temp_override(
                window=window,
                screen=screen,
                area=area,
                region=wregion(area),
            ):
                bpy.ops.wm.redraw_timer(
                    type='DRAW_WIN_SWAP',
                    iterations=1,
                )

        except Exception as e:
            log('redraw failed:', e)

    time.sleep(0.15)


def split_area(area, direction, factor, flush=True):
    window = win()
    screen = window.screen

    if screen is None:
        raise RuntimeError('No screen available for area split')

    before = set(screen.areas)

    with bpy.context.temp_override(
        window=window,
        screen=screen,
        area=area,
        region=wregion(area),
    ):
        bpy.ops.screen.area_split(
            direction=direction,
            factor=factor,
        )

    # Re-resolve the window and screen after the operator.
    after_areas = areas()
    new = [a for a in after_areas if a not in before]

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
    window = win()
    screen = window.screen

    if screen is None:
        raise RuntimeError('No screen available for area close')

    with bpy.context.temp_override(
        window=window,
        screen=screen,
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

    if not rest:
        raise RuntimeError('No main editor area available to collapse')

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

    if bottom is None:
        raise RuntimeError('Could not create Animation bottom area')

    if bottom.y > main.y:
        main, bottom = bottom, main

    bottom.type = 'DOPESHEET_EDITOR'
    redraw()
    bottom.spaces.active.ui_mode = 'DOPESHEET'

    leftcol = split_area(
        main,
        'VERTICAL',
        LEFT_SPLIT_FACTOR,
    )

    if leftcol is None:
        raise RuntimeError('Could not create Animation Outliner area')

    if leftcol.x > main.x:
        main, leftcol = leftcol, main

    leftcol.type = 'OUTLINER'
    redraw()
    leftcol.spaces.active.display_mode = 'UNIFIED'

    rcol = split_area(main, 'VERTICAL', 0.76)

    if rcol is None:
        raise RuntimeError('Could not create Animation Properties area')

    if rcol.x < main.x:
        main, rcol = rcol, main

    rcol.type = 'PROPERTIES'
    redraw()

    log('animation built:', [ageo(a) for a in areas()])


def script_setup():
    # Addon installation is deliberately NOT performed here.
    # It has its own timer callback and screen-recovery wait.
    allws = list(bpy.data.workspaces)

    if not allws:
        raise RuntimeError('No workspaces exist')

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

    window = win()
    screen = window.screen

    if screen is None:
        raise RuntimeError('No screen available for workspace duplication')

    before = set(bpy.data.workspaces)

    with bpy.context.temp_override(
        window=window,
        screen=screen,
        area=areas()[0],
        region=wregion(areas()[0]),
    ):
        bpy.ops.workspace.duplicate()

    copies = [
        w for w in bpy.data.workspaces
        if w not in before
    ]

    if not copies:
        raise RuntimeError(
            'Workspace duplication produced no new workspace'
        )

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

    # Animation is active when this function is called.
    bpy.ops.wm.save_userpref()
    bpy.ops.wm.save_homefile(filepath=STARTUP_BLEND)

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
    log_windows('build phase ' + str(n))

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
                [a.type for a in areas()],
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

            if bottom is None:
                raise RuntimeError(
                    'Could not create Cinematics bottom area'
                )

            B['main'] = main
            B['bottom'] = bottom

        elif n == 4:
            B['bottom'].type = 'SEQUENCE_EDITOR'

            main = B['main']

            leftcol = split_area(
                main,
                'VERTICAL',
                LEFT_SPLIT_FACTOR,
                flush=False,
            )

            if leftcol is None:
                raise RuntimeError(
                    'Could not create Cinematics Outliner area'
                )

            B['main'] = main
            B['leftcol'] = leftcol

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

            if rcol is None:
                raise RuntimeError(
                    'Could not create Cinematics Properties area'
                )

            B['main'] = main
            B['rcol'] = rcol

        elif n == 6:
            B['rcol'].type = 'PROPERTIES'

            log(
                'cinematics built:',
                [ageo(a) for a in areas()],
            )

            ws = bpy.data.workspaces.get('Animation')

            if ws is None:
                raise RuntimeError('Animation workspace not found')

            win().workspace = ws

        elif n == 7:
            # Settle and verify both workspace screens before saving.
            for workspace in bpy.data.workspaces:
                win().workspace = workspace

                log_windows('verify ' + workspace.name)

                log(
                    'verify',
                    workspace.name,
                    [a.type for a in areas()],
                )

            win().workspace = bpy.data.workspaces.get('Animation')

        elif n == 8:
            # Validate the required add-on before writing preferences/homefile.
            import fork_ui_addon

            fork_ui_addon._STATE['dirty'] = False
            fork_ui_addon._STATE['failed'] = False

            save_outputs()

            # Write ready only after all output files have been written.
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

    if n == 8:
        return 1.5

    return 0.45


def addon_install_tick():
    """
    Install/enable the addon in its own timer callback.

    Do not access screen areas or start workspace construction in this tick.
    """
    log_windows('before addon installation')

    try:
        install_addon()

    except Exception as e:
        import traceback
        traceback.print_exc()

        log('addon installation tick failed:', e)
        open(STATE, 'w').write('error:addon_install')
        return None

    ADDON_WAIT['started'] = time.monotonic()
    ADDON_WAIT['attempts'] = 0

    log('addon installation tick complete; waiting for screen recovery')

    bpy.app.timers.register(
        addon_screen_wait_tick,
        first_interval=ADDON_POLL_INTERVAL,
    )

    return None


def addon_screen_wait_tick():
    """
    Wait for a usable window/screen after addon enable.

    Re-enumerate windows and inspect their screens on every poll.
    """
    ADDON_WAIT['attempts'] += 1
    log_windows('after addon enable poll ' + str(ADDON_WAIT['attempts']))

    try:
        # win() resolves from the current window manager every time.
        window = win()

        if window.screen is not None:
            log(
                'screen recovered after addon enable:',
                window.screen.name,
                'polls=',
                ADDON_WAIT['attempts'],
            )

            # Only now begin workspace setup.
            script_setup()

            PHASE['n'] = 1
            open(STATE, 'w').write('building')

            bpy.app.timers.register(
                timer_tick,
                first_interval=1.2,
            )

            log('workspace build timer registered')
            return None

    except Exception as e:
        log('screen not ready after addon enable:', e)

    elapsed = time.monotonic() - ADDON_WAIT['started']

    if elapsed >= ADDON_TIMEOUT:
        log(
            'ERROR: no usable window/screen after addon enable within',
            ADDON_TIMEOUT,
            'seconds; attempts=',
            ADDON_WAIT['attempts'],
        )

        open(STATE, 'w').write('error:addon_screen_timeout')
        return None

    return ADDON_POLL_INTERVAL


def startup_tick():
    """
    Initial GUI readiness poll.

    No addon installation or workspace setup happens until a GUI window
    with a non-None screen is available.
    """
    if BOOT['started'] is None:
        BOOT['started'] = time.monotonic()
        log('waiting for GUI window and screen')

    BOOT['attempts'] += 1

    log_windows('initial GUI poll ' + str(BOOT['attempts']))

    try:
        window = win()

        if window.screen is not None:
            log(
                'initial GUI ready:',
                window.screen.name,
                'polls=',
                BOOT['attempts'],
            )

            # Addon installation runs in a separate timer callback.
            open(STATE, 'w').write('installing_addon')

            bpy.app.timers.register(
                addon_install_tick,
                first_interval=0.1,
            )

            log('addon installation timer registered')
            return None

    except Exception as e:
        log('initial GUI not ready:', e)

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


# Module body only initializes state and registers the first timer.
# All GUI-dependent work is deferred.
open(STATE, 'w').write('waiting_for_gui')

bpy.app.timers.register(
    startup_tick,
    first_interval=BOOT_POLL_INTERVAL,
)
