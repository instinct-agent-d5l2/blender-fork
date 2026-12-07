"""Evaluate native tracking, focus pulling, lens and composition controls."""
import bpy,math,tempfile,os
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.render.use_sequencer=False;sc.render.use_compositing=False
camera=bpy.data.objects.new('Control camera',bpy.data.cameras.new('Control lens'));sc.collection.objects.link(camera);sc.camera=camera;camera.location=(0,-6,3)
target=bpy.data.objects.new('Follow target',None);sc.collection.objects.link(target)
constraint=camera.constraints.new('TRACK_TO');constraint.target=target;constraint.track_axis='TRACK_NEGATIVE_Z';constraint.up_axis='UP_Y'
for frame,point in [(1,(-2,0,1)),(9,(2,1,2))]:target.location=point;target.keyframe_insert('location',frame=frame)
for f in target.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
for frame in (1,5,9):
 sc.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=camera.evaluated_get(dg);t=target.evaluated_get(dg)
 forward=-(e.matrix_world.to_3x3()@Vector((0,0,1))).normalized();direction=(t.matrix_world.translation-e.matrix_world.translation).normalized()
 assert forward.dot(direction)>.99999
# Animated focus distance is actually evaluated, not just a panel property.
camera.data.dof.use_dof=True;camera.data.dof.focus_distance=3;camera.data.dof.keyframe_insert('focus_distance',frame=1);camera.data.dof.focus_distance=11;camera.data.dof.keyframe_insert('focus_distance',frame=9)
for f in camera.data.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
sc.frame_set(5);bpy.context.view_layer.update();assert abs(camera.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.dof.focus_distance-7)<1e-5
camera.data.dof.aperture_fstop=2.8;assert abs(camera.data.dof.aperture_fstop-2.8)<1e-5
camera.data.show_composition_thirds=True;camera.data.show_composition_center=True;assert camera.data.show_composition_thirds and camera.data.show_composition_center
# Focal length changes projected framing for the same camera position.
from bpy_extras.object_utils import world_to_camera_view
sc.frame_set(5);bpy.context.view_layer.update();point=target.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation+Vector((.5,0,0))
camera.data.lens=35;bpy.context.view_layer.update();wide=world_to_camera_view(sc,camera,point)
camera.data.lens=70;bpy.context.view_layer.update();tight=world_to_camera_view(sc,camera,point)
assert abs(tight.x-.5)>abs(wide.x-.5)*1.9
# Orthographic scale changes framing without changing the camera transform.
old=camera.matrix_world.copy();camera.data.type='ORTHO';camera.data.ortho_scale=4;bpy.context.view_layer.update();small=world_to_camera_view(sc,camera,point)
camera.data.ortho_scale=8;bpy.context.view_layer.update();large=world_to_camera_view(sc,camera,point)
assert abs(small.x-.5)>abs(large.x-.5)*1.9 and camera.matrix_world==old
print('CAMERA_TRACK_FOLLOW_WORLD_AIM_FOCUS_PULL_LENS_ORTHOGRAPHIC_FRAMING_NATIVE_GUIDES_OK',flush=True)
