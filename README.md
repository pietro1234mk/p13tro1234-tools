# P13TRO1234 TOOLS

Applicazione gratuita e open source per Windows, Linux e macOS.

## Funzioni della prima versione
- Rilevamento dei giochi installati nelle librerie Steam standard.
- Apertura della cartella del gioco selezionato.
- Importazione di mod da ZIP nella cartella del gioco, con controllo dei percorsi e senza sovrascrivere file esistenti.
- Elenco e rimozione dei file importati e registrati dall'app.
- Catalogo locale di script Lua: vengono conservati, non eseguiti.

## Limiti attuali
La compatibilità delle mod dipende dal singolo gioco. Questa versione non sblocca giochi o DLC, non aggira DRM e non offre cheat universali. Non sono ancora implementati backup/ripristino automatico e interruttori ACCENDI/SPEGNI.

## Avvio da sorgente
Richiede Python 3.10+ e Tkinter:

```bash
python src/p13tro_tools.py
```

## Build
GitHub Actions è configurato per generare build Windows, Linux e macOS con avvio manuale del workflow o quando viene pubblicato un tag `v*`. Con un tag viene inoltre creata una GitHub Release. Le build devono ancora essere eseguite e verificate.

## Licenza
MIT. Vedi [LICENSE](LICENSE).
