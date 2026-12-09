"""Render reanudable de los 576 WebP; ejecutarlo en Blender background."""
import bpy,sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT;frames=(ROOT / 'web/frames');frames.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
opts=[i.identifier for i in prefs.bl_rna.properties['compute_device_type'].enum_items]
if 'OPTIX' in opts:prefs.compute_device_type='OPTIX'
prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
s.cycles.device=next(i.identifier for i in s.cycles.bl_rna.properties['device'].enum_items if i.identifier=='GPU')
s.cycles.samples=48;s.cycles.adaptive_threshold=.035;s.cycles.use_denoising=True;s.render.use_persistent_data=True
s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
def enum(owner,prop,value):setattr(owner,prop,next(i.identifier for i in owner.bl_rna.properties[prop].enum_items if i.identifier==value))
enum(s.render.image_settings,'media_type','IMAGE');enum(s.render.image_settings,'file_format','WEBP');enum(s.render.image_settings,'color_mode','RGB');s.render.image_settings.quality=90
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if '--ranges' in args:
    requested=[]
    for spec in args[args.index('--ranges')+1].split(','):
        first,last=map(int,spec.split(':'));assert 1<=first<=last<=576
        requested.extend(range(first,last+1))
    requested=sorted(set(requested));start=min(requested);end=max(requested)
else:
    start=int(args[0]) if args else 1;end=int(args[1]) if len(args)>1 else 576;requested=list(range(start,end+1))
missing=[f for f in requested if '--force' in args or not ((ROOT / 'web/frames') / ('prensa-%04d.webp'%f)).exists() or ((ROOT / 'web/frames') / ('prensa-%04d.webp'%f)).stat().st_size<=1000]
runs=[]
for f in missing:
    if runs and runs[-1][1]+1==f:runs[-1][1]=f
    else:runs.append([f,f])
def written(scene):print('FRAME_COMPLETE',scene.frame_current,flush=True)
bpy.app.handlers.render_write.append(written)
s.render.filepath=str(ROOT / 'web/frames/prensa-');s.render.use_file_extension=True
for first,last in runs:
    s.frame_start=first;s.frame_end=last;s.frame_set(first)
    bpy.ops.render.render(animation=True)
bpy.app.handlers.render_write.remove(written)
print('RENDER_COMPLETE',start,end,flush=True)
