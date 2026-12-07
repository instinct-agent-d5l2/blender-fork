"""Real Rain packed project copy, source hash/path/dirty and declared tile retention.
Run on the local Rain CC-BY4.0 fixture with --disable-autoexec.
Rain Rig (CC) Blender Foundation | studio.blender.org
Source https://studio.blender.org/characters/rain/v3/
"""
import bpy,os,json,hashlib
import fork_project_package as p
import fork_dependencies as d
source=bpy.data.filepath;before=hashlib.sha256(open(source,'rb').read()).hexdigest();dirty=bpy.data.is_dirty
rows=d._scan(bpy.context.scene);assert all(r[2] in {'FOUND','PACKED'} for r in rows),rows
destination=os.environ['FORK_RAIN_PACKED_DESTINATION']
size=p._package(bpy.context.scene,destination)
assert bpy.data.filepath==source and bpy.data.is_dirty==dirty
assert hashlib.sha256(open(source,'rb').read()).hexdigest()==before
assert not any(i.packed_file or i.packed_files for i in bpy.data.images if i.source not in {'GENERATED','VIEWER'})
print('REAL_RAIN_PACKED_SEPARATE_COPY_ORIGINAL_UNTOUCHED',size,flush=True)
