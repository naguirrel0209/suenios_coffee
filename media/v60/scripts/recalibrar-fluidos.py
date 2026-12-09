"""Aumenta precisión de la superficie libre sin volver a aplicar materiales/apoyos."""
import bpy,math,json,numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from math import sin,cos,pi
from mathutils import Vector,Euler
OUT=ROOT
s=bpy.context.scene
assert s.get('realism_version')==2
states=json.loads((ROOT / 'reports/estados-v60.json').read_text(encoding='utf-8'))
liquid=s.objects['JARRA · líquido y menisco'];cupfluid=s.objects['Taza · café servido'];wastefluid=s.objects['Cuenco · agua descartada']
def datareplace(o,verts,faces):
    mats=list(o.data.materials)
    if o.data.shape_keys:o.shape_key_clear()
    me=bpy.data.meshes.new(o.name+' · precisión');me.from_pydata(verts,[],faces);me.update();o.data=me
    for m in mats:me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
source=(ROOT / 'scripts/mejorar-realismo.py').read_text(encoding='utf-8')
start=source.index('# Volumen recortado por una superficie horizontal')
end=source.index('drops=sorted',start)
exec(compile(source[start:end],'definiciones-fluidos','exec'))
for f in range(1,385):
    s.frame_set(f);st=states[f-1];rot=s.objects['JARRA · equipo único'].rotation_euler.to_matrix()
    rate=max(0,st['cup_ml']-(states[f-2]['cup_ml'] if f>1 else 0))
    activity=1 if st['drip'] else max([max(0,1-(f-(start+3))/8) if f>=start+3 else 0 for start in [295,298,303,309,315]])
    planes=[]
    for o,model,ml,R,act in [(liquid,jarModel,st['server_ml'],rot,activity),(cupfluid,cupModel,st['cup_ml'],Euler((0,0,0)).to_matrix(),min(1,rate/8)),(wastefluid,wasteModel,st['waste_ml'],Euler((0,0,0)).to_matrix(),1 if 42<=f<=54 else 0)]:
        arr,c,v=model.surface(ml,R,f,act)
        planes.append(c)
        sh=o.shape_key_add(name='Volumen %03d · %.2f ml'%(f,ml));sh.data.foreach_set('co',arr.ravel())
        for ff,value in [(max(1,f-1),0),(f,1)]+([(f+1,0)] if f<384 else []):sh.value=value;sh.keyframe_insert('value',frame=ff)
    st['server_level']=planes[0] if abs(s.objects['JARRA · equipo único'].rotation_euler.y)<.001 else None
    st['cup_level']=planes[1];st['waste_level']=planes[2]
    jarz=s.objects['JARRA · equipo único'].location.z
    cup=s.objects['TAZA · servicio final'];waste=s.objects['DESCARTE · cuenco']
    for name,endz,straight in [('CAFÉ · hilo filtrado',jarz+planes[0]+.003,True),('SERVICIO · jarra a taza',cup.location.z+cup.scale.z*planes[1]+.003,False),('DESCARTE · agua a cuenco',waste.location.z+planes[2]+.003,False)]:
        pts=s.objects[name].data.splines[0].points;a=pts[0].co.z
        for i,p in enumerate(pts):
            t=i/23;p.co.z=a+(endz-a)*(t if straight else t*t);p.keyframe_insert('co',frame=f)
    for i,start in enumerate([295,298,303,309,315]):
        t=(f-start)/3
        if 0<=t<=1:
            o=s.objects['Gota residual %02d'%i];origin=s.objects['V60 + filtro + lecho · equipo único'].location.z+1.79
            o.location.z=origin-(origin-(jarz+planes[0]+.003))*t*t;o.keyframe_insert('location',frame=f)
    if f%96==0:print('PRECISION',f,flush=True)
s.frame_set(150)
(ROOT / 'reports/estados-v60.json').write_text(json.dumps(states,indent=2),encoding='utf-8')
bpy.data.libraries.write(str(ROOT / 'blender/v60-suenos.blend'),{s},fake_user=True)
print('FLUIDOS_PRECISOS_GUARDADOS')
