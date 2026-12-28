"""L'editor dentro il browser (Pyodide): stesse azioni di editor.py, senza server e senza installazione."""
import os, sys, json, io, zipfile, pickle, shutil
import motore, modelli, risorse
from motore import Mappa, Errore, pulisci
RISERVATI = {'alleanza','porti contesi','fosso di helm','fosso di helm 5 vs 3','tre guadi'}
def da_leggere(): return json.dumps(risorse.fonti())
def leggi_gioco(avviso,nomi):
    """Legge le mappe già copiate in memoria; restituisce i dati da conservare nel browser."""
    ris = risorse.carica(avviso); ris['nomi'] = {n.lower() for n in json.loads(nomi)}; motore._ris = ris; return pickle.dumps((risorse.VER,ris))
def riprendi(b):
    v,ris = pickle.loads(bytes(b))
    if v!=risorse.VER: return False
    motore._ris = ris; return True
def nome_ok(n):
    n = pulisci(dict(nome=n,el=[]))['nome']
    if n in RISERVATI: raise Errore(f'"{n}" è il nome di una mappa originale: scegline un altro.')
    if 'map mp '+n in motore.risorse().get('nomi',()): raise Errore('Esiste già una mappa ufficiale con questo nome: scegline un altro.')
    return n
def azione(a,q):
    if a=='info': return dict(temi={k:v['nome'] for k,v in motore.TEMI.items()},tane={k:v[2] for k,v in motore.TANE.items()})
    if a=='modello': return modelli.alleanza(q['id']=='porti')
    if a=='pulisci': nome_ok(q['pr'].get('nome','')); return pulisci(q['pr'])
    if a=='casuale':
        g,l = int(q['giocatori']),int(q['lato'])
        if not 2<=g<=8 or l not in (400,500,600) or q['tema'] not in motore.TEMI: raise Errore('Impostazioni non valide.')
        return modelli.proponi(g,q['tema'],l,q['acqua'],int(q['seme'])%100000,prove=3)
    if a=='controlla': return Mappa(q['pr']).costruisci().rapporto()
    if a=='anteprima': return Mappa(q['pr']).png(max(150,min(750,int(q.get('w',300)))))
    if a=='zip':
        n = nome_ok(q['pr'].get('nome','')); m = Mappa(q['pr']).costruisci()
        if m.err: return dict(rapporto=m.rapporto()),None
        shutil.rmtree('/uscita',ignore_errors=True); d = m.salva('/uscita'); b = io.BytesIO(); p = io.BytesIO(); m.pergamena(800).save(p,'PNG')
        with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
            for x in sorted(os.listdir(d)): z.write(os.path.join(d,x),f'map mp {n}/{x}')
            z.writestr('anteprima.png',p.getvalue()); z.writestr('LEGGIMI.txt',motore.leggimi(n,len(m.start)))
        return dict(rapporto=m.rapporto(),fatto=f'Scaricata: {n}.zip. Estrai la cartella "map mp {n}" in %APPDATA%\\Age of the Ring\\maps e riavvia il gioco.'),b.getvalue()
    raise Errore('Comando sconosciuto.')
def esegui(a,q):
    """Per il browser: (json, bytes o None, errore o None)."""
    try:
        r = azione(a,json.loads(q))
        if isinstance(r,bytes): return None,r,None
        if isinstance(r,tuple): return json.dumps(r[0]),r[1],None
        return json.dumps(r),None,None
    except Errore as e: return None,None,str(e)
    except Exception as e:
        import traceback; traceback.print_exc(); return None,None,f'Errore interno: {type(e).__name__}: {e}'
