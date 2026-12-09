"""Convierte la biblioteca exportada desde Blender vivo en un .blend de apertura directa.
Solo ejecutar en un proceso Blender --background dedicado, nunca en la sesión del usuario.
"""
import bpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
assert bpy.app.background, 'Este script requiere un proceso background independiente'
out=ROOT
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('SUEÑOS'))
if bpy.context.window:bpy.context.window.scene=s
for sc in list(bpy.data.scenes):
    if sc!=s and len(sc.objects)==0:bpy.data.scenes.remove(sc)
s.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'blender/v60-suenos.blend'),compress=True)
print('FINAL_SCENES',[(sc.name,len(sc.objects)) for sc in bpy.data.scenes])
