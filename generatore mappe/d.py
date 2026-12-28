import sys;sys.path.insert(0,sys.argv[1])
from c import *;import collections
class Rd:
    def __init__(s,b,n):s.b=b;s.p=0;s.n=n
    def f(s,k):
        v=struct.unpack_from('<'+k,s.b,s.p);s.p+=struct.calcsize('<'+k);return v if len(v)>1 else v[0]
    def st(s):
        l=s.f('H');v=s.b[s.p:s.p+l].decode('latin1');s.p+=l;return v
    def us(s):
        l=s.f('H');v=s.b[s.p:s.p+2*l].decode('utf-16le');s.p+=2*l;return v
    def props(s):
        o=[]
        for _ in range(s.f('H')):
            k=s.f('I');t=k&255;nm=s.n[k>>8]
            v=s.f('B') if t==0 else s.f('i') if t==1 else s.f('f') if t==2 else s.us() if t==4 else s.st()
            o.append((nm,t,v))
        return o
def objects(n,d):
    r=Rd(d,n);o=[]
    while r.p<len(d):
        i,v,z=r.f('IHI');e=r.p+z
        x,y,zz,a,fl=r.f('ffffI');nm=r.st();o.append((nm,x,y,zz,a,fl,r.props(),v));assert r.p==e
    return o
def blend(d,w,h):
    r=Rd(d,{});N=w*h;assert r.f('I')==N
    g=lambda k,s:(struct.unpack_from('<%d%s'%(N,k),d,r.p),setattr(r,'p',r.p+N*s))[0]
    T=g('H',2);B=g('I',4);W=g('I',4);C=g('I',4);bw=(w+7)//8;bits=[]
    for k in range(5):bits.append(d[r.p:r.p+bw*h]);r.p+=bw*h
    return r,T,B,W,C,bits
if __name__=='__main__':
    for n in ['anorien','adorn river']:
        names,c=parse(unpack(open(R+f'map mp {n}/map mp {n}.map','rb').read()));D={a:d for a,v,d in c}
        w,h,bo=struct.unpack_from('<III',D['HeightMapData'])
        print('==',n,w,h,bo);H=struct.unpack_from('<%dH'%(w*h),D['HeightMapData'],28);print('heights',min(H),max(H),collections.Counter(H).most_common(5))
        print('world',Rd(D['WorldInfo'],names).props())
        r,T,B,W,C,bits=blend(D['BlendTileData'],w,h);d=D['BlendTileData']
        print('bits set',[sum(bin(x).count('1') for x in b) for b in bits],'pos',r.p,len(d),'next',collections.Counter(d[r.p:r.p+w*h]).most_common(4))
        save=r.p
        for skip in (w*h+(w+7)//8*h,(w+7)//8*h+w*h):
            r.p=save+skip;print('tail',struct.unpack_from('<8I',d,r.p),d[r.p:r.p+80])
        for k in ('StandingWaterAreas','RiverAreas','EnvironmentData','MPPositionList'):print(k,D[k][:420])
        o=objects(names,D['ObjectsList']);seen=set()
        for q in o:
            if q[0] in('CaptureFlag','Inn','WargLair','CaveTrollLair','SignalFire','FarmTemplate','TreeEvergreen01') and q[0] not in seen or 'aypoint' in q[0] or q[5]&~1 and len(seen)<30 and q[0] not in seen:seen.add(q[0]);print(q)
