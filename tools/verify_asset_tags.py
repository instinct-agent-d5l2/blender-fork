"""Native asset exact-tag add/remove, no duplicate IDs, reserved metadata preservation and reopen."""
import bpy,tempfile,os,subprocess,json
import fork_assets as a
ob=bpy.context.object;ob.name='Tagged local asset';a._mark(ob,'Characters','original')
a._edit_tag('OBJECT',ob.name,' favourite-like ')
a._edit_tag('OBJECT',ob.name,'one, literal tag')
a._edit_tag('OBJECT',ob.name,'one, literal tag')
assert len([t for t in ob.asset_data.tags if t.name=='one, literal tag'])==1
assert not ob.asset_data.tags.get('one')
assert bpy.ops.fork.asset_favourite(kind='OBJECT',name=ob.name)=={'FINISHED'}
objects={o.as_pointer() for o in bpy.data.objects}
assert bpy.ops.fork.asset_tag(kind='OBJECT',name=ob.name,tag='original',operation='REMOVE')=={'FINISHED'}
assert not ob.asset_data.tags.get('original')
assert ob.asset_data.tags.get('favourite') and ob.asset_data.tags.get('category:Characters')
for tag,remove in [('favourite',True),('category:Characters',True),(' ',False),('missing',True)]:
 before=[t.name for t in ob.asset_data.tags]
 try:a._edit_tag('OBJECT',ob.name,tag,remove);raise AssertionError('Invalid mutation accepted')
 except ValueError:pass
 assert before==[t.name for t in ob.asset_data.tags]
plain=bpy.data.materials.new('Unmarked');plain.use_fake_user=True
try:a._edit_tag('MATERIAL',plain.name,'new');raise AssertionError('Unmarked accepted')
except ValueError:pass
root=tempfile.mkdtemp(prefix='asset-tag-');path=os.path.join(root,'tagged.blend');bpy.ops.wm.save_as_mainfile(filepath=path)
code="import bpy;ob=bpy.data.objects['Tagged local asset'];tags={t.name for t in ob.asset_data.tags};assert tags=={'category:Characters','favourite','favourite-like','one, literal tag'},tags"
r=subprocess.run([bpy.app.binary_path,'-b',path,'--disable-autoexec','--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stdout+r.stderr
# Linked library tags cannot be changed, and no local replacement is silently created.
library=os.path.join(root,'tag-library.blend');bpy.data.libraries.write(library,{ob},fake_user=True)
with bpy.data.libraries.load(library,link=True) as (source,dest):dest.objects=['Tagged local asset']
linked=dest.objects[0];before=[t.name for t in linked.asset_data.tags]
try:a._edit_tag('OBJECT',linked.name,'forbidden');raise AssertionError('Linked accepted')
except ValueError:pass
assert before==[t.name for t in linked.asset_data.tags]
assert objects=={o.as_pointer() for o in bpy.data.objects if not o.library}
print('ASSET_EXACT_TAG_EDIT_RESERVED_METADATA_NO_DUPLICATES_LINKED_GUARD_REOPEN_OK',flush=True)
