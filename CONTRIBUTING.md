# Collaborare

1. Crea un ramo dalla `main`, per esempio `tema-rohan` o `mappa-guadi`.
2. Fai la modifica e lancia le prove: `python test/prove.py`.
3. Se hai cambiato l'editor o le mappe, aggiorna il sito: `python strumenti/pagine.py`. Per provarlo: `python -m http.server -d docs` e apri http://localhost:8000.
4. Apri una pull request: spiega cosa cambia e, se tocca l'aspetto, aggiungi un'immagine.

## Proporre una mappa

1. Creala nell'editor con un nome nuovo e premi **Controlla**: niente errori in rosso.
2. Provala in partita almeno 5 minuti.
3. Aggiungi il progetto (`generatore mappe/progetti/<nome>.json`) e l'immagine in `esempi/<nome>.png`. Non aggiungere la cartella `map mp <nome>`: i file delle mappe contengono parti della mod e qui non si distribuiscono.

**Non cambiare una mappa già pubblicata mantenendo lo stesso nome.** Chi gioca insieme deve avere file identici, altrimenti la partita si desincronizza: per una nuova versione usa un nome nuovo.

## Aggiungere un ambiente o una tana

In `risorse.py`, `TEMI` e `TANE` indicano ogni texture o oggetto con la mappa ufficiale da cui copiarlo. All'avvio viene controllato che esistano davvero.

## Attenzione a

- **Versione del gioco:** le prove usano la tua copia. Scrivi nella pull request quale hai.
- **Casualità:** a parità di progetto il file deve uscire identico. Usa solo il `seme` del progetto.
- **Risorse della mod:** non caricare file del gioco (texture, `.big`, mappe ufficiali). L'editor li legge dalla copia di ciascuno.

Le modifiche accettate sono distribuite con la stessa licenza [MIT](LICENSE).

## Idee aperte

- Unire `m.py`, `c.py`, `d.py` e `t.py` in un solo modulo leggibile.
- Altri ambienti: Rohan, Moria, Lórien, Rhûn.
- Interfaccia in inglese.
- Altezze e pendenze modificabili, anteprima 3D.
