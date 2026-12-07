"""Destructive, isolated test scene only: run Blender with --factory-startup.
Tests data operations, native project persistence and measured candidate checks.
Does not certify artistic intent, UI gestures or playback/audio sync.
"""
import bpy, tempfile, os
import fork_features as f
sc = bpy.context.scene
initial_objects = {o.as_pointer() for o in sc.objects}
sc.timeline_markers.clear()
sc.frame_set(10)
assert bpy.ops.fork.shot_add() == {'FINISHED'}
m = sc.timeline_markers[0]
assert m['fork_shot']
assert bpy.ops.fork.shot_edit(marker=m.name, shot_name='Opening', start=10, end=21,
    description='Wide establishing', notes='Keep horizon', continuity='Prop on left', transition='Hard cut') == {'FINISHED'}
m = sc.timeline_markers['Opening']
assert m['fork_end'] == 21 and m['fork_notes'] == 'Keep horizon'
assert bpy.ops.fork.shot_template(marker=m.name) == {'FINISHED'}
sc.frame_set(30)
assert bpy.ops.fork.shot_from_template(template='Opening') == {'FINISHED'}
assert sc.timeline_markers['Opening.002']['fork_end'] == 41
sc.frame_set(50)
assert bpy.ops.fork.shot_reuse(marker='Opening') == {'FINISHED'}
assert sc.timeline_markers['Opening.003']['fork_end'] == 61
# Stored template restores the same camera, not a duplicate scene or object.
assert sc.timeline_markers['Opening.002'].camera == m.camera
assert {o.as_pointer() for o in sc.objects} == initial_objects
with tempfile.TemporaryDirectory(prefix='Shot test ') as d:
    path = os.path.join(d, 'shot round trip.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    assert sc.timeline_markers['Opening']['fork_continuity'] == 'Prop on left'
    assert sc['fork_shot_templates']['Opening']['duration'] == 12
ob = bpy.data.objects.new('Motion probe', None)
sc.collection.objects.link(ob)
for obj in sc.objects: obj.select_set(False)
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
for frame, x in ((1, 0), (2, .2), (3, 0), (4, .2)):
    ob.location = (x, 0, 0)
    ob.keyframe_insert('location', frame=frame)
for fc in ob.animation_data.action.fcurves:
    for k in fc.keyframe_points:
        k.interpolation = 'LINEAR'
sc.frame_set(20)
old_camera = sc.camera
issues = f._sample_motion(bpy.context, 1, 4, 0, .05, .02, .01)
assert sum('sliding' in i for i in issues) == 3, issues
assert sum('jitter' in i for i in issues) == 2, issues
assert sc.frame_current == 20 and sc.camera == old_camera
assert not f._sample_motion(bpy.context, 1, 4, 10, .05, .5, .5)
try:
    f._sample_motion(bpy.context, 4, 1, 0, .05, .02, .01)
    raise AssertionError('Reversed frame range accepted')
except ValueError:
    pass
print('FORK_SHOT_METADATA_AND_MOTION_OK', flush=True)

# Exact broken-reference checks, including pose-bone constraints.
ob=bpy.context.active_object
con=ob.constraints.new('COPY_LOCATION');con.name='MissingTarget'
assert any('MissingTarget' in s for s in f._constraint_issues(ob))
con.target=scam=bpy.context.scene.camera
assert not f._constraint_issues(ob)
# A valid solver without a generic target must not be called broken just
# because its RNA uses tracking data rather than a target property.
solver=ob.constraints.new('CAMERA_SOLVER');solver.name='ValidNoTargetProperty'
assert not any('ValidNoTargetProperty' in s for s in f._constraint_issues(ob))
ob.keyframe_insert('location',frame=1)
a=ob.animation_data.action;a.fcurves.new('missing_property')
assert any('missing_property' in s for s in f._animation_reference_issues())
assert not any('path location' in s for s in f._animation_reference_issues())
# Check a pose constraint as well as the armature object.
bpy.ops.object.armature_add();rig=bpy.context.active_object
c=rig.pose.bones[0].constraints.new('COPY_ROTATION');c.name='BoneMissing'
assert any('BoneMissing' in s for s in f._constraint_issues(rig))


print('FORK_REFERENCE_CONSTRAINT_OK', flush=True)
