"""Object-colored onion wire setting is explicit and scoped to one viewport."""
import bpy,runpy,os
runpy.run_path(os.path.join(os.path.dirname(__file__),'verify_onion_skin.py'),run_name='__main__')
views=[a.spaces.active for screen in bpy.data.screens for a in screen.areas if a.type=='VIEW_3D']
assert len(views)>=2
for sp in views:sp.shading.wireframe_color_type='THEME'
before=[sp.shading.wireframe_color_type for sp in views]
views[0].shading.wireframe_color_type='OBJECT'
assert views[0].shading.wireframe_color_type=='OBJECT'
assert [sp.shading.wireframe_color_type for sp in views[1:]]==before[1:]
views[0].shading.wireframe_color_type=before[0]
print('EXPLICIT_PER_VIEWPORT_NATIVE_ONION_WIRE_COLOR_CONTROL_OK',flush=True)
