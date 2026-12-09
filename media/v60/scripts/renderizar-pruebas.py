"""Cuatro renders de control de la pasada de realismo, sin tocar la secuencia web."""
import bpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
out=(ROOT / 'images/pruebas-realismo');out.mkdir(exist_ok=True)
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('SUEÑOS'))
if bpy.context.window:bpy.context.window.scene=s
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
except (TypeError,RuntimeError):s.cycles.device='CPU'
s.render.use_persistent_data=False;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
for f in [90,150,250,354]:
    s.frame_set(f);s.render.filepath=str((ROOT / 'images/pruebas-realismo') / ('v60-%04d.png'%f));bpy.ops.render.render(write_still=True,scene=s.name)
    print('PRUEBA_COMPLETA',f,flush=True)
