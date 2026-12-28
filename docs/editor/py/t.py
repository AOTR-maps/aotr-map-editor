import sys;sys.path.insert(0,sys.argv[1])
from d import *
def tail(r,w,h):
    r.p+=w*h+(w+7)//8*h
    a=r.f('IIII');tx=[(r.f('IIII'),r.st()) for _ in range(a[3])]
    m=r.f('II');bl=[r.f('I6BiI') for _ in range(max(a[1]-1,0))];cl=[r.b[r.p+i*38:r.p+i*38+38] for i in range(max(a[2]-1,0))]
    r.p+=38*len(cl);return a,tx,m,bl,cl
def load(n):
    names,c=parse(unpack(open(R+f'map mp {n}/map mp {n}.map','rb').read()));D={a:d for a,v,d in c}
    w,h,bo=struct.unpack_from('<III',D['HeightMapData']);H=struct.unpack_from('<%dH'%(w*h),D['HeightMapData'],28)
    return names,c,D,w,h,bo,H
if __name__=='__main__':
    for n in sys.argv[2:]:
        names,c,D,w,h,bo,H=load(n);r,T,B,W,C,bits=blend(D['BlendTileData'],w,h);a,tx,m,bl,cl=tail(r,w,h)
        print('==',n,a,'left',len(r.b)-r.p,m);print([(x[0],x[1],x[2],s) for x,s in tx][:12]);print(bl[:3])
        def tex(t):
            for x,s in tx:
                if x[0]*4<=t<(x[0]+x[1])*4:return s
        ok=0;tt=0
        for y in range(0,h,7):
            for x in range(0,w,5):
                t=T[y*w+x]
                for q,s in tx:
                    if q[0]*4<=t<(q[0]+q[1])*4:
                        k=q[2];tt+=1;ok+=(t==(q[0]+(y//2%k)*k+x//2%k)*4+y%2*2+x%2)
        print('tile formula',ok,tt)
        st={}
        for y in range(1,h-1):
            for x in range(1,w-1):
                b=B[y*w+x]
                if b and W[y*w+x]==0:
                    q=bl[b-1];s=tex(q[0]);z=st.setdefault(q[1:7],[collections.Counter(),0]);z[1]+=1
                    for dx in(-1,0,1):
                        for dy in(-1,0,1):
                            if tex(T[(y+dy)*w+x+dx])==s:z[0][dx,dy]+=1
        for k,(z,q) in sorted(st.items()):print(k,q,{d:round(v/q,2) for d,v in z.most_common(6)})
        print('sec tile eq formula',sum(1 for y in range(h) for x in range(w) if B[y*w+x] and bl[B[y*w+x]-1][0]%4==y%2*2+x%2),sum(1 for b in B if b),'magic',collections.Counter(q[7:] for q in bl))
        imp=lambda i:bits[0][(i//w)*((w+7)//8)+(i%w)//8]>>(i%w%8)&1
        d=D['StandingWaterAreas'];rr=Rd(d,{})
        for _ in range(rr.f('I')):
            i=rr.f('I');nm=(rr.st(),rr.st());uv=rr.f('f');ad=rr.f('B');s2=(rr.st(),rr.st());P=[rr.f('ff') for _ in range(rr.f('I'))];z=rr.f('I');fx=(rr.st(),rr.st());print('water',nm,uv,ad,s2,len(P),z,fx)
            cc=collections.Counter()
            for y in range(0,h-1,2):
                for x in range(0,w-1,2):
                    X,Y=(x-bo)*10,(y-bo)*10;ins=False
                    for (ax,ay),(bx,by) in zip(P,P[1:]+P[:1]):
                        if (ay>Y)!=(by>Y) and X<(bx-ax)*(Y-ay)/(by-ay)+ax:ins=not ins
                    if ins:
                        dz=z-H[y*w+x]/25.6
                        if dz>0:cc[int(dz//2)*2,imp(y*w+x)]+=1
            print(' depth,impassable',sorted(cc.items()))
        b0=collections.Counter()
        for y in range(bo,h-bo-1,3):
            for x in range(bo,w-bo-1,3):
                i=y*w+x;q=[H[i],H[i+1],H[i+w],H[i+w+1]];b0[min(int((max(q)-min(q))/25.6//2)*2,20),imp(i)]+=1
        print('slope,imp',sorted(b0.items()));print('border imp',sum(imp(y*w+x) for y in range(h) for x in range(bo))/h/bo)
