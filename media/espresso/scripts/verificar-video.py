"""Decodificar ambos MP4 y compararlos con los renders que los originan."""
import bpy,json
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT;QA=(ROOT / 'images/revision-video');QA.mkdir(exist_ok=True)
def enum(o,p,v):
    options=[i.identifier for i in o.bl_rna.properties[p].enum_items]
    try:setattr(o,p,v)
    except (ValueError,TypeError) as ex:raise ValueError((p,v,options,str(ex))) from ex
def pixels(path,size=None):
    im=bpy.data.images.load(str(path),check_existing=False)
    if size:im.scale(*size)
    w,h=im.size;arr=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(arr);bpy.data.images.remove(im)
    return arr.reshape(h,w,4)[:,:,:3]
checks=[]
for filename,w,h,frames in [('espresso-preview.mp4',768,768,[70,188,270,329,390,430,550,576]),('desktop/espresso-desktop.mp4',1920,864,[390,576])]:
    s=bpy.data.scenes.new('Espresso QA · '+filename)
    if bpy.context.window:bpy.context.window.scene=s
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=576
    enum(s.view_settings,'view_transform','Standard');s.view_settings.exposure=0;s.view_settings.gamma=1
    enum(s.render.image_settings,'media_type','IMAGE');enum(s.render.image_settings,'file_format','PNG');enum(s.render.image_settings,'color_mode','RGB')
    ed=s.sequence_editor_create();strips=ed.strips if hasattr(ed,'strips') else ed.sequences;movie=strips.new_movie('MP4 final',str(ROOT / 'videos' / filename),channel=1,frame_start=1)
    assert movie.frame_final_duration==576
    for f in frames:
        file=QA/(('desktop-' if w==1920 else 'cuadrado-')+'%04d.png'%f)
        s.frame_set(f);s.render.filepath=str(file);bpy.ops.render.render(write_still=True,scene=s.name)
        decoded=pixels(file);source=pixels((ROOT / 'web/frames') / ('espresso-%04d.webp'%f),(h,h))
        if w==1920:decoded=decoded[:,296:296+864,:];decoded=decoded[:,64:-64,:];source=source[:,64:-64,:]
        err=float(np.mean(np.abs(decoded-source)));checks.append({'video':filename,'frame':f,'meanAbsoluteRGBError':err})
        assert err<.025,(filename,f,err)
result={'passed':True,'comparisons':checks,'threshold':.025,'frameCount':576}
(ROOT / 'reports/verificacion-video.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
