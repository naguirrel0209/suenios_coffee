import struct
from pathlib import Path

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
