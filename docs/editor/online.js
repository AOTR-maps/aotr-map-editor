// Collega la pagina dell'editor al motore nel browser. Nessun file dell'utente viene inviato a un server.
(()=>{
const w=new Worker('worker.js'),att={};let n=0,pronto;const el=i=>document.getElementById(i);
w.onmessage=({data:m})=>{if(m.stato!=null){testo(m.stato);return}const p=att[m.id];delete att[m.id];if(m.errore)p[1](Error(m.errore));else p[0](m.r)};w.onerror=e=>testo('Errore: '+(e.message||'il motore non parte. Controlla la connessione e ricarica la pagina.'));
const manda=o=>new Promise((s,f)=>{att[++n]=[s,f];w.postMessage({id:n,...o})});
const db=new Promise((s,f)=>{const r=indexedDB.open('aotr-mappe',1);r.onupgradeneeded=()=>{r.result.createObjectStore('dati');r.result.createObjectStore('progetti')};r.onsuccess=()=>s(r.result);r.onerror=()=>f(r.error)});
const tx=async(s,m,f)=>{const d=await db;return new Promise((a,b)=>{const r=f(d.transaction(s,m).objectStore(s));r.onsuccess=()=>a(r.result);r.onerror=()=>b(r.error)})};
const leggi=(s,k)=>tx(s,'readonly',o=>o.get(k)),scrivi=(s,k,v)=>tx(s,'readwrite',o=>o.put(v,k)),chiavi=()=>tx('progetti','readonly',o=>o.getAllKeys());
function testo(t){const e=el('ol-stato');if(e)e.textContent=t}
document.addEventListener('DOMContentLoaded',()=>{
 document.body.insertAdjacentHTML('beforeend',`<dialog id="ol"><h2>Editor online</h2><div id="ol-gioco" hidden><p style="color:var(--tx)">Per creare le mappe servono texture e oggetti di Age of the Ring. Indica la cartella <b>maps</b> del gioco, di solito:</p><p style="color:var(--tx)"><code>C:\\AgeoftheRing\\aotr\\maps</code></p><p>I file restano sul tuo PC: vengono letti dal browser, non inviati. Lo chiede solo la prima volta.</p><div class="rg"><button id="ol-scegli" class="pr">Scegli la cartella</button></div><input id="ol-dir" type="file" webkitdirectory hidden></div><p id="ol-stato" role="status">Avvio…</p></dialog>`);
 el('ol').oncancel=e=>e.preventDefault();el('ol').showModal();
 el('installa').hidden=true;el('salva').textContent='Salva';el('zip').textContent='Scarica la mappa';el('zip').classList.add('pr');el('mie').insertAdjacentHTML('beforebegin','<a href="../" style="color:var(--acc)">Presentazione</a>');
 el('salva').insertAdjacentHTML('afterend','<button id="ol-esporta" title="Scarica il progetto come file, da riaprire anche nell\'editor per PC">Esporta</button><button id="ol-importa">Importa</button><input id="ol-file" type="file" accept=".json" hidden>')
});
async function cartella(){ // restituisce un elenco {nome cartella minuscolo: funzione(file) -> File}
 if(window.showDirectoryPicker){const h=await showDirectoryPicker({id:'aotr'}),o={};let m=h;for(const p of['aotr','maps']){for await(const[k,v]of m.entries())if(v.kind==='directory'&&k.toLowerCase()===p){m=v;break}}
  for await(const[k,v]of m.entries())if(v.kind==='directory')o[k.toLowerCase()]=async f=>{for await(const[a,b]of v.entries())if(a.toLowerCase()===f)return b.getFile()};return o}
 return new Promise((s,f)=>{const i=el('ol-dir');i.onchange=()=>s(daElenco(i.files));i.oncancel=()=>f(new DOMException('','AbortError'));i.click()})}
function daElenco(F){const o={};for(const f of F){const p=f.webkitRelativePath.toLowerCase().split('/'),c=p.at(-2);if(c&&c.startsWith('map mp ')){const m=(o[c]??=Object.assign(async n=>m.f[n],{f:{}}));m.f[p.at(-1)]=f}}return o}
async function prepara(){let c=null;try{c=await leggi('dati','gioco')}catch{}
 const r=await manda({a:'avvia',cache:c});if(!r.pronto){el('ol-gioco').hidden=false;testo('');
  await new Promise(fatto=>{const prova=async pr=>{el('ol-scegli').disabled=true;try{const o=await pr;testo('Cerco le mappe…');const F=[];for(const nome of r.servono){const d=o['map mp '+nome],map=d&&await d('map mp '+nome+'.map'),ini=d&&await d('map.ini');if(!map||!ini)throw Error(`Qui non trovo la mappa ufficiale "${nome}". Scegli la cartella maps di Age of the Ring aggiornato.`);F.push({nome,map,ini})}
    const b=await manda({a:'leggi',file:F,nomi:Object.keys(o)});try{await scrivi('dati','gioco',b)}catch{}fatto()}catch(e){testo(e.name==='AbortError'?'':e.message)}finally{el('ol-scegli').disabled=false}};
   el('ol-scegli').onclick=()=>prova(cartella());window.olProva=F=>prova(Promise.resolve(daElenco(F)))})}
 el('ol').close()}
const scarica=(b,n,t)=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([b],{type:t}));a.download=n;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),6e4)};
let inCorso=false,ultima=null; // delle anteprime conta solo l'ultima richiesta
async function anteprima(q){return new Promise((s,f)=>{if(ultima)ultima.f(Error('superata'));ultima={q,s,f};gira()})}
async function gira(){if(inCorso||!ultima)return;inCorso=true;const u=ultima;ultima=null;try{const r=await manda({a:'anteprima',q:JSON.stringify(u.q)});u.s(new Blob([r.bytes],{type:'image/png'}))}catch(e){u.f(e)}inCorso=false;gira()}
const f=async(a,q)=>(await manda({a,q:JSON.stringify(q)}));
window.apiOnline=async(a,q)=>{await(pronto??=document.readyState==='loading'?new Promise(r=>addEventListener('DOMContentLoaded',r)).then(prepara):prepara());
 if(a==='anteprima')return anteprima({...q,w:300});
 if(a==='info')return{...(await f(a,q)).json,progetti:await chiavi()};
 if(a==='apri')return(await leggi('progetti',q.nome)).pr;
 if(a==='salva'){const p=(await f('pulisci',q)).json;if(p.nome!==q.aperto&&!q.ok&&await leggi('progetti',p.nome))return{conferma:`Esiste già un progetto "${p.nome}". Lo sostituisco?`};await scrivi('progetti',p.nome,{pr:p,img:document.getElementById('c').toDataURL('image/jpeg',.85)});return{nome:p.nome}}
 if(a==='mappe'){const o=[['alleanza','m:alleanza'],['porti contesi','m:porti']].map(([nome,apri])=>({nome,apri,img:`../img/${nome.replace(' ','-')}.jpg`,nota:'Modello di partenza'}));for(const k of await chiavi())o.push({nome:k,apri:'p:'+k,img:(await leggi('progetti',k)).img,nota:'Il tuo progetto'});return{mappe:o,dove:'I progetti restano in questo browser: usa Esporta per averne una copia.'}}
 const r=await f(a,q);if(a==='zip'&&r.bytes)scarica(r.bytes,pr.nome+'.zip','application/zip');return r.json};
document.addEventListener('DOMContentLoaded',()=>{el('ol-esporta').onclick=()=>scarica(JSON.stringify(pr,null,1),pr.nome+'.json','application/json');el('ol-importa').onclick=()=>el('ol-file').click();
 el('ol-file').onchange=e=>{const x=e.target.files[0];e.target.value='';if(x)lavora('Apro…',async()=>{let p;try{p=JSON.parse(await x.text())}catch{throw Error('Questo file non è un progetto dell\'editor.')}p=(await f('pulisci',{pr:p})).json;memo();carica(p)})}});
})();
