"""Convertir la biblioteca de autoría en un editable que abre directamente la escena."""
import bpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
assert bpy.app.background,'Solo ejecutar en un Blender background independiente.'
s=bpy.data.scenes['ESPRESSO · Sueños Coffee']
if bpy.context.window:bpy.context.window.scene=s
for other in list(bpy.data.scenes):
    if other!=s and not other.objects:bpy.data.scenes.remove(other)
s.frame_set(1)
for ob in s.objects:ob.select_set(False)
control=s.objects['CTRL_Portafiltro_Unico'];control.select_set(True);s.view_layers[0].objects.active=control
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective=next(i.identifier for i in bpy.types.RegionView3D.bl_rna.properties['view_perspective'].enum_items if i.identifier=='CAMERA')
            area.spaces.active.region_3d.view_camera_zoom=0
        if area.type=='DOPESHEET_EDITOR':
            region=next((r for r in area.regions if r.type=='WINDOW'),None)
            if region and bpy.context.window and screen==bpy.context.window.screen:
                try:
                    with bpy.context.temp_override(window=bpy.context.window,area=area,region=region):bpy.ops.action.view_all()
                except (RuntimeError,TypeError):pass
target=(ROOT / 'blender/espresso-suenos.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('EDITABLE_READY',target,'scenes',len(bpy.data.scenes),'objects',len(s.objects))
