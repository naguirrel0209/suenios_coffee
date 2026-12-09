"""Detecta el artefacto negro de Cycles en una región fija del papel (frames 70–315)."""
import bpy,numpy as np,json,sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
out=ROOT
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
last=int(args[0]) if args else 315
buf=np.empty(768*768*4,dtype=np.float32);report=[]
for f in range(70,last+1):
    p=(ROOT / 'web/frames') / ('v60-%04d.webp'%f)
    im=bpy.data.images.load(str(p),check_existing=False)
    im.pixels.foreach_get(buf)
    # Interior posterior del papel: no contiene café, partículas ni burbujas.
    roi=buf.reshape(768,768,4)[768-275:768-260,380:420,:3]
    value=float(np.median(roi))
    report.append({'frame':f,'paper_median':round(value,5)})
    bpy.data.images.remove(im)
bad=[r for r in report if r['paper_median']<.10]
result={'passed':not bad,'range':[70,last],'frames_checked':len(report),'dark_artifacts':bad,'min_paper_median':min(r['paper_median'] for r in report)}
(ROOT / 'reports/inspeccion-sombras.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
assert not bad,'Revisar fotogramas indicados'
