import bpy
import os
import sys
import time
import shutil
import importlib

# Paths are relative to this script's repository.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(ROOT, 'fork-assets')
TEMPLATE_DIR = os.path.join(ASSET_DIR, 'layout-templates')
ARTIFACT_DIR = os.path.join(ROOT, 'out')
STARTUP_BLEND = os.path.join(ASSET_DIR, 'startup.blend')

LOG = open('/tmp/fork/build.log2', 'w', buffering=1)

STATE = '/tmp/fork/state.txt'
CMD = '/tmp/fork/cmd.txt'

LEFT_SPLIT_FACTOR = 0.24

POLL_INTERVAL = 0.5
GUI_TIMEOUT = 60.0

PHASE = {'name': 'initial_gui'}
WAIT = {'started': None, 'attempts': 0}
B = {}


def log(*args):
    msg = ' '.join(str(x) for x in args)
    LOG.write(msg + '\n')
    print('FORKBUILD:', msg, flush=True)


def log_windows(step):
    """Log all current windows and their workspace/screen state."""
    try:
        wm = bpy.context.window_manager
        windows = list(wm.windows) if wm is not None else []

        if not windows:
            log(step, 'windows: <none>')
            return

        for i, window in enumerate(windows):
            try:
                workspace = window.workspace
                workspace_name = (
                    workspace.name if workspace is not None else '<None>'
                )
            except Exception as e:
                workspace_name = '<error: ' + str(e) + '>'

            try:
                screen = window.screen
                screen_name = (
                    screen.name if screen is not None else '<None>'
                )
            except Exception as e:
                screen_name = '<error: ' + str(e) + '>'

            log(
                step,
                'window',
                i,
                'workspace=',
                workspace_name,
                'screen=',
                screen_name,
            )

    except Exception as e:
        log(step, 'window enumeration failed:', e)


def windows_ready():
    """
    Require every current window to have both a workspace and a screen.
    No window or screen is retained between timer callbacks.
    """
    wm = bpy.context.window_manager

    if wm is None:
        return False

    windows = list(wm.windows)

    if not windows:
        return False

    for window in windows:
        try:
            if window.workspace is None or window.screen is None:
                return False
        except Exception:
            return False

    return True


def win():
    """Resolve a currently valid GUI window afresh on every call."""
    wm = bpy.context.window_manager

    if wm is None:
        raise RuntimeError('Window manager is unavailable')

    windows = list(wm.windows)

    if not windows:
        raise RuntimeError('No Blender GUI windows are available')

    context_window = bpy.context.window

    if context_window is not None:
        for window in windows:
            if window == context_window:
                if window.workspace is not None and window.screen is not None:
                    return window
                break

    for window in windows:
        if window.workspace is not None and window.screen is not None:
            return window

    raise RuntimeError(
        'No Blender GUI window currently has both workspace and screen'
    )


def areas():
    window = win()
    screen = window.screen

    if screen is None:
        raise RuntimeError('Resolved window has no screen')

    return list(screen.areas)


def wregion(area):
    return next(r for r in area.regions if r.type == 'WINDOW')


def ageo(area):
    return (
        area.type,
        area.x,
        area.y,
        area.width,
        area.height,
    )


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

    # Re-resolve after the operator.
    after = areas()
    new_areas = [candidate for candidate in after if candidate not in before]

    if flush:
        redraw()

    log(
        'split',
        direction,
        factor,
        'new',
        len(new_areas),
        'on',
        win().workspace.name,
    )

    return new_areas[0] if new_areas else None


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


def register_addon_directly():
    """
    Import and register the addon without Blender preferences operators.

    This registers it in the current Blender process only. It does not
    persist addon enablement into user preferences or startup.blend.
    """
    addon_dir = '/tmp/fork'

    if addon_dir not in sys.path:
        sys.path.insert(0, addon_dir)

    importlib.invalidate_caches()

    if 'fork_ui_addon' in sys.modules:
        addon = importlib.reload(sys.modules['fork_ui_addon'])
    else:
        addon = importlib.import_module('fork_ui_addon')

    register_fn = getattr(addon, 'register', None)

    if not callable(register_fn):
        raise RuntimeError(
            'fork_ui_addon.py does not expose a callable register()'
        )

    register_fn()

    log('addon registered directly; preferences enablement unchanged')

    return addon


def collapse(flush=True):
    current_areas = areas()

    chrome = [
        area for area in current_areas
        if area.type in ('TOPBAR', 'STATUSBAR')
    ]

    rest = [
        area for area in current_areas
        if area not in chrome
    ]

    if not rest:
        raise RuntimeError('No main editor area available to collapse')

    main = max(rest, key=lambda area: area.width * area.height)

    for area in rest:
        if area is not main:
            try:
                close_area(area)

                if flush:
                    redraw()

            except Exception as e:
                log('close failed:', e)

    main.type = 'VIEW_3D'

    if flush:
        redraw()

    log('kept chrome:', [ageo(area) for area in chrome])
    return main


def build_animation_layout():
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

    log('animation built:', [ageo(area) for area in areas()])


def duplicate_cinematics_workspace():
    window = win()
    screen = window.screen

    if screen is None:
        raise RuntimeError('No screen available for workspace duplication')

    before = set(bpy.data.workspaces)

    current_areas = list(screen.areas)

    if not current_areas:
        raise RuntimeError('No area available for workspace duplication')

    area = current_areas[0]

    with bpy.context.temp_override(
        window=window,
        screen=screen,
        area=area,
        region=wregion(area),
    ):
        bpy.ops.workspace.duplicate()

    created = [
        workspace for workspace in bpy.data.workspaces
        if workspace not in before
    ]

    if not created:
        raise RuntimeError(
            'Workspace duplication produced no new workspace'
        )

    created[0].name = 'Cinematics'

    log(
        'duplicated workspace:',
        created[0].name,
        'current:',
        win().workspace.name,
    )


def build_cinematics_layout():
    main = collapse(flush=False)

    bottom = split_area(
        main,
        'HORIZONTAL',
        0.24,
        flush=False,
    )

    if bottom is None:
        raise RuntimeError('Could not create Cinematics bottom area')

    if bottom.y > main.y:
        main, bottom = bottom, main

    bottom.type = 'SEQUENCE_EDITOR'

    leftcol = split_area(
        main,
        'VERTICAL',
        LEFT_SPLIT_FACTOR,
        flush=False,
    )

    if leftcol is None:
        raise RuntimeError('Could not create Cinematics Outliner area')

    if leftcol.x > main.x:
        main, leftcol = leftcol, main

    leftcol.type = 'OUTLINER'
    leftcol.spaces.active.display_mode = 'UNIFIED'

    rcol = split_area(
        main,
        'VERTICAL',
        0.76,
        flush=False,
    )

    if rcol is None:
        raise RuntimeError('Could not create Cinematics Properties area')

    if rcol.x < main.x:
        main, rcol = rcol, main

    rcol.type = 'PROPERTIES'

    log('cinematics built:', [ageo(area) for area in areas()])


def fix_animation_outliner():
    """
    Repair the inherited Animation layout in its own timer tick.

    Sets the left Outliner to UNIFIED, widens it to approximately 24% of
    the window width, and corrects the middle/right editor types when needed.
    """
    window = win()
    screen = window.screen

    if screen is None:
        raise RuntimeError('Animation window has no screen')

    if window.workspace.name != 'Animation':
        raise RuntimeError(
            'Refusing to edit Animation layout while active workspace is ' +
            window.workspace.name
        )

    before_geometry = [ageo(area) for area in screen.areas]
    log('animation areas before repair:', before_geometry)

    candidates = [
        area for area in screen.areas
        if area.type == 'OUTLINER' and area.x == 0
    ]

    if not candidates:
        raise RuntimeError(
            'Animation has no left OUTLINER area at x == 0; areas=' +
            repr(before_geometry)
        )

    if len(candidates) > 1:
        log(
            'multiple left Animation Outliners found; using widest candidate:',
            len(candidates),
        )

    outliner = max(candidates, key=lambda area: area.width)

    log(
        'animation Outliner before settings:',
        'x=', outliner.x,
        'width=', outliner.width,
        'display_mode=', outliner.spaces.active.display_mode,
    )

    outliner.spaces.active.display_mode = 'UNIFIED'

    window_width = max(
        area.x + area.width for area in screen.areas
    )

    target_width = int(round(window_width * LEFT_SPLIT_FACTOR))
    delta = target_width - outliner.width

    log(
        'animation Outliner target:',
        'window_width=', window_width,
        'target_width=', target_width,
        'current_width=', outliner.width,
        'delta=', delta,
        'display_mode=', outliner.spaces.active.display_mode,
    )

    if delta != 0:
        edge_x = outliner.x + outliner.width
        edge_y = outliner.y + outliner.height // 2

        log(
            'animation Outliner moving vertical edge:',
            'x=', edge_x,
            'y=', edge_y,
            'delta=', delta,
        )

        with bpy.context.temp_override(
            window=window,
            screen=screen,
            area=outliner,
            region=wregion(outliner),
        ):
            bpy.ops.screen.area_move(
                x=edge_x,
                y=edge_y,
                delta=delta,
            )

        log('animation Outliner area_move returned')
    else:
        log('animation Outliner already at target width; no area_move needed')

    # Re-resolve areas after area_move; Blender may update area geometry.
    window = win()
    screen = window.screen

    geometry_after_width = [ageo(area) for area in screen.areas]
    log('animation areas after Outliner width adjustment:', geometry_after_width)

    updated_outliners = [
        area for area in screen.areas
        if area.type == 'OUTLINER' and area.x == 0
    ]

    if not updated_outliners:
        raise RuntimeError(
            'Animation left OUTLINER missing after area_move; areas=' +
            repr(geometry_after_width)
        )

    final_outliner = max(updated_outliners, key=lambda area: area.width)
    final_mode = final_outliner.spaces.active.display_mode
    final_width = final_outliner.width

    log(
        'animation Outliner after width adjustment:',
        'x=', final_outliner.x,
        'width=', final_width,
        'target_width=', target_width,
        'display_mode=', final_mode,
    )

    if final_mode != 'UNIFIED':
        raise RuntimeError(
            'Animation Outliner display_mode is not UNIFIED: ' +
            str(final_mode)
        )

    if abs(final_width - target_width) > 3:
        raise RuntimeError(
            'Animation Outliner width did not reach target: actual=' +
            str(final_width) + ', target=' + str(target_width)
        )

    # Correct the middle/right editor types only when they are reversed.
    middle_properties = [
        area for area in screen.areas
        if area.type == 'PROPERTIES'
        and area.x > 0
        and area.width > 400
    ]

    right_view3d = [
        area for area in screen.areas
        if area.type == 'VIEW_3D' and area.x >= 800
    ]

    if middle_properties and right_view3d:
        middle_area = max(
            middle_properties,
            key=lambda area: area.width,
        )
        right_area = max(
            right_view3d,
            key=lambda area: area.x,
        )

        if middle_area != right_area:
            log(
                'animation editor swap before:',
                'middle=', ageo(middle_area),
                'right=', ageo(right_area),
            )

            middle_area.type = 'VIEW_3D'

            log(
                'animation editor swap:',
                'middle area at',
                (middle_area.x, middle_area.y),
                'changed to VIEW_3D',
            )

            # Re-resolve the right-side area after changing the middle area type.
            right_candidates = [
                area for area in win().screen.areas
                if area.type == 'VIEW_3D' and area.x >= 800
            ]

            if right_candidates:
                right_area = max(
                    right_candidates,
                    key=lambda area: area.x,
                )
                right_area.type = 'PROPERTIES'

                log(
                    'animation editor swap:',
                    'right area at',
                    (right_area.x, right_area.y),
                    'changed to PROPERTIES',
                )
            else:
                log(
                    'animation editor swap could not re-resolve right VIEW_3D area; '
                    'final layout verification will determine success',
                    [ageo(area) for area in win().screen.areas],
                )
        else:
            log(
                'animation editor swap skipped: middle and right selections '
                'resolved to the same area',
                ageo(middle_area),
            )

    else:
        # The layout may already be correct. Check before deciding whether
        # a swap is necessary; do not raise based on the reversed-layout
        # candidates being absent.
        current_middle = [
            area for area in screen.areas
            if area.type == 'VIEW_3D'
            and area.x > 0
            and area.width > 400
        ]

        current_right = [
            area for area in screen.areas
            if area.type == 'PROPERTIES' and area.x >= 800
        ]

        if current_middle and current_right:
            log(
                'animation editor layout already correct; swap not needed:',
                'middle VIEW_3D=', [ageo(area) for area in current_middle],
                'right PROPERTIES=', [ageo(area) for area in current_right],
            )
        else:
            log(
                'animation editor layout is neither the reversed arrangement '
                'nor the verified correct arrangement; leaving editor types '
                'unchanged and checking final layout',
                [ageo(area) for area in screen.areas],
            )

    # Final geometry/type report and postconditions.
    window = win()
    screen = window.screen
    after_geometry = [ageo(area) for area in screen.areas]
    log('animation areas after repair:', after_geometry)

    final_middle = [
        area for area in screen.areas
        if area.type == 'VIEW_3D'
        and area.x > 0
        and area.width > 400
    ]

    final_right = [
        area for area in screen.areas
        if area.type == 'PROPERTIES' and area.x >= 800
    ]

    if not final_middle or not final_right:
        raise RuntimeError(
            'Animation final editor layout is not VIEW_3D wide middle and '
            'PROPERTIES narrow right; '
            'middle VIEW_3D=' + repr([ageo(area) for area in final_middle]) +
            '; right PROPERTIES=' + repr([ageo(area) for area in final_right]) +
            '; areas=' + repr(after_geometry)
        )

    log(
        'animation editor types verified:',
        'middle VIEW_3D=', [ageo(area) for area in final_middle],
        'right PROPERTIES=', [ageo(area) for area in final_right],
    )


def save_outputs():
    """Write startup.blend, workspace templates, and CI artifact copies."""
    log('save_outputs: creating output directories')
    os.makedirs(ASSET_DIR, exist_ok=True)
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    os.makedirs(ARTIFACT_DIR, exist_ok=True)

    log('save_outputs: saving user preferences')
    bpy.ops.wm.save_userpref()
    log('save_outputs: user preferences save returned')

    # Blender 4.2 save_homefile() has no filepath argument.
    # It writes startup.blend into Blender's user CONFIG directory.
    log('save_outputs: calling bpy.ops.wm.save_homefile()')
    bpy.ops.wm.save_homefile()
    log('save_outputs: save_homefile returned')

    config_startup = bpy.utils.user_resource(
        'CONFIG',
        path='startup.blend',
    )

    log('save_outputs: resolved CONFIG startup path:', config_startup)

    if config_startup and os.path.isfile(config_startup):
        source_size = os.path.getsize(config_startup)
        log(
            'save_outputs: CONFIG startup exists:',
            config_startup,
            'size=',
            source_size,
            'bytes',
        )

        log(
            'save_outputs: copying CONFIG startup to repository asset:',
            STARTUP_BLEND,
        )
        shutil.copy2(config_startup, STARTUP_BLEND)

        if not os.path.isfile(STARTUP_BLEND):
            raise RuntimeError(
                'Startup copy did not create destination: ' + STARTUP_BLEND
            )

        log(
            'save_outputs: repository startup copy verified:',
            STARTUP_BLEND,
            'size=',
            os.path.getsize(STARTUP_BLEND),
            'bytes',
        )

    else:
        log(
            'save_outputs: CONFIG startup file is missing:',
            config_startup,
        )
        log(
            'save_outputs: using fallback save_as_mainfile with copy=True:',
            STARTUP_BLEND,
        )

        bpy.ops.wm.save_as_mainfile(
            filepath=STARTUP_BLEND,
            copy=True,
        )

        log('save_outputs: save_as_mainfile fallback returned')

        if not os.path.isfile(STARTUP_BLEND):
            raise RuntimeError(
                'Fallback save_as_mainfile did not create: ' + STARTUP_BLEND
            )

        log(
            'save_outputs: fallback startup file verified:',
            STARTUP_BLEND,
            'size=',
            os.path.getsize(STARTUP_BLEND),
            'bytes',
        )

    for workspace_name in ('Animation', 'Cinematics'):
        log('save_outputs: locating workspace template:', workspace_name)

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

        log(
            'save_outputs: writing workspace template:',
            workspace_name,
            'to',
            template_path,
        )

        bpy.data.libraries.write(
            template_path,
            {workspace},
            fake_user=True,
            compress=True,
        )

        if not os.path.isfile(template_path):
            raise RuntimeError(
                'Workspace template was not created: ' + template_path
            )

        log(
            'save_outputs: workspace template verified:',
            template_path,
            'size=',
            os.path.getsize(template_path),
            'bytes',
        )

    artifact_asset_dir = os.path.join(
        ARTIFACT_DIR,
        'fork-assets',
    )

    artifact_template_dir = os.path.join(
        artifact_asset_dir,
        'layout-templates',
    )

    log('save_outputs: creating artifact directories')
    os.makedirs(artifact_template_dir, exist_ok=True)

    artifact_startup = os.path.join(
        artifact_asset_dir,
        'startup.blend',
    )

    log(
        'save_outputs: copying startup asset to artifact:',
        artifact_startup,
    )

    shutil.copy2(STARTUP_BLEND, artifact_startup)

    if not os.path.isfile(artifact_startup):
        raise RuntimeError(
            'Artifact startup copy was not created: ' + artifact_startup
        )

    log(
        'save_outputs: artifact startup copy verified:',
        artifact_startup,
        'size=',
        os.path.getsize(artifact_startup),
        'bytes',
    )

    for workspace_name in ('Animation', 'Cinematics'):
        filename = workspace_name + '.blend'
        source_template = os.path.join(TEMPLATE_DIR, filename)
        artifact_template = os.path.join(
            artifact_template_dir,
            filename,
        )

        log(
            'save_outputs: copying workspace template to artifact:',
            source_template,
            '->',
            artifact_template,
        )

        shutil.copy2(
            source_template,
            artifact_template,
        )

        if not os.path.isfile(artifact_template):
            raise RuntimeError(
                'Artifact workspace template copy was not created: ' +
                artifact_template
            )

        log(
            'save_outputs: artifact template verified:',
            artifact_template,
            'size=',
            os.path.getsize(artifact_template),
            'bytes',
        )

    log('save_outputs: all startup and workspace files saved')


def set_workspace_for_next_tick(workspace_name, next_phase):
    """
    Perform one workspace switch in this callback.

    The next phase is not executed until a later callback has checked all
    windows for valid workspace and screen pointers.
    """
    if not windows_ready():
        raise RuntimeError(
            'Refusing workspace switch: a window lacks workspace or screen'
        )

    workspace = bpy.data.workspaces.get(workspace_name)

    if workspace is None:
        raise RuntimeError('Workspace not found: ' + workspace_name)

    window = win()

    log_windows('before switching to ' + workspace_name)

    window.workspace = workspace

    PHASE['name'] = next_phase

    log(
        'requested workspace switch to',
        workspace_name,
        '; next phase:',
        next_phase,
    )

    log_windows('immediately after switching to ' + workspace_name)


def verify_after_switch(expected_workspace, next_phase):
    """
    Run in a separate timer callback after a workspace switch.
    """
    log_windows('verify switch to ' + expected_workspace)

    if not windows_ready():
        log('window invariant not ready after workspace switch')
        return POLL_INTERVAL

    window = win()

    if window.workspace.name != expected_workspace:
        log(
            'active workspace not yet expected:',
            window.workspace.name,
            'expected:',
            expected_workspace,
        )
        return POLL_INTERVAL

    PHASE['name'] = next_phase
    log('workspace switch verified:', expected_workspace)

    return 0.1


def fail_build(stage, error):
    import traceback
    traceback.print_exc()

    log('FAILED:', stage, error)

    try:
        open(STATE, 'w').write('error:' + stage)
    except Exception:
        pass

    return None


def build_tick():
    stage = PHASE['name']
    log_windows('build tick ' + stage)

    try:
        if not windows_ready():
            log('waiting: a window lacks workspace or screen')
            return POLL_INTERVAL

        if stage == 'build_animation':
            # This stage creates the Animation layout and duplicate workspace.
            build_animation_layout()
            PHASE['name'] = 'duplicate_cinematics'
            return 0.5

        elif stage == 'duplicate_cinematics':
            duplicate_cinematics_workspace()
            PHASE['name'] = 'switch_to_cinematics'
            return 0.5

        elif stage == 'switch_to_cinematics':
            set_workspace_for_next_tick(
                'Cinematics',
                'verify_cinematics_switch',
            )
            return 0.5

        elif stage == 'verify_cinematics_switch':
            return verify_after_switch(
                'Cinematics',
                'build_cinematics',
            )

        elif stage == 'build_cinematics':
            build_cinematics_layout()
            PHASE['name'] = 'switch_to_animation'
            return 0.5

        elif stage == 'switch_to_animation':
            set_workspace_for_next_tick(
                'Animation',
                'verify_animation_switch',
            )
            return 0.5

        elif stage == 'verify_animation_switch':
            return verify_after_switch(
                'Animation',
                'verify_all_workspaces',
            )

        elif stage == 'verify_all_workspaces':
            log_windows('final workspace verification')

            if not windows_ready():
                return POLL_INTERVAL

            names = [
                workspace.name
                for workspace in bpy.data.workspaces
            ]

            if 'Animation' not in names or 'Cinematics' not in names:
                raise RuntimeError(
                    'Expected Animation and Cinematics workspaces; found ' +
                    repr(names)
                )

            # Keep Animation active for startup.blend.
            # This switch is its own phase; saving happens in a later tick.
            set_workspace_for_next_tick(
                'Animation',
                'verify_final_animation',
            )
            return 0.5

        elif stage == 'verify_final_animation':
            return verify_after_switch(
                'Animation',
                'fix_animation_outliner',
            )

        elif stage == 'fix_animation_outliner':
            # Repair Animation's Outliner and middle/right editor types
            # in its own timer callback after Animation is active.
            fix_animation_outliner()
            PHASE['name'] = 'save'
            return 0.5

        elif stage == 'save':
            log_windows('before save')

            if not windows_ready():
                return POLL_INTERVAL

            # The addon was directly registered in this process.
            # No preference enablement is persisted by this script.
            addon = sys.modules.get('fork_ui_addon')

            if addon is None:
                raise RuntimeError('fork_ui_addon is not imported')

            addon_state = getattr(addon, '_STATE', None)

            if isinstance(addon_state, dict):
                addon_state['dirty'] = False
                addon_state['failed'] = False

            save_outputs()

            # State becomes ready only after every output was written.
            open(STATE, 'w').write('ready')
            log('saved; state=ready; Blender will quit shortly')

            PHASE['name'] = 'quit'
            return 1.5

        elif stage == 'quit':
            log_windows('before quit')
            log('quitting Blender after successful save')
            bpy.ops.wm.quit_blender()
            return None

        else:
            # Preserve the original workspace watcher behavior.
            if os.path.exists(CMD):
                try:
                    cmd = open(CMD).read().strip()
                    os.remove(CMD)
                except Exception:
                    cmd = ''

                if cmd in ('cinematics', 'animation'):
                    # Route watcher requests through the same guarded,
                    # one-switch-per-tick sequence.
                    target = cmd.capitalize()

                    set_workspace_for_next_tick(
                        target,
                        'watcher_verify_' + target,
                    )
                    return 0.5

                elif cmd == 'quit':
                    log('watcher requested quit')
                    bpy.ops.wm.quit_blender()
                    return None

            if stage.startswith('watcher_verify_'):
                target = stage[len('watcher_verify_'):]
                return verify_after_switch(target, 'watcher_idle')

            return 0.35

    except Exception as e:
        return fail_build(stage, e)


def addon_register_tick():
    """Directly register the addon in its own timer callback."""
    log_windows('before direct addon registration')

    try:
        register_addon_directly()

    except Exception as e:
        return fail_build('addon_registration', e)

    log_windows('after direct addon registration')

    # Registration is complete. Wait in later timer callbacks before
    # starting any screen/workspace modifications.
    WAIT['started'] = time.monotonic()
    WAIT['attempts'] = 0
    PHASE['name'] = 'wait_after_addon'

    log('direct addon registration complete; waiting for window invariants')

    bpy.app.timers.register(
        post_addon_wait_tick,
        first_interval=POLL_INTERVAL,
    )

    return None


def post_addon_wait_tick():
    WAIT['attempts'] += 1

    log_windows(
        'post-addon wait poll ' + str(WAIT['attempts'])
    )

    if windows_ready():
        log(
            'all windows have workspace and screen after addon registration',
            'polls=',
            WAIT['attempts'],
        )

        PHASE['name'] = 'build_animation'

        bpy.app.timers.register(
            build_tick,
            first_interval=0.5,
        )

        log('workspace build timer registered')
        return None

    elapsed = time.monotonic() - WAIT['started']

    if elapsed >= 30.0:
        log(
            'ERROR: window workspace/screen invariant not restored within '
            '30 seconds after addon registration',
        )

        open(STATE, 'w').write('error:addon_window_timeout')
        return None

    return POLL_INTERVAL


def initial_gui_tick():
    log_windows('initial GUI readiness poll')

    if windows_ready():
        log('initial GUI window/workspace/screen invariant is ready')

        open(STATE, 'w').write('registering_addon')

        # Registration is deliberately a distinct timer callback.
        bpy.app.timers.register(
            addon_register_tick,
            first_interval=0.1,
        )

        log('direct addon registration timer registered')
        return None

    if WAIT['started'] is None:
        WAIT['started'] = time.monotonic()

    elapsed = time.monotonic() - WAIT['started']

    if elapsed >= GUI_TIMEOUT:
        log(
            'ERROR: no valid GUI window/workspace/screen within',
            GUI_TIMEOUT,
            'seconds',
        )

        open(STATE, 'w').write('error:gui_timeout')
        return None

    return POLL_INTERVAL


# Module body performs no GUI, workspace, screen, or addon operations.
open(STATE, 'w').write('waiting_for_gui')

bpy.app.timers.register(
    initial_gui_tick,
    first_interval=POLL_INTERVAL,
)
