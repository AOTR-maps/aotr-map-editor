"""Le due mappe ad anello già fatte, come progetti modificabili, e il generatore di mappe casuali."""
import math, random
import numpy as np
def _L(*p): return [[3000-a,3000+b] for a,b in p]     # settore del giocatore a ovest: u verso ovest, v verso nord
def alleanza(mare=False):
    P = lambda t,a,b,**k: dict(t=t,x=3000-a,y=3000+b,**k); M = lambda r,*p: dict(t='monte',p=_L(*p),r=r); S = lambda *p: dict(t='strada',p=_L(*p)); st = (2350,1000); e = [P('base',*st),P('avamposto',0,0),P('tana',2700,2700,k='troll')]
    if mare:
        e += [dict(t='lago',x=3000-1180,y=3000,rx=480,ry=780),P('porto',1525,520),P('locanda',1560,1560),P('fuoco',470,0),P('tana',2050,330,k='mannari')]
        e += [M(125,(1980,1980),(2420,2420)),M(115,(2050,0),(2420,0)),M(50,(330,150),(400,200)),M(80,(1950,1420),(1900,1560))]
        e += [S(st,(2000,1150),(1660,1330),(1250,1250),(700,700),(0,0)),S(st,(2050,720),(1690,570)),S(st,(2680,600),(2720,0)),S(st,(2640,1600),(2700,2700)),S((0,0),(470,0))]
        b = [(2750,1150,110),(2150,1650,110),(2500,300,90),(1800,900,80),(2300,2050,90),(2880,2100,100),(2880,350,80)]
    else:
        e += [P('locanda',1230,0),P('fuoco',1000,1000),P('tana',1880,360,k='mannari')]
        e += [M(130,(1820,1820),(2380,2380)),M(120,(1850,0),(2400,0)),M(105,(1520,430),(1330,830)),M(70,(600,250),(520,430)),M(70,(1050,480),(1000,560))]
        e += [S(st,(1950,1080),(1560,1230),(1000,1000),(560,620),(0,0)),S(st,(2020,650),(1700,230),(1230,0),(700,60),(0,0)),S(st,(2680,600),(2720,0)),S(st,(2640,1600),(2700,2700))]
        b = [(2750,1150,110),(2050,1550,110),(2500,300,90),(1750,820,80),(2300,2050,90),(2880,2100,100),(1420,1050,60),(2880,350,80),(820,230,60)]
    e += [P('bosco',u,v,r=r) for u,v,r in b]
    d = 'Quattro laghi, otto porti e un\'isola al centro.' if mare else 'Otto settori identici tra le montagne e un avamposto conteso al centro.'
    return dict(nome='porti contesi bis' if mare else 'alleanza bis',descr=d+' Alleati: posizioni 1-4 (ovest). IA: posizioni 5-8 (est).',lato=600,sim='8',tema='gondor',squadre='ovest-est',seme=11,el=e)

def casuale(giocatori=8,tema='gondor',lato=600,acqua='no',seme=1):
    """Una proposta: basi ben distanziate, monti fra i vicini, obiettivi in mezzo, strade, eventuali laghi o fiume."""
    from motore import SIM, ap, orbita, Errore
    if giocatori%2 and acqua=='fiume': acqua = 'laghi'      # il fiume divide due squadre uguali
    r = random.Random(seme*1009+giocatori*7+lato+len(acqua)); C = lato*5.; q = lato/600
    sim = {8:['8','4r','4s'],6:['lr','2r'],4:['4r','4s','2r'],2:['2r']}.get(giocatori,['no']); sim = 'lr' if acqua=='fiume' and giocatori%2==0 else r.choice(sim); G = SIM[sim]; nb = giocatori//len(G); e = []
    # basi
    buone = []; F = C-560*max(q,.85)
    for _ in range(6000):
        B = [(r.uniform(-F,F),r.uniform(-F,F)) for _ in range(nb)]
        if nb>2:                                            # ad arco: tutto il giro, o mezzo se l'altra metà è speculare
            giro = 2*math.pi/len(G); a0 = -math.pi/2 if len(G)>1 else r.uniform(0,6.3); R0 = F*r.uniform(.88,1.12)
            B = [(R0*r.uniform(.96,1.04)*math.cos(t),R0*r.uniform(.96,1.04)*math.sin(t)) for t in (a0+giro*(i+.5+r.uniform(-.2,.2))/nb for i in range(nb))]
            B = [(max(-F,min(F,a)),max(-F,min(F,b))) for a,b in B]
        if any(max(abs(a),abs(b))<.62*F for a,b in B): continue
        raggi = [math.hypot(*b) for b in B]
        if max(raggi)>1.1*min(raggi): continue               # stessa distanza dal centro per tutti
        O = [o for b in B for o in orbita(G,b)]
        if len(O)!=giocatori: continue
        m = min(math.dist(a,b) for i,a in enumerate(O) for b in O[:i])
        if acqua=='fiume': m = min(m,2.6*min(abs(b[0]) for b in O))
        buone.append((m,B,O))
    if not buone: raise Errore('Non trovo posto per tutte le basi: prova con una mappa più grande o meno giocatori.')
    g_ = (np.arange(50)+.5)*lato/5-C; gx,gy = np.meshgrid(g_,g_)     # fra le più distanziate, quella che divide meglio il terreno
    def equa(b):
        a = np.bincount(np.argmin([np.hypot(gx-x,gy-y) for x,y in b[2]],0).ravel(),minlength=giocatori); return b[0]*(a.min()/a.max())**2
    msep,B,O = max(sorted(buone,key=lambda b:-b[0])[:250 if nb>1 else 60],key=equa); el = lambda t,p,**k: e.append(dict(t=t,x=round(p[0]+C),y=round(p[1]+C),**k)); ln = lambda t,P,**k: e.append(dict(t=t,p=[[round(a+C),round(b+C)] for a,b in P],**k))
    for b in B: el('base',b)
    occ = [(o,620*q+80) for o in O]; el('avamposto',(0,0)); occ.append(((0,0),420))
    def posto(d,a,b,asse=.4,prove=400):
        for _ in range(prove):
            p = (r.uniform(-1,1)*b*C,r.uniform(-1,1)*b*C)
            if r.random()<asse and len(G)>1:
                g = r.choice(G[1:]); m = ap(g,p); p = ((p[0]+m[0])/2,(p[1]+m[1])/2)
            if max(abs(p[0]),abs(p[1]))<a*C: continue
            o = orbita(G,p)
            if any(math.dist(x,y)<2*d for i,x in enumerate(o) for y in o[:i]) or any(math.dist(x,c)<d+k for x in o for c,k in occ): continue
            occ.extend((x,d) for x in o); return p
    # acqua
    if acqua=='laghi':
        for _ in range(1 if giocatori>4 else r.choice((1,2))):
            for R in (520,440,370,310):
                p = posto(R*q+110,.25,.72,.75,250)
                if p: break
            if p:
                k = r.uniform(.8,1); rx,ry = R*q,R*q*k; el('lago',p,rx=round(rx),ry=round(ry)); v = min(O,key=lambda o:math.dist(o,p)); a = math.atan2(v[1]-p[1],v[0]-p[0])
                im = orbita(G,p)
                for s in ((0,) if len(im)<len(G) else (0,math.pi)): el('porto',(p[0]+rx*math.cos(a+s),p[1]+ry*math.sin(a+s)))
    if acqua=='fiume':                                        # due rami con un ponte di terra al centro e due guadi
        for k in (-1,1): ln('fiume',[(0,k*(C+150)),(0,k*(430+210*q))],r=round(210*q)); ln('guado',[(-330*q,k*.62*C),(330*q,k*.62*C)],r=160); occ.append(((0,k*.62*C),330))
        for k in range(-6,7): occ.append(((0,k*C/6),230*q+60))
    # obiettivi
    ob = []
    for t,n,d,a,b in (('locanda',2 if giocatori<8 else 1,200,.2,.72),('fuoco',1,190,.12,.7),('tana',2 if giocatori<8 else 1,170,.3,.88),('tana',1,170,.5,.9)):
        for _ in range(n):
            p = posto(d*q+20,a,b)
            if p:
                kw = {'k':r.choice({'neve':['lupi','troll','goblin'],'mordor':['troll','goblin','ragni','draghi'],'bosco':['ragni','mannari','spettri'],'harad':['mannari','goblin','troll'],'contea':['mannari','spettri','colline'],'gondor':['mannari','troll','goblin','colline']}[tema])} if t=='tana' else {}
                el(t,p,**kw); ob.append((t,p))
    # monti tra basi vicine (le strade li attraversano aprendo i passi)
    fatti = []
    for b in B:
        for o in O:
            d = math.dist(b,o)
            if 1<d<1.45*msep:
                m = ((b[0]+o[0])/2,(b[1]+o[1])/2); k = max(abs(m[0]),abs(m[1]))
                if k<.25*C or any(math.dist(m,f)<200 for x in fatti for f in orbita(G,x)): continue
                fatti.append(m); f0,f1 = max(.62,.5*C/k if k else 1),min(1.35,(C-420*q)/k)
                if f1*k-f0*k>250: ln('monte',[(m[0]*f0,m[1]*f0),(m[0]*f1,m[1]*f1)],r=round(r.uniform(100,130)*q))
    for _ in range(3 if giocatori<8 else 2):
        p = posto(210*q,.2,.75,0)
        if p: a = r.uniform(0,3.14); l = r.uniform(80,190)*q; ln('monte',[(p[0]-l*math.cos(a),p[1]-l*math.sin(a)),(p[0]+l*math.cos(a),p[1]+l*math.sin(a))],r=round(r.uniform(70,100)*q))
    # strade
    def curva(a,b):
        d = math.dist(a,b); n = (-(b[1]-a[1])/d,(b[0]-a[0])/d) if d else (0,0); k = r.uniform(-.09,.09)*d; return [a,((a[0]+b[0])/2+n[0]*k,(a[1]+b[1])/2+n[1]*k),b]
    vie = set()
    for b in B:
        if acqua!='fiume': ln('strada',curva(b,(0,0)))
        else: l = -1 if b[0]<0 else 1; ln('strada',[b,(l*(420*q+60),0),(0,0)]); ln('strada',[b,(l*(420*q+60),math.copysign(.62*C,b[1])),(0,math.copysign(.62*C,b[1]))])
        for o in sorted((o for o in O if 1<math.dist(o,b)<1.3*msep),key=lambda o:math.dist(o,b))[:2]:
            c_ = tuple(sorted((tuple(round(v) for v in b),tuple(round(v) for v in o))))
            if c_ not in vie and (acqua=='no' or (acqua=='fiume' and o[0]*b[0]>0)):
                vie |= {tuple(sorted((tuple(round(v) for v in ap(g,b)),tuple(round(v) for v in ap(g,o))))) for g in G}; ln('strada',curva(b,o))
    for t,p in ob:
        if t=='locanda': ln('strada',curva(p,min(O,key=lambda o:math.dist(o,p))))
    for _ in range(max(3,40//len(G))):
        p = (r.uniform(-.93,.93)*C,r.uniform(-.93,.93)*C)
        if all(math.dist(p,o)>430 for o in O): el('bosco',p,r=round(r.uniform(70,130)))
    return dict(nome=f'casuale {seme}',descr='',lato=lato,sim=sim,tema=tema,squadre='ovest-est',seme=seme,el=e)

def proponi(giocatori,tema,lato,acqua,seme,prove=5):
    """Costruisce e controlla diverse proposte e tiene la prima senza problemi (o la migliore)."""
    from motore import Mappa, Errore
    meglio = None
    for k in range(prove):
        try: pr = casuale(giocatori,tema,lato,acqua,seme+k*1000); m = Mappa(pr).costruisci()
        except Errore: continue                                # basi non piazzabili con questo seme
        v = (len(m.err),len(m.avv))
        if meglio is None or v<meglio[0]: meglio = (v,pr)
        if v==(0,0): break
    if not meglio: raise Errore('Non trovo una disposizione valida: prova con una mappa più grande o meno giocatori.')
    meglio[1]['nome'] = f'casuale {seme}'; return meglio[1]
