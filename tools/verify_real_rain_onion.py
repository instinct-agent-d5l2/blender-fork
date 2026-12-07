"""Real Rain evaluated deformed-head onion capture and nonmutation check.
External fixture, --disable-autoexec. Rain Rig (CC) Blender Foundation | studio.blender.org
Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0.
"""
import bpy,json,os,tempfile,subprocess
from mathutils import Vector
import fork_onion_skin as o
sc=bpy.context.scene;rig=bpy.data.objects['RIG-rain'];head=bpy.data.objects['GEO-rain-head']
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
for ob in bpy.context.selected_objects:ob.select_set(False)
head.hide_set(False);head.hide_select=False;head.select_set(True);bpy.context.view_layer.objects.active=head
source=rig.animation_data.action;mesh=head.data;original_vertices=[tuple(v.co) for v in mesh.vertices]
keys=[(c.data_path,c.array_index,[tuple(p.co) for p in c.keyframe_points]) for c in source.fcurves]
def evaluated(frame):
 sc.frame_set(frame,subframe=.25);bpy.context.view_layer.update();e=head.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return [e.matrix_world@v.co for v in e.data.vertices]
reference={5:evaluated(5),13:evaluated(13)}
# Marker evaluation may not replace a manually chosen active camera.
bound=bpy.data.objects.new('Bound camera',bpy.data.cameras.new('Bound camera'));sc.collection.objects.link(bound)
manual=bpy.data.objects.new('Manual camera',bpy.data.cameras.new('Manual camera'));sc.collection.objects.link(manual)
marker=sc.timeline_markers.new('Onion camera cut',frame=1);marker.camera=bound
sc.frame_set(9,subframe=.25);sc.camera=manual;selected={ob.name for ob in bpy.context.selected_objects}
made=o._capture(bpy.context,1,1,4)
assert sc.frame_current==9 and sc.frame_subframe==.25 and sc.camera==manual
assert head.data==mesh and original_vertices==[tuple(v.co) for v in mesh.vertices]
assert rig.animation_data.action==source and keys==[(c.data_path,c.array_index,[tuple(p.co) for p in c.keyframe_points]) for c in source.fcurves]
assert bpy.context.object==head and selected=={ob.name for ob in bpy.context.selected_objects}
errors={}
for ghost in made:
 frame=ghost['fork_onion_frame'];points=[ghost.matrix_world@v.co for v in ghost.data.vertices]
 assert len(points)==len(reference[frame])
 errors[frame]=max((a-b).length for a,b in zip(reference[frame],points))
 assert errors[frame]<1e-6
 assert ghost.hide_render and ghost.hide_select and ghost.display_type=='WIRE'
# Fresh process retains actual evaluated snapshot geometry without requiring regenerated rig scripts.
root=os.environ.get('FORK_RAIN_EVIDENCE') or tempfile.mkdtemp(prefix='rain-onion-');os.makedirs(root,exist_ok=True)
project=os.path.join(root,'rain-onions.blend');bpy.ops.wm.save_as_mainfile(filepath=project)
refpath=os.path.join(root,'reference.json')
with open(refpath,'w') as f:json.dump({str(k):[list(p) for p in v] for k,v in reference.items()},f)
code="""import bpy,json
from mathutils import Vector
with open(REF) as f:ref=json.load(f)
ghosts=[ob for ob in bpy.context.scene.objects if ob.get('fork_onion_snapshot')]
assert len(ghosts)==2
for ghost in ghosts:
 points=ref[str(ghost['fork_onion_frame'])]
 assert max((Vector(a)-ghost.matrix_world@v.co).length for a,v in zip(points,ghost.data.vertices))<1e-6
 assert ghost.hide_render and ghost.hide_select and ghost.display_type=='WIRE'
print('REAL_RAIN_ONION_GEOMETRY_FRESH_REOPEN_OK',flush=True)
""".replace('REF',repr(refpath))
p=subprocess.run([bpy.app.binary_path,'-b','--disable-autoexec',project,'--python-exit-code','1','--python-expr',code],capture_output=True,text=True,timeout=90)
with open(os.path.join(root,'reopen.log'),'w') as f:f.write(p.stdout+p.stderr)
assert p.returncode==0,p.stdout+p.stderr
# Cleanup removes only generated ghosts, not genuine rig/mesh or user data sharing collection.
col=next(c for c in sc.collection.children if c.get('fork_onion_collection'));ordinary=bpy.data.objects.new('User item',None);col.objects.link(ordinary)
o._clear(sc)
assert ordinary.name in sc.objects and head.name in sc.objects and rig.name in sc.objects
assert not [ob for ob in sc.objects if ob.get('fork_onion_snapshot')]
print('REAL_RAIN_EVALUATED_HEAD_ONION_EXACT_GEOMETRY_STATE_SOURCE_REOPEN_SAFE_CLEAR_OK',json.dumps(errors),flush=True)
