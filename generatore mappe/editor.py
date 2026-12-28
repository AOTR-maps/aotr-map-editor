"""Editor di mappe per Age of the Ring: apre una pagina nel browser, tutto resta su questo PC."""
import sys, os, json, re, io, zipfile, threading, webbrowser, traceback, filecmp, shutil, subprocess
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote
from urllib.request import urlopen, Request
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); RADICE = os.path.dirname(QUI)
import gioco
if __name__=='__main__':
    try: gioco.chiedi()
    except (EOFError,KeyboardInterrupt): sys.exit(1)
import motore, modelli
from motore import Mappa, Errore, pulisci
PROG = os.path.join(QUI,'progetti'); USC = os.path.join(RADICE,'mappe create'); GIOCO = os.path.join(os.environ['APPDATA'],'Age of the Ring','maps'); PORTA = 8765
RISERVATI = {'alleanza','porti contesi','fosso di helm','fosso di helm 5 vs 3','tre guadi'}       # le mappe originali non si sovrascrivono
UNO = threading.Lock()

def nome_ok(n):
    n = pulisci(dict(nome=n,el=[]))['nome']
    if n in RISERVATI: raise Errore(f'"{n}" è il nome di una mappa originale: scegline un altro, così i tuoi amici non si trovano file diversi.')
    if os.path.isdir(os.path.join(motore.R,'map mp '+n)): raise Errore('Esiste già una mappa ufficiale con questo nome: scegline un altro.')
    return n
def uguali(a,b): return sorted(os.listdir(a))==sorted(os.listdir(b)) and all(filecmp.cmp(os.path.join(a,f),os.path.join(b,f),False) for f in os.listdir(a))
def crea(pr):
    n = nome_ok(pr.get('nome','')); m = Mappa(pr).costruisci()
    if m.err: return m,None
    d = m.salva(USC); m.pergamena(800).save(os.path.join(d,'..','pergamena '+n+'.png')); return m,d
def salva_progetto(pr):
    n = nome_ok(pr.get('nome','')); os.makedirs(PROG,exist_ok=True); p = os.path.join(PROG,n+'.json'); t = p+'.tmp'
    with open(t,'w',encoding='utf8') as f: json.dump(pulisci(pr),f,ensure_ascii=False,indent=1)
    os.replace(t,p); return n

def jpeg(im): b = io.BytesIO(); im.convert('RGB').save(b,'JPEG',quality=88); return b.getvalue()
def immagine(n):
    """Immagine della mappa in JPEG leggero: la pergamena grande se c'è, altrimenti la miniatura del gioco."""
    if not re.fullmatch(r'[a-z0-9][a-z0-9 ]{1,60}',n): return None
    for p in (os.path.join(USC,f'pergamena {n}.png'),os.path.join(RADICE,'pergamena-'+n.replace(' ','-')+'.png'),os.path.join(RADICE,'esempi',n+'.png')):
        if os.path.isfile(p): return jpeg(motore.Image.open(p))
    p = os.path.join(GIOCO,'map mp '+n,f'map mp {n}_pic.tga')
    if os.path.isfile(p): return jpeg(motore.Image.open(p).resize((400,400)))
def galleria():
    cart = lambda d,f: sorted(f(x) for x in os.listdir(d) if f(x)) if os.path.isdir(d) else []
    inst = cart(GIOCO,lambda x: x[7:].lower() if x.lower().startswith('map mp ') and os.path.isdir(os.path.join(GIOCO,x)) else None); prog = cart(PROG,lambda x: x[:-5] if x.endswith('.json') else None)
    return [dict(nome=n,installata=n in inst,apri='p:'+n if n in prog else {'alleanza':'m:alleanza','porti contesi':'m:porti'}.get(n)) for n in sorted({*inst,*prog})]

def azione(nome,q):
    if nome=='mappe': return dict(mappe=galleria(),cartella=GIOCO)
    if nome=='info':
        return dict(temi={k:v['nome'] for k,v in motore.TEMI.items()},tane={k:v[2] for k,v in motore.TANE.items()},progetti=sorted(f[:-5] for f in os.listdir(PROG) if f.endswith('.json')) if os.path.isdir(PROG) else [])
    if nome=='modello': return modelli.alleanza(q['id']=='porti')
    if nome=='casuale':
        g,l = int(q['giocatori']),int(q['lato'])
        if not 2<=g<=8 or l not in (400,500,600) or q['tema'] not in motore.TEMI: raise Errore('Impostazioni non valide.')
        return modelli.proponi(g,q['tema'],l,q['acqua'],int(q['seme'])%100000)
    if nome=='apri': return pulisci(json.load(open(os.path.join(PROG,pulisci(dict(nome=q['nome'],el=[]))['nome']+'.json'),encoding='utf8')))
    if nome=='salva':
        n = nome_ok(q['pr'].get('nome',''))
        if n!=q.get('aperto') and os.path.exists(os.path.join(PROG,n+'.json')) and not q.get('ok'): return dict(conferma=f'Esiste già un progetto "{n}". Lo sostituisco?')
        return dict(nome=salva_progetto(q['pr']))
    if nome=='controlla': m = Mappa(q['pr']).costruisci(); return m.rapporto()
    if nome=='installa':
        n = nome_ok(q['pr'].get('nome','')); dst = os.path.join(GIOCO,'map mp '+n)
        m,d = crea(q['pr'])
        if not d: return dict(rapporto=m.rapporto())
        if os.path.isdir(dst) and not uguali(d,dst):
            if not q.get('ok'): return dict(conferma=f'Nel gioco c\'è già "{n}" in una versione diversa. La sostituisco? Gli amici che hanno la vecchia dovranno ricevere quella nuova.',rapporto=m.rapporto())
        os.makedirs(dst,exist_ok=True)
        for f in os.listdir(d): shutil.copy2(os.path.join(d,f),os.path.join(dst,f))
        if not uguali(d,dst): raise Errore('Nella cartella del gioco ci sono file in più o la copia non è riuscita: controlla '+dst)
        salva_progetto(q['pr']); return dict(rapporto=m.rapporto(),fatto=f'Installata. Avvia (o riavvia) il gioco: la trovi tra le mappe create come "{n}", {len(m.start)} giocatori.')
    if nome=='zip':
        n = nome_ok(q['pr'].get('nome','')); m,d = crea(q['pr'])
        if not d: return dict(rapporto=m.rapporto())
        z = os.path.join(USC,n+'.zip'); g = len(m.start); w = 'map mp '+n
        with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
            for x in sorted(os.listdir(d)): f.write(os.path.join(d,x),f'{w}/{x}')
            f.write(os.path.join(USC,'pergamena '+n+'.png'),'anteprima.png')
            f.writestr('LEGGIMI.txt',motore.leggimi(n,g))
        salva_progetto(q['pr']); subprocess.Popen(['explorer','/select,',z]); return dict(rapporto=m.rapporto(),fatto=f'Zip pronto ({os.path.getsize(z)/1e6:.1f} MB): mappe create\\{n}.zip')
    raise Errore('Comando sconosciuto.')

class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def invia(s,c,b,t='application/json; charset=utf-8'):
        s.send_response(c); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store'); s.end_headers()
        for i in range(0,len(b),8192): s.wfile.write(b[i:i+8192])     # a pezzi: con blocchi grandi la connessione locale di Windows a volte si ferma
    def locale(s): return s.headers.get('Host') in (f'127.0.0.1:{PORTA}',f'localhost:{PORTA}')
    def do_GET(s):
        if not s.locale(): return s.invia(403,b'{}')
        if s.path=='/': return s.invia(200,open(os.path.join(QUI,'editor.html'),'rb').read(),'text/html; charset=utf-8')
        if s.path.startswith('/img/'):
            b = immagine(unquote(s.path[5:]))
            if b: return s.invia(200,b,'image/jpeg')
        s.invia(404,b'{}')
    def do_POST(s):
        # solo la pagina dell'editor può dare comandi, non altri siti aperti nel browser
        if not s.locale() or s.headers.get('Content-Type')!='application/json' or s.headers.get('Origin') not in (None,f'http://127.0.0.1:{PORTA}',f'http://localhost:{PORTA}'): return s.invia(403,b'{}')
        try:
            n = int(s.headers.get('Content-Length',0))
            if n>2_000_000: raise Errore('Progetto troppo grande.')
            q = json.loads(s.rfile.read(n) or b'{}'); a = s.path[1:]
            if a=='anteprima': return s.invia(200,Mappa(q['pr']).png(max(150,min(750,int(q.get('w',375))))),'image/png')
            if a in ('installa','zip','salva'):
                with UNO: r = azione(a,q)
            else: r = azione(a,q)
            s.invia(200,json.dumps(r,ensure_ascii=False).encode('utf8'))
        except Errore as e: s.invia(400,json.dumps({'errore':str(e)}).encode())
        except PermissionError as e: s.invia(400,json.dumps({'errore':'File in uso: chiudi il gioco e riprova. '+str(e.filename or '')}).encode())
        except Exception as e: traceback.print_exc(); s.invia(500,json.dumps({'errore':f'Errore interno: {type(e).__name__}: {e}'}).encode())
if __name__=='__main__':
    for x in sys.argv[1:]:
        if x.startswith('--porta='): PORTA = int(x[8:])
    apri = '--no-browser' not in sys.argv; srv = None
    ThreadingHTTPServer.allow_reuse_address = False              # su Windows eviterebbe di accorgersi che la porta è occupata
    for PORTA in range(PORTA,PORTA+10):
        url = f'http://127.0.0.1:{PORTA}/'
        try: srv = ThreadingHTTPServer(('127.0.0.1',PORTA),H); break
        except OSError:
            try: suo = 'tane' in json.load(urlopen(Request(url+'info',b'{}',{'Content-Type':'application/json'}),timeout=3))
            except Exception: suo = False
            if suo:
                print('L\'editor è già aperto: apro la pagina.')
                if apri: webbrowser.open(url)
                sys.exit()
            print('La porta',PORTA,'è usata da un altro programma: provo la successiva.')
    if not srv: print('Nessuna porta libera.'); sys.exit(1)
    try: motore.risorse()
    except Exception as e: print('\nERRORE:',e); input('Premi Invio per chiudere.'); sys.exit(1)
    print('Editor pronto:',url,'\nLascia aperta questa finestra mentre lo usi; chiudila per terminare.')
    if apri: webbrowser.open(url)
    srv.serve_forever()
