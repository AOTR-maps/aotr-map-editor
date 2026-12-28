import sys;sys.path.insert(0,sys.argv[1])
from t import *
import math,random,functools,os,zlib,shutil,glob
OUT=sys.argv[2];KIND=sys.argv[3];SEA=KIND=='porti contesi';NAME='map mp '+KIND;random.seed(11)
hy=math.hypot;sm=lambda t:(lambda t:t*t*(3-2*t))(max(0,min(1,t)));lerp=lambda a,b,t:a+(b-a)*t;pk=struct.pack;S_=lambda s:pk('<H',len(s))+s.encode('latin1')
PW=PH=600;BO=30;w=h=PW+2*BO;N=w*h;CX=3000;WL=55
def seg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];L=dx*dx+dy*dy;t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)) if L else 0;return math.dist(p,(a[0]+t*dx,a[1]+t*dy))
# settore base: u=max(|x|,|y|), v=min(|x|,|y|); 8 copie identiche
ST=(2350,1000);poly=lambda *p:list(zip(p,p[1:]))
if SEA:
    RG=[((1980,1980),(2420,2420),125),((2050,0),(2420,0),115),((330,150),(400,200),50),((1950,1420),(1900,1560),80)]
    INN=(1560,1560);FIRE=(470,0);WARG=(2050,330);PORT=(1525,520);PF=(1690,570);IF=(1645,1645);FF=(360,0)
    LN=poly(ST,(2000,1150),(1660,1330),(1250,1250),(700,700),(0,0))+poly(ST,(2050,720),PF)+poly(ST,(2680,600),(2720,0))+poly(ST,(2640,1600),(2700,2700))+poly((0,0),FIRE)
    CL=[(2750,1150,110),(2150,1650,110),(2500,300,90),(1800,900,80),(2300,2050,90),(2880,2100,100),(2880,350,80)]
else:
    RG=[((1820,1820),(2380,2380),130),((1850,0),(2400,0),120),((1520,430),(1330,830),105),((600,250),(520,430),70),((1050,480),(1000,560),70)]
    INN=(1230,0);FIRE=(1000,1000);WARG=(1880,360);IF=(1345,0);FF=(1085,1085);PORT=None
    LN=poly(ST,(1950,1080),(1560,1230),FIRE,(560,620),(0,0))+poly(ST,(2020,650),(1700,230),INN,(700,60),(0,0))+poly(ST,(2680,600),(2720,0))+poly(ST,(2640,1600),(2700,2700))
    CL=[(2750,1150,110),(2050,1550,110),(2500,300,90),(1750,820,80),(2300,2050,90),(2880,2100,100),(1420,1050,60),(2880,350,80),(820,230,60)]
TROLL=(2700,2700);NEU=[INN,FIRE,WARG,TROLL,(0,0)]+([PORT,PF] if SEA else [])
def field(u,v):
    wob=math.sin(u/83+v/61)+math.sin(v/47-u/97)+.5*math.sin(u/29+v/33);return wob
@functools.lru_cache(None)
def geo(u,v):
    wob=field(u,v);z=60+2.2*math.sin(u/310+.6)*math.cos(v/270)
    for q in(ST,(0,0)):z=lerp(z,60,sm((520-hy(u-q[0],v-q[1]))/200))
    r=max(sm((1-(seg((u,v),a,b)+13*wob)/R_)/.5) for a,b,R_ in RG);dep=-999
    if SEA:
        dep=(1-hy((u-1180)/480,v/780))*480+9*wob;z=lerp(z,30,sm(dep/90))
        p=sm(1-max(0,abs(u-1525)-115)/45)*sm(1-max(0,abs(v-520)-100)/45)
        if p>0:z=lerp(z,53,p)
    z+=(62+7*wob)*r
    d=u-CX
    if d>0:m=sm(d/170);z+=m*(80+9*wob);r=max(r,m*.9)
    pu,pv=u+22*math.sin(v/130)+14*math.sin(u/90),v+22*math.sin(u/120)+14*math.sin(v/80)
    return z,r,dep,min(seg((pu,pv),*s) for s in LN),wob
uv=lambda X,Y:(max(abs(X-CX),abs(Y-CX)),min(abs(X-CX),abs(Y-CX)))
IM=[(sx,sy,sw) for sw in(0,1) for sx in(-1,1) for sy in(-1,1)]
mp=lambda p,t:(CX+t[0]*(p[1] if t[2] else p[0]),CX+t[1]*(p[0] if t[2] else p[1]))
def orb(p):
    o=[]
    for t in IM:
        q=mp(p,t)
        if q not in o:o.append(q)
    return o
PADS=[(ST,170),(INN,120),(FIRE,100),(WARG,85),(TROLL,95),((0,0),210)]+([(PF,110)] if SEA else [])
Hh=[0]*N;Tx=[0]*N
for y in range(h):
    for x in range(w):
        X,Y=(x-BO)*10,(y-BO)*10;u,v=uv(X,Y);z,r,dep,l,wob=geo(u,v);Hh[y*w+x]=round(z*25.6)
        n=math.sin(X/210+1)+math.sin(Y/260+X/500)+.35*wob;t=2 if n>.95 else 1 if n<-.95 else 0
        if any(hy(u-a,v-b)<q+12*wob for a,b,q in CL):t=3
        if l<44+6*wob or any(hy(u-a,v-b)<q+9*wob for (a,b),q in PADS):t=4
        if dep>-45:t=4
        if dep>45:t=5
        if r>.08:t=6
        Tx[y*w+x]=t
TEX=['GrassRohan04','GrassMediumType47','PelanorGrass07','IthilienDirt12','DirtRohan02','DirtRohan05','CliffRhun01']
names,c,D,ow,oh,_,_=load('anorien');nid={v:k for k,v in names.items()}
r0,*_=blend(D['BlendTileData'],ow,oh);src={s:q for q,s in tail(r0,ow,oh)[1]};tl=[];cs=0
for s in TEX:q=src[s];tl.append((cs,q[1],q[2],s));cs+=q[1]
def tile(t,x,y):s,_,k,_=tl[t];return (s+(y//2%k)*k+x//2%k)*4+y%2*2+x%2
Ti=[tile(Tx[i],i%w,i//w) for i in range(N)];Bl=[0]*N;ds={}
for y in range(1,h-1):
    for x in range(1,w-1):
        i=y*w+x;E_,W_,N_,S2=Tx[i+1],Tx[i-1],Tx[i+w],Tx[i-w];ne,nw,se,sw=Tx[i+w+1],Tx[i+w-1],Tx[i-w+1],Tx[i-w-1];s=max(E_,W_,N_,S2,ne,nw,se,sw)
        if s<=Tx[i]:continue
        e,q,n,o=E_==s,W_==s,N_==s,S2==s
        f=(0,0,1,0,0,1) if e and n else (0,0,0,1,0,1) if q and n else (0,0,1,0,1,1) if e and o else (0,0,0,1,1,1) if q and o else (1,0,0,0,0,0) if e else (1,0,0,0,1,0) if q else (0,1,0,0,0,0) if n else (0,1,0,0,1,0) if o else (0,0,1,0,0,0) if ne==s else (0,0,0,1,0,0) if nw==s else (0,0,1,0,1,0) if se==s else (0,0,0,1,1,0)
        Bl[i]=ds.setdefault((tile(s,x,y),f),len(ds)+1)
bw=(w+7)//8;ib=bytearray(bw*h);imp=bytearray(N)
for y in range(h-1):
    for x in range(w-1):
        i=y*w+x;q=(Hh[i],Hh[i+1],Hh[i+w],Hh[i+w+1])
        if max(q)-min(q)>154:imp[i]=1;ib[y*bw+x//8]|=1<<x%8
bd=pk('<I',N)+pk('<%dH'%N,*Ti)+pk('<%dI'%N,*Bl)+bytes(8*N)+bytes(ib)+bytes(4*bw*h)+bytes(N)+b'\xff'*(bw*h)+pk('<4I',cs,len(ds)+1,1,len(tl))+b''.join(pk('<4I',a,b,k,0)+S_(s) for a,b,k,s in tl)+bytes(8)+b''.join(pk('<I6BiI',t,*f,-1,2061107200) for t,f in ds)
hd=pk('<7I',w,h,BO,1,PW,PH,N)+pk('<%dH'%N,*Hh)
# oggetti
A=objects(names,D['ObjectsList']);TP={o[0]:o for o in A};WPT=next(o for o in A if any(p[2]=='Player_1_Start' for p in o[6]))
for m_ in ['adorn river','celduin']+(['evendim'] if SEA else []):
    q=load(m_)
    for o in objects(q[0],q[2]['ObjectsList']):TP.setdefault(o[0],o)
def ser(o):
    nm,x,y,z,a,fl,pr,v=o;b=pk('<ffffI',x,y,z,a,fl)+S_(nm)+pk('<H',len(pr))
    for k,t,q in pr:b+=pk('<I',nid[k]<<8|t)+(pk('<B',q) if t==0 else pk('<i',q) if t==1 else pk('<f',q) if t==2 else pk('<H',len(q))+q.encode('utf-16le') if t==4 else S_(q))
    return pk('<IHI',nid['Object'],v,len(b))+b
O=[];wid=0
def put(nm,p,a=0,sc=None):
    t=TP[nm];i=len(O)+1;O.append((nm,p[0],p[1],0.,a,t[5],[(k,ty,f'{nm} {i}' if k=='uniqueID' else sc if k=='objectPrototypeScale' and sc else v) for k,ty,v in t[6] if k in nid and k!='objectName'],3))
def way(nm,p):
    global wid;wid+=1;O.append((WPT[0],p[0],p[1],0.,0.,0,[(k,ty,nm if k in('uniqueID','waypointName') else wid if k=='waypointID' else v) for k,ty,v in WPT[6]],3))
q=orb(ST);we=sorted((p for p in q if p[0]<CX),key=lambda p:(p[0],p[1]));STA=we+[(6000-x,y) for x,y in we]
for i,p in enumerate(STA):way(f'Player_{i+1}_Start',p)
for i,p in enumerate(orb((1950,1330) if SEA else (1950,1380))):way(f'SpawnPoint_SkirmishGollum_{i+1}',p)
def okf(p):
    u,v=p;z,r,dep,l,_=geo(u,v);return v>=160 and u-v>=230 and min(seg(p,*s) for s in LN)>=120 and math.dist(p,ST)>=330 and min(math.dist(p,q) for q in NEU)>=270 and min(seg(p,a,b)-R_ for a,b,R_ in RG)>=95 and dep<-140
FA=[]
for p in sorted(filter(okf,((u,v) for u in range(900,2900,20) for v in range(160,2700,20) if v<u)),key=lambda p:math.dist(p,ST)):
    if len(FA)<13 and all(math.dist(p,q)>=290 for q in FA):FA.append(p)
farm=[q for p in FA for q in orb(p)]
for p in farm:put('FarmTemplate',p)
ang=lambda p,q:math.atan2(q[1]-p[1],q[0]-p[0])
inn,fire,warg,troll=map(orb,(INN,FIRE,WARG,TROLL))
for p in inn:put('Inn',p,ang(p,(CX,CX)))
for p in fire:put('SignalFire',p)
for p in warg:put('WargLair',p,ang(p,min(STA,key=lambda s:math.dist(s,p))))
for p in troll:put('CaveTrollLair',p,ang(p,(CX,CX)))
put('Outpost',(CX,CX));flags=orb(IF)+orb(FF)+[(CX,CX-110)];ship=[]
if SEA:
    for t in IM:
        p=mp(PORT,t);q=mp((PORT[0]-100,PORT[1]),t);ship.append(p);put('ShipWright',p,ang(p,q))
    flags+=orb(PF)
for p in flags:put('CaptureFlag',p)
KT=['TreeEvergreen01','TreeEvergreen02','PTree09_Med','TreeFall03'];tr=[]
def tree(p,t,ks,sep,seen):
    u,v=p
    if not(0<=v<=u<2985):return
    z,r,dep,l,_=geo(round(u,-1),round(v,-1))
    if r>.02 or dep>-60 or min(seg(p,*s) for s in LN)<85 or math.dist(p,ST)<340 or min(math.dist(p,q) for q in FA)<110 or min(math.dist(p,q) for q in NEU)<190 or any(math.dist(p,q)<sep for q in seen):return
    seen.append(p);X=mp(p,t);tr.append(X);put(random.choice(ks),X,random.uniform(-3,3),random.uniform(.9,1.3))
for t in IM:
    seen=[]
    for a,b,R_ in CL:
        for _ in range(70):f=random.uniform(0,6.3);d=R_*math.sqrt(random.random());tree((a+d*math.cos(f),b+d*math.sin(f)),t,KT,32,seen)
    for _ in range(70):tree((random.uniform(300,2980),random.uniform(0,2900)),t,KT,70,seen)
    for _ in range(90):tree((random.uniform(300,2980),random.uniform(0,2900)),t,['OptGrass09','OptGrass04','GladdenFieldsShrub01'],50,seen)
    for a,b,R_ in RG:
        for k in(0,.5,1):
            f=random.uniform(0,6.3);p=(lerp(a[0],b[0],k)+(R_+25)*math.cos(f),lerp(a[1],b[1],k)+(R_+25)*math.sin(f))
            if 0<=p[1]<=p[0] and min(seg(p,*s) for s in LN)>90 and geo(round(p[0],-1),round(p[1],-1))[2]<-60:put('RockGrey14',mp(p,t),random.uniform(-3,3))
wd=bytes(4)
if SEA:
    rr=Rd(D['StandingWaterAreas'],{});rr.p=8;rr.st();rr.st();rr.f('f');rr.f('B');rr.st();rr.st();Pq=[rr.f('ff') for _ in range(rr.f('I'))]
    ar=lambda P:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]));wd=pk('<I',4)
    for i,(x0,y0,x1,y1) in enumerate(((1280,2140,2380,3860),(3620,2140,4720,3860),(2140,1280,3860,2380),(2140,3620,3860,4720))):
        wp=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        if ar(wp)*ar(Pq)<0:wp.reverse()
        wd+=pk('<I',i+1)+S_('Lago %d'%(i+1))+S_('')+pk('<fB',.06,0)+S_('WaterRippleBump.tga')+S_('SkyEnv.tga')+pk('<I',4)+b''.join(pk('<ff',*p) for p in wp)+pk('<I',WL)+S_('Wtr_Gondor.W3D')+S_('LUTDepthTint.tga')
new={'HeightMapData':hd,'BlendTileData':bd,'ObjectsList':b''.join(map(ser,O)),'StandingWaterAreas':wd,'RiverAreas':bytes(4)}
def nmrec(s,i):
    l=len(s);b=b''
    while 1:
        b+=bytes([l&127|(128 if l>127 else 0)]);l>>=7
        if not l:return b+s.encode('latin1')+pk('<I',i)
f=b'CkMp'+pk('<I',len(names))+b''.join(nmrec(s,i) for i,s in names.items())+b''.join(pk('<IHI',nid[a],v,len(new.get(a,d)))+new.get(a,d) for a,v,d in c)
# controlli
nn,cc=parse(f);DD={a:d for a,v,d in cc};assert [(a,v) for a,v,_ in cc]==[(a,v) for a,v,_ in c]
r,_,B,_,_,_=blend(DD['BlendTileData'],w,h);vis=DD['BlendTileData'][r.p+N:r.p+N+bw*h];a_,_,_,bl,_=tail(r,w,h);assert r.p==len(r.b) and max(B)==len(bl) and vis==b'\xff'*len(vis) and len(objects(nn,DD['ObjectsList']))==len(O)
cell=lambda p:(int(p[1]//10)+BO)*w+int(p[0]//10)+BO
inn_=lambda j:BO<=j%w<BO+PW and BO<=j//w<BO+PH
def dist(src,ok):
    d={cell(s):0 for s in src};q=collections.deque(d)
    while q:
        i=q.popleft()
        for j in(i+1,i-1,i+w,i-w):
            if j not in d and inn_(j) and ok(j):d[j]=d[i]+1;q.append(j)
    return d
land=lambda j:not imp[j] and Hh[j]>51*25.6
tgt=STA+farm+inn+fire+warg+troll+flags+ship+[(CX,CX)];d0=dist([STA[0]],land);bad=[p for p in tgt if cell(p) not in d0];assert not bad,bad
dc=dist([(CX,CX)],land);print(KIND,'cammino base-centro',sorted({dc[cell(s)]*10 for s in STA}))
q=collections.deque(j for j in range(N) if inn_(j) and not land(j));cl={j:0 for j in q}
while q:
    i=q.popleft()
    for j in(i+1,i-1,i+w,i-w):
        if inn_(j) and j not in cl:cl[j]=cl[i]+1;q.append(j)
for k in(24,20,16,12,8):
    dd=dist([STA[0]],lambda j:land(j) and cl[j]>=k)
    if all(cell(s) in dd for s in STA+[(CX,CX)]):print(' passi: tutti collegati con larghezza almeno',k*20);break
area=collections.Counter()
for y in range(0,PH,2):
    for x in range(0,PW,2):
        p=(x*10+5,y*10+5);j=cell(p)
        if land(j) and Hh[j]>56*25.6:area[min(range(8),key=lambda k:math.dist(p,STA[k]))]+=1
print(' terreno edificabile per giocatore (milioni)',[round(area[k]*400/1e6,2) for k in range(8)],'zone eco',[sum(min(range(8),key=lambda k:math.dist(p,STA[k]))==i for p in farm) for i in range(8)],'vicini',sorted(round(math.dist(STA[0],s)) for s in STA[1:])[:2])
if SEA:
    deep=lambda j:Hh[j]<45*25.6
    for a in ship:
        fr=[mp((PORT[0]-215,PORT[1]),t) for t in IM];i=ship.index(a);dl=dist([fr[i]],deep);assert deep(cell(fr[i])) and sum(cell(z) in dl for z in fr)==2 and len(dl)>5000
    print(' 8 porti, ogni lago collega 2 porti, celle navigabili per lago',len(dl))
tx_='\n'.join(open(p,encoding='latin1').read() for p in glob.glob(R+'../data/ini/object/n*/*.ini'));print(' oggetti assenti',[u for u in {o[0] for o in O if 'aypoint' not in o[0]} if not re.search(r'(?mi)^[^\w\n;]*(Object|ChildObject|ObjectReskin)\s+'+u+r'\b',tx_)],'tot',len(O),'MB',round(len(f)/1e6,1))
# pergamena
def paper(W,mark=False):
    k=6000/W;im=[]
    G=[[geo(*(round(q/10)*10 for q in uv(min(5999,(x+.5)*k),min(5999,(W-y-.5)*k)))) for x in range(W)] for y in range(W)]
    cls=[[2 if g[1]>.12 else 1 if g[2]>10 else 0 for g in row] for row in G];th=max(1,W//260)
    for y in range(W):
        row=[]
        for x in range(W):
            g=G[y][x];n=math.sin(x*37.7/W+math.sin(y*23/W)*2)*math.sin(y*31.3/W+1)*9+random.uniform(-5,5);ed=min(x,y,W-1-x,W-1-y)/W;s=lerp(.42,1,sm(ed/.09+.12*math.sin(x*60/W)*math.sin(y*53/W)));q=[186+n,152+n,96+n*.8]
            c_=cls[y][x];edge=any(cls[min(W-1,max(0,y+dy))][min(W-1,max(0,x+dx))]!=c_ for dx,dy in((th,0),(-th,0),(0,th),(0,-th)))
            if c_==2:q=[a*.74 for a in q]
            if c_==1:q=[a*b for a,b in zip(q,(.62,.72,.86))]
            if c_==0 and 30<g[3]<30+max(14,k*1.3):q=[a*.72 for a in q]
            if edge:q=[a*.38 for a in q]
            row.append([max(0,min(255,int(a*s))) for a in q])
        im.append(row)
    return im
dst=OUT+'/'+NAME;os.makedirs(dst,exist_ok=True);open(f'{dst}/{NAME}.map','wb').write(f);shutil.copy(R+'map mp anorien/map.ini',dst+'/map.ini')
def tga(fn,W,H_):
    im=paper(W);im=[im[int((y+.5)*W/H_)] for y in range(H_)];open(fn,'wb').write(pk('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,W,H_,32,8)+b''.join(bytes((p[2],p[1],p[0],255)) for row in reversed(im) for p in row))
tga(f'{dst}/{NAME}.tga',128,128);tga(f'{dst}/{NAME}_art.tga',160,160);tga(f'{dst}/{NAME}_pic.tga',256,192)
W=800;im=paper(W);raw=b''.join(b'\0'+bytes(v for p in r for v in p) for r in im);ch=lambda t,d:pk('>I',len(d))+t+d+pk('>I',zlib.crc32(t+d))
open(f'{OUT}/pergamena-{KIND.replace(" ","-")}.png','wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',pk('>IIBBBBB',W,W,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
import json;json.dump({'P':STA,'Locanda':inn,'Fuoco':fire,'Mannari':warg,'Troll':troll,'Avamposto':[(CX,CX)],'Porto':ship,'eco':farm},open(f'{OUT}/{KIND}.json','w'))
