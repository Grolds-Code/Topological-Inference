"""Independent geography. Minimal binary reader restricted to the two pinned inputs."""
import hashlib
from pathlib import Path
import struct
import sys
from urllib.request import urlopen
import numpy as np
from phase3q.study import scenarios
from phase3q.policies import singles,trace
from .design import count, unknown, plan
from .study import save

REF = '99a5e62c35056310cde6a2d17646b728cea406b3'
SHA = {'dbf':'19347bc08e0b475915f8f17ac8c4be07e1b9f20084f0d0a0ab3f2b155b3795c3',
       'shp':'e66da6bad0da15c421dff0ff862617f2c6cd354befb223317a8353a2714ca7c8'}


def read(folder,ext):
    url = f'https://raw.githubusercontent.com/r-spatial/sf/{REF}/inst/shape/nc.{ext}'
    data = (Path(folder)/('nc.'+ext)).read_bytes() if folder else urlopen(url,timeout=45).read()
    if hashlib.sha256(data).hexdigest()!=SHA[ext]:
        raise ValueError('unexpected file')
    return data


def counties(folder):
    data = read(folder,'dbf')
    n,start,width = struct.unpack_from('<IHH',data,4)
    cols = {}
    offset = 1
    for i in range(32,start-1,32):
        key = data[i:i+11].split(b'\0')[0].decode()
        cols[key] = slice(offset,offset+data[i+16])
        offset += data[i+16]
    assert n==100 and offset==width
    shape = read(folder,'shp')
    pos = 100
    rows = []
    for i in range(n):
        num,length = struct.unpack_from('>ii',shape,pos)
        kind,x,y,z,w = struct.unpack_from('<i4d',shape,pos+8)
        pos += 8+length*2
        record = data[start+width*i:start+width*(i+1)]
        assert num==i+1 and kind==5 and record[:1]==b' '
        flags = [float(record[cols[f]])>3000 for f in ('BIR74','BIR79')]
        rows.append((i,[(x+z)/2,(y+w)/2],flags))
    assert pos==len(shape)
    return rows


def run(rows):
    rng = np.random.default_rng(1372103)
    out = []
    for _,mode,draw,_,_,f,degree,states,u,truth in scenarios({'NC':rows}):
        def observe(x):
            return [bool(y&x) for y in truth]
        m = count(unknown(f,states,u))
        ids = list(singles(u))
        uniform = sum(trace(f,states,u,degree,observe,
                            [ids[i] for i in rng.permutation(len(ids))])[-1] for _ in range(10))
        greedy = plan(f,states,u,degree,observe)[0][0]
        out.append([mode,draw,m,uniform,greedy])
    save('transfer.csv','mask draw ambiguous random_sum10 greedy',out)
    for mode in ('random','cluster'):
        print(mode,np.array([r[2:] for r in out if r[0]==mode]).sum(0))


if __name__=='__main__':
    run(counties(sys.argv[1] if len(sys.argv)>1 else None))
