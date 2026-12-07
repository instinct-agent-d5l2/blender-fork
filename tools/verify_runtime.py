"""Fail-loud full-runtime smoke test. Does not certify interactive workflows."""
import bpy, os, tempfile
assert bpy.app.build_options.cycles, 'Cycles missing'
assert bpy.app.build_options.audaspace, 'Audio missing'
assert bpy.app.build_options.codec_ffmpeg, 'FFmpeg missing'
assert bpy.app.build_options.compositor_cpu, 'CPU compositor missing'
assert hasattr(bpy.ops.wm, 'obj_export'), 'OBJ export missing'
assert hasattr(bpy.ops.wm, 'ply_export'), 'PLY export missing'
assert hasattr(bpy.ops.wm, 'stl_export'), 'STL export missing'
sc = bpy.context.scene
sc.render.resolution_x = sc.render.resolution_y = 32
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.cycles.samples = 1
with tempfile.TemporaryDirectory(prefix='Blender smoke ') as d:
    for engine in ('BLENDER_EEVEE_NEXT', 'CYCLES'):
        sc.render.engine = engine
        sc.render.filepath = os.path.join(d, engine + '.png')
        bpy.ops.render.render(write_still=True)
        assert os.path.getsize(sc.render.filepath) > 0
        print('FORK_RENDER_OK', engine, flush=True)
    path = os.path.join(d, 'save and reopen.blend')
    sc['fork_roundtrip_probe'] = 'persisted'
    bpy.ops.wm.save_as_mainfile(filepath=path)
    bpy.ops.wm.open_mainfile(filepath=path)
    assert bpy.context.scene['fork_roundtrip_probe'] == 'persisted'
print('FORK_FULL_RUNTIME_OK', flush=True)
