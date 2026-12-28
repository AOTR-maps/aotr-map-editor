// Python nel browser: motore delle mappe in un processo separato, così la pagina non si blocca.
const V='https://cdn.jsdelivr.net/pyodide/v0.29.0/full/';importScripts(V+'pyodide.js');
const MOD=['gioco','m','c','d','t','risorse','motore','modelli','online'];let py,on;
const stato=t=>postMessage({stato:t});
// RefPack, la compressione delle mappe del gioco: qui è decine di volte più veloce che in Python
function spacchetta(b){if(!(b[0]===69&&b[1]===65&&b[2]===82&&b[3]===0))return b;const d=b.subarray(8),n=d[0]&0x80?4:3;let i=2;if(d[0]&1)i+=n;let L=0;for(let k=0;k<n;k++)L=L*256+d[i+k];i+=n;const o=new Uint8Array(L);let q=0;
 while(i<d.length){const c=d[i];let p,l,f=0;if(c<0x80){p=c&3;l=((c>>2)&7)+3;f=((c&0x60)<<3)+d[i+1]+1;i+=2}else if(c<0xC0){p=d[i+1]>>6;l=(c&63)+4;f=((d[i+1]&63)<<8)+d[i+2]+1;i+=3}else if(c<0xE0){p=c&3;l=((c&12)<<6)+d[i+3]+5;f=((c&16)<<12)+(d[i+1]<<8)+d[i+2]+1;i+=4}else if(c<0xFC){p=((c&31)<<2)+4;l=0;i++}else{p=c&3;o.set(d.subarray(i+1,i+1+p),q);q+=p;break}
  o.set(d.subarray(i,i+p),q);q+=p;i+=p;for(let k=0;k<l;k++,q++)o[q]=o[q-f]}
 if(q!==L)throw Error('Mappa del gioco illeggibile');return o}
async function avvia(cache){stato('Scarico Python (solo la prima volta)…');py=await loadPyodide({indexURL:V});stato('Carico le librerie…');await py.loadPackage(['numpy','scipy','pillow']);
 py.FS.mkdirTree('/app');py.FS.mkdirTree('/gioco/aotr/maps/map mp anorien');py.FS.writeFile('/app/cartella gioco.txt','/gioco');
 for(const m of MOD){const r=await fetch('py/'+m+'.py');if(!r.ok)throw Error('Manca '+m+'.py');py.FS.writeFile('/app/'+m+'.py',await r.text())}
 py.runPython("import sys;sys.path.insert(0,'/app')");on=py.pyimport('online');let ok=false;if(cache)try{ok=on.riprendi(cache)}catch(e){console.warn(e)}
 return{pronto:ok,servono:JSON.parse(on.da_leggere())}}
async function leggi(file,nomi){for(const f of file){const d='/gioco/aotr/maps/map mp '+f.nome;py.FS.mkdirTree(d);const b=new Uint8Array(await f.map.arrayBuffer());py.FS.writeFile(d+'/map mp '+f.nome+'.map',spacchetta(b));py.FS.writeFile(d+'/map.ini',new Uint8Array(await f.ini.arrayBuffer()))}
 const p=on.leggi_gioco(stato,JSON.stringify(nomi)),r=p.toJs();p.destroy();for(const f of file)py.FS.unlink('/gioco/aotr/maps/map mp '+f.nome+'/map mp '+f.nome+'.map');return r}
function esegui(a,q){const p=on.esegui(a,q),[j,b,e]=[p.get(0),p.get(1),p.get(2)];const B=b?b.toJs():null;if(b)b.destroy();p.destroy();if(e)throw Error(e);return{json:j?JSON.parse(j):null,bytes:B}}
let coda=Promise.resolve();onmessage=({data:m})=>{coda=coda.then(async()=>{try{const r=m.a==='avvia'?await avvia(m.cache):m.a==='leggi'?await leggi(m.file,m.nomi):esegui(m.a,m.q);postMessage({id:m.id,r})}catch(e){postMessage({id:m.id,errore:String(e.message||e).trim().split('\n').at(-1)})}})};
