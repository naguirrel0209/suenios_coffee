"""Comprobación del espresso editable: volumen, peso, asiento, trayectorias y cámara."""
import bpy,bmesh,json,math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT=ROOT;s=bpy.context.scene
assert s.name=='ESPRESSO · Sueños Coffee'
states=json.loads((ROOT / 'reports/estados-espresso.json').read_text(encoding='utf-8'))
errors=[];samples=[]
def volume(ob):
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me)
    v=abs(bm.calc_volume())*abs(ob.matrix_world.determinant())*1e6;manifold=all(ed.is_manifold for ed in bm.edges)
    bm.free();ev.to_mesh_clear();return v,manifold
for f in [1,18,70,108,144,145,180,220,232,270,288,289,310,316,324,329,330,348,355,363,375,390,410,425,430,432,433,461,493,550,576]:
    s.frame_set(f);bpy.context.view_layer.update();v,closed=volume(s.objects['Espresso_Volumen_0_a_36g']);expected=states[f-1]['espresso_g']
    samples.append({'frame':f,'expected_ml':expected,'mesh_ml':v,'closed':closed})
    if not closed:errors.append(['openLiquid',f])
    if expected>1 and abs(v-expected)/expected>.025:errors.append(['volume',f,v,expected])
for st in states:
    if st['espresso_g']<0 or st['espresso_g']>36.000001:errors.append(['massRange',st['frame']])
    if 330<=st['frame']<=444 and not (0<=st['espresso_g']-st['display_g']<.100001):errors.append(['display',st['frame']])
assert states[429]['espresso_g']==36 and states[429]['display_g']==36 and not states[429]['pump_on']
assert states[332]['espresso_g']==0 and states[346]['espresso_g']==0
assert states[329]['display_g']==0 and states[328]['display_g']==68
seat=[]
for f in range(324,439):
    s.frame_set(f);p=s.objects['CTRL_Portafiltro_Unico'];delta=(p.location-Vector((.13,-.018,.214))).length
    okay=delta<1e-6 and abs(p.rotation_euler.z)<1e-6;seat.append({'frame':f,'seated':okay})
    if not okay:errors.append(['seat',f])
boundary=[]
for a,b in [(144,145),(288,289),(432,433)]:
    ds={key:(Vector(states[a-1][key])-Vector(states[b-1][key])).length for key in ['cup_position','pf_position']}
    boundary.append({'frames':[a,b],'positionDeltas':ds})
    if max(ds.values())>1e-6:errors.append(['boundary',a,b,ds])
flatness=[]
for f in [108,188,220,270]:
    s.frame_set(f);ob=s.objects['Cafe_Lecho_Fino_18g'];ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
    zz=[v.co.z for v in list(me.vertices)[:1153]];spread=max(zz)-min(zz);flatness.append({'frame':f,'surfaceRangeM':spread});ev.to_mesh_clear()
    if f>=188 and spread>1e-6:errors.append(['puckNotFlat',f,spread])
tamper=[]
for f in range(226,245):
    st=states[f-1];delta=abs(st['tamper_bottom_z']-st['bed_center_z']);tamper.append({'frame':f,'contactErrorM':delta})
    if delta>1e-6:errors.append(['tamperContact',f,delta])
framing=[]
for f in [22,70,108,144,180,220,270,310,324,329,355,390,430,461,480,493,514,541,550,559,576]:
    s.frame_set(f);bpy.context.view_layer.update()
    name='Portafiltro_Canasta' if f<=310 else ('Selector_Moleteado' if 537<=f<=560 else 'Taza_Demitasse_Ceramica')
    ob=s.objects[name];coords=[world_to_camera_view(s,s.camera,ob.matrix_world@Vector(c)) for c in ob.bound_box]
    inside=all(0<=p.x<=1 and 0<=p.y<=1 and p.z>0 for p in coords)
    framing.append({'frame':f,'subject':name,'inside':inside})
    if not inside:errors.append(['framing',f,name])
jets=[]
for f in range(364,431):
    s.frame_set(f);ob=s.objects['Espresso_Chorro_Fino'];ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
    pt=sum((me.vertices[-10+k].co for k in range(10)),Vector())/10
    cup=s.objects['CTRL_Taza_Unica'];d=math.hypot(pt.x-cup.location.x,pt.y-cup.location.y)
    above=.177-(cup.location.z+.058);jets.append({'frame':f,'headDistanceFromCupAxisM':d,'outletAboveRimM':above})
    if d>.020 or above<.04:errors.append(['jetOutsideCup',f,d,above])
    ev.to_mesh_clear()
ext=[im.filepath for im in bpy.data.images if im.source=='FILE' and not im.packed_file]
tool_clearance=[]
for f in range(145,289):
    s.frame_set(f);a=s.objects['CTRL_Tamper_Vertical'].location;b=s.objects['CTRL_Distribuidor'].location
    d=math.hypot(a.x-b.x,a.y-b.y);overlap=d<.058 and a.z<b.z+.033 and a.z+.068>b.z
    tool_clearance.append({'frame':f,'separate':not overlap})
    if overlap:errors.append(['toolCollision',f])
result={'passed':not errors,'errors':errors,'liquidSamples':samples,'seating':seat,'boundaries':boundary,'puckFlatness':flatness,'tamperContact':tamper,'toolClearance':tool_clearance,'framing':framing,'jetInsideCup':jets,'externalImages':ext,'objectCount':len(s.objects),'frames':576,'fps':24,'recipe':{'doseG':18,'yieldG':36,'realExtractionSeconds':[25,30]},'pauseBeforeDropsFrames':[333,347]}
(ROOT / 'reports/verificacion-escena.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({'passed':not errors,'errors':errors,'objects':len(s.objects),'externalImages':ext}))
assert not errors,errors
