"""Full-runtime camera thumbnail pack/reopen and native dissolve pixel smoke.
Only on an isolated --factory-startup scene. No interactive workflow claim.
"""
import bpy, tempfile, os
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 1
sc.render.use_sequencer = True
sc.frame_set(10,subframe=.5)
sc.timeline_markers.clear()
m = sc.timeline_markers.new('Thumbnail', frame=1)
m.camera = sc.camera
r = sc.render
before = (sc.camera, sc.frame_current, sc.frame_subframe, r.resolution_x, r.resolution_y,
          r.resolution_percentage, r.filepath, r.image_settings.file_format, r.use_sequencer)
assert bpy.ops.fork.shot_thumbnail(marker=m.name) == {'FINISHED'}
assert before == (sc.camera, sc.frame_current, sc.frame_subframe, r.resolution_x, r.resolution_y,
                  r.resolution_percentage, r.filepath, r.image_settings.file_format, r.use_sequencer)
image_name = m['fork_thumbnail']
img = bpy.data.images[image_name]
assert img.packed_file and tuple(img.size) == (128, 72)
assert max(img.pixels[:]) > 0
with tempfile.TemporaryDirectory(prefix='Thumbnail test ') as d:
    path = os.path.join(d, 'packed shot.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    name = sc.timeline_markers['Thumbnail']['fork_thumbnail']
    assert bpy.data.images[name].packed_file
    assert tuple(bpy.data.images[name].size) == (128, 72)
    sc.sequence_editor_clear()
    editor = sc.sequence_editor_create()
    a = editor.sequences.new_effect('Red', 'COLOR', 1, 1, frame_end=25)
    a.color = (1, 0, 0)
    b = editor.sequences.new_effect('Blue', 'COLOR', 2, 13, frame_end=37)
    b.color = (0, 0, 1)
    for strip in editor.sequences:
        strip.select = True
    assert bpy.ops.fork.shot_dissolve() == {'FINISHED'}
    effect = editor.active_strip
    assert effect.type == 'GAMMA_CROSS'
    assert (effect.frame_final_start, effect.frame_final_end) == (13, 25)
    assert effect.input_1 == a and effect.input_2 == b
    assert effect.select and not a.select and not b.select
    sc.view_settings.view_transform = 'Standard'
    r = sc.render
    r.resolution_x = r.resolution_y = 16
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    r.filepath = os.path.join(d, 'dissolve.png')
    sc.frame_set(19)
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(r.filepath)
    i = 4 * (8 * 16 + 8)
    red, green, blue, alpha = image.pixels[i:i+4]
    assert red > .1 and blue > .1 and green < .01, (red, green, blue)
print('FORK_PACKED_THUMBNAIL_AND_DISSOLVE_OK', flush=True)

# Controlled render failure: confirm restoration without changing production.
sc=bpy.context.scene;m=sc.timeline_markers.new('Failure',frame=2);m.camera=sc.camera
sc.frame_set(12,subframe=.25);r=sc.render
before=(sc.camera,sc.frame_current,sc.frame_subframe,r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,r.image_settings.file_format,r.use_sequencer)
# Patch the callable wrapper, not a temporary bpy.ops namespace instance.
g=type(bpy.ops.render.render).__call__.__globals__;old=g['_op_call']
def fail(name,*args,**kwargs):
 if name=='render.render':raise RuntimeError('Controlled render failure')
 return old(name,*args,**kwargs)
g['_op_call']=fail
try:
 try:bpy.ops.fork.shot_thumbnail(marker=m.name)
 except RuntimeError as e:assert 'Controlled render failure' in str(e)
finally:g['_op_call']=old
assert before==(sc.camera,sc.frame_current,sc.frame_subframe,r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,r.image_settings.file_format,r.use_sequencer)
assert not m.get('fork_thumbnail')


print('FORK_THUMBNAIL_FAILURE_RESTORE_OK', flush=True)
