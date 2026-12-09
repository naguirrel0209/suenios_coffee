"""Render reanudable. Blender --background v60-suenos.blend --python renderizar-v60.py.
Argumentos tras --: fotograma inicial, final. Las imágenes WebP son el master web.
"""
import bpy, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('SUEÑOS'))
s.render.use_persistent_data=False  # Evita sombras obsoletas al reducir geometría de agua.
if bpy.context.window:bpy.context.window.scene=s
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
except (TypeError,RuntimeError):s.cycles.device='CPU'
print('RENDER_DEVICES',[(d.name,d.type,d.use) for d in prefs.devices],flush=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
first=int(args[0]) if args else 1;last=int(args[1]) if len(args)>1 else 384
force='--force' in args
frames=(ROOT / 'web/frames');frames.mkdir(parents=True,exist_ok=True)
s.render.image_settings.file_format='WEBP';s.render.image_settings.quality=90
s.render.image_settings.color_mode='RGB'
for f in range(first,last+1):
    dest=(ROOT / 'web/frames') / ('v60-%04d.webp'%f)
    if not force and dest.exists() and dest.stat().st_size>1000:continue
    t=time.time();s.frame_set(f);s.render.filepath=str(dest)
    bpy.ops.render.render(write_still=True,scene=s.name)
    print('V60_FRAME',f,'SECONDS',round(time.time()-t,2),flush=True)
print('V60_RENDER_COMPLETE',first,last,flush=True)
