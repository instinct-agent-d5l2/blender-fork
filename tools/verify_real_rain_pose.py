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
root=os.path.abspath(os.environ.get('FORK_RAIN_EVIDENCE','rain-evidence'));os.makedirs(root,exist_ok=True);rows=[]
for name in ('reference','pose','restored'):
 if name=='pose':
  rig.pose.bones['FK-Head'].rotation_mode='XYZ';rig.pose.bones['FK-Head'].rotation_euler.z=.2
  rig.pose.bones['MSTR-Jaw'].rotation_mode='XYZ';rig.pose.bones['MSTR-Jaw'].rotation_euler.x=.14
  rig.pose.bones['TGT-Eyes'].location.x=.025
 elif name=='restored':poses._apply(bpy.context,'Rain reference')
 points=verts();delta=max((a-b).length for a,b in zip(base,points));rows.append({'state':name,'max_head_vertex_world_delta':delta})
 if name=='pose':assert delta>.001,'Real character head did not deform'
 if name=='restored':assert delta<1e-5,'Pose restore changed real character mesh'
 sc.render.filepath=root+'/rain-'+name+'.png';bpy.ops.render.render(write_still=True)
open(root+'/rain-evidence.json','w').write(json.dumps(rows,indent=2))
print('REAL_RAIN_CHARACTER_POSE_SAVE_CHANGE_APPLY_EVALUATED_MESH_AND_RENDER_OK',json.dumps(rows),flush=True)
