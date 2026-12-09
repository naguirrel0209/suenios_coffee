"""Integridad de secuencia, MP4 cuadrado/panorámico y referencias del visor."""
import sys
sys.dont_write_bytecode=True
import json,hashlib,re
from pathlib import Path
from media_utils import dimensions,video_info
OUT=Path(__file__).resolve().parent
manifest=json.loads((OUT/'web/espresso-manifest.json').read_text(encoding='utf-8'))
integrity=json.loads((OUT/'integridad-espresso.json').read_text(encoding='utf-8'))
paths=[OUT/'web/frames'/('espresso-%04d.webp'%f) for f in range(1,577)]
assert len(list((OUT/'web/frames').glob('espresso-*.webp')))==576
for p in paths:assert dimensions(p)==[768,768],str(p)
for row in integrity['files']:
    p=OUT/row['file'];assert p.stat().st_size==row['bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
assert hashlib.sha256((OUT/'espresso-suenos.blend').read_bytes()).hexdigest()==integrity['editableSHA256']
assert (OUT/'web/espresso-inicio.webp').read_bytes()==paths[0].read_bytes()
assert (OUT/'web/espresso-poster.webp').read_bytes()==paths[-1].read_bytes()
for i,f in enumerate([108,278,430,576],1):assert (OUT/'web'/('espresso-paso-%02d.webp'%i)).read_bytes()==paths[f-1].read_bytes()
assert dimensions(OUT/'espresso-cuatro-pasos.png')==[1536,1536]
assert dimensions(OUT/'espresso-lecho-antes-despues.png')==[1536,768]
square=video_info(OUT/'espresso-preview.mp4');wide=video_info(OUT/'desktop/espresso-desktop.mp4')
for v,d in [(square,[768,768]),(wide,[1920,864])]:
    assert v['codec']=='avc1' and v['dimensions']==d and v['frameCount']==576 and v['durationSeconds']==24 and v['fps']==24,v
for name in ['espresso-desktop-inicio.webp','espresso-desktop-poster.webp','espresso-desktop-control.webp']:assert dimensions(OUT/'desktop'/name)==[1920,864]
pan=json.loads((OUT/'desktop/panoramica.json').read_text(encoding='utf-8'))
assert pan['sourceSHA256']==hashlib.sha256((OUT/'espresso-preview.mp4').read_bytes()).hexdigest()
assert pan['videoSHA256']==hashlib.sha256((OUT/'desktop/espresso-desktop.mp4').read_bytes()).hexdigest()
html=(OUT/'revisar-espresso.html').read_text(encoding='utf-8');refs=re.findall(r'(?:src|href|poster)="([^"#]+)"',html)
for ref in refs:assert (OUT/ref).is_file(),ref
assert sum(st['lastFrame']-st['firstFrame']+1 for st in manifest['steps'])==576
result={'passed':True,'square':square,'desktop':wide,'webpCount':576,'verifiedHashes':len(integrity['files']),'localReferences':refs,'contactDimensions':[1536,1536],'websiteChanged':False}
(OUT/'verificacion-recursos.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
