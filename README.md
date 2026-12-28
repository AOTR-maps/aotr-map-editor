# AotR Map Editor

Editor nel browser per creare mappe di [Age of the Ring](https://www.moddb.com/mods/the-horse-lords-a-total-modification-for-bfme), la mod di *La Battaglia per la Terra di Mezzo II: L'Ascesa del Re Stregone*. Progetto amatoriale, non affiliato al team di Age of the Ring.

*English: a browser-based editor that generates playable `.map` files for Age of the Ring: symmetry, six themes, random maps, playability checks, one-click install. Interface and docs are in Italian; issues and pull requests in English are welcome.*

![5 vs 3](esempi/5%20vs%203.png)

**Sito ed editor online:** https://aotr-maps.github.io/aotr-map-editor/

## Cosa fa

- Disegni basi, strade, monti, laghi, fiumi, guadi, porti, boschi e obiettivi; la simmetria li ripete per gli altri giocatori.
- Sei ambienti (Gondor, Contea, Bosco Atro, Neve, Mordor, Harad) con texture e luci della mod.
- Mappe casuali da 2 a 8 giocatori, controlli su passaggi, spazio ed economia, installazione nel gioco e zip per gli amici.

## Come si avvia

Servono Windows, Python 3.10+ e Age of the Ring installato: l'editor legge texture, luci e oggetti dalle mappe ufficiali del tuo gioco.

```
python -m pip install -r requirements.txt
```

Poi doppio clic su `Crea Mappe.bat`.

## Com'è organizzato

| Percorso | Contenuto |
|---|---|
| `generatore mappe/editor.py`, `editor.html` | server locale e interfaccia |
| `generatore mappe/motore.py` | da progetto a file `.map`, controlli, immagini |
| `generatore mappe/modelli.py` | modelli di partenza e mappe casuali |
| `generatore mappe/risorse.py` | temi, tane, dati letti dal gioco (con cache) |
| `generatore mappe/gioco.py` | trova la cartella del gioco |
| `generatore mappe/m.py`, `c.py`, `d.py`, `t.py` | lettura del formato `.map` |
| `generatore mappe/ring.py` | script originale di Alleanza e Porti Contesi |
| `generatore mappe/progetti/` | mappe riapribili nell'editor |
| `esempi/` | immagini di mappe create con il progetto (i file delle mappe non sono distribuiti) |
| `generatore mappe/online.py`, `online/` | editor nel browser: Python gira nella pagina con [Pyodide](https://pyodide.org) |
| `docs/` | il sito; `docs/index.html` si scrive a mano, il resto lo crea `strumenti/pagine.py` |
| `strumenti/portatile.py` | crea lo zip con Python incluso, per chi non sviluppa |
| `test/` | prove automatiche |

Il formato del file è spiegato in [FORMATO.md](FORMATO.md). Per collaborare leggi [CONTRIBUTING.md](CONTRIBUTING.md).

## Stato

Le mappe si caricano in gioco. Vanno ancora provati a fondo in partita il comportamento dell'IA, i porti, gli assedi e gli ambienti diversi da Gondor: segnalazioni benvenute.

## Licenza e crediti

Il codice è distribuito con licenza [MIT](LICENSE). La licenza riguarda solo ciò che è stato scritto per questo progetto.

Age of the Ring, le sue mappe e le sue risorse appartengono ai rispettivi autori e non sono coperte dalla licenza MIT. Le mappe generate contengono impostazioni riprese dalle mappe della mod (luci, script di base e `map.ini`): per questo qui non ci sono mappe finite.
