"""Trova la cartella di Age of the Ring su questo PC (quella che contiene 'aotr', 'bfme2' e 'rotwk')."""
import os, string
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),'cartella gioco.txt')
def valida(p): return bool(p) and os.path.isdir(os.path.join(p,'aotr','maps','map mp anorien'))
def _registro():
    import winreg
    b = r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'
    for h in (winreg.HKEY_LOCAL_MACHINE,winreg.HKEY_CURRENT_USER):
        for v in (winreg.KEY_WOW64_32KEY,winreg.KEY_WOW64_64KEY):
            try: k = winreg.OpenKey(h,b,0,winreg.KEY_READ|v)
            except OSError: continue
            for i in range(winreg.QueryInfoKey(k)[0]):
                try:
                    n = winreg.EnumKey(k,i)
                    if 'age of the ring' in n.lower(): yield winreg.QueryValueEx(winreg.OpenKey(k,n),'InstallLocation')[0]
                except OSError: pass
def trova():
    try: p = open(FILE,encoding='utf8').read().strip()
    except OSError: p = ''
    if valida(p): return p
    try: r = list(_registro())
    except Exception: r = []
    for p in r+[f'{d}:\\{x}AgeoftheRing' for d in string.ascii_uppercase[2:] for x in ('','Games\\','Giochi\\','Program Files (x86)\\','Program Files\\')]:
        if valida(p): return p
def chiedi():
    """Se non lo trova da solo, chiede il percorso e lo ricorda."""
    p = trova()
    while not p:
        print('\nNon trovo Age of the Ring. Apri la cartella del gioco (quella con dentro "aotr", "bfme2" e "rotwk"),\nclicca sulla barra dell\'indirizzo, copia il percorso e incollalo qui.')
        q = input('Cartella del gioco: ').strip().strip('"')
        if valida(q):
            p = q; open(FILE,'w',encoding='utf8').write(p)
        else: print('Qui non c\'è Age of the Ring, riprova.')
    return p
