"""Autoría de espresso en Blender. Conserva las escenas abiertas y escribe solo la nueva."""
import bpy,bmesh,math,random,json
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from math import pi,sin,cos,sqrt
from mathutils import Vector

OUT=ROOT;OUT.mkdir(exist_ok=True)
assert 'ESPRESSO · Sueños Coffee' not in bpy.data.scenes,'La escena ya existe: no duplicar el lote.'
s=bpy.data.scenes.new('ESPRESSO · Sueños Coffee')
if bpy.context.window:bpy.context.window.scene=s
def enum(o,p,v):
    available=[i.identifier for i in o.bl_rna.properties[p].enum_items]
    try:setattr(o,p,v)
    except (ValueError,TypeError) as exc:raise ValueError((p,v,available,str(exc))) from exc
def e(a,b,f):
    t=max(0.,min(1.,(f-a)/(b-a)));return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def vec(a,b,t):return Vector(a).lerp(Vector(b),t)
def coll(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
rig=coll('00 · Controles');machine=coll('01 · Máquina');grinder=coll('02 · Molino');pfcol=coll('03 · Portafiltro y molienda');toolscol=coll('04 · Distribución y tamper');cupcol=coll('05 · Taza, espresso y crema');scaleCol=coll('06 · Balanza');studio=coll('07 · Estudio')
def empty(name,col,parent=None):
    o=bpy.data.objects.new(name,None);col.objects.link(o);o.parent=parent;o.empty_display_size=.025;return o
def mesh(name,verts,faces,mat,col,parent=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(name,me);col.objects.link(ob);ob.parent=parent
    if mat:me.materials.append(mat)
    for p in me.polygons:p.use_smooth=smooth
    return ob
def bevel(ob,width=.001,segments=3):
    typ=next(i.identifier for i in bpy.types.Modifier.bl_rna.properties['type'].enum_items if i.identifier=='BEVEL')
    mod=ob.modifiers.new('Bordes mecanizados',typ);mod.width=width;mod.segments=segments
    return ob
def box(name,loc,size,mat,col,parent=None,edge=.001):
    x,y,z=(q/2 for q in size)
    verts=[(-x,-y,-z),(-x,-y,z),(-x,y,-z),(-x,y,z),(x,-y,-z),(x,-y,z),(x,y,-z),(x,y,z)]
    faces=[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]
    ob=mesh(name,verts,faces,mat,col,parent,False);ob.location=loc
    if edge:bevel(ob,edge,4)
    return ob
def lathe(name,profile,mat,col,parent=None,N=96):
    verts=[];rings=[];faces=[]
    for r,z in profile:
        if r==0:rings.append([len(verts)]);verts.append((0,0,z))
        else:
            rings.append(list(range(len(verts),len(verts)+N)));verts.extend((r*cos(2*pi*k/N),r*sin(2*pi*k/N),z) for k in range(N))
    for a,b in zip(rings,rings[1:]):
        for k in range(N):
            j=(k+1)%N
            if len(a)==1:faces.append((a[0],b[k],b[j]))
            elif len(b)==1:faces.append((a[k],b[0],a[j]))
            else:faces.append((a[k],b[k],b[j],a[j]))
    return mesh(name,verts,faces,mat,col,parent)
def cyl(name,r,z0,z1,mat,col,parent=None):return lathe(name,[(0,z0),(r,z0),(r,z1),(0,z1)],mat,col,parent,N=64)
def ring(name,r0,r1,z0,z1,mat,col,parent=None):return lathe(name,[(r0,z0),(r1,z0),(r1,z1),(r0,z1),(r0,z0)],mat,col,parent)
def tube(name,points,r,mat,col,parent=None,sides=12):
    verts=[];faces=[]
    for i,pt in enumerate(points):
        pt=Vector(pt);d=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
        ref=Vector((0,1,0)) if abs(d.y)<.95 else Vector((1,0,0));u=d.cross(ref).normalized();v=d.cross(u).normalized()
        verts.extend(tuple(pt+r*(u*cos(2*pi*k/sides)+v*sin(2*pi*k/sides))) for k in range(sides))
    for j in range(len(points)-1):
        for k in range(sides):faces.append((j*sides+k,(j+1)*sides+k,(j+1)*sides+(k+1)%sides,j*sides+(k+1)%sides))
    faces.extend([tuple(range(sides-1,-1,-1)),tuple((len(points)-1)*sides+k for k in range(sides))])
    return mesh(name,verts,faces,mat,col,parent)
def oval(name,loc,scale,mat,col,parent=None,N=16,M=10):
    profile=[(sin(pi*j/M),-cos(pi*j/M)) for j in range(M+1)]
    profile[0]=(0,-1);profile[-1]=(0,1)
    ob=lathe(name,profile,mat,col,parent,N);ob.location=loc;ob.scale=scale;return ob
def material(name,color,rough=.3,metal=0,trans=0,ior=1.45):
    m=bpy.data.materials.new('Espresso · '+name);m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for key,val in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),('Transmission Weight',trans),('IOR',ior)]:bs.inputs[key].default_value=val
    return m
def procedural(mat,c0,c1,scale,depth,strength=.2):
    nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    geo=nt.nodes.new('ShaderNodeNewGeometry');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=3
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*c0,1);ramp.color_ramp.elements[1].color=(*c1,1)
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=depth
    nt.links.new(geo.outputs['Position'],noise.inputs['Vector']);nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);nt.links.new(ramp.outputs['Color'],bs.inputs['Base Color']);nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return noise
def posekey(ob,f):
    for prop in ['location','rotation_euler','scale']:ob.keyframe_insert(prop,frame=f)
def vis(ob,f,on):
    for part in [ob]+list(ob.children_recursive):
        part.hide_render=part.hide_viewport=not on;part.keyframe_insert('hide_render',frame=f);part.keyframe_insert('hide_viewport',frame=f)
def bake(ob,fn,frames):
    ob.shape_key_add(name='Basis');keys=ob.data.shape_keys;keys.use_relative=False
    for f in frames[1:]:
        key=ob.shape_key_add(name='F%04d'%f);enum(key,'interpolation','KEY_LINEAR');key.data.foreach_set('co',np.asarray(fn(f),dtype=np.float32).ravel())
    for i,f in enumerate(frames):keys.eval_time=i*10;keys.keyframe_insert('eval_time',frame=f)

graphite=material('grafito satinado',(.018,.020,.021),.33,.45)
steel=material('acero cepillado',(.48,.52,.54),.27,1)
chrome=material('cromo pulido',(.65,.69,.70),.13,1)
copper=material('cobre discreto',(.46,.205,.083),.3,1)
rubber=material('goma mate',(.008,.009,.010),.64)
wood=material('madera oscura',(.060,.024,.011),.34)
procedural(wood,(.025,.009,.003),(.10,.045,.015),850,.00012,.12)
glass=material('vidrio borosilicato',(.97,.985,1),.025,0,1,1.47)
ceramic=material('cerámica crema satinada',(.68,.62,.52),.24)
groundmat=material('molienda fina',(.047,.019,.007),.8)
procedural(groundmat,(.015,.005,.0018),(.12,.046,.012),4200,.00018,.35)
coffee=material('espresso líquido',(.24,.079,.016),.10,0,.55,1.335)
absorb=coffee.node_tree.nodes.new('ShaderNodeVolumeAbsorption');absorb.inputs['Color'].default_value=(.48,.14,.022,1);absorb.inputs['Density'].default_value=90
coffee.node_tree.links.new(absorb.outputs['Volume'],next(n for n in coffee.node_tree.nodes if n.type=='OUTPUT_MATERIAL').inputs['Volume'])
cremamat=material('crema fina',(.44,.23,.071),.4)
procedural(cremamat,(.23,.099,.027),(.62,.36,.13),1800,.000045,.12)
lightink=material('marfil de instrumentos',(.73,.66,.49),.4)
led=material('display cálido',(.66,.69,.53),.4)
ledbs=next(n for n in led.node_tree.nodes if n.type=='BSDF_PRINCIPLED');ledbs.inputs['Emission Color'].default_value=(.65,.72,.51,1);ledbs.inputs['Emission Strength'].default_value=2
amber=material('testigo ámbar',(.45,.15,.025),.3)
ab=next(n for n in amber.node_tree.nodes if n.type=='BSDF_PRINCIPLED');ab.inputs['Emission Color'].default_value=(.60,.18,.025,1)

# Máquina única: grupo abierto, bayoneta, bandeja y controles.
mach=empty('CTRL_Maquina_Unica',rig)
box('Maquina_Base',(.13,.045,.018),(.26,.30,.024),graphite,machine,mach,.008)
box('Maquina_Carcasa',(.13,.116,.19),(.235,.135,.31),graphite,machine,mach,.014)
box('Maquina_Frente_Acero',(.13,.047,.206),(.217,.006,.252),steel,machine,mach,.006)
box('Maquina_Tapa',(.13,.116,.350),(.247,.147,.012),graphite,machine,mach,.005)
box('Maquina_Linea_Cobre',(.13,.041,.333),(.213,.002,.003),copper,machine,mach,.0006)
box('Grupo_Puente',(.13,.015,.250),(.087,.086,.039),chrome,machine,mach,.009)
group=ring('Grupo_Collar_Bayoneta',.0345,.044,.225,.260,chrome,machine,mach);group.location=(.13,-.018,0)
ring('Grupo_Junta_Negra',.029,.034,.224,.228,rubber,machine,mach).location=(.13,-.018,0)
cyl('Grupo_Ducha',.028,.239,.241,steel,machine,mach).location=(.13,-.018,0)
box('Bandeja_Rejilla',(.13,-.039,.0315),(.239,.120,.003),chrome,machine,mach,.003)
for i in range(17):box('Ranura_Bandeja_%02d'%i,(.023+i*.013,-.043,.0332),(.0025,.105,.0007),rubber,machine,mach,.0005)
for x in [.031,.229]:
    for y in [-.075,.166]:cyl('Pie_Maquina',.012,0,.006,rubber,machine,mach).location=(x,y,0)
gauge=empty('Manometro',machine,mach);gauge.location=(.078,.040,.293);gauge.rotation_euler.x=pi/2
ring('Manometro_Bisel',.018,.022,0,.006,copper,machine,gauge)
cyl('Manometro_Esfera',.0178,.003,.0055,graphite,machine,gauge)
for k in range(13):
    a=mix(-.75*pi,.75*pi,k/12);tick=box('Marca_Manometro_%02d'%k,(.014*sin(a),.014*cos(a),.006),(.00055,.0023,.0003),lightink,machine,gauge,.0001);tick.rotation_euler.z=-a
needle=empty('CTRL_Aguja_Presion',rig,gauge)
box('Aguja_Presion',(0,.006,.0068),(.00055,.012,.0005),lightink,machine,needle,.0001)
brewbutton=empty('Pulsador_Extraccion',machine,mach);brewbutton.location=(.184,.039,.294);brewbutton.rotation_euler.x=pi/2
ring('Pulsador_Bisel',.009,.013,0,.005,chrome,machine,brewbutton);cyl('Pulsador_Luz',.0088,.001,.0052,amber,machine,brewbutton)
wandpoints=[(.232,.035,.247),(.243,.018,.238),(.250,-.005,.211),(.250,-.018,.139),(.244,-.028,.091)]
tube('Vaporizador',wandpoints,.0032,chrome,machine,mach,16)
oval('Vaporizador_Punta',(.244,-.028,.091),(.004,.004,.007),graphite,machine,mach)

# Molino único y selector sin etiquetas de dirección universal.
grind=empty('CTRL_Molino_Unico',rig);grind.location=(-.22,.035,0)
box('Molino_Base',(0,0,.014),(.14,.15,.028),graphite,grinder,grind,.011)
lathe('Molino_Cuerpo',[(0,.027),(.050,.027),(.057,.044),(.057,.235),(.048,.265),(0,.265)],graphite,grinder,grind)
ring('Molino_Collar_Cobre',.048,.052,.245,.249,copper,grinder,grind)
dial=empty('CTRL_Selector_Molienda',rig,grind)
ring('Selector_Moleteado',.038,.057,.261,.280,graphite,grinder,dial)
for k in range(48):
    a=k*2*pi/48;ob=box('Estria_Selector_%02d'%k,(.057*cos(a),.057*sin(a),.270),(.0015,.002,.016),steel,grinder,dial,.0003);ob.rotation_euler.z=a
box('Selector_Indice_Cobre',(0,-.058,.270),(.005,.003,.016),copper,grinder,dial,.0004)
lathe('Tolva_Vidrio',[(.028,.282),(.030,.282),(.069,.370),(.069,.398),(.067,.398),(.067,.372),(.027,.285),(.028,.282)],glass,grinder,grind)
cyl('Tolva_Tapa',.070,.398,.404,graphite,grinder,grind)
lathe('Tolva_Reserva_Cafe',[(0,.285),(.026,.285),(.060,.359),(.057,.369),(0,.380)],groundmat,grinder,grind)
rng=random.Random(181836)
for i in range(46):
    a=rng.random()*2*pi;r=.055*sqrt(rng.random());z=.369+.011*(1-(r/.055)**2)
    bean=oval('Grano_Tolva_%02d'%i,(r*cos(a),r*sin(a),z),(.0047,.0073,.0033),groundmat,grinder,grind,N=12,M=8);bean.rotation_euler=(rng.random()*.35,rng.random()*.35,rng.random()*pi)
    tube('Hendidura_Grano_%02d'%i,[(0,-.7,.70),(.10,0,.99),(0,.7,.70)],.045,rubber,grinder,bean,6)
box('Molino_Conducto',(0,-.060,.231),(.029,.079,.024),steel,grinder,grind,.004)
box('Molino_Boca',(0,-.090,.217),(.020,.023,.004),rubber,grinder,grind,.001)
for sign in [-1,1]:tube('Horquilla_Portafiltro',[(sign*.037,-.043,.127),(sign*.037,-.090,.127),(sign*.022,-.100,.127)],.0025,chrome,grinder,grind)

DOSE=Vector((-.22,-.055,.128));WORK=Vector((-.04,-.19,.044));LOCK=Vector((.13,-.018,.214));REST=Vector((.26,-.22,0));ON_SCALE=Vector((.13,-.018,.055));HERO=Vector((-.050,-.235,0))
pf=empty('CTRL_Portafiltro_Unico',rig)
lathe('Portafiltro_Canasta',[(0,-.020),(.022,-.020),(.028,-.009),(.030,.004),(.0335,.006),(.0335,.010),(.0286,.012),(.0278,-.014),(0,-.014)],steel,pfcol,pf)
ring('Portafiltro_Borde_Pulido',.0285,.0336,.009,.012,chrome,pfcol,pf)
for sign in [-1,1]:box('Portafiltro_Oreja',(sign*.034,0,.006),(.011,.012,.007),steel,pfcol,pf,.001)
tube('Portafiltro_Cuello',[(0,-.027,-.001),(0,-.053,-.002)],.008,chrome,pfcol,pf,20)
lathe('Portafiltro_Mango',[(0,0),(.010,0),(.011,.015),(.0105,.100),(.008,.114),(0,.116)],rubber,pfcol,pf).rotation_euler.x=pi/2
handle=s.objects['Portafiltro_Mango'];handle.location=(0,-.048,-.002)
lathe('Portafiltro_Salida_Unica',[(0,-.021),(.012,-.021),(.009,-.027),(.0033,-.037),(.0022,-.037),(.005,-.026),(0,-.023)],chrome,pfcol,pf)
pf['Uso']='Una sola canasta y un solo mango durante los cuatro pasos; giro de bayoneta en 316–324.'

box('Tapete_Compactado',(-.06,-.22,.011),(.24,.15,.022),rubber,toolscol,edge=.005)
tamper=empty('CTRL_Tamper_Vertical',rig)
lathe('Tamper_Base',[(0,0),(.0272,0),(.0275,.001),(.0275,.008),(.021,.012),(0,.012)],steel,toolscol,tamper)
lathe('Tamper_Empunadura',[(0,.010),(.009,.010),(.012,.019),(.015,.044),(.012,.064),(0,.068)],wood,toolscol,tamper)
ring('Tamper_Acento',.009,.012,.013,.016,copper,toolscol,tamper)
distributor=empty('CTRL_Distribuidor',rig)
lathe('Distribuidor_Base',[(0,0),(.0268,0),(.027,.005),(.027,.011),(0,.011)],steel,toolscol,distributor)
cyl('Distribuidor_Pomo',.030,.009,.033,graphite,toolscol,distributor)
ring('Distribuidor_Acento',.029,.0305,.022,.024,copper,toolscol,distributor)

# Taza y balanza originales de esta nueva escena; nunca se sustituyen por copias.
cup=empty('CTRL_Taza_Unica',rig)
lathe('Taza_Demitasse_Ceramica',[(0,0),(.019,0),(.023,.002),(.024,.008),(.031,.055),(.0308,.058),(.029,.058),(.0287,.055),(.0205,.005),(0,.005)],ceramic,cupcol,cup,N=128)
angles=np.linspace(-pi/2,pi/2,36)
tube('Taza_Asa',[(.029+.020*cos(a),0,.030+.020*sin(a)) for a in angles],.0026,ceramic,cupcol,cup,16)
scale=empty('CTRL_Balanza_Unica',rig)
box('Balanza_Base',(.13,-.018,.043),(.119,.118,.018),rubber,scaleCol,scale,.004)
box('Balanza_Plataforma',(.13,-.007,.053),(.104,.085,.004),graphite,scaleCol,scale,.002)
box('Balanza_Pantalla',(.13,-.065,.0528),(.061,.021,.0018),rubber,scaleCol,scale,.001)
screen=empty('Display_7_Segmentos',scaleCol,scale);screen.location=(.13,-.065,.054)
segments={'a':(0,.0055,.0065,.0010),'b':(.0035,.0027,.001,.0045),'c':(.0035,-.0027,.001,.0045),'d':(0,-.0055,.0065,.001),'e':(-.0035,-.0027,.001,.0045),'f':(-.0035,.0027,.001,.0045),'g':(0,0,.0065,.001)}
digits={'0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg','6':'acdefg','7':'abc','8':'abcdefg','9':'abcdfg',' ':''}
segs=[]
for index,xoff in enumerate([-.019,-.006,.013]):
    row={}
    for name,(x,y,w,h) in segments.items():row[name]=box('LED_%d_%s'%(index,name),(xoff+x,y,.0003),(w,h,.0005),led,scaleCol,screen,.00015)
    segs.append(row)
decimal=box('LED_Decimal',(.003,-.0054,.0003),(.0015,.0015,.0005),led,scaleCol,screen,.0002)

def pfpose(f):
    loc=vec(DOSE,WORK,e(122,144,f));a=.16
    if f>=290:
        t=e(292,310,f);loc=vec(WORK,(LOCK.x,LOCK.y,.174),t);loc.z+=.050*sin(pi*t)
        loc.z=mix(loc.z,LOCK.z,e(310,316,f));a=mix(.16,-.62,e(292,310,f))*(1-e(316,324,f))
    return loc,a
def cuppose(f):
    t=e(318,328,f);loc=vec(REST,ON_SCALE,t);loc.z+=.040*sin(pi*t)
    if f>=433:
        t=e(439,461,f);loc=vec(ON_SCALE,HERO+Vector((0,0,.027)),t);loc.z+=.032*sin(pi*t)
        lift=.060*e(475,493,f)*(1-e(511,530,f));loc+=Vector((0,-.025*e(475,493,f)*(1-e(511,530,f)),lift))
        loc.z-=.027*e(533,548,f)
    return loc
def mass(f):
    return .6*e(351,363,f)+35.4*e(363,430,f)
def height(f):
    v=mass(f)*1e-6;lo=.005;hi=.055
    for _ in range(35):
        h=(lo+hi)/2;d=h-.005;r0=.0205;r1=r0+.0082*d/.05
        vol=pi*d*(r0*r0+r0*r1+r1*r1)/3
        if vol<v:lo=h
        else:hi=h
    return (lo+hi)/2
def bedheight(f,x,y):
    rr=sqrt(x*x+y*y)/.0275;dose=e(18,108,f);flat=e(164,188,f);press=e(226,234,f)
    base=mix(-.013,.004,dose);mound=.008*(1-rr**2)*dose*(1-flat)
    return base+mound-.008*press
N=96;RINGS=12
xy=[(0,0)]+[(.0275*j/RINGS*cos(2*pi*k/N),.0275*j/RINGS*sin(2*pi*k/N)) for j in range(1,RINGS+1) for k in range(N)]
tc=len(xy);faces=[(0,1+k,1+(k+1)%N) for k in range(N)]
for j in range(1,RINGS):
    a=1+(j-1)*N;b=1+j*N
    for k in range(N):faces.append((a+k,b+k,b+(k+1)%N,a+(k+1)%N))
for k in range(N):
    a=1+(RINGS-1)*N;kk=(k+1)%N;faces.extend([(a+k,tc+k,tc+kk,a+kk),(tc+N,tc+kk,tc+k)])
def bedcoords(f):return [(x,y,bedheight(f,x,y)) for x,y in xy]+[(.0275*cos(2*pi*k/N),.0275*sin(2*pi*k/N),-.014) for k in range(N)]+[(0,0,-.014)]
bed=mesh('Cafe_Lecho_Fino_18g',bedcoords(1),faces,groundmat,pfcol,pf)
particles=[]
for i in range(1500):
    a=rng.random()*2*pi;r=.0268*sqrt(rng.random());particles.append((r*cos(a),r*sin(a),rng.uniform(.00012,.00028),rng.uniform(18,105),rng.random()*2*pi))
gf=[]
for i in range(len(particles)):
    q=i*6;gf.extend([(q,q+2,q+3),(q,q+3,q+4),(q,q+4,q+5),(q,q+5,q+2),(q+1,q+3,q+2),(q+1,q+4,q+3),(q+1,q+5,q+4),(q+1,q+2,q+5)])
def groundcoords(f):
    verts=[]
    for x,y,sz,birth,a in particles:
        fall=e(birth,birth+6,f);size=sz*e(birth-1,birth,f);xx=x*fall;yy=y*fall
        z=mix(.089,bedheight(f,x,y)+size*.5,fall)
        ripple=(1-e(164,188,f))*.0015*sin(x*160+y*210)
        if fall>=.999:z+=ripple
        size*=mix(1,.65,e(226,234,f))
        verts.extend([(xx,yy,z+size),(xx,yy,z-size),(xx+size*cos(a),yy+size*sin(a),z),(xx+size*cos(a+pi/2),yy+size*sin(a+pi/2),z),(xx-size*cos(a),yy-size*sin(a),z),(xx-size*cos(a+pi/2),yy-size*sin(a+pi/2),z)])
    return verts
grounds=mesh('Cafe_1500_Fragmentos_Finos',groundcoords(1),gf,groundmat,pfcol,pf)

def liquidcoords(f,crema=False):
    h=height(f);r=.0205+.0082*(h-.005)/.05
    cover=.18+.82*e(351,392,f) if crema else 1
    rr=r*cover;thickness=.00085*e(351,415,f) if crema else 0
    amplitude=.00018*e(355,366,f)*(1-e(427,451,f))
    verts=[]
    for x,y in xy:
        u=sqrt(x*x+y*y)/.0275;wave=amplitude*sin(u*23-f*.49)*max(0,1-u)
        verts.append((x/.0275*rr,y/.0275*rr,h+thickness+wave))
    bottom=h-.00006 if crema else .005
    br=rr if crema else .0205
    verts.extend((br*cos(2*pi*k/N),br*sin(2*pi*k/N),bottom) for k in range(N));verts.append((0,0,bottom));return verts
drink=mesh('Espresso_Volumen_0_a_36g',liquidcoords(1),faces,coffee,cupcol,cup)
crema=mesh('Crema_Capa_Delgada',liquidcoords(1,True),faces,cremamat,cupcol,cup)
bubbles=[]
for i in range(22):
    a=rng.random()*2*pi;r=rng.uniform(.007,.021);r0=rng.uniform(.00012,.00032)
    ob=oval('Crema_Microburbuja_%02d'%i,(r*cos(a),r*sin(a),.02),(r0,r0,r0*.25),cremamat,cupcol,cup,N=10,M=6);bubbles.append((ob,r0))

SN=28;SS=10
jfaces=[(j*SS+k,(j+1)*SS+k,(j+1)*SS+(k+1)%SS,j*SS+(k+1)%SS) for j in range(SN) for k in range(SS)]
jfaces.extend([tuple(range(SS-1,-1,-1)),tuple(SN*SS+k for k in range(SS))])
OUTLET=LOCK+Vector((0,0,-.037))
def jetcoords(f):
    start=OUTLET;end=ON_SCALE+Vector((.001,0,height(f)+.0003))
    duration=(-.08+sqrt(.08**2+2*9.81*(start.z-end.z)))/9.81
    velocity=Vector(((end.x-start.x)/duration,(end.y-start.y)/duration,-.08))
    head=min(duration,max(.000001,(f-360)/24));tail=min(duration,max(0,(f-427)/24))
    rate=max(.001,(mass(min(f,427)+3.5)-mass(min(f,427)+2.5))*67/35.4)
    active=360<f<431;rad=.00112*sqrt(rate) if active else .000001
    verts=[]
    for j in range(SN+1):
        t=mix(tail,max(tail+.000001,head),j/SN);pt=start+velocity*t+Vector((0,0,-4.905*t*t));rr=rad*(1-.27*j/SN)*(1+.035*sin(j*.7-f*.9))
        verts.extend(tuple(pt+Vector((rr*cos(2*pi*k/SS),rr*sin(2*pi*k/SS),0))) for k in range(SS))
    return verts
jet=mesh('Espresso_Chorro_Fino',jetcoords(1),jfaces,coffee,cupcol)
drop=oval('Espresso_Primeras_Gotas',(0,0,0),(.001,.001,.0014),coffee,cupcol,N=16,M=10)

# Estudio con la paleta espresso y reflejos suaves.
floor=material('estudio espresso',(.021,.017,.014),.6)
procedural(floor,(.015,.012,.010),(.024,.019,.015),380,.00008,.08)
box('Estudio_Fondo', (0,0,-.035),(200,200,.070),floor,studio,edge=0)
world=bpy.data.worlds.new('Espresso · ambiente oscuro');world.use_nodes=True;s.world=world
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.18,.20,.23,1);bg.inputs['Strength'].default_value=.16
def aim(ob,target):ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,target,power,size,sizey,color):
    typ=next(i.identifier for i in bpy.types.Light.bl_rna.properties['type'].enum_items if i.identifier=='AREA')
    data=bpy.data.lights.new(name,typ);ob=bpy.data.objects.new(name,data);studio.objects.link(ob);ob.location=loc;aim(ob,target)
    data.energy=power;enum(data,'shape','RECTANGLE');data.size=size;data.size_y=sizey;data.color=color
    ob.visible_camera=False;ob.visible_transmission=False
    return ob
area('Luz_Suave_Principal',(-.42,-.36,.68),(0,0,.12),17,.42,.58,(1,.88,.73))
area('Luz_Recorte_Cobre',(.19,.40,.55),(0,0,.17),15,.36,.48,(1,.83,.65))
area('Luz_Relleno_Frontal',(.50,-.35,.35),(0,0,.15),6,.28,.40,(.82,.91,1))
area('Luz_Tira_Reflejo',(-.45,.12,.32),(-.12,-.05,.18),5,.12,.40,(1,.94,.84))
camdata=bpy.data.cameras.new('Espresso · óptica producto');cam=bpy.data.objects.new('Camara_Espresso',camdata);studio.objects.link(cam);s.camera=cam
camdata.clip_start=.004;camdata.clip_end=250;camdata.dof.use_dof=False
WIDE=((.54,-.90,.54),(-.025,-.015,.17),52)
DOSEC=((.045,-.43,.38),(-.205,-.055,.145),68)
WORKC=((.12,-.47,.34),(-.04,-.19,.055),60)
EXTRACT=((.32,-.42,.59),(.13,-.022,.145),62)
HEROC=((.12,-.48,.40),(-.05,-.235,.032),65)
ADJUST=((.05,-.40,.46),(-.22,.025,.265),60)
anchors=[(1,WIDE),(22,DOSEC),(112,DOSEC),(144,WORKC),(278,WORKC),(290,WIDE),(320,EXTRACT),(432,EXTRACT),(463,HEROC),(514,HEROC),(537,ADJUST),(560,ADJUST),(576,HEROC)]
def camera_pose(f):
    for (a,pa),(b,pb) in zip(anchors,anchors[1:]):
        if a<=f<=b:
            t=e(a,b,f);return vec(pa[0],pb[0],t),vec(pa[1],pb[1],t),mix(pa[2],pb[2],t)
    return Vector(HEROC[0]),Vector(HEROC[1]),HEROC[2]

frames=sorted(set(list(range(1,577,3))+[18,108,144,145,164,188,206,218,226,234,244,258,278,288,289,330,348,351,360,363,430,432,433,576]))
for ob,fn in [(bed,bedcoords),(grounds,groundcoords),(drink,liquidcoords),(crema,lambda f:liquidcoords(f,True))]:bake(ob,fn,frames)
bake(jet,jetcoords,list(range(1,577)))
states=[]
TP=Vector((-.14,-.22,.022));DP=Vector((.035,-.25,.022))
for f in range(1,577):
    pf.location,angle=pfpose(f);pf.rotation_euler.z=angle;posekey(pf,f)
    cup.location=cuppose(f);posekey(cup,f)
    # Distribución y compactación con bases planas y movimientos verticales de contacto.
    t=e(145,155,f);dl=vec(DP,WORK+Vector((0,0,.16)),t)
    if f>=155:dl=WORK+Vector((0,0,mix(.16,.010,e(155,164,f))-.006*e(164,188,f)+.196*e(188,198,f)))
    if f>=198:dl=vec(WORK+Vector((0,0,.20)),DP,e(198,211,f))
    distributor.location=dl;distributor.rotation_euler.z=2*pi*1.25*e(164,188,f);posekey(distributor,f)
    t=e(206,218,f);tl=vec(TP,WORK+Vector((0,0,.155)),t);tl.z+=.04*sin(pi*t)
    if f>=218:tl=WORK+Vector((0,0,mix(.155,.004,e(218,226,f))-.008*e(226,234,f)+.194*e(244,258,f)))
    if f>=258:tl=vec(WORK+Vector((0,0,.19)),TP,e(258,278,f))
    tamper.location=tl;posekey(tamper,f)
    dial.rotation_euler.z=.09*e(541,559,f);posekey(dial,f)
    needle.rotation_euler.z=mix(1.9,-.5,e(333,351,f)*(1-e(430,445,f)));posekey(needle,f)
    ab.inputs['Emission Strength'].default_value=2.2 if 333<=f<430 else .15;ab.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
    # Lectura del peso: masa de taza antes de tara y bebida neta después, sin adelantar 36.0.
    screenon=325<=f<=444;reading=68 if 325<=f<330 else math.floor(mass(f)*10+1e-7)/10
    chars=f'{reading:04.1f}'.replace('.','') if screenon else '   '
    for row,ch in zip(segs,chars):
        for name,ob in row.items():vis(ob,f,screenon and name in digits[ch])
    vis(decimal,f,screenon)
    vis(bed,f,f>=19);vis(grounds,f,f>=19);vis(drink,f,f>=352);vis(crema,f,f>=353);vis(jet,f,360<f<431)
    phase=(f-348)%4;tt=phase/24;dz=-.08*tt-4.905*tt*tt
    drop.location=OUTLET+Vector((0,0,dz));drop.scale=(.0010,.0010,.0015);posekey(drop,f);vis(drop,f,348<=f<=359)
    for ob,r0 in bubbles:
        ob.location.z=height(f)+.00085*e(351,415,f);posekey(ob,f);vis(ob,f,383<=f)
    loc,target,lens=camera_pose(f);cam.location=loc;aim(cam,target);posekey(cam,f);camdata.lens=lens;camdata.keyframe_insert('lens',frame=f)
    pf['Dosis_g']=18*e(18,108,f);pf.keyframe_insert('["Dosis_g"]',frame=f)
    cup['Espresso_g']=mass(f);cup.keyframe_insert('["Espresso_g"]',frame=f)
    states.append({'frame':f,'step':(f-1)//144+1,'dose_g':18*e(18,108,f),'espresso_g':mass(f),'display_g':reading if screenon else None,'tared':f>=330,'pump_on':333<=f<430,'cup_position':list(cup.location),'pf_position':list(pf.location),'pf_rotation_z':angle,'coffee_height':height(f),'crema_thickness':.00085*e(351,415,f),'tamper_bottom_z':tamper.location.z,'bed_center_z':pf.location.z+bedheight(f,0,0)})

# Las curvas densas y las claves absolutas funcionan al avanzar y retroceder sin scripts.
for action in bpy.data.actions:
    curves=[]
    if hasattr(action,'fcurves'):curves.extend(action.fcurves)
    for layer in action.layers:
        for strip in layer.strips:
            if hasattr(strip,'channelbags'):
                for bag in strip.channelbags:curves.extend(bag.fcurves)
    for curve in curves:
        for point in curve.keyframe_points:enum(point,'interpolation','CONSTANT' if curve.data_path.startswith('hide_') else 'LINEAR')
for f,name in [(1,'01 · DOSIFICA'),(145,'02 · DISTRIBUYE Y COMPACTA'),(289,'03 · EXTRAE'),(433,'04 · PRUEBA Y AJUSTA'),(576,'FIN · ESPRESSO LISTO')]:s.timeline_markers.new(name,frame=f)
enum(s.unit_settings,'system','METRIC');s.unit_settings.scale_length=1
try:s.render.engine='CYCLES'
except TypeError as exc:raise RuntimeError(str(exc))
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    enum(prefs,'compute_device_type','OPTIX');prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    enum(s.cycles,'device','GPU')
except (ValueError,RuntimeError):enum(s.cycles,'device','CPU')
s.cycles.samples=96;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.025;s.cycles.max_bounces=12;s.cycles.transmission_bounces=8;s.cycles.volume_bounces=2
s.render.resolution_x=s.render.resolution_y=1024;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=576
enum(s.view_settings,'view_transform','AgX');s.view_settings.exposure=-.10
enum(s.render.image_settings,'media_type','IMAGE');enum(s.render.image_settings,'file_format','WEBP');enum(s.render.image_settings,'color_mode','RGB');s.render.image_settings.quality=90
s.render.filepath='//../web/frames/espresso-';s.render.use_persistent_data=True
s['Receta']='18 g de molienda fina; 36 g en taza; 25–30 s reales, comprimidos. Pausa de preinfusión antes de gotas.'
s['Tramos']='1–144 dosifica / 145–288 distribuye y compacta / 289–432 extrae / 433–576 prueba y ajusta. 24 fps, 24 s.'
s['Balanza']='68.0 g ilustrativos de taza antes de tara. 0.0 desde F330. Bebida neta de F351 a F430; 36.0 al cortar. Apagada tras retirar taza.'
s['Ajuste']='Giro ilustrativo de 0.09 rad del selector; sin regla universal fino/grueso. El sentido se decide según resultado en el texto HTML.'
s['Reproduccion']='Mallas y curvas horneadas. Sin cachés, fuentes externas, texturas externas ni ejecución automática de scripts.'
s['Integracion']='Recursos preparados para scroll reversible; sitio y textos originales sin modificar.'
readme=bpy.data.texts.new('LEEME · Espresso');readme.write('\n'.join(s[k] for k in ['Receta','Tramos','Balanza','Ajuste','Reproduccion','Integracion']))
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.region_3d.view_camera_zoom=0
s.frame_set(1);bpy.context.view_layer.update()
(ROOT / 'reports/estados-espresso.json').write_text(json.dumps(states,indent=2),encoding='utf-8')
# Escribir solo la escena nueva y sus dependencias conserva los archivos y escenas previos.
bpy.data.libraries.write(str(ROOT / 'blender/espresso-suenos.blend'),{s},fake_user=True,compress=True)
print('ESPRESSO_SAVED',str(ROOT / 'blender/espresso-suenos.blend'),'objects',len(s.objects),'frames',576)
