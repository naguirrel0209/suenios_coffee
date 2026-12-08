"""Ajustes finales de continuidad en la escena V60 aprobada. Ejecutar en Blender vivo."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
out=Path(r'C:\Users\norma\OneDrive\Documentos\Norman\SueniosCoffee\videos\v60')
s=bpy.context.scene
states=json.loads((out/'estados-v60.json').read_text(encoding='utf-8'))
liquid=s.objects['JARRA · líquido y menisco'];drip=s.objects['CAFÉ · hilo filtrado']
stream=s.objects['AGUA · chorro desde cuello a lecho'];kettle=s.objects['HERVIDOR · pivote en boca']
def ease(a,b,f):
    t=max(0,min(1,(f-a)/(b-a)));return t*t*(3-2*t)
inside=[(.12,.53),(.16,.622),(.36,.708),(.65,.694),(1.03,.604),(1.40,.372),(1.55,.370)]
def rad(z):
    for (a,r),(b,q) in zip(inside,inside[1:]):
        if a<=z<=b:return r+(q-r)*(z-a)/(b-a)
    return inside[0][1] if z<.12 else inside[-1][1]
def vol(h):
    dz=max(0,h-.12)/120
    return sum(math.pi*rad(.12+(i+.5)*dz)**2*dz for i in range(120))*343
def height(ml):
    lo=.12;hi=1.55
    for _ in range(30):
        mid=(lo+hi)/2
        if vol(mid)<ml:lo=mid
        else:hi=mid
    return (lo+hi)/2
for f,state in enumerate(states,1):
    s.frame_set(f)
    ml=80*ease(14,32,f)*(1-ease(42,54,f)) if f<70 else max(0,22*ease(116,175,f)+228*ease(205,288,f)+30*ease(289,318,f)-280*ease(341,367,f))
    h=height(max(.02,ml));angle=s.objects['JARRA · equipo único'].rotation_euler.y
    shape=liquid.data.shape_keys.key_blocks[f]
    tilt=math.tan(max(-1.1,min(1.1,angle)))
    for k in range(20):
        t=k/19
        for j in range(64):
            a=math.tau*j/64;z=.121+(h-.121)*t
            for _ in range(4):
                r=max(.001,rad(z)-.012);z=max(.122,min(1.53,.121+(h-.121+tilt*r*math.cos(a))*t))
            r=max(.001,rad(z)-.012);shape.data[k*64+j].co=(r*math.cos(a),r*math.sin(a),z)
    liquid.scale=(1,1,1) if ml>.1 else (.00001,)*3;liquid.keyframe_insert('scale',frame=f)
    endz=h+.02 if ml>.1 else .135
    dr=.009 if 14<=f<=32 or 116<=f<=175 or 205<=f<=294 else .000001
    for i,p in enumerate(drip.data.splines[0].points):
        t=i/23;p.co=(0,0,1.79+(endz-1.79)*t*t,1);p.keyframe_insert('co',frame=f)
    drip.data.bevel_depth=dr;drip.data.keyframe_insert('bevel_depth',frame=f)
    if f<70:
        if 7<=f<=29:
            tip=Vector((.38,0,3.5));kettle.location=tip;kettle.keyframe_insert('location',frame=f)
            impact=Vector((.38,0,1.82+(.38-.078)/.627))
        else:tip=kettle.location.copy();impact=Vector((.38,0,1.82+(.38-.078)/.627))
        for i,p in enumerate(stream.data.splines[0].points):
            co=tip.lerp(impact,i/23);p.co=(*co,1);p.keyframe_insert('co',frame=f)
    state['rinse_ml']=round(ml,4) if f<70 else 0
    state['server_ml']=round(ml,4);state['server_level']=h;state['drip']=dr>.00001
    state['tip']=list(kettle.location)
out.joinpath('estados-v60.json').write_text(json.dumps(states,indent=2),encoding='utf-8')
s.frame_set(240)
bpy.data.libraries.write(str(out/'v60-suenos.blend'),{s},fake_user=True)
print('CONTINUIDAD_AJUSTADA')
