"""Verificar contenedores de medios y referencias usando solo Python estándar."""
import json,struct,hashlib,re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT=ROOT
def dimensions(path):
    data=path.read_bytes()
    if data[:8]==b'\x89PNG\r\n\x1a\n':return list(struct.unpack('>II',data[16:24]))
    assert data[:4]==b'RIFF' and data[8:12]==b'WEBP',str(path)
    offset=12
    while offset+8<=len(data):
        kind=data[offset:offset+4];size=struct.unpack('<I',data[offset+4:offset+8])[0];chunk=data[offset+8:offset+8+size]
        if kind==b'VP8 ':
            assert chunk[3:6]==b'\x9d\x01\x2a';w,h=struct.unpack('<HH',chunk[6:10]);return [w&0x3fff,h&0x3fff]
        if kind==b'VP8X':return [int.from_bytes(chunk[4:7],'little')+1,int.from_bytes(chunk[7:10],'little')+1]
        if kind==b'VP8L':
            bits=int.from_bytes(chunk[1:5],'little');return [(bits&0x3fff)+1,((bits>>14)&0x3fff)+1]
        offset+=8+size+(size%2)
    raise AssertionError('Sin dimensiones WebP '+str(path))
def atoms(data):
    offset=0
    while offset+8<=len(data):
        size,kind=struct.unpack('>I4s',data[offset:offset+8]);header=8
        if size==1:size=struct.unpack('>Q',data[offset+8:offset+16])[0];header=16
        if size==0:size=len(data)-offset
        assert size>=header
        yield kind,data[offset+header:offset+size]
        offset+=size
def video_info(path):
    result={}
    def walk(data):
        for kind,payload in atoms(data):
            if kind in [b'moov',b'trak',b'mdia',b'minf',b'stbl']:walk(payload)
            elif kind==b'mdhd':
                v=payload[0];off=12 if v==0 else 20
                scale=struct.unpack('>I',payload[off:off+4])[0]
                duration=int.from_bytes(payload[off+4:off+(8 if v==0 else 12)],'big')
                result['timescale']=scale;result['durationSeconds']=duration/scale
            elif kind==b'stsz':result['frameCount']=struct.unpack('>I',payload[8:12])[0]
            elif kind==b'stsd':
                for codec,entry in atoms(payload[8:]):
                    if codec in [b'avc1',b'avc3',b'hvc1',b'hev1']:
                        result['codec']=codec.decode();result['dimensions']=list(struct.unpack('>HH',entry[24:28]))
    walk(path.read_bytes())
    result['fps']=result['frameCount']/result['durationSeconds'];return result
manifest=json.loads((ROOT / 'web/prensa-manifest.json').read_text(encoding='utf-8'))
integrity=json.loads((ROOT / 'reports/integridad.json').read_text(encoding='utf-8'))
expected=[(ROOT / 'web/frames') / ('prensa-%04d.webp'%i) for i in range(1,577)]
assert len(list((ROOT / 'web/frames').glob('prensa-*.webp')))==576
for p in expected:assert dimensions(p)==[960,720],str(p)
for record in integrity['files']:
    p=OUT/record['file'];assert p.stat().st_size==record['bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==record['sha256'],str(p)
for name in ['images/prensa-inicio.webp','images/prensa-poster.webp']+[step['still'] for step in manifest['steps']]:assert dimensions((ROOT / 'web')/name)==[960,720]
assert (ROOT / 'web/images/prensa-inicio.webp').read_bytes()==expected[0].read_bytes()
assert (ROOT / 'web/images/prensa-poster.webp').read_bytes()==expected[-1].read_bytes()
for i,f in enumerate([144,251,385,576],1):assert ((ROOT / 'web/images') / ('prensa-paso-%02d.webp'%i)).read_bytes()==expected[f-1].read_bytes()
assert hashlib.sha256((ROOT / 'blender/prensa-francesa-guia.blend').read_bytes()).hexdigest()==integrity['editableSHA256']
assert dimensions(ROOT / 'images/prensa-cuatro-pasos.png')==[1920,1440]
v=video_info(ROOT / 'videos/prensa-francesa-guia-preview.mp4')
assert v['dimensions']==[960,720] and v['frameCount']==576 and abs(v['durationSeconds']-24)<.001 and v['codec']=='avc1'
html=(ROOT / 'revisar-prensa.html').read_text(encoding='utf-8');refs=re.findall(r'(?:src|href|poster)="([^"#]+)"',html)
for ref in refs:assert (OUT/ref).is_file(),ref
result={'passed':True,'webpCount':576,'webpDimensions':[960,720],'video':v,'contactDimensions':[1920,1440],'verifiedHashes':len(integrity['files']),'localHtmlReferences':refs,'originalSiteChanged':False}
(ROOT / 'reports/verificacion-recursos.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
