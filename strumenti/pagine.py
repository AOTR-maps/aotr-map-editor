"""Aggiorna il sito in docs/: editor online e immagini degli esempi. La presentazione (docs/index.html) si scrive a mano."""
import os, shutil, glob
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); G = 'generatore mappe/'
os.makedirs('docs/editor/py',exist_ok=True); os.makedirs('docs/img',exist_ok=True)
for m in ('gioco','m','c','d','t','risorse','motore','modelli','online'): shutil.copyfile(G+m+'.py',f'docs/editor/py/{m}.py')
for f in ('worker.js','online.js'): shutil.copyfile(G+'online/'+f,'docs/editor/'+f)
h = open(G+'editor.html',encoding='utf8').read(); assert h.count('<script>')==1
open('docs/editor/index.html','w',encoding='utf8',newline='\n').write(h.replace('<script>','<script src="online.js"></script>\n<script>'))
for p in sorted(glob.glob('esempi/*.png')): Image.open(p).convert('RGB').save('docs/img/'+os.path.basename(p)[:-4].replace(' ','-')+'.jpg',quality=86)
open('docs/.nojekyll','w').close(); print('docs/ aggiornata:',round(sum(os.path.getsize(os.path.join(a,f)) for a,_,F in os.walk('docs') for f in F)/1e6,1),'MB')
