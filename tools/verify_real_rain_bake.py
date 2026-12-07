"""Genuine Rain selected head/jaw/eye bake geometry and retained source/time.
External fixture only, --disable-autoexec. No embedded rig scripts executed.
Rain Rig (CC) Blender Foundation | studio.blender.org
Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0.
"""
import bpy,json
from mathutils import Vector
rig=bpy.data.objects['RIG-rain'];head=bpy.data.objects['GEO-rain-head'];sc=bpy.context.scene
for ob in bpy.context.selected_objects:ob.select_set(False)
rig.hide_set(False);rig.hide_select=False;rig.select_set(True);bpy.context.view_layer.objects.active=rig
if rig.mode!='POSE':bpy.ops.object.mode_set(mode='POSE')
controls=['FK-Head','MSTR-Jaw','TGT-Eyes']
for b in rig.data.bones:b.select=b.name in controls
rig.data.bones.active=rig.data.bones['FK-Head']
def points(frame):
 sc.frame_set(frame);bpy.context.view_layer.update();e=head.evaluated_get(bpy.context.evaluated_depsgraph_get());return [e.matrix_world@v.co for v in e.data.vertices]
frames=[1,5,9,13,17];before={f:points(f) for f in frames};source=rig.animation_data.action
sc.frame_set(7,subframe=.25);camera=sc.camera
r=bpy.ops.fork.bake_motion(start=1,end=17,step=1);assert r=={'FINISHED'},r
assert sc.frame_current==7 and sc.frame_subframe==.25 and sc.camera==camera
assert rig.animation_data.action!=source and source.use_fake_user
errors={f:max((a-b).length for a,b in zip(before[f],points(f))) for f in frames}
assert max(errors.values())<1e-5,errors
print('REAL_RAIN_BAKE_GEOMETRIC_ERRORS',json.dumps(errors),flush=True)
print('REAL_RAIN_BAKE_CONTROL_CONSTRAINTS',[(n,[(c.type,c.mute,c.influence) for c in rig.pose.bones[n].constraints]) for n in controls],flush=True)
