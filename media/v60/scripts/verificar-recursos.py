"""Valida la entrega renderizada sin dependencias externas (WebP + ISO MP4)."""
import json,struct,hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
from html.parser import HTMLParser
out=ROOT
def u32(b):return int.from_bytes(b,'big')
def webp_size(p):
    b=p.read_bytes();assert b[:4]==b'RIFF' and b[8:12]==b'WEBP',str(p)
    at=12
    while at+8<=len(b):
        tag=b[at:at+4];n=int.from_bytes(b[at+4:at+8],'little');data=b[at+8:at+8+n]
        if tag==b'VP8X':return 1+int.from_bytes(data[4:7],'little'),1+int.from_bytes(data[7:10],'little')
        if tag==b'VP8 ':return int.from_bytes(data[6:8],'little')&16383,int.from_bytes(data[8:10],'little')&16383
        if tag==b'VP8L':
            bits=int.from_bytes(data[1:5],'little');return (bits&16383)+1,((bits>>14)&16383)+1
        at+=8+n+(n%2)
    raise ValueError('WebP sin imagen: '+str(p))
frames=[(ROOT / 'web/frames') / ('v60-%04d.webp'%i) for i in range(1,385)]
assert all(p.exists() for p in frames),'Faltan fotogramas'
assert len(list((ROOT / 'web/frames').glob('v60-*.webp')))==384
assert all(webp_size(p)==(768,768) for p in frames),'Dimensiones incorrectas'
assert all(p.stat().st_size>1000 for p in frames),'Fotograma incompleto'
video=(ROOT / 'videos/v60-preview.mp4').read_bytes();atoms=[]
containers={b'moov',b'trak',b'mdia',b'minf',b'stbl',b'edts',b'udta'}
def parse(start,end):
    at=start
    while at+8<=end:
        n=u32(video[at:at+4]);tag=video[at+4:at+8];head=8
        if n==1:n=int.from_bytes(video[at+8:at+16],'big');head=16
        if n==0:n=end-at
        assert n>=head and at+n<=len(video),'Átomo MP4 incompleto'
        payload=video[at+head:at+n];atoms.append((tag,payload))
        if tag in containers:parse(at+head,at+n)
        at+=n
parse(0,len(video))
mvhd=next(v for k,v in atoms if k==b'mvhd')
if mvhd[0]==0:scale=u32(mvhd[12:16]);duration=u32(mvhd[16:20])/scale
else:scale=u32(mvhd[20:24]);duration=int.from_bytes(mvhd[24:32],'big')/scale
assert abs(duration-16)<.001,(duration,'duración')
counts=[u32(v[8:12]) for k,v in atoms if k==b'stsz']
assert 384 in counts,counts
assert b'avc1' in video,'El MP4 debe usar H.264'
assert not any(k==b'hdlr' and v[8:12]==b'soun' for k,v in atoms),'Audio no solicitado'
poster=(ROOT / 'web/images/v60-poster.webp')
assert poster.read_bytes()==frames[-1].read_bytes(),'El póster debe ser el último fotograma'
class Links(HTMLParser):
    def __init__(self):super().__init__();self.paths=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','poster','href') and v and not v.startswith(('#','http:','https:')):self.paths.append(v)
links=Links();links.feed((ROOT / 'revisar-v60.html').read_text(encoding='utf-8'))
assert all((out/p).exists() for p in links.paths),'Referencia HTML ausente'
result={'passed':True,'frames':384,'resolution':[768,768],'fps':384/duration,'duration_seconds':duration,'codec':'H.264 / avc1','audio':False,'webp_bytes':sum(p.stat().st_size for p in frames),'mp4_bytes':len(video),'blend_bytes':(ROOT / 'blender/v60-suenos.blend').stat().st_size,'poster_matches_last_frame':True,'html_local_references_exist':True,'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [(ROOT / 'blender/v60-suenos.blend'),(ROOT / 'videos/v60-preview.mp4'),poster]}}
(ROOT / 'reports/verificacion-recursos.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
