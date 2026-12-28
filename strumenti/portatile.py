"""Crea 'portatile/Crea Mappe AotR.zip': editor e Python incluso, per chi vuole solo usarlo."""
import os, sys, shutil, subprocess, urllib.request, zipfile, io, hashlib
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
URL = 'https://www.python.org/ftp/python/3.10.11/python-3.10.11-embed-amd64.zip'; SHA = '608619f8619075629c9c69f361352a0da6ed7e62f83a0e19c63e0ea32eb7629d'
D = 'portatile/Crea Mappe AotR'
if os.path.exists(D): sys.exit(f'Esiste già "{D}": spostala o cancellala, poi riprova.')
b = urllib.request.urlopen(URL,timeout=60).read()
if hashlib.sha256(b).hexdigest()!=SHA: sys.exit('Il file di Python scaricato non è quello atteso.')
ig = shutil.ignore_patterns('__pycache__','cache','cartella gioco.txt')
os.makedirs(D); shutil.copytree('generatore mappe',D+'/generatore mappe',ignore=ig); shutil.copytree('esempi',D+'/esempi'); shutil.copy('Crea Mappe.bat',D); shutil.copy('requirements.txt',D); shutil.copy('strumenti/LEGGIMI portatile.txt',D+'/LEGGIMI.txt')
zipfile.ZipFile(io.BytesIO(b)).extractall(D+'/python'); open(D+'/python/python310._pth','w').write('python310.zip\n.\nLib\\site-packages\n')
subprocess.run([sys.executable,'-m','pip','install','-q','--target',D+'/python/Lib/site-packages','--python-version','3.10','--platform','win_amd64','--only-binary=:all:','numpy==2.2.6','scipy==1.15.3','pillow'],check=True)
shutil.make_archive('portatile/Crea Mappe AotR','zip','portatile','Crea Mappe AotR'); print('Pronto: portatile/Crea Mappe AotR.zip',round(os.path.getsize('portatile/Crea Mappe AotR.zip')/1e6),'MB')
