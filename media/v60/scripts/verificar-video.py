"""Decodifica cuatro momentos del MP4 y los compara con los renders web originales."""
import bpy,numpy as np,tempfile,json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
out=ROOT
s=bpy.data.scenes.new('QA temporal · video V60')
if bpy.context.window:bpy.context.window.scene=s
s.render.resolution_x=s.render.resolution_y=768;s.render.resolution_percentage=100;s.render.fps=24
s.view_settings.view_transform='Standard';s.view_settings.exposure=0;s.view_settings.gamma=1
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
ed=s.sequence_editor_create();strips=ed.strips if hasattr(ed,'strips') else ed.sequences
movie=strips.new_movie('MP4 entregado',str(ROOT / 'videos/v60-preview.mp4'),channel=1,frame_start=1)
assert movie.frame_duration==384,movie.frame_duration
checks=[]
with tempfile.TemporaryDirectory(prefix='.qa-video-',dir=out) as temp:
    for f in [90,150,250,384]:
        s.frame_set(f);p=Path(temp)/('%04d.png'%f);s.render.filepath=str(p)
        bpy.ops.render.render(write_still=True,scene=s.name)
        arrays=[]
        for path in [p,(ROOT / 'web/frames') / ('v60-%04d.webp'%f)]:
            im=bpy.data.images.load(str(path),check_existing=False);a=np.empty(768*768*4,dtype=np.float32);im.pixels.foreach_get(a);arrays.append(a.reshape(768,768,4)[:,:,:3]);bpy.data.images.remove(im)
        error=float(np.mean(np.abs(arrays[0]-arrays[1])))
        checks.append({'frame':f,'mean_absolute_rgb_error':round(error,6),'passed':error<.025})
result={'passed':all(x['passed'] for x in checks),'decoded_frames':checks,'duration_frames':movie.frame_duration}
(ROOT / 'reports/verificacion-video.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2));assert result['passed'],'El MP4 no coincide con sus renders'
