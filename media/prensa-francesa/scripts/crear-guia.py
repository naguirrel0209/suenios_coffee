"""Adaptación editable de la escena anterior. Ejecutar en Blender sobre la animada."""
import bpy, bmesh, math, json, random
import numpy as np
from math import pi, sin, cos, sqrt
from mathutils import Vector, Matrix
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

OUT = ROOT
s = bpy.context.scene
assert 'CTRL_Prensa_Inclinacion' in s.objects
assert Path(bpy.data.filepath).name == 'prensa-francesa-animada.blend'
master=s.objects['CTRL_Prensa_Inclinacion']; plunger=s.objects['CTRL_Embolo_Deslizar_Z']
coffee_ctrl=s.objects['CTRL_Cafe_Nivel']; cup=s.objects['CTRL_Taza']; cupctrl=s.objects['CTRL_Cafe_Taza']
liquid=s.objects['Cafe_Volumen_Nivel_Ajustable']; cup_liquid=s.objects['Cafe_Taza_Nivel_y_Ondas']
stream=s.objects['Chorro_Cafe_Trayectoria_Horneada']; cam=s.camera
for obj in s.objects:
    obj.animation_data_clear()
    if obj.data and hasattr(obj.data,'animation_data_clear'): obj.data.animation_data_clear()
    if obj.type=='MESH' and obj.data.shape_keys: obj.shape_key_clear()

def enum(owner,prop,value):
    options=[i.identifier for i in owner.bl_rna.properties[prop].enum_items]
    if value not in options: raise ValueError((prop,value,options))
    setattr(owner,prop,value)

def ease(a,b,f):
    t=max(0.,min(1.,(f-a)/(b-a))); return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t
def collection(name):
    c=bpy.data.collections.new(name); s.collection.children.link(c); return c
extras=collection('07 · GUIA / Precalentado, molienda y mezcla')
def empty(name,parent=None):
    o=bpy.data.objects.new(name,None); extras.objects.link(o); o.parent=parent; o.empty_display_size=.025; return o
def mat(name,color,rough=.3,metal=0,trans=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for key,val in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),('Transmission Weight',trans),('IOR',1.333 if trans else 1.45)]: bs.inputs[key].default_value=val
    return m
def mesh(name,verts,faces,material,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); extras.objects.link(o); o.parent=parent
    me.materials.append(material)
    for p in me.polygons:p.use_smooth=True
    return o
def replace(o,verts,faces):
    old=o.data; material=old.materials[0]
    me=bpy.data.meshes.new(o.name+' · guía'); me.from_pydata(verts,[],faces); me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    me.materials.append(material);o.data=me
    for p in me.polygons:p.use_smooth=True
    return o
def lathe(name,profile,material,parent=None,N=72):
    verts=[(r*cos(2*pi*k/N),r*sin(2*pi*k/N),z) for r,z in profile for k in range(N)]
    faces=[(j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k) for j in range(len(profile)-1) for k in range(N)]
    return mesh(name,verts,faces,material,parent)
def tube(name,points,radius,material,parent=None,sides=10):
    verts=[];faces=[]
    for i,p in enumerate(points):
        p=Vector(p); d=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
        ref=Vector((0,1,0)) if abs(d.y)<.95 else Vector((1,0,0))
        n=d.cross(ref).normalized();b=d.cross(n).normalized()
        verts.extend(tuple(p+radius*(n*cos(2*pi*k/sides)+b*sin(2*pi*k/sides))) for k in range(sides))
    for j in range(len(points)-1):
        for k in range(sides):faces.append((j*sides+k,j*sides+(k+1)%sides,(j+1)*sides+(k+1)%sides,(j+1)*sides+k))
    faces.extend([tuple(range(sides-1,-1,-1)),tuple((len(points)-1)*sides+k for k in range(sides))])
    return mesh(name,verts,faces,material,parent)
def visibility(o,f,visible):
    for part in [o]+list(o.children_recursive):
        part.hide_render=not visible;part.hide_viewport=not visible
        part.keyframe_insert('hide_render',frame=f);part.keyframe_insert('hide_viewport',frame=f)
def keypose(o,f):
    o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f);o.keyframe_insert('scale',frame=f)
def bake(o,fn,frames):
    o.shape_key_add(name='Basis'); keys=o.data.shape_keys;keys.use_relative=False
    for f in frames[1:]:
        k=o.shape_key_add(name='F%04d'%f);enum(k,'interpolation','KEY_LINEAR');k.data.foreach_set('co',np.asarray(fn(f),dtype=np.float32).ravel())
    for i,f in enumerate(frames):
        keys.eval_time=i*10;keys.keyframe_insert('eval_time',frame=f)

copper=bpy.data.materials['COBRE · satinado fino']; steel=bpy.data.materials['ACERO · varilla y malla']
black=bpy.data.materials['NEGRO · asa fenolica satinada']; coffee=bpy.data.materials['CAFE · transmision ambar + absorcion']
water=mat('AGUA · clara / precalentado',(.94,.975,1),.045,trans=1)
ceramic=mat('CERAMICA · arena / cuenco de descarte',(.61,.51,.39),.3)
grounds_mat=mat('MOLIENDA · fragmentos gruesos de tueste medio',(.052,.021,.008),.77)
bs=next(n for n in grounds_mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
noise=grounds_mat.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1800;noise.inputs['Detail'].default_value=3
ramp=grounds_mat.node_tree.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.012,.004,.0015,1);ramp.color_ramp.elements[1].color=(.16,.065,.018,1)
bump=grounds_mat.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.3;bump.inputs['Distance'].default_value=.0004
grounds_mat.node_tree.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);grounds_mat.node_tree.links.new(ramp.outputs['Color'],bs.inputs['Base Color']);grounds_mat.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);grounds_mat.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
# Agua ambarada visible a través de vidrio, con absorción volumétrica original.
absorb=next(n for n in coffee.node_tree.nodes if n.type=='VOLUME_ABSORPTION');absorb.inputs['Density'].default_value=48

PRESS_SCALE=.82
YAW=.22; START=Vector((.025,.018,0)); CUP=Vector((-.225,-.105,0)); BOWL=Vector((-.215,.155,0)); SPOUT=Vector((-.0675,0,.205))*PRESS_SCALE
R=.0494; FLOOR=.016; CEILING=.195; SERVED=.000420; TOTAL=.000480
cup.location=CUP;cup.scale=(1.45,)*3;cup.rotation_euler.z=pi
master.scale=(PRESS_SCALE,)*3
coffee_ctrl.location=(0,0,FLOOR);coffee_ctrl.scale=(1,1,1)
cupctrl.location=(0,0,.0045);cupctrl.scale=(1,1,1)
lidctrl=empty('CTRL_Tapa_Retirar_Colocar')
for name in ['Tapa_Cobre_Satinado','Tapa_Guia_Embolo']:
    s.objects[name].parent=lidctrl
plunger.parent=lidctrl
lidctrl['Uso']='Tapa y émbolo se retiran juntos; desde F324 tapa fija, émbolo desliza en Z.'
for c in plunger.constraints:
    if c.type=='LIMIT_LOCATION':c.min_z=-.147
lathe('Cuenco_Precalentado_Descarte',[(0,.002),(.057,.002),(.065,.009),(.074,.044),(.074,.049),(.070,.050),(.067,.044),(.058,.009),(0,.007)],ceramic).location=BOWL

# Tetera pequeña de cobre. El pico termina sobre el centro de la prensa.
kettle=empty('CTRL_Tetera_Agua_Caliente')
lathe('Tetera_Cuerpo_Cobre',[(0,0),(.034,0),(.043,.012),(.043,.05),(.033,.066),(.029,.069),(0,.069)],copper,kettle)
lathe('Tetera_Tapa',[(0,.070),(.031,.070),(.032,.073),(.019,.077),(0,.077)],copper,kettle)
lathe('Tetera_Pomo',[(0,.077),(.006,.077),(.007,.086),(0,.086)],black,kettle,N=32)
tube('Tetera_Pico_Cuello',[(.036,0,.018),(.06,0,.028),(.070,0,.070),(.082,0,.100),(.105,0,.106)],.0036,copper,kettle,16)
tube('Tetera_Asa', [(-.032,0,.057),(-.061,0,.063),(-.067,0,.035),(-.056,0,.012),(-.036,0,.010)],.0045,black,kettle)

# Cuchara con cazoleta cóncava y mango de acero.
spoon=empty('CTRL_Cuchara_Mezcla',master)
lathe('Cuchara_Cazoleta',[(0,-.002),(.006,-.0015),(.009,0),(.010,.002),(.009,.0026),(.006,0),(0,-.0005)],steel,spoon,N=48).scale=(.72,1,1)
tube('Cuchara_Mango',[(0,.007,.001),(0,.012,.095),(0,.022,.205)],.00165,steel,spoon,12)
# Cucharón para añadir molienda; un objeto separado para que se vea su procedencia.
scoop=empty('CTRL_Cucharon_Molienda')
lathe('Cucharon_Cobre',[(0,0),(.019,0),(.022,.009),(.022,.026),(.020,.027),(.019,.009),(0,.003)],copper,scoop,N=48)
tube('Cucharon_Mango',[(-.020,0,.015),(-.075,0,.015)],.0028,black,scoop)

def spill_angle(volume):
    # Buscar la inclinación a la que la superficie toca el borde interior del pico.
    lo=0.;hi=pi/2-.0001
    for _ in range(32):
        a=(lo+hi)/2;g=math.tan(a)
        capacity=float(np.dot(np.clip(CEILING-g*R-g*sx-FLOOR,0,CEILING-FLOOR),sw))
        if capacity>volume/PRESS_SCALE**3:lo=a
        else:hi=a
    return (lo+hi)/2

def pose(f):
    # Se conserva el planteamiento original: inclinación, elevación y alineación del pico.
    if f<145:
        a=spill_angle(max(.000001,rinse(min(f,86))))*ease(48,68,f)*(1-ease(88,103,f)); dest=BOWL+Vector((.024,0,.095)); blend=ease(48,68,f)*(1-ease(88,103,f))
    else:
        a=spill_angle(max(.000001,coffee_volume(f)))*ease(490,516,f)*(1-ease(551,568,f));dest=CUP+Vector((.023,0,.13));blend=ease(490,516,f)*(1-ease(551,568,f))
    rot=Matrix.Rotation(YAW,3,'Z')@Matrix.Rotation(-a,3,'Y');loc=START.lerp(dest-rot@SPOUT,blend)
    loc.z=.125*PRESS_SCALE*sin(a)
    if f>=145:loc.z=max(loc.z,(.145-(rot@SPOUT).z)*blend)
    return loc,rot,a
def rinse(f):return .00008*ease(10,35,f)*(1-ease(68,86,f))
def filled(f):return TOTAL*ease(151,216,f)
def drained(f):return SERVED*ease(516,550,f)
def received(f):return drained(f-3)
def coffee_volume(f):return filled(f)-drained(f)
def lidpos(f):
    lift=ease(296,305,f);center=ease(305,316,f);lower=ease(316,324,f)
    return Vector((.15*(1-center),.105*(1-center),mix(-.155,.05,lift)-.05*lower))
def piston(f):return -.147*ease(438,484,f)

# Superficies cerradas con menisco, ondas amortiguadas y volumen conservado al inclinar.
N=96;RINGS=16
xy=[(0.,0.)]+[(R*j/RINGS*cos(2*pi*k/N),R*j/RINGS*sin(2*pi*k/N)) for j in range(1,RINGS+1) for k in range(N)]
TC=len(xy); faces=[]
for k in range(N):faces.append((0,1+k,1+(k+1)%N))
for j in range(1,RINGS):
    aa=1+(j-1)*N;bb=1+j*N
    for k in range(N):faces.append((aa+k,bb+k,bb+(k+1)%N,aa+(k+1)%N))
for k in range(N):
    a=1+(RINGS-1)*N;kk=(k+1)%N
    faces.append((a+k,TC+k,TC+kk,a+kk));faces.append((TC+N,TC+kk,TC+k))
sx=[];sw=[]
for j in range(32):
    for k in range(72):
        sx.append(R*(j+.5)/32*cos(2*pi*(k+.5)/72));sw.append(pi*R*R*((j+1)**2-j*j)/(32**2)/72)
sx=np.array(sx);sw=np.array(sw)
def vessel(f,vol,ripples=True):
    a=pose(f)[2];g=-math.tan(a);lo=-4.;hi=4.
    for _ in range(38):
        h=(lo+hi)/2;v=float(np.dot(np.clip(h+g*sx-FLOOR,.000001,CEILING-FLOOR),sw))
        if v<max(vol/PRESS_SCALE**3,.00000001):lo=h
        else:hi=h
    h=(lo+hi)/2;coords=[]
    amp=(.0011*ease(152,165,f)*(1-ease(216,223,f))+.0013*ease(224,233,f)*(1-ease(269,302,f))) if ripples else .00025*ease(10,15,f)*(1-ease(35,44,f))
    for x,y in xy:
        u=sqrt(x*x+y*y)/R
        wave=amp*sin(u*19-f*.36+math.atan2(y,x)*2)*max(0,1-u)**.7
        z=max(.000001,min(CEILING-FLOOR,h+g*x-FLOOR+wave+.00025*u**12))
        coords.append((x,y,z))
    coords.extend((R*cos(2*pi*k/N),R*sin(2*pi*k/N),0) for k in range(N));coords.append((0,0,0));return coords
replace(liquid,vessel(1,coffee_volume(1)),faces);liquid.location=(0,0,0)
rinseobj=mesh('Agua_Precalentado_Nivel',vessel(1,rinse(1),False),faces,water,coffee_ctrl)
def cupcoords(f):
    v=received(f)/(1.45**3);lo=.0045;hi=.064
    # Interior ligeramente cónico de la taza original, ya reutilizada a mayor capacidad.
    for _ in range(32):
        h=(lo+hi)/2;d=h-.0045;r0=.0308;r1=r0+.0026*d/.060
        volume=pi*d*(r0*r0+r0*r1+r1*r1)/3
        if volume<v:lo=h
        else:hi=h
    h=(lo+hi)/2;rt=.0308+.0026*(h-.0045)/.060
    amp=.00045*ease(520,526,f)*(1-ease(553,573,f))
    coords=[]
    for x,y in xy:
        u=sqrt(x*x+y*y)/R;coords.append((x/R*rt,y/R*rt,max(.000001,h-.0045+amp*sin(u*20-f*.4)*(1-u))))
    coords.extend((.0308*cos(2*pi*k/N),.0308*sin(2*pi*k/N),0) for k in range(N));coords.append((0,0,0));return coords
replace(cup_liquid,cupcoords(1),faces)
def bowlcoords(f):
    v=.00008-rinse(max(35,f));h=.007+v/(pi*.060**2)
    verts=[(x/R*.058,y/R*.058,h) for x,y in xy]
    verts.extend((.058*cos(2*pi*k/N),.058*sin(2*pi*k/N),.007) for k in range(N));verts.append((0,0,.007));return verts
bowlwater=mesh('Agua_Descartada_Cuenco',bowlcoords(1),faces,water);bowlwater.location=BOWL

# Chorro balístico original adaptado a tres acciones: precalentar, descartar y servir.
SN=32;SS=10
sf=[(j*SS+k,(j+1)*SS+k,(j+1)*SS+(k+1)%SS,j*SS+(k+1)%SS) for j in range(SN) for k in range(SS)]
sf.extend([tuple(range(SS-1,-1,-1)),tuple(SN*SS+k for k in range(SS))])
def jet(f,kind):
    if kind=='in':
        active=10<f<36 or 151<f<217
        start=START+Vector((0,0,.280));end=START+Vector((.004,0,PRESS_SCALE*(FLOOR+(rinse(f) if f<145 else coffee_volume(f))/(pi*R*R*PRESS_SCALE**3))))
        v0=Vector((0,0,-.08));duration=sqrt(max(.001,2*(start.z-end.z)/9.81));radius=.0025
    else:
        discard=kind=='out';a,b=(68,86) if discard else (516,550);emitted=min(f,b)
        loc,rot,ang=pose(emitted);start=loc+rot@SPOUT
        end=BOWL+Vector((0,0,.008+(.00008-rinse(f))/(pi*.06**2))) if discard else CUP+Vector((.001,0,(cupcoords(f)[0][2]+.0045)*1.45))
        duration=(-.08+sqrt(.08**2+2*9.81*max(.005,start.z-end.z)))/9.81
        v0=Vector(((end.x-start.x)/duration,(end.y-start.y)/duration,-.08));active=a<f<b+4
        head=min(duration,max(0,(f-a)/24));tail=min(duration,max(0,(f-b)/24))
        rate=max(.0005,(ease(a,b,emitted+.5)-ease(a,b,emitted-.5))*(b-a))
        # La duración se comprime: conservar el grosor visual del chorro original.
        radius=(.0026 if discard else .0043)*sqrt(rate)
    if kind=='in':head=duration;tail=0
    if not active:head=tail=.000001;radius=.000001
    verts=[]
    for j in range(SN+1):
        t=mix(tail,max(tail+.000001,head),j/SN);p=start+v0*t+Vector((0,0,-.5*9.81*t*t))
        if kind=='in':p=start.lerp(end,j/SN)
        d=(v0+Vector((0,0,-9.81*t))).normalized();n=d.cross(Vector((0,1,0))).normalized();bvec=d.cross(n).normalized()
        rr=radius*(1-.35*j/SN)*(1+.035*sin(j*.9-f*.5))
        verts.extend(tuple(p+rr*(n*cos(2*pi*k/SS)+bvec*sin(2*pi*k/SS))) for k in range(SS))
    return verts
replace(stream,jet(1,'serve'),sf)
injet=mesh('Chorro_Agua_Caliente',jet(1,'in'),sf,water)
outjet=mesh('Chorro_Descarte_Precalentado',jet(1,'out'),sf,water)

# Fragmentos facetados de 1–2.5 mm: malla única con trayectorias deterministas, sin caché.
rng=random.Random(20261208); particles=[]
for i in range(620):
    r=.046*sqrt(rng.random());a=rng.random()*2*pi
    particles.append((r*cos(a),r*sin(a),rng.uniform(.017,.024),rng.uniform(.00065,.00125),rng.random()*2*pi,rng.uniform(109,129),rng.random()))
gf=[]
for i in range(len(particles)):
    q=i*6;gf.extend([(q,q+2,q+3),(q,q+3,q+4),(q,q+4,q+5),(q,q+5,q+2),(q+1,q+3,q+2),(q+1,q+4,q+3),(q+1,q+5,q+4),(q+1,q+2,q+5)])
def graincoords(f):
    verts=[];level=FLOOR+coffee_volume(f)/(pi*R*R*PRESS_SCALE**3);pressz=.172+piston(f)
    for x,y,z,sz,a,birth,phase in particles:
        sz*=ease(birth-1,birth,f)
        settle=ease(birth,birth+9,f);drop=1-settle
        xx=x*settle;yy=y*settle;zz=z+.235*drop
        wet=ease(155,212,f);motion=(1-ease(330,429,f))*wet
        if f>145:
            angle=.35*sin(f*.055+phase*6)*motion+2.0*ease(228,269,f)
            xx=x*cos(angle)-y*sin(angle);yy=x*sin(angle)+y*cos(angle)
            suspension=(.012+.044*phase)*wet*(.40+.60*(1-ease(330,429,f)))
            zz=min(z+suspension,level-.002)
            zz=min(zz,pressz-.002-sz);zz=max(z,zz)
        jitter=.0006*sin(f*.3+phase*9)*motion if f>145 else 0
        zz+=jitter
        verts.extend([(xx,yy,zz+sz*.8),(xx,yy,zz-sz*.6),(xx+sz*cos(a),yy+sz*sin(a),zz),(xx+sz*cos(a+pi/2),yy+sz*sin(a+pi/2),zz),(xx+sz*cos(a+pi),yy+sz*sin(a+pi),zz),(xx+sz*cos(a+3*pi/2),yy+sz*sin(a+3*pi/2),zz)])
    return verts
grains=mesh('Cafe_Molienda_Gruesa_620_Fragmentos',graincoords(1),gf,grounds_mat,master)
# Lecho irrregular visible debajo de las partículas, retenido al fondo al servir.
bed=lathe('Cafe_Lecho_Poroso_30g',[(0,0),(.045,0),(.047,.004),(.045,.006),(0,.006)],grounds_mat,master,N=96)
bed.location.z=.016
tex=bpy.data.textures.new('Porosidad molienda',type='CLOUDS');tex.noise_scale=.002
dis=bed.modifiers.new('Relieve de molienda gruesa','DISPLACE');dis.texture=tex;dis.strength=.0012;dis.mid_level=.5

frames=list(range(1,577,3));frames.append(576)
for obj,fn in [(liquid,lambda f:vessel(f,coffee_volume(f))), (rinseobj,lambda f:vessel(f,rinse(f),False)),(cup_liquid,cupcoords),(bowlwater,bowlcoords),(grains,graincoords)]:bake(obj,fn,frames)
jetframes=list(range(1,577))
for obj,kind in [(stream,'serve'),(injet,'in'),(outjet,'out')]:bake(obj,lambda f,k=kind:jet(f,k),jetframes)

states=[]
for f in range(1,577):
    loc,rot,a=pose(f);master.location=loc;master.rotation_euler=(0,-a,YAW);keypose(master,f)
    lidctrl.location=START+Matrix.Rotation(YAW,3,'Z')@(lidpos(f)*PRESS_SCALE) if f<324 else loc
    lidctrl.rotation_euler=(0,0,YAW) if f<324 else master.rotation_euler
    lidctrl.scale=(PRESS_SCALE,)*3
    keypose(lidctrl,f)
    plunger.location=(0,0,piston(f));keypose(plunger,f)
    coffee_ctrl['Volumen_ml']=coffee_volume(f)*1e6;coffee_ctrl.keyframe_insert('["Volumen_ml"]',frame=f)
    cupctrl['Volumen_ml']=received(f)*1e6;cupctrl.keyframe_insert('["Volumen_ml"]',frame=f)
    visibility(liquid,f, f>=152);visibility(rinseobj,f,10<f<87);visibility(cup_liquid,f,f>=520);visibility(bowlwater,f,f>=70)
    visibility(injet,f,10<f<36 or 151<f<217);visibility(outjet,f,68<f<90);visibility(stream,f,516<f<554)
    visibility(grains,f,f>=109);visibility(bed,f,f>=120)
    bed.scale.z=ease(118,140,f);bed.keyframe_insert('scale',frame=f)
    bs.inputs['Roughness'].default_value=mix(.77,.40,ease(155,214,f))
    bs.inputs['Roughness'].keyframe_insert('default_value',frame=f)
    # Pico de tetera alineado con chorro, orientación hacia la prensa.
    kettle.rotation_euler=(0,math.radians(32),pi)
    kr=kettle.rotation_euler.to_matrix();kettle.location=START+Vector((0,0,.280))-kr@Vector((.105,0,.106))
    enter=(1-ease(1,9,f)) if f<100 else (1-ease(145,151,f))
    leave=ease(35,46,f) if f<100 else ease(216,227,f)
    kettle.location.x+=.42*(enter+leave);keypose(kettle,f);visibility(kettle,f,f<47 or 145<=f<228)
    sc=ease(102,110,f)*(1-ease(133,144,f));scoop.location=START+Vector((.010,.008,PRESS_SCALE*.277+.25*(1-sc)));scoop.rotation_euler=(0,-.8*ease(107,130,f),0);keypose(scoop,f);visibility(scoop,f,102<=f<=143)
    t=ease(222,240,f);exit=ease(268,288,f);ang=2*pi*1.25*ease(240,268,f)
    spoon.location=(.023*cos(ang),.023*sin(ang),mix(.65,.052,t)+.60*exit);spoon.rotation_euler=(.12*cos(ang),.12*sin(ang),-ang);keypose(spoon,f);visibility(spoon,f,222<=f<=288)
    # Encuadre estable que contiene tapa retirada, tetera, prensa, cuenco y taza.
    final=ease(557,576,f);target=Vector((mix(-.035,-.072,final),.012,mix(.145,.125,final)))
    cam.location=(mix(.30,.28,final),mix(-.88,-.85,final),mix(.47,.43,final));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();keypose(cam,f)
    cam.data.lens=54;cam.data.keyframe_insert('lens',frame=f)
    states.append({'frame':f,'step':min(4,(f-1)//144+1),'rinse_ml':round(rinse(f)*1e6,5),'press_ml':round(coffee_volume(f)*1e6,5),'cup_ml':round(received(f)*1e6,5),'in_flight_ml':round((drained(f)-received(f))*1e6,5),'tilt_deg':round(math.degrees(a),3),'piston_z':round(piston(f),6),'lid_world':list(lidctrl.location)})

for action in bpy.data.actions:
    curves=[]
    if hasattr(action,'fcurves'):curves.extend(action.fcurves)
    for layer in action.layers:
        for strip in layer.strips:
            if hasattr(strip,'channelbags'):
                for bag in strip.channelbags:curves.extend(bag.fcurves)
    for curve in curves:
        for k in curve.keyframe_points:enum(k,'interpolation','CONSTANT' if curve.data_path.startswith('hide_') else 'LINEAR')
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
for f,name in [(1,'01 · COMIENZA CON EL CAFÉ'),(145,'02 · AÑADE AGUA Y MEZCLA'),(289,'03 · DALE SU TIEMPO'),(433,'04 · BAJA EL ÉMBOLO Y SIRVE'),(576,'FIN · TAZA SERVIDA')]:s.timeline_markers.new(name,frame=f)
s.frame_start=1;s.frame_end=576;s.render.fps=24;s.render.resolution_x=1280;s.render.resolution_y=960;s.render.resolution_percentage=100
s.cycles.samples=96;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.025;s.render.use_persistent_data=False
enum(s.render.image_settings,'media_type','IMAGE');enum(s.render.image_settings,'file_format','WEBP');enum(s.render.image_settings,'color_mode','RGB');s.render.image_settings.quality=90
s.render.filepath='//../web/frames/prensa-';s.render.film_transparent=False
s['Estado']='Guía de cuatro pasos · 24 segundos comprimidos · sin texto incrustado'
s['Receta']='30 g molienda gruesa; 480 g agua 92–96 °C; infusión real ~4 min. Precalentado 80 ml adicionales descartados.'
s['Liquidos']='Geometría horneada en claves de forma, sin simulación externa; 420 ml servidos y 60 ml retenidos/estimados.'
s['Origen']='Copia adaptada de prensa-francesa-animada.blend; modelo, luces, émbolo y vertido originales reutilizados.'
s['Tramos']='1–144 / 145–288 / 289–432 / 433–576. Todos inclusivos, 24 fps.'
s['Uso_web']='Progreso reversible p: frame=1+round(clamp(p,0,1)*575); reduced motion: póster final. No integrado en sitio.'
text=bpy.data.texts.new('LEEME · Guía de preparación');text.write(s['Receta']+'\n'+s['Tramos']+'\n'+s['Liquidos']+'\nEl editable no requiere ejecución automática de scripts.\n')
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.region_3d.view_camera_zoom=0
s.frame_set(1);bpy.context.view_layer.update()
(ROOT).mkdir(exist_ok=True)
(ROOT / 'reports/estados.json').write_text(json.dumps(states,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'blender/prensa-francesa-guia.blend'))
print('GUIDE_SAVED',bpy.data.filepath,len(s.objects))
