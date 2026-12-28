"""Motore: da un progetto (dizionario JSON) a una mappa .map di Age of the Ring, con controlli e anteprime."""
import math, struct, random, os, io, re, collections
import numpy as np
from scipy import ndimage
from PIL import Image
from risorse import carica, TEMI, TANE, QUI
from t import parse, blend, tail, objects, R
pk = struct.pack; S_ = lambda s: pk('<H',len(s))+s.encode('latin1'); hy = np.hypot
BO = 30; WL = 55
_ris = None
def risorse():
    global _ris
    if _ris is None: _ris = carica(print)
    return _ris
class Errore(Exception): pass
def leggimi(n,g):
    """Istruzioni messe nello zip della mappa."""
    w = 'map mp '+n
    return ('\ufeff'+f"""MAPPA "{n}" PER AGE OF THE RING - {g} giocatori

1. Aggiorna il gioco dal launcher: dobbiamo avere tutti la stessa versione. Poi chiudilo.
2. Premi Windows + R, incolla  %APPDATA%\\Age of the Ring  e premi Invio.
3. Apri la cartella "maps" (se non c'è, creala) e copiaci la cartella "{w}".
4. Avvia il gioco: la mappa è nell'elenco, tra le mappe create.

Non modificare i file: devono essere identici per tutti, altrimenti la partita si desincronizza.
Se ricevi una versione nuova, sostituisci la cartella intera.
""").replace('\n','\r\n').encode('utf8')

# ---------- simmetrie (matrici 2x2 attorno al centro)
_I,_X,_Y,_R = (1,0,0,1),(-1,0,0,1),(1,0,0,-1),(-1,0,0,-1)
SIM = {'no':[_I],'lr':[_I,_X],'ud':[_I,_Y],'2r':[_I,_R],'4s':[_I,_X,_Y,_R],'4r':[_I,(0,-1,1,0),_R,(0,1,-1,0)],
       '8':[_I,_X,_Y,_R,(0,1,1,0),(0,-1,1,0),(0,1,-1,0),(0,-1,-1,0)]}
def ap(g,p): return (g[0]*p[0]+g[1]*p[1],g[2]*p[0]+g[3]*p[1])
def orbita(G,p,eps=1):
    o = []
    for g in G:
        q = ap(g,p)
        if all(math.dist(q,z)>eps for z in o): o.append(q)
    return o
PUNTI = ('base','locanda','fuoco','tana','avamposto','porto')
RAGGIO = {'base':170,'locanda':120,'fuoco':100,'tana':90,'avamposto':210}
NOMI = {'base':'Base','locanda':'Locanda','fuoco':'Fuoco di segnalazione','tana':'Tana','avamposto':'Avamposto','porto':'Porto'}
TIPI = PUNTI+('monte','lago','fiume','guado','strada','bosco')

def pulisci(pr):
    """Valida il progetto e restituisce una copia sicura."""
    nome = re.sub(r'\s+',' ',str(pr.get('nome','')).strip().lower())
    if not re.fullmatch(r'[a-z0-9][a-z0-9 ]{1,28}',nome): raise Errore('Il nome può avere solo lettere senza accenti, numeri e spazi (da 2 a 29 caratteri).')
    lato = int(pr.get('lato',600)); sim = pr.get('sim','no'); tema = pr.get('tema','gondor'); sq = pr.get('squadre','ovest-est')
    if lato not in (400,500,600): raise Errore('Dimensione non valida.')
    if sim not in SIM or tema not in TEMI or sq not in ('ovest-est','nord-sud','alternate'): raise Errore('Impostazioni non valide.')
    num = lambda v,a,b: min(b,max(a,float(v))); M = lato*10; el = []
    if len(pr.get('el',[]))>400: raise Errore('Troppi elementi (massimo 400).')
    for e in pr.get('el',[]):
        t = e.get('t')
        if t not in TIPI: raise Errore(f'Elemento sconosciuto: {t}')
        n = {'t':t}
        if t in ('monte','fiume','guado','strada'):
            n['p'] = [[num(x,-200,M+200),num(y,-200,M+200)] for x,y in e['p'][:60]]
            if len(n['p'])<2: raise Errore('Una linea ha meno di due punti.')
            if t!='strada': n['r'] = num(e.get('r',100),30,600)
        else:
            n['x'],n['y'] = num(e['x'],0,M),num(e['y'],0,M)
            if t=='lago': n['rx'],n['ry'] = num(e.get('rx',400),80,2500),num(e.get('ry',400),80,2500)
            if t=='bosco': n['r'] = num(e.get('r',110),40,500)
            if t=='tana': n['k'] = e.get('k') if e.get('k') in TANE else 'mannari'
        el.append(n)
    return dict(nome=nome,descr=re.sub(r'["\r\n\\]',' ',str(pr.get('descr','')))[:300],lato=lato,sim=sim,tema=tema,squadre=sq,seme=int(pr.get('seme',1))%2**31,el=el)

class Mappa:
    def __init__(s,pr):
        s.pr = pr = pulisci(pr); s.P = pr['lato']; s.C = s.P*5.; s.G = SIM[pr['sim']]; s.err = []; s.avv = []
        c = s.C; z = lambda p: (p[0]-c,p[1]-c); s.pt = {k:[] for k in PUNTI}   # (punto base, tipo tana, immagini)
        s.seg = {k:[] for k in ('monte','fiume','guado','strada')}; s.laghi = []; s.boschi = []; s.b_boschi = []; s.b_monti = []
        for e in pr['el']:
            t = e['t']
            if t in PUNTI:
                p = z((e['x'],e['y'])); im = [q for q in orbita(s.G,p) if all(math.dist(q,w)>1 for o in s.pt[t] for w in o[2])]
                if im: s.pt[t].append((p,e.get('k'),im))
            elif t in s.seg:
                P = [z(q) for q in e['p']]
                for g in s.G:
                    Q = [ap(g,q) for q in P]; s.seg[t] += [(a,b,e.get('r',44)) for a,b in zip(Q,Q[1:])]
                if t=='monte': s.b_monti += [(a,b,e['r']) for a,b in zip(P,P[1:])]
            elif t=='lago':
                for g in s.G:
                    q = ap(g,z((e['x'],e['y']))); r = (e['rx'],e['ry']) if g[0] else (e['ry'],e['rx'])
                    if (q,r) not in s.laghi: s.laghi.append((q,r))
            else:
                p = z((e['x'],e['y'])); s.b_boschi.append((p,e['r'])); s.boschi += [(q,e['r']) for q in orbita(s.G,p)]
        for k in s.seg: s.seg[k] = list(dict.fromkeys(s.seg[k]))
        s.tutti = lambda *t: [q for k in t for o in s.pt[k] for q in o[2]]
        sx = s.tutti('base'); sq = pr['squadre']                       # numerazione dei giocatori
        kx = {'ovest-est':lambda p:(round(p[0])>0,-round(abs(p[0])),round(p[1])),'nord-sud':lambda p:(round(p[1])<0,-round(abs(p[1])),round(p[0])),
              'alternate':lambda p:round(math.atan2(p[1],p[0]),3)}[sq]
        s.start = sorted(sx,key=kx)
        s._porti()
    # ---------- campi
    def _rumore(s,X,Y):
        """Rilievo morbido e bordi irregolari, uguali per tutte le copie della simmetria."""
        n = len(s.G); f = 1/math.sqrt(n); a = np.zeros_like(X); w = np.zeros_like(X); dx = np.zeros_like(X); dy = np.zeros_like(X); k = s.pr['seme']%97
        for g in s.G:
            u = g[0]*X+g[1]*Y+31*k; v = g[2]*X+g[3]*Y+17*k
            a += np.sin(u/310+.6)*np.cos(v/270); w += np.sin(u/83+v/61)+np.sin(v/47-u/97)+.5*np.sin(u/29+v/33)
            du = 22*np.sin(v/130)+14*np.sin(u/90); dv = 22*np.sin(u/120)+14*np.sin(v/80)
            dx += g[0]*du+g[2]*dv; dy += g[1]*du+g[3]*dv          # inversa = trasposta
        return 2.6*np.tanh(a*f*.85),np.clip(w*f,-2.5,2.5),dx*f,dy*f
    def _acqua(s,X,Y,wob):
        """Profondità in unità dalla riva: positiva in acqua."""
        d = np.full(X.shape,-9e3)
        for (x,y),(rx,ry) in s.laghi: d = np.maximum(d,(1-hy((X-x)/rx,(Y-y)/ry))*min(rx,ry)+9*wob)
        for a,b,r in s.seg['fiume']: d = np.maximum(d,r-s._ds(X,Y,a,b)+9*wob)
        return d
    @staticmethod
    def _ds(X,Y,a,b):
        dx,dy = b[0]-a[0],b[1]-a[1]; L = dx*dx+dy*dy; t = np.clip(((X-a[0])*dx+(Y-a[1])*dy)/L,0,1) if L else 0
        return hy(X-a[0]-t*dx,Y-a[1]-t*dy)
    def campi(s,xs,ys):
        """xs crescente, ys crescente: coordinate rispetto al centro. Restituisce un dizionario di matrici [y,x]."""
        X,Y = np.meshgrid(xs,ys); hill,wob,dx,dy = s._rumore(X,Y); C = s.C
        def fin(a,b,R):   # finestra della griglia che contiene il segmento
            i = slice(np.searchsorted(xs,min(a[0],b[0])-R),np.searchsorted(xs,max(a[0],b[0])+R)); j = slice(np.searchsorted(ys,min(a[1],b[1])-R),np.searchsorted(ys,max(a[1],b[1])+R)); return j,i
        def piu_vicino(L,R,disp=False,raggio=False):
            o = np.full(X.shape,999.)
            for a,b,r in L:
                w = fin(a,b,R+(r if raggio else 0)+(40 if disp else 0))
                if o[w].size: o[w] = np.minimum(o[w],s._ds(X[w]+(dx[w] if disp else 0),Y[w]+(dy[w] if disp else 0),a,b)-(r if raggio else 0))
            return o
        punto = lambda L,R: piu_vicino([(p,p,r) for p,r in L],R,raggio=True)
        st = piu_vicino(s.seg['strada'],320,disp=True); f = dict(X=X,Y=Y,wob=wob,strada=st)
        pads = punto([(p,RAGGIO[k]) for k in RAGGIO for p in s.tutti(k)]+[(q['bandiera'],110) for q in s.porti],320); f['pad'] = pads
        sm = lambda t: (lambda t:t*t*(3-2*t))(np.clip(t,0,1)); lerp = lambda a,b,t: a+(b-a)*t
        z = 60+hill; z = lerp(z,60,sm((punto([(p,320) for p in s.start]+[(p,320) for p in s.tutti('avamposto')],240)*-1+200)/200)); z = lerp(z,60,sm(1-pads/90))
        m = np.zeros(X.shape); f['monte_d'] = piu_vicino(s.seg['monte'],320,raggio=True)
        for a,b,r in s.seg['monte']:
            w = fin(a,b,r+40)
            if m[w].size: m[w] = np.maximum(m[w],sm((1-(s._ds(X[w],Y[w],a,b)+13*wob[w])/r)/.5))
        m *= sm((st-95)/90)*sm((pads-10)/80)                      # strade e luoghi aprono un varco nelle montagne
        dep = s._acqua(X,Y,wob); z = lerp(z,30,sm(dep/90)); g = piu_vicino(s.seg['guado'],60,raggio=True)
        gu = sm(1-g/45); z = np.where(z<53.6,lerp(z,53.6,gu),z)   # guado: fondale basso, si passa a piedi
        for q in s.porti:
            p = q['p']; d = np.maximum(np.abs((X-p[0])*q['v'][0]+(Y-p[1])*q['v'][1]),np.abs((X-p[0])*q['v'][1]-(Y-p[1])*q['v'][0])); z = lerp(z,53,sm(1-np.maximum(0,d-112)/45))
        m = np.where(dep>-20,m*sm(-dep/20),m); z = z+(62+7*wob)*m
        d = np.maximum(np.abs(X),np.abs(Y))-C; b = sm(d/170)*(d>0); z = z+b*(80+9*wob); m = np.maximum(m,b*.9)
        f.update(z=np.clip(z,5,2500),monte=m,dep=dep); return f
    def _porti(s):
        """Ogni porto si mette da solo sulla riva più vicina, rivolto verso l'acqua."""
        s.porti = []; 
        def dep(x,y):
            X = np.atleast_1d(np.asarray(x,float)); Y = np.atleast_1d(np.asarray(y,float)); return s._acqua(X,Y,np.zeros_like(X))
        for p,_,im in s.pt['porto']:
            A = np.arange(0,2*math.pi,math.pi/36); ok = False
            for r in range(0,460,15):
                X,Y = p[0]+r*np.cos(A),p[1]+r*np.sin(A); d = np.abs(dep(X,Y)-8); i = int(np.argmin(d))
                if d[i]<12: ok = True; break
            if not ok: s.err.append((p,'Il porto è lontano dall\'acqua: spostalo sulla riva di un lago o di un fiume.')); continue
            q = (float(X[i]),float(Y[i])); D = np.maximum(-250,np.minimum(200,dep(q[0]+230*np.cos(A),q[1]+230*np.sin(A)))); v = ((D*np.cos(A)).sum(),(D*np.sin(A)).sum()); L = math.hypot(*v)
            if L<1e-6: s.err.append((p,'Il porto non riesce a orientarsi: spostalo un po\'.')); continue
            v = (v[0]/L,v[1]/L)
            if dep(q[0]+215*v[0],q[1]+215*v[1])[0]<45: s.err.append((p,'Davanti al porto l\'acqua è troppo stretta o bassa per le navi.')); continue
            b = (q[0]-165*v[0]-50*v[1],q[1]-165*v[1]+50*v[0]); fr = (q[0]+215*v[0],q[1]+215*v[1])
            for g in s.G:
                if all(math.dist(ap(g,q),z['p'])>1 for z in s.porti): s.porti.append(dict(p=ap(g,q),v=ap(g,v),bandiera=ap(g,b),fronte=ap(g,fr)))
    # ---------- costruzione
    def costruisci(s):
        P = s.P; s.w = w = P+2*BO; ax = (np.arange(w)-BO)*10-s.C; f = s.f = s.campi(ax,ax); s.H = H = np.rint(f['z']*25.6).astype(np.int64)
        X,Y,wob,dep = f['X'],f['Y'],f['wob'],f['dep']; n = np.sin(X/210+1)+np.sin(Y/260+X/500)+.35*wob; T = np.where(n>.95,2,np.where(n<-.95,1,0))
        for (x,y),r in s.boschi: T[hy(X-x,Y-y)<r+12*wob] = 3
        T[(f['strada']<44+6*wob)|(f['pad']<9*wob)|(dep>-45)] = 4; T[dep>45] = 5; T[f['monte']>.08] = 6; s.T = T
        q = np.stack([H[:-1,:-1],H[:-1,1:],H[1:,:-1],H[1:,1:]]); s.imp = np.zeros((w,w),bool); s.imp[:-1,:-1] = q.max(0)-q.min(0)>154
        s.land = ~s.imp&(H>51*25.6); s.inn = np.zeros((w,w),bool); s.inn[BO:BO+P,BO:BO+P] = True; s.land &= s.inn
        s._economia(); s._oggetti(); s._controlli(); return s
    def cel(s,p): return int((p[1]+s.C)//10)+BO,int((p[0]+s.C)//10)+BO
    def _vicini(s):
        X,Y = s.f['X'],s.f['Y']
        return np.argmin(np.stack([hy(X-a,Y-b) for a,b in s.start]),0) if s.start else None
    def _economia(s):
        s.farm = []; s.farm_di = [0]*len(s.start)
        if not s.start: return
        f = s.f; neu = s.tutti('locanda','fuoco','tana','avamposto')+[q[k] for q in s.porti for k in ('p','bandiera')]; X,Y = f['X'],f['Y']; ok = (f['strada']>=120)&(f['monte_d']>=95)&(f['dep']<-140)&s.land&(np.maximum(abs(X),abs(Y))<s.C-100)
        for q in neu: ok &= hy(X-q[0],Y-q[1])>=270
        for q in s.start: ok &= hy(X-q[0],Y-q[1])>=330
        s.nv = nv = s._vicini(); ok[1::2] = False; ok[:,1::2] = False
        for p,_,im in s.pt['base']:
            io = min(range(len(s.start)),key=lambda i:math.dist(p,s.start[i])); j,i = np.nonzero(ok&(nv==io)); d = hy(X[j,i]-p[0],Y[j,i]-p[1]); c = 0
            for k in np.argsort(d,kind='stable'):
                q = (float(X[j[k],i[k]]),float(Y[j[k],i[k]]))
                if any(math.dist(q,z)<290 for z in s.farm): continue
                o = orbita(s.G,q)
                if any(math.dist(a,b)<290 for m,a in enumerate(o) for b in o[:m]): continue
                if c+len(o)/len(im)>13: continue                 # le basi sull'asse ricevono anche le copie speculari
                s.farm += o; c += len(o)/len(im)
                if c>=13: break
        for q in s.farm: s.farm_di[min(range(len(s.start)),key=lambda i:math.dist(q,s.start[i]))] += 1
    def _oggetti(s):
        ris = risorse(); th = TEMI[s.pr['tema']]; rnd = random.Random(s.pr['seme']); s.O = O = []; f = s.f; s.wid = 0; s.nid = {v:k for k,v in ris['names'].items()}; C = s.C
        def put(nm,p,a=0,sc=None):
            t = ris['ogg'][nm]; i = len(O)+1
            O.append((nm,p[0]+C,p[1]+C,0.,a,t[5],[(k,ty,f'{nm} {i}' if k=='uniqueID' else sc if k=='objectPrototypeScale' and sc else v) for k,ty,v in t[6] if k in s.nid and k!='objectName'],3))
        def way(nm,p):
            t = ris['way']; s.wid += 1; O.append((t[0],p[0]+C,p[1]+C,0.,0.,0,[(k,ty,nm if k in ('uniqueID','waypointName') else s.wid if k=='waypointID' else v) for k,ty,v in t[6]],3))
        ang = lambda p,q: math.atan2(q[1]-p[1],q[0]-p[0])
        for i,p in enumerate(s.start): way(f'Player_{i+1}_Start',p)
        for i,p in enumerate(s.start):
            q = sorted((x for x in s.farm if min(range(len(s.start)),key=lambda k:math.dist(x,s.start[k]))==i),key=lambda x:math.dist(x,p)); way(f'SpawnPoint_SkirmishGollum_{i+1}',q[len(q)//2] if q else p)
        for p in s.farm: put('FarmTemplate',p)
        def fuori(p,d=118):
            r = math.hypot(*p); return (p[0],p[1]-d) if r<30 else (p[0]*(1+d/r),p[1]*(1+d/r))
        fl = []
        for p in s.tutti('locanda'): put(th['locanda'],p,ang(p,(0,0))); fl.append(fuori(p))
        for p in s.tutti('fuoco'): put('SignalFire',p); fl.append(fuori(p))
        for _,k,im in s.pt['tana']:
            for p in im: put(TANE[k][0],p,ang(p,min(s.start,key=lambda q:math.dist(p,q))) if s.start else 0)
        for p in s.tutti('avamposto'): put('Outpost',p); fl.append((p[0],p[1]-110))
        for q in s.porti: put('ShipWright',q['p'],math.atan2(q['v'][1],q['v'][0])); fl.append(q['bandiera'])
        for p in fl: put('CaptureFlag',p)
        s.bandiere = fl
        gr = collections.defaultdict(list)
        def lontano(q,d,agg=True):
            a,b = int(q[0]//80),int(q[1]//80)
            if any(math.dist(q,z)<d for i in (-1,0,1) for j in (-1,0,1) for z in gr[a+i,b+j]): return False
            if agg: gr[a,b].append(q)
            return True
        neu = s.tutti('locanda','fuoco','tana','avamposto')+[q['p'] for q in s.porti]+[q['bandiera'] for q in s.porti]; L = C-15
        libero = np.ones(s.H.shape,bool)&(f['monte']<=.02)&(f['dep']<=-60)&(f['strada']>=85); X,Y = f['X'],f['Y']
        for P_,d in ((s.start,340),(s.farm,110),(neu,190)):
            for q in P_:
                j,i = s.cel(q); r = d//10+1; w_ = (slice(max(0,j-r),j+r+1),slice(max(0,i-r),i+r+1)); libero[w_] &= hy(X[w_]-q[0],Y[w_]-q[1])>=d
        s.alb = []
        def pianta(p,ks,sep):
            for q in orbita(s.G,p):
                if max(abs(q[0]),abs(q[1]))<L and libero[s.cel(q)] and lontano(q,sep): put(rnd.choice(ks),q,rnd.uniform(-3,3),rnd.uniform(.9,1.3)); s.alb.append(q)
        ks = [a for a,_ in th['alberi']]; er = [a for a,_ in th['erba']]; U = lambda: (rnd.uniform(-L,L),rnd.uniform(-L,L)); area = (s.P/600)**2/len(s.G)
        for p,r in s.b_boschi:
            for _ in range(int(70*(r/100)**2)): a = rnd.uniform(0,6.283); d = r*math.sqrt(rnd.random()); pianta((p[0]+d*math.cos(a),p[1]+d*math.sin(a)),ks,32)
        for _ in range(int(1100*area)): pianta(U(),ks,70)
        for _ in range(int(1400*area)): pianta(U(),er,50)
        for a,b,r in s.b_monti:
            for k in np.linspace(0,1,max(2,int(math.dist(a,b)/220)+1)):
                an = rnd.uniform(0,6.283); p = (a[0]+(b[0]-a[0])*k+(r+25)*math.cos(an),a[1]+(b[1]-a[1])*k+(r+25)*math.sin(an))
                for q in orbita(s.G,p):
                    if max(abs(q[0]),abs(q[1]))<L and libero[s.cel(q)]: put(th['sasso'][0],q,rnd.uniform(-3,3))
    def _dist(s,p):
        """Passi a piedi dal punto p a tutte le celle (-1 = irraggiungibile)."""
        d = np.full(s.land.shape,-1,np.int32); j,i = s.cel(p)
        if not s.land[j,i]: return d
        fr = np.array([j*s.w+i]); D = d.ravel(); L = s.land.ravel(); D[fr] = 0; k = 0
        while len(fr):
            k += 1; v = (1,-1,s.w,-s.w) if k%2 else (1,-1,s.w,-s.w,s.w+1,s.w-1,1-s.w,-1-s.w); q = np.concatenate([fr+o for o in v]);   # passi alterni: le diagonali contano giuste
            q = q[L[q]&(D[q]<0)]; D[q] = k; fr = np.unique(q)
        return d
    def _controlli(s):
        E,A,C = s.err,s.avv,s.C; n = len(s.start); s.dati = {'giocatori':n}
        if n<2: E.append((None,'Servono almeno due basi.'))
        if n>8: E.append((None,f'Ci sono {n} basi: il massimo è 8.'))
        posti = [(k,p) for k in PUNTI[:-1] for p in s.tutti(k)]
        for i,(k,p) in enumerate(posti):
            if max(abs(p[0]),abs(p[1]))>C-(330 if k=='base' else 130): E.append((p,f'{NOMI[k]} troppo vicina al bordo.'))
            j,c = s.cel(p); r = 25 if k=='base' else 9; W = (slice(max(0,j-r),j+r+1),slice(max(0,c-r),c+r+1))
            if (s.f['dep'][W]>-20).any(): E.append((p,f'{NOMI[k]}: c\'è acqua troppo vicino.'))
            elif s.imp[W][hy(s.f['X'][W]-p[0],s.f['Y'][W]-p[1])<(250 if k=='base' else 85)].mean()>.03: E.append((p,f'{NOMI[k]}: il terreno intorno è troppo ripido.'))
            for h,q in posti[:i]:
                m = 1000 if k==h=='base' else 420 if 'base' in (k,h) else 260
                if math.dist(p,q)<m: E.append((p,f'{NOMI[k]} e {NOMI[h].lower()} sono troppo vicine (minimo {m}).'))
        for q in s.porti:
            if not s.land[s.cel(q['bandiera'])] or max(map(abs,q['bandiera']))>C-60: E.append((q['p'],'Porto: dietro non c\'è terra libera.'))
        if n<2 or n>8: return
        lab,_ = ndimage.label(s.land); l0 = lab[s.cel(s.start[0])]
        for k,p in posti+[('porto',q['bandiera']) for q in s.porti]:
            if lab[s.cel(p)]!=l0 or not l0: E.append((p,f'{NOMI[k]} non raggiungibile a piedi: apri un passaggio (strada tra i monti o guado sull\'acqua).'))
        for p in s.farm+s.bandiere:
            if lab[s.cel(p)]!=l0: s.f.setdefault('isolati',[]).append(p)
        if s.f.get('isolati'): A.append((s.f['isolati'][0],f"{len(s.f['isolati'])} zone (economia o bandiere) stanno in un'area isolata."))
        fronti = [s.cel(q['fronte']) for q in s.porti]
        if fronti:
            ln,_ = ndimage.label((s.H<45*25.6)&s.inn); v = [int(ln[c]) for c in fronti]; cn = collections.Counter(v)
            for q,k in zip(s.porti,v):
                if not k: E.append((q['p'],'Porto: davanti non c\'è acqua navigabile.'))
                elif cn[k]<2: A.append((q['p'],'Questo porto è l\'unico sul suo specchio d\'acqua: le navi non avranno avversari.'))
        if E: return
        cd = ndimage.distance_transform_cdt(np.pad(s.land,1),'taxicab')[1:-1,1:-1]; s.dati['passaggio'] = 0
        for k in range(30,1,-2):
            q = ndimage.label(cd>=k)[0]; v = {int(q[s.cel(p)]) for p in s.start}
            if len(v)==1 and 0 not in v: s.dati['passaggio'] = k*20; break
        if s.dati['passaggio']<160: A.append((None,f"I passaggi tra le basi sono stretti (circa {s.dati['passaggio']}): gli eserciti si incastrano."))
        av = s.tutti('avamposto') or [(0.,0.)]; meta = min(av,key=lambda p:math.hypot(*p)); D = s._dist(meta)
        if (D>=0).any(): 
            m = [int(D[s.cel(p)])*10 for p in s.start]; s.dati['cammino'] = m
            if max(m)>1.12*min(m): A.append((s.start[m.index(max(m))],f'Distanze dal centro diverse: da {min(m)} a {max(m)}.'))
        ed = s.land&(s.H>56*25.6); ar = np.bincount(s.nv[ed],minlength=n)*100/1e6; s.dati['terreno'] = [round(float(a),2) for a in ar]; s.dati['economia'] = s.farm_di
        if ar.max()>1.12*ar.min(): A.append((s.start[int(ar.argmin())],f'Spazio per costruire diverso: da {ar.min():.1f} a {ar.max():.1f} milioni.'))
        if min(s.farm_di)<7: A.append((s.start[s.farm_di.index(min(s.farm_di))],f'Poche zone economiche per una base ({min(s.farm_di)}): allarga lo spazio intorno.'))
        if len(s.O)>9000: A.append((None,f'{len(s.O)} oggetti: la mappa potrebbe rallentare. Riduci i boschi.'))
        s.dati['oggetti'] = len(s.O)
    def rapporto(s):
        f = lambda L: [{'x':None if p is None else p[0]+s.C,'y':None if p is None else p[1]+s.C,'m':m} for p,m in L]
        visti = set(); E = [e for e in f(s.err) if not (e['m'] in visti or visti.add(e['m']))]
        return dict(errori=E,avvisi=f(s.avv),dati=s.dati,start=[[p[0]+s.C,p[1]+s.C] for p in s.start],farm=[[p[0]+s.C,p[1]+s.C] for p in s.farm],
                    porti=[[q['p'][0]+s.C,q['p'][1]+s.C,q['v'][0],q['v'][1]] for q in s.porti])
    # ---------- file .map
    @staticmethod
    def fusione(T,tile):
        """Sfumature fra texture vicine: (indici per cella, elenco descrittori)."""
        w = T.shape[1]; B = np.zeros(T.shape,np.int64); c = T[1:-1,1:-1]; E,W,N,S = T[1:-1,2:],T[1:-1,:-2],T[2:,1:-1],T[:-2,1:-1]; ne,nw,se,sw = T[2:,2:],T[2:,:-2],T[:-2,2:],T[:-2,:-2]
        s = np.maximum.reduce([E,W,N,S,ne,nw,se,sw]); e,q,n,o = E==s,W==s,N==s,S==s
        F = [(0,0,1,0,0,1),(0,0,0,1,0,1),(0,0,1,0,1,1),(0,0,0,1,1,1),(1,0,0,0,0,0),(1,0,0,0,1,0),(0,1,0,0,0,0),(0,1,0,0,1,0),(0,0,1,0,0,0),(0,0,0,1,0,0),(0,0,1,0,1,0),(0,0,0,1,1,0)]
        k = np.select([e&n,q&n,e&o,q&o,e,q,n,o,ne==s,nw==s,se==s],range(11),11); yy,xx = np.mgrid[1:T.shape[0]-1,1:w-1]
        cod = np.where(s>c,tile(s,xx,yy)*16+k,-1); u,inv = np.unique(cod,return_inverse=True); inv = inv.reshape(cod.shape); da = 1 if u[0]<0 else 0
        B[1:-1,1:-1] = np.where(cod<0,0,inv-da+1); return B,[(int(v)//16,F[int(v)%16]) for v in u[da:]]
    def file(s):
        ris = risorse(); P,w,H,T = s.P,s.w,s.H,s.T; N = w*w; tl = []; cs = 0
        for nm,n,k in ris['temi'][s.pr['tema']]['tex']: tl.append((cs,n,k,nm)); cs += n
        b0 = np.array([t[0] for t in tl]); kk = np.array([t[2] for t in tl]); tile = lambda t,x,y: (b0[t]+(y//2%kk[t])*kk[t]+x//2%kk[t])*4+y%2*2+x%2
        yy,xx = np.mgrid[0:w,0:w]; Ti = tile(T,xx,yy); assert Ti.max()<65536; Bl,ds = s.fusione(T,tile); bw = (w+7)//8
        ib = np.packbits(s.imp,axis=1,bitorder='little').tobytes(); assert len(ib)==bw*w
        bd = pk('<I',N)+Ti.astype('<u2').tobytes()+Bl.astype('<u4').tobytes()+bytes(8*N)+ib+bytes(4*bw*w)+bytes(N)+b'\xff'*(bw*w)+pk('<4I',cs,len(ds)+1,1,len(tl))+b''.join(pk('<4I',a,b,k,0)+S_(n) for a,b,k,n in tl)+bytes(8)+b''.join(pk('<I6BiI',t,*f,-1,2061107200) for t,f in ds)
        hd = pk('<7I',w,w,BO,1,P,P,N)+H.astype('<u2').tobytes(); nid = s.nid
        def ser(o):
            nm,x,y,z,a,fl,pr,v = o; b = pk('<ffffI',x,y,z,a,fl)+S_(nm)+pk('<H',len(pr))
            for k,t,q in pr: b += pk('<I',nid[k]<<8|t)+(pk('<B',q) if t==0 else pk('<i',q) if t==1 else pk('<f',q) if t==2 else pk('<H',len(q))+q.encode('utf-16le') if t==4 else S_(q))
            return pk('<IHI',nid['Object'],v,len(b))+b
        R = []; lab,_ = ndimage.label((s.f['dep']>-25)&(s.H<WL*25.6+60))                    # specchi d'acqua: un rettangolo per zona
        for j,i in ndimage.find_objects(lab): R.append([(i.start-BO)*10-30,(j.start-BO)*10-30,(i.stop-BO)*10+30,(j.stop-BO)*10+30])
        un = True
        while un:
            un = False
            for a in range(len(R)):
                for b in range(a):
                    p,q = R[a],R[b]
                    if p[0]<q[2] and q[0]<p[2] and p[1]<q[3] and q[1]<p[3]: R[b] = [min(p[0],q[0]),min(p[1],q[1]),max(p[2],q[2]),max(p[3],q[3])]; R.pop(a); un = True; break
                if un: break
        wd = pk('<I',len(R)); s.acque = R
        for i,(x0,y0,x1,y1) in enumerate(R):
            p = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            if not ris['acqua']: p.reverse()
            wd += pk('<I',i+1)+S_(f'Acqua {i+1}')+S_('')+pk('<fB',.06,0)+S_('WaterRippleBump.tga')+S_('SkyEnv.tga')+pk('<I',4)+b''.join(pk('<ff',*q) for q in p)+pk('<I',WL)+S_('Wtr_Gondor.W3D')+S_('LUTDepthTint.tga')
        new = {'HeightMapData':hd,'BlendTileData':bd,'ObjectsList':b''.join(map(ser,s.O)),'StandingWaterAreas':wd,'RiverAreas':bytes(4),**ris['temi'][s.pr['tema']]['luci']}; names,c = ris['names'],ris['c']
        def nmrec(t,i):
            l = len(t); b = b''
            while 1:
                b += bytes([l&127|(128 if l>127 else 0)]); l >>= 7
                if not l: return b+t.encode('latin1')+pk('<I',i)
        f = b'CkMp'+pk('<I',len(names))+b''.join(nmrec(t,i) for i,t in names.items())+b''.join(pk('<IHI',nid[a],v,len(new.get(a,d)))+new.get(a,d) for a,v,d in c)
        s.verifica(f,c); return f
    def verifica(s,f,c):
        """Rilegge il file appena creato e lo confronta con quello che doveva contenere."""
        w = s.w; nn,cc = parse(f); D = {a:d for a,v,d in cc}; bw = (w+7)//8
        r,Ti,B,_,_,_ = blend(D['BlendTileData'],w,w); vis = D['BlendTileData'][r.p+w*w:r.p+w*w+bw*w]; bl = tail(r,w,w)[3]
        if [(a,v) for a,v,_ in cc]!=[(a,v) for a,v,_ in c] or r.p!=len(r.b) or max(B)!=len(bl) or vis!=b'\xff'*len(vis) or len(objects(nn,D['ObjectsList']))!=len(s.O): raise Errore('Verifica del file non riuscita: la mappa non è stata salvata.')
    # ---------- immagini
    def terreno(s,W=750):
        """Vista dall'alto con i colori medi delle texture del tema."""
        k = s.P*10/W; xs = (np.arange(W)+.5)*k-s.C; f = s.campi(xs,xs); z = f['z']; col = np.array([t[2] for t in TEMI[s.pr['tema']]['tex']],float); wob = f['wob']
        n = np.sin(f['X']/210+1)+np.sin(f['Y']/260+f['X']/500)+.35*wob; T = np.where(n>.95,2,np.where(n<-.95,1,0))
        for (x,y),r in s.boschi: T[hy(f['X']-x,f['Y']-y)<r+12*wob] = 3
        T[(f['strada']<44+6*wob)|(f['pad']<9*wob)|(f['dep']>-45)] = 4; T[f['dep']>45] = 5; T[f['monte']>.08] = 6; I = col[T]
        for i in range(3): I[...,i] = ndimage.gaussian_filter(I[...,i],.8)
        gy,gx = np.gradient(z,k); I *= np.clip(1.12+(gx*-.7+gy*.7)*1.1,.45,1.7)[...,None]; a = np.clip((WL-z)/14,0,1)[...,None]; a = np.where(z[...,None]<WL,.45+.45*a,0); I = I*(1-a)+np.array([52,92,122.])*a
        im = Image.fromarray(np.clip(I*1.12,0,255).astype('u1')[::-1]); return im
    def png(s,W=750):
        b = io.BytesIO(); s.terreno(W).save(b,'PNG',compress_level=1); return b.getvalue()
    def pergamena(s,W):
        k = s.P*10/W; xs = (np.arange(W)+.5)*k-s.C; f = s.campi(xs,xs); fl = lambda a: a[::-1]; c = fl(np.where(f['monte']>.12,2,np.where((f['dep']>10)&(f['z']<WL),1,0))); th = max(1,W//260); st = fl(f['strada'])
        y,x = np.mgrid[0:W,0:W]; n = np.sin(x*37.7/W+np.sin(y*23/W)*2)*np.sin(y*31.3/W+1)*9+np.random.default_rng(s.pr['seme']).uniform(-5,5,(W,W)); ed = np.minimum.reduce([x,y,W-1-x,W-1-y])/W
        t = np.clip(ed/.09+.12*np.sin(x*60/W)*np.sin(y*53/W),0,1); sf = .42+.58*t*t*(3-2*t); q = np.stack([186+n,152+n,96+n*.8],-1); e = np.zeros((W,W),bool); p = np.pad(c,th,'edge')
        for dx,dy in ((th,0),(-th,0),(0,th),(0,-th)): e |= p[th+dy:th+dy+W,th+dx:th+dx+W]!=c
        q[c==2] *= .74; q[c==1] *= (.62,.72,.86); q[(c==0)&(st>30)&(st<30+max(14,k*1.3))] *= .72; q[e] *= .38
        return Image.fromarray(np.clip(q*sf[...,None],0,255).astype('u1'))
    def salva(s,cartella):
        """Scrive la cartella completa della mappa; restituisce il percorso."""
        if s.err: raise Errore('Ci sono errori da correggere: '+s.err[0][1])
        nm = 'map mp '+s.pr['nome']; dst = os.path.join(cartella,nm); f = s.file(); os.makedirs(dst,exist_ok=True); w = lambda n,b: open(os.path.join(dst,n),'wb').write(b)
        w(nm+'.map',f); w('map.ini',risorse()['temi'][s.pr['tema']]['ini'].encode('latin1')); tit = ' '.join(x.capitalize() if len(x)>2 else x for x in s.pr['nome'].split()); tit = tit[0].upper()+tit[1:]
        cat = [n for k,n in (('locanda','Inn'),('fuoco','Signal Fire'),('avamposto','Outpost')) if s.pt[k]]+(['Dock'] if s.porti else []); cr = sorted({TANE[k][2] for _,k,_ in s.pt['tana']})
        d = (s.pr['descr'] or f"Mappa per {len(s.start)} giocatori.").encode('latin1','replace').decode('latin1')+(' \\n Capturable: '+', '.join(cat) if cat else '')+(' \\n Creeps: '+', '.join(cr) if cr else '')+' \\n Region: '+TEMI[s.pr['tema']]['regione']
        ch = 'Map:MAPMP'+s.pr['nome'].replace(' ',''); w('map.str',f'{ch}\n"{tit}"\nEnd\n\n{ch}/Desc\n"{d}"\nEnd\n'.encode('latin1'))
        def tga(n,W,h):
            a = np.asarray(s.pergamena(W)); a = a[((np.arange(h)+.5)*W/h).astype(int)][::-1]; b = np.dstack([a[...,2],a[...,1],a[...,0],np.full(a.shape[:2],255,'u1')]); w(n,pk('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,W,h,32,8)+b.tobytes())
        tga(nm+'.tga',128,128); tga(nm+'_art.tga',160,160); tga(nm+'_pic.tga',256,192); return dst
