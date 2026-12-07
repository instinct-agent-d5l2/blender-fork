
"""Background acceptance for the shared Scene + Sequence panel (right-hand 3D View N-panel).

Run with Blender 4.2.23:
  blender -b --factory-startup --python-exit-code 1 --python tools/verify_unified_hierarchy.py
"""
import bpy
import os
import subprocess
import tempfile
import traceback

passes = 0
fails = 0

def check(condition, label):
    global passes, fails
    if condition:
        passes += 1
        print("PASS:", label, flush=True)
    else:
        fails += 1
        print("FAIL:", label, flush=True)

try:
    import fork_unified_hierarchy as unified
    check(getattr(bpy, "_fork_unified_hierarchy_registered", False), "startup module self-registers")
    check(getattr(bpy, "_fork_unified_hierarchy_version", None) == 4,
          "startup module reports expected implementation version")
    check(unified.FORK_PT_unified_hierarchy.bl_space_type == "VIEW_3D", "panel uses native 3D View")
    check(unified.FORK_PT_unified_hierarchy.bl_region_type == "UI", "panel is in the 3D View sidebar UI region")
    check(getattr(bpy.types, "FORK_PT_unified_hierarchy", None) is unified.FORK_PT_unified_hierarchy,
          "panel class is registered with Blender")
    check(unified.FORK_PT_unified_hierarchy.bl_category == "Hierarchy", "panel category is Hierarchy")

    scene = bpy.context.scene
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    a = bpy.data.objects.new("Hierarchy Alpha", bpy.data.meshes.new("AlphaMesh"))
    b = bpy.data.objects.new("Hierarchy Beta", bpy.data.meshes.new("BetaMesh"))
    scene.collection.objects.link(a)
    scene.collection.objects.link(b)
    bpy.context.view_layer.objects.active = a
    a.select_set(True)

    result = bpy.ops.fork.unified_object_select(name=b.name, extend=False)
    check(result == {"FINISHED"} and b.select_get() and not a.select_get(),
          "single selection selects exactly the requested native object")
    result = bpy.ops.fork.unified_object_select(name=a.name, extend=True)
    check(result == {"FINISHED"} and a.select_get() and b.select_get(),
          "extend selection supports multi-select without duplicating objects")

    result = bpy.ops.fork.unified_visibility(name=b.name, hidden=True)
    check(result == {"FINISHED"} and b.hide_get(), "per-object viewport hide")
    result = bpy.ops.fork.unified_visibility(name=b.name, hidden=False)
    check(result == {"FINISHED"} and not b.hide_get(), "per-object viewport reveal")

    # Hiding an object in Blender can remove it from the current selection.
    # The visibility test above therefore invalidates the selection precondition
    # for _assign(), which intentionally operates on context.selected_objects.
    # Re-establish the exact two-object selection so this test measures role
    # assignment rather than the side effect of the preceding hide operation.
    for selected in list(bpy.context.selected_objects):
        selected.select_set(False)
    a.select_set(True)
    b.select_set(True)
    bpy.context.view_layer.objects.active = a
    check(a.select_get() and b.select_get(),
          "role assignment setup selects both native test objects")

    import fork_hierarchy
    role_collection = fork_hierarchy._assign(bpy.context, "Characters")
    # Use collection name lookup and Blender datablock pointers. Python `is`
    # compares wrapper identity, which is not the datablock identity contract.
    role_a = role_collection.objects.get(a.name)
    role_b = role_collection.objects.get(b.name)
    check(role_a is not None and role_b is not None
          and role_a.as_pointer() == a.as_pointer()
          and role_b.as_pointer() == b.as_pointer(),
          "existing explicit role organization remains compatible")
    check(a.get("fork_scene_role") == "Characters" and b.get("fork_scene_role") == "Characters",
          "role metadata remains on native objects")
    scene.fork_unified_role = "Characters"
    check(unified._collection_has_matches(bpy.context, scene.collection),
          "native collection tree retains role-filtered collection ancestry")
    scene.fork_unified_role = "ALL"

    marker_shot = scene.timeline_markers.new("Unified Shot", frame=12)
    marker_shot["fork_shot"] = True
    marker_event = scene.timeline_markers.new("Unified Event", frame=18)
    check(("SHOT", "Unified Shot", 12, marker_shot) in unified._sequence_items(bpy.context),
          "camera-less explicit shots appear in unified sequence data")
    check(("EVENT", "Unified Event", 18, marker_event) in unified._sequence_items(bpy.context),
          "ordinary markers remain events, not shots")

    result = bpy.ops.fork.unified_sequence_select(kind="SHOT", name=marker_shot.name, extend=False)
    check(result == {"FINISHED"} and marker_shot.select and scene.frame_current == 12,
          "shot selection updates native marker and current frame")
    result = bpy.ops.fork.unified_sequence_select(kind="EVENT", name=marker_event.name, extend=True)
    check(result == {"FINISHED"} and marker_event.select and marker_shot.select,
          "timeline selection can extend across native markers")

    # Blender permits duplicate timeline marker names. The hierarchy row must
    # select the exact row's marker, not the first marker returned by .get(name).
    duplicate_a = scene.timeline_markers.new("Duplicate Marker", frame=40)
    duplicate_b = scene.timeline_markers.new("Duplicate Marker", frame=50)
    duplicate_items = [item for item in unified._sequence_items(bpy.context)
                       if item[0] == "EVENT" and item[1] == "Duplicate Marker"]
    marker_index = next(index for index, marker in enumerate(scene.timeline_markers)
                        if marker.as_pointer() == duplicate_b.as_pointer())
    result = bpy.ops.fork.unified_sequence_select(
        kind="EVENT", name=duplicate_b.name, marker_index=marker_index,
        marker_frame=duplicate_b.frame, extend=False)
    check(len(duplicate_items) == 2 and result == {"FINISHED"}
          and duplicate_b.select and not duplicate_a.select
          and scene.frame_current == 50,
          "duplicate marker names select the exact indexed row")
    frame_before_ambiguous = scene.frame_current
    # Blender's bpy.ops wrapper raises RuntimeError when an operator reports
    # ERROR, even when the operator's execute() result is CANCELLED. Treat that
    # exception as the observable refusal and verify that it did not mutate state.
    ambiguous_error = None
    try:
        bpy.ops.fork.unified_sequence_select(
            kind="EVENT", name="Duplicate Marker", extend=False)
    except RuntimeError as error:
        ambiguous_error = str(error)
    check(ambiguous_error is not None
          and "Marker name is ambiguous" in ambiguous_error
          and scene.frame_current == frame_before_ambiguous
          and duplicate_b.select and not duplicate_a.select,
          "ambiguous name-only marker selection reports refusal without changing state")

    editor = scene.sequence_editor_create()
    strip = editor.sequences.new_effect(
        name="Unified Color Strip", type="COLOR", channel=1, frame_start=4, frame_end=14
    )
    result = bpy.ops.fork.unified_sequence_select(kind="STRIP", name=strip.name, extend=False)
    check(result == {"FINISHED"} and strip.select and editor.active_strip == strip
          and scene.frame_current == strip.frame_final_start,
          "native sequence strip selection updates active strip and frame")

    # Save/reopen proves native object data and marker state persist; UI interaction
    # and Asset Browser drag/drop are covered by the separate manual GUI protocol.
    temp = tempfile.mkdtemp(prefix="fork-unified-hierarchy-")
    blend_path = os.path.join(temp, "unified-hierarchy.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    expr = (
        "import bpy; "
        "a=bpy.data.objects.get('Hierarchy Alpha'); "
        "b=bpy.data.objects.get('Hierarchy Beta'); "
        "assert a and b; "
        "role=bpy.data.collections.get('Characters'); "
        "assert role and role.objects.get(a.name) and role.objects.get(b.name); "
        "assert a.get('fork_scene_role') == 'Characters' and b.get('fork_scene_role') == 'Characters'; "
        "shot=bpy.context.scene.timeline_markers.get('Unified Shot'); "
        "event=bpy.context.scene.timeline_markers.get('Unified Event'); "
        "assert shot and shot.frame == 12 and shot.get('fork_shot', False); "
        "assert event and event.frame == 18 and not event.get('fork_shot', False); "
        "strip=bpy.context.scene.sequence_editor.sequences_all.get('Unified Color Strip'); "
        "assert strip and strip.type == 'COLOR' and strip.frame_final_start == 4"
    )
    proc = subprocess.run(
        [bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1",
         blend_path, "--python-expr", expr],
        capture_output=True, text=True, timeout=120
    )
    check(proc.returncode == 0, "save/reopen preserves native hierarchy objects and timeline markers")
    if proc.returncode != 0:
        print(proc.stdout, flush=True)
        print(proc.stderr, flush=True)

except Exception:
    fails += 1
    traceback.print_exc()

status = "PASS" if fails == 0 else "FAIL"
print("RESULT %s passes=%d fails=%d" % (status, passes, fails), flush=True)
if fails:
    raise SystemExit(1)
