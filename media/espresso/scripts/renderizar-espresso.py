"""Render reanudable de 576 fotogramas cuadrados WebP."""
import bpy,sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT;frames=(ROOT / 'web/frames');frames.mkdir(parents=True,exist_ok=True)
s=bpy.data.scenes['ESPRESSO · Sueños Coffee']
if bpy.context.window:bpy.context.window.scene=s
def enum(o,p,v):
    opts=[i.identifier for i in o.bl_rna.properties[p].enum_items]
    try:setattr(o,p,v)
    except (ValueError,TypeError) as ex:raise ValueError((p,v,opts,str(ex))) from ex
prefs=bpy.context.preferences.addons['cycles'].preferences;enum(prefs,'compute_device_type','OPTIX');prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
enum(s.cycles,'device','GPU');s.cycles.samples=48;s.cycles.adaptive_threshold=.035;s.cycles.use_denoising=True;s.render.use_persistent_data=True
s.render.resolution_x=s.render.resolution_y=768;s.render.resolution_percentage=100
enum(s.render.image_settings,'media_type','IMAGE');enum(s.render.image_settings,'file_format','WEBP');enum(s.render.image_settings,'color_mode','RGB');s.render.image_settings.quality=90
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if '--ranges' in args:
    requested=[]
    for text in args[args.index('--ranges')+1].split(','):
        a,b=map(int,text.split(':'));assert 1<=a<=b<=576;requested.extend(range(a,b+1))
    requested=sorted(set(requested))
else:requested=list(range(int(args[0]) if args else 1,int(args[1])+1 if len(args)>1 else 577))
missing=[f for f in requested if '--force' in args or not ((ROOT / 'web/frames') / ('espresso-%04d.webp'%f)).exists() or ((ROOT / 'web/frames') / ('espresso-%04d.webp'%f)).stat().st_size<1000]
runs=[]
for f in missing:
    if runs and runs[-1][1]+1==f:runs[-1][1]=f
    else:runs.append([f,f])
def written(scene):print('FRAME_COMPLETE',scene.frame_current,flush=True)
bpy.app.handlers.render_write.append(written);s.render.filepath=str(ROOT / 'web/frames/espresso-');s.render.use_file_extension=True
for a,b in runs:s.frame_start=a;s.frame_end=b;s.frame_set(a);bpy.ops.render.render(animation=True)
bpy.app.handlers.render_write.remove(written);print('RENDER_COMPLETE',flush=True)
