"""Prove automatiche: python test/prove.py  (serve Age of the Ring installato, dura meno di un minuto)."""
import os, sys, json, glob, pathlib, unittest
from concurrent.futures import ProcessPoolExecutor
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GEN = os.path.join(RADICE,'generatore mappe'); sys.path.insert(0,GEN)
import gioco
def costruisci(p):
    import motore
    m = motore.Mappa(p).costruisci()
    if not m.err: m.file()                       # rilegge e verifica il file prodotto
    return p['nome'],[e[1] for e in m.err],m.farm_di
@unittest.skipUnless(gioco.trova(),'Age of the Ring non trovato')
class Prove(unittest.TestCase):
    def test_mappe(s):
        import motore, modelli; motore.risorse()
        P = [modelli.alleanza(),modelli.alleanza(True)]+[json.loads(pathlib.Path(f).read_text('utf8')) for f in glob.glob(os.path.join(GEN,'progetti','*.json'))]
        for k,t in enumerate(motore.TEMI): P.append(modelli.proponi((2,4,6,8,5,4)[k%6],t,(400,500,600,600,600,500)[k%6],('no','laghi','fiume')[k%3],k+1))
        with ProcessPoolExecutor(min(4,os.cpu_count() or 1)) as ex:
            for nome,err,eco in ex.map(costruisci,P):
                with s.subTest(nome): s.assertEqual(err,[]); s.assertGreaterEqual(min(eco),5)
    def test_ripetibile(s):
        import motore, modelli; p = modelli.casuale(4,'gondor',400,'no',2)
        s.assertEqual(motore.Mappa(p).costruisci().file(),motore.Mappa(p).costruisci().file())
    def test_errori_segnalati(s):
        import motore; b = [dict(t='base',x=1000,y=3000),dict(t='base',x=5000,y=3000)]; f = [[3000,-150],[3000,6150]]
        prova = lambda *e: motore.Mappa(dict(nome='prova',lato=600,sim='no',el=b+list(e))).costruisci().err
        s.assertTrue(prova(dict(t='fiume',p=f,r=200))); s.assertFalse(prova(dict(t='fiume',p=f,r=200),dict(t='guado',p=[[2700,3000],[3300,3000]],r=160)))
        s.assertTrue(prova(dict(t='porto',x=3000,y=3000)))
class Sito(unittest.TestCase):
    def test_editor_online_aggiornato(s):
        for f in glob.glob(os.path.join(RADICE,'docs','editor','py','*.py')): s.assertEqual(pathlib.Path(f).read_text('utf8'),pathlib.Path(GEN,os.path.basename(f)).read_text('utf8'),'lancia strumenti/pagine.py')
class Contenuto(unittest.TestCase):
    def test_nessuna_mappa_distribuita(s):
        import subprocess; L = subprocess.check_output(['git','-c','core.quotepath=off','ls-files'],cwd=RADICE,encoding='utf8').splitlines()
        s.assertTrue(L); s.assertEqual([f for f in L if f.lower().endswith(('.map','.tga','.ini','.str','.big','.zip'))],[])
if __name__=='__main__': unittest.main(verbosity=2)
