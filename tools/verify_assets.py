import bpy,tempfile,os,subprocess
import fork_assets as a
root=tempfile.mkdtemp(prefix='native-assets-');project=os.path.join(root,'Project.blend')
ob=bpy.context.object;ob.name='Hero asset'
mat=bpy.data.materials.new('Surface asset');act=bpy.data.actions.new('Action asset');collection=bpy.data.collections.new('Set asset')
for item in (ob,mat,act,collection):a._mark(item,'Characters','hero, reusable')
assert len(list(a._all()))>=4
assert a._matches(ob,'hero','Characters',False)
assert not a._matches(ob,'hero','Materials',False)
assert not a._matches(ob,'hero','Characters',True)
assert bpy.ops.fork.asset_favourite(kind='OBJECT',name=ob.name)=={'FINISHED'}
assert a._matches(ob,'hero','Characters',True)
a._mark(ob,'Models','hero');assert not a._matches(ob,'','Characters',False) and a._matches(ob,'','Models',True)
assert len([t for t in ob.asset_data.tags if t.name=='hero'])==1
# Project and exported native library preserve the metadata and asset IDs.
bpy.ops.wm.save_as_mainfile(filepath=project)
path=os.path.join(root,'Library.blend');assert bpy.ops.fork.asset_export(filepath=path)=={'FINISHED'}
assert bpy.data.filepath==project
with bpy.data.libraries.load(path,link=False) as (source,dest):
 assert ob.name in source.objects and mat.name in source.materials and act.name in source.actions and collection.name in source.collections
code="import bpy;ob=bpy.data.objects['Hero asset'];assert ob.asset_data;assert ob.asset_data.tags.get('favourite');assert ob.asset_data.tags.get('category:Models')"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
# No duplicate scene object is created by metadata/favourite operations.
objects={o.as_pointer() for o in bpy.data.objects}
assert bpy.ops.fork.asset_favourite(kind='OBJECT',name=ob.name)=={'FINISHED'}
assert objects=={o.as_pointer() for o in bpy.data.objects}
before_scene=bpy.context.scene;before_frame=before_scene.frame_current
assert bpy.ops.fork.asset_browser()=={'FINISHED'}
area=next(x for x in bpy.context.window.screen.areas if x.type=='FILE_BROWSER' and x.ui_type=='ASSETS')
assert bpy.context.scene==before_scene and before_scene.frame_current==before_frame
with bpy.context.temp_override(area=area):assert bpy.ops.fork.asset_browser_return()=={'FINISHED'}
assert area.type in {'SEQUENCE_EDITOR','DOPESHEET_EDITOR'}
assert objects=={o.as_pointer() for o in bpy.data.objects}
print('NATIVE_ASSET_MARK_TAG_CATEGORY_SEARCH_FAVOURITE_LIBRARY_PERSISTENCE_OK',flush=True)
