# Il formato `.map`

Ricavato leggendo le mappe ufficiali; non è documentazione ufficiale. Numeri little-endian. Una mappa è una cartella `map mp <nome>` in `%APPDATA%\Age of the Ring\maps`.

| File | Uso |
|---|---|
| `<cartella>.map` | terreno e oggetti |
| `.tga`, `_art.tga`, `_pic.tga` | immagini 128x128, 160x160, 256x192 |
| `map.ini` | nebbia, locande della regione, impostazioni IA |
| `map.str` | titolo e descrizione: chiave `Map:MAPMP<nome senza spazi>` |

## Contenitore

- Inizia con `EAR\0` (compresso RefPack) oppure `CkMp` (non compresso: il gioco lo accetta, ed è ciò che scriviamo).
- Segue la tabella dei nomi (id, testo), poi i blocchi: id `u32`, versione `u16`, lunghezza `u32`, dati.

## Terreno

- Una cella vale 10 unità. Attorno all'area giocabile c'è un bordo di 30 celle.
- `HeightMapData` v5: altezze `u16`, 25,6 = 1 unità. Pendio non percorribile: oltre 6 unità di dislivello in una cella.
- `BlendTileData` v18, per cella: texture `u16`, sfumatura, sfumatura a tre e scarpata `u32`, cinque mappe di bit (la prima è l'impercorribilità), un byte, e infine la **mappa di visibilità: tutta a `0xFF`, altrimenti il terreno si vede nero**.
- Poi elenco texture e descrittori di sfumatura da 18 byte (numero finale 2061107200).
- `StandingWaterAreas` v2: poligoni d'acqua con la loro quota.

## Oggetti

`ObjectsList` v3: nome, posizione, angolo e proprietà tipizzate. I giocatori partono dai waypoint `Player_1_Start` … `Player_8_Start`.

- `FarmTemplate`: indica all'IA dove costruire l'economia.
- `ShipWright`: porto conquistabile. Va su una base piana circa 2 unità sotto il livello dell'acqua, rivolto verso l'acqua (angolo 0 = est).
- Locande, fuochi, avamposti e porti hanno vicino una `CaptureFlag`.
