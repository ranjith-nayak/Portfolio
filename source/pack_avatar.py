import json,numpy as np,gzip,fast_simplification as fs
from scipy.spatial import cKDTree
TG={'skin':46000,'skinC':80000,'hair':52000,'hand':14000}
H=json.load(open('m.json'));B=open('m.bin','rb').read();out=[];blob=b''
def morton(q):
    r=np.zeros(len(q),np.int64)
    for b in range(10):
        for k in range(3):r|=((q[:,k]>>b)&1)<<(3*b+k)
    return r
def planes(a,w):  # delta per column, byte planes
    d=np.diff(a.astype(np.int64),axis=0,prepend=0);m=1<<(8*w);d=(d+m//2)%m-m//2;d=((d<<1)^(d>>63))%m;d=d.astype('<u4');return b''.join(((d[:,k]>>(8*b))&255).astype('u1').tobytes() for k in range(a.shape[1]) for b in range(w))
for o in H:
    n,t=o['v'],o['t'];g=lambda k,dt,m:np.frombuffer(B,dt,m*3,o[k]).reshape(-1,3)
    p=g('p','<u2',n);nn=g('nn','i1',n);c=g('c','u1',n);ix=g('i','<u4' if o['big'] else '<u2',t).astype(np.int64);d=g('d','<i2',n) if 'd' in o else None
    if o['n'] in TG:
        v2,t2=fs.simplify(p.astype(np.float32),ix.astype(np.int32),target_count=TG[o['n']]);j=cKDTree(p.astype(float)).query(v2)[1];p=np.clip(np.round(v2),0,65535).astype('<u2');nn=nn[j];c=c[j];d=d[j] if d is not None else None;ix=t2.astype(np.int64);t=len(ix);n=len(p)
    p=p>>2;o['hi']=[a+(b-a)*4 for a,b in zip(o['lo'],o['hi'])]
    ce=(p[ix].astype(np.int64)<<2).astype(np.int64).mean(1).astype(np.int64)>>6;ix=ix[np.argsort(morton(ce),kind='stable')]
    f=ix.ravel();u,first=np.unique(f,return_index=True);order=u[np.argsort(first)];inv=np.full(n,-1);inv[order]=np.arange(len(order));f=inv[f];n=len(order)
    hw=np.maximum.accumulate(np.concatenate([[-1],f[:-1]]))+1;e=hw-f;assert e.min()>=0
    r={'n':o['n'],'v':n,'t':t,'lo':[round(x,5) for x in o['lo']],'hi':[round(x,5) for x in o['hi']],'big':bool(n>65535)}
    if d is not None:r['d']=1
    e=e.astype('<u4');blob+=planes(p[order],2)+planes(nn[order],1)+planes(c[order],1)+(planes(d[order],2) if d is not None else b'')+b''.join(((e>>(8*b))&255).astype('u1').tobytes() for b in range(3));out.append(r)
gz=gzip.compress(blob,9);open('avatar.bin','wb').write(gz);json.dump(out,open('head.json','w'),separators=(',',':'));print('was',len(gzip.compress(B,9))//1024,'KB now',len(gz)//1024,'KB')
