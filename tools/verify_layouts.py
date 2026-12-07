"""Exercise native layout-only save/append without project replacement.
Use only isolated --factory-startup. Not an interactive gesture acceptance test.
"""
import bpy,tempfile,os,hashlib
import fork_layouts as f
scene=bpy.context.scene
scene['layout_identity_probe']='preserved'
scene.frame_set(19)
objects={o.as_pointer() for o in bpy.data.objects}
scenes={s.as_pointer() for s in bpy.data.scenes}
with tempfile.TemporaryDirectory(prefix='Layout probes ') as d:
    path=os.path.join(d,'layout backup.blend')
    original=bpy.context.workspace
    f._backup_workspace(original,path)
    assert os.path.getsize(path)>0
    restored=f._append_layout(path,original.name)
    assert restored!=original and restored.screens
    assert original in bpy.data.workspaces.values()
    for kind in ('Animation','Cinematics','Layout'):
        assert bpy.ops.fork.layout_clean_copy(kind=kind)=={'FINISHED'}
    assert objects=={o.as_pointer() for o in bpy.data.objects}
    assert scenes=={s.as_pointer() for s in bpy.data.scenes}
    assert bpy.context.scene==scene and scene['layout_identity_probe']=='preserved' and scene.frame_current==19
    try:
        f._append_layout(path,'No such workspace')
        raise AssertionError('Missing workspace was accepted')
    except ValueError:pass
    project=os.path.join(d,'current project.blend')
    bpy.ops.wm.save_as_mainfile(filepath=project)
    digest=hashlib.sha256(open(project,'rb').read()).hexdigest()
    try:
        bpy.ops.fork.layout_backup(filepath=project)
        raise AssertionError('Current project overwrite was allowed')
    except RuntimeError as e:
        assert 'separate layout file' in str(e)
    assert hashlib.sha256(open(project,'rb').read()).hexdigest()==digest
print('LAYOUT_BACKUP_CLEAN_COPY_SCENE_IDENTITY_AND_PROJECT_GUARD_OK',flush=True)
