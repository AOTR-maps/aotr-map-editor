"""Prende dalle mappe ufficiali di AotR ciò che serve (texture, luci, modelli degli oggetti) e lo tiene in cache."""
import sys, os, re, pickle, collections
QUI = os.path.dirname(os.path.abspath(__file__))
_a, sys.argv = sys.argv, [sys.argv[0], QUI]   # i vecchi moduli leggono la cartella da argv
sys.path.insert(0, QUI)
from t import load, blend, tail, objects, parse, Rd, R
sys.argv = _a
CACHE = os.path.join(QUI, 'cache', 'risorse.pkl'); VER = 1

# texture: prato, variante 1, variante 2, sottobosco, terra battuta, fondale, roccia  (nome, mappa di origine, colore medio)
TEMI = {
 'gondor': dict(nome='Gondor', luci='anorien', regione='Gondor', locanda='Inn', tex=[
   ('GrassRohan04','anorien',(120,106,63)),('GrassMediumType47','anorien',(90,90,53)),('PelanorGrass07','anorien',(99,97,52)),('IthilienDirt12','anorien',(95,86,64)),
   ('DirtRohan02','anorien',(131,118,89)),('DirtRohan05','anorien',(117,106,82)),('CliffRhun01','anorien',(123,113,90))],
   alberi=[('TreeEvergreen01','anorien'),('TreeEvergreen02','anorien'),('PTree09_Med','anorien'),('TreeFall03','anorien')],
   erba=[('OptGrass09','anorien'),('OptGrass04','anorien'),('GladdenFieldsShrub01','anorien')], sasso=('RockGrey14','anorien')),
 'contea': dict(nome='Contea', luci='alternate shire', regione='Eriador', locanda='Inn', tex=[
   ('GrassShire01','alternate shire',(87,100,26)),('GrassShire02','alternate shire',(77,80,29)),('GrassShire03','alternate shire',(106,109,37)),('GrassShire13','alternate shire',(65,77,9)),
   ('DirtShire04','alternate shire',(78,66,40)),('DirtRohan05','anorien',(117,106,82)),('CliffShire03','lorien',(74,72,52))],
   alberi=[('TreeShire01','alternate shire'),('TreeShire02','alternate shire'),('TreeShire03','alternate shire')],
   erba=[('OptGrass02','alternate shire'),('EttenmoorsShrub02','alternate shire'),('ElvenWoodFlowerGrassOpt','alternate shire')], sasso=('RockGrey14','anorien')),
 'bosco': dict(nome='Bosco Atro', luci='mirkwood eaves', regione='Rhovanion', locanda='Inn', tex=[
   ('GrassMirkWood02','mirkwood eaves',(68,60,39)),('GrassAnfalas06','mirkwood eaves',(74,68,43)),('GrassMirkWood01','mirkwood eaves',(75,61,40)),('DirtMirkWood05','mirkwood eaves',(106,103,82)),
   ('DirtMirkWood07','mirkwood eaves',(76,67,55)),('DirtMirkWood03','mirkwood eaves',(64,56,49)),('CliffFangorn03','shire',(73,72,60))],
   alberi=[('TreeMirkwood03a','mirkwood eaves'),('TreeMirkwood02a','mirkwood eaves'),('TreeEvergreen02c','mirkwood eaves'),('TreeFall01','mirkwood eaves')],
   erba=[('GladdenFieldsShrub01','anorien'),('OptGrass04','anorien')], sasso=('RockGrey16','mirkwood eaves')),
 'neve': dict(nome='Neve del Forochel', luci='wilds of forochel', regione='Forodwaith', locanda='InnSnow', tex=[
   ('SnowCaradhras21','wilds of forochel',(188,191,197)),('SnowCaradhras06','wilds of forochel',(203,204,207)),('SnowCaradhras02','wilds of forochel',(184,185,178)),('SnowCaradhras20','wilds of forochel',(205,206,209)),
   ('DirtCaradhras04','wilds of forochel',(127,124,122)),('StoneCaradhras03','wilds of forochel',(173,175,177)),('CliffCaradhras02a','angmar',(92,94,94))],
   alberi=[('AOTRTreeRedwood02d_Snow','wilds of forochel'),('AOTRTreeRedwood01d_Snow','wilds of forochel'),('AOTRTreeDouglasFir01_Snow','wilds of forochel'),('TreeSnowyDead06','wilds of forochel')],
   erba=[('SnowyShrub05','angmar')], sasso=('SnowyRock09','wilds of forochel')),
 'mordor': dict(nome='Mordor', luci='mount doom', regione='Mordor', locanda='Inn', tex=[
   ('DirtMordor01','mount doom',(69,65,60)),('DirtMordor03','mount doom',(59,57,52)),('DirtMordor04','mount doom',(81,75,65)),('RockMordor02','mount doom',(65,62,57)),
   ('DirtMordor08','mount doom',(106,103,92)),('RockMordor01','mount doom',(61,59,56)),('CliffMordor03','mount doom',(61,57,54))],
   alberi=[('TreeEttenmoors01','mount doom'),('TreeGladdenFields01','mount doom')],
   erba=[('MordorRockClump05','mount doom'),('MordorRockClump02','mount doom')], sasso=('MordorRockClump04','mount doom')),
 'harad': dict(nome='Harad', luci='near harad', regione='Harad', locanda='InnDesert', tex=[
   ('LotRSandType02','near harad',(157,138,100)),('DirtRhun07','near harad',(148,127,88)),('RohanDirt02','near harad',(149,130,90)),('LotRSandType04','near harad',(139,124,90)),
   ('DirtMediumType12','near harad',(175,153,116)),('RohanDirt01','near harad',(155,134,96)),('LotRDesertCliffType04','harad oasis',(132,117,88))],
   alberi=[('TreeHarad01','near harad'),('TreeHarad02','near harad'),('TreeHarad03','near harad')],
   erba=[('OptGrass04','near harad'),('OptGrass05','near harad')], sasso=('RockGrey17','near harad')),
}
TANE = {'mannari':('WargLair','anorien','Mannari'),'troll':('CaveTrollLair','anorien','Troll delle caverne'),'goblin':('MoriarGoblinLair','dimrill dale','Goblin'),
 'ragni':('SpiderLair','mirkwood eaves','Ragni'),'spettri':('BarrowWightLair','barrow downs','Spettri dei tumuli'),'lupi':('WhiteWolfLair','greylin','Lupi bianchi'),
 'colline':('WildHillTrollLair','high moor','Troll delle colline'),'draghi':('FireDrakeLair','grey mountains','Draghi di fuoco')}
FISSI = [('InnSnow','coldfells'),('InnDesert','red desert of kahir')]
BASE = ['anorien','adorn river','celduin','evendim']      # qui ci sono locande, porti, avamposto, fuochi, bandiere

def fonti():
    s = list(BASE)
    for t in TEMI.values(): s += [t['luci'],t['sasso'][1]]+[x[1] for x in t['tex']+t['alberi']+t['erba']]
    s += [v[1] for v in TANE.values()]+[m for _,m in FISSI]
    return sorted(set(s))
def _leggi(n):
    names,c,D,w,h,_,_ = load(n); o = {}; way = None
    for x in objects(names,D['ObjectsList']):
        o.setdefault(x[0],x)
        if any(p[2]=='Player_1_Start' for p in x[6]): way = x
    r = blend(D['BlendTileData'],w,h)[0]; tx = {s:(q[1],q[2]) for q,s in tail(r,w,h)[1]}
    luci = {k:D[k] for k in ('GlobalLighting','EnvironmentData','PostEffectsChunk')}
    acqua = None
    if n=='anorien':
        rr = Rd(D['StandingWaterAreas'],{}); rr.p = 8; rr.st(); rr.st(); rr.f('f'); rr.f('B'); rr.st(); rr.st(); P = [rr.f('ff') for _ in range(rr.f('I'))]
        acqua = sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))>0
    return n,dict(ogg=o,way=way,tex=tx,luci=luci,ini=open(R+f'map mp {n}/map.ini',encoding='latin1').read(),
                  base=(names,c) if n=='anorien' else None,acqua=acqua)
def carica(avviso=lambda s:None):
    F = fonti(); mancanti = [n for n in F if not os.path.exists(R+f'map mp {n}/map mp {n}.map')]
    if mancanti: raise RuntimeError('Nel gioco non trovo queste mappe ufficiali: '+', '.join(mancanti)+'. Il gioco (cercato in '+R+') è installato e aggiornato?')
    chiave = (VER,[(n,os.path.getsize(p),int(os.path.getmtime(p))) for n in F for p in [R+f'map mp {n}/map mp {n}.map',R+f'map mp {n}/map.ini']],repr(TEMI),repr(TANE))
    try:
        k,ris = pickle.load(open(CACHE,'rb'))
        if k==chiave: return ris
    except Exception: pass
    avviso('Prima apertura (o gioco aggiornato): leggo le mappe ufficiali, ci vuole qualche secondo...')
    if sys.platform=='emscripten':                             # nel browser non ci sono processi paralleli
        M = {}
        for i,n in enumerate(F): avviso(f'Leggo le mappe del gioco: {i+1} di {len(F)}...'); M.update([_leggi(n)])
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(min(6,os.cpu_count() or 2)) as ex: M = dict(ex.map(_leggi,F))
    ogg = {}
    for n in BASE+[m for m in F if m not in BASE]:
        for k,v in M[n]['ogg'].items(): ogg.setdefault(k,v)
    serve = {'CaptureFlag','FarmTemplate','Inn','SignalFire','Outpost','ShipWright'}|{k for k,_ in FISSI}|{v[0] for v in TANE.values()}
    for t in TEMI.values(): serve |= {t['sasso'][0]}|{x[0] for x in t['alberi']+t['erba']}
    if serve-set(ogg): raise RuntimeError('Oggetti non trovati nelle mappe ufficiali: '+', '.join(sorted(serve-set(ogg))))
    p = R+'../data/ini/includes/innsystemcommandsets.inc'; cmd = open(p,encoding='latin1').read() if os.path.exists(p) else None; temi = {}   # nel browser c'è solo la cartella maps
    for k,t in TEMI.items():
        for s,m,_ in t['tex']:
            if s not in M[m]['tex']: raise RuntimeError(f'Texture {s} non trovata nella mappa {m}')
        ini = M['anorien']['ini'].replace('_Gondor',"_"+t['regione']) if k!='gondor' else M['anorien']['ini']
        w = lambda s: re.search(r'(?ms)^Weather\b.*?^End\b',s)
        a,b = w(ini),w(M[t['luci']]['ini'])
        if b: ini = ini[:a.start()]+b.group(0)+ini[a.end():]
        if cmd is not None and not all(re.search(rf"(?m)^CommandSet CommandSetInn{l}Faction_{t['regione']}\b",cmd) for l in ('Good','Evil')): raise RuntimeError('Regione non coerente: '+k)
        temi[k] = dict(tex=[(s,)+M[m]['tex'][s] for s,m,_ in t['tex']],luci=M[t['luci']]['luci'],ini=ini)
    names,c = M['anorien']['base']
    ris = dict(names=names,c=c,way=M['anorien']['way'],acqua=M['anorien']['acqua'],temi=temi,ogg={k:ogg[k] for k in serve})
    os.makedirs(os.path.dirname(CACHE),exist_ok=True); pickle.dump((chiave,ris),open(CACHE,'wb')); return ris
if __name__=='__main__':
    import time; t0 = time.time(); r = carica(print); print(round(time.time()-t0,1),'s'); print({k:[x for x in v['tex']] for k,v in r['temi'].items()})
    for k,v in r['temi'].items(): print(k,re.findall(r'CommandSetInn\w+',v['ini'])[:2],len(v['ini']))
