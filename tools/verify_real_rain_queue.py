"""Local genuine-character test. Rain Rig (CC) Blender Foundation | studio.blender.org
Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0.
No embedded scripts are executed.
"""
import bpy,math,json,os
from mathutils import Vector
import fork_pose_library as poses
sc=bpy.context.scene;rig=bpy.data.objects['RIG-rain'];head=bpy.data.objects['GEO-rain-head']
for ob in bpy.context.selected_objects:ob.select_set(False)
rig.hide_set(False);rig.hide_select=False;rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='POSE')
controls=['FK-Head','MSTR-Jaw','TGT-Eyes']
for bone in rig.data.bones:bone.select=bone.name in controls
rig.data.bones.active=rig.data.bones['FK-Head']
def verts():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=head.evaluated_get(dg)
 return [e.matrix_world@v.co for v in e.data.vertices]
base=verts()
poses._save(bpy.context,'Rain reference')
bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=True;sc.cycles.device='CPU'
sc.render.resolution_x=320;sc.render.resolution_y=320;sc.render.resolution_percentage=100;sc.render.use_sequencer=False;sc.render.use_compositing=False
sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='Standard'
for ob in sc.objects:
 if ob.type=='MESH':
  for mod in ob.modifiers:
   if mod.type=='SUBSURF':mod.render_levels=min(mod.render_levels,1)
center=sum(base,Vector())/len(base);print('HEAD_BOUNDS_CENTER',list(center),flush=True)
cam=bpy.data.objects.new('Acceptance camera',bpy.data.cameras.new('Acceptance camera'));sc.collection.objects.link(cam)
cam.location=center+Vector((0,-1.8,.05));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=65;sc.camera=cam
sc.world=bpy.data.worlds.new('Acceptance studio world');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.25,.25,.25,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.7
for name,offset,power in [('Key',(-1,-2,2),400),('Fill',(1,-1,.6),170),('Rim',(0,1,1.5),300)]:
 light=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'));sc.collection.objects.link(light);light.location=center+Vector(offset);light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler();light.data.energy=power;light.data.shape='DISK';light.data.size=2

import fork_render_queue as q,time
root=os.environ['FORK_RAIN_EVIDENCE'];os.makedirs(root,exist_ok=True)
sc.frame_set(7,subframe=.25);original=(bpy.data.filepath,sc.frame_current,sc.frame_subframe,sc.camera,sc.render.filepath)
job=q._add(bpy.context,1,2,100,root)
end=time.monotonic()+100
while time.monotonic()<end:
 q._tick()
 if job['status'] in {'DONE','FAILED'}:break
 time.sleep(.2)
assert job['status']=='DONE',job
while q.PROCESS:q._tick();time.sleep(.1)
assert original==(bpy.data.filepath,sc.frame_current,sc.frame_subframe,sc.camera,sc.render.filepath)
with open(os.path.join(job['folder'],'progress.json')) as f:assert json.load(f)['engine']=='CYCLES'
for frame in (1,2):
 path=os.path.join(job['output'],'frame_%06d.png'%frame);image=bpy.data.images.load(path);assert tuple(image.size)==(320,320)
print('REAL_RAIN_BACKGROUND_CYCLES_2FRAME_QUEUE_ORIGINAL_STATE_OK',job['output'],flush=True)
