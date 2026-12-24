# P13TRO1234 TOOLS

Applicazione gratuita per **Windows e Linux** con dashboard multicolore **Fusione Tools**.

## Funzioni

- **Libreria Giochi:** rileva i giochi Steam installati, mostra il relativo AppID e permette di cercare per nome o ID.
- **Giochi non Steam:** aggiungi manualmente un gioco scegliendo la sua cartella; puoi anche associargli uno Steam AppID.
- **Importazione cartelle:** importa una cartella che contiene file di mod o Lua tramite selezione della cartella oppure trascinamento nell'area dedicata (quando il sistema desktop supporta il drag-and-drop).
- **Mod Manager:** importa ZIP o cartelle nel gioco selezionato; controlla i percorsi e non sovrascrive i file già esistenti.
- **ACCENDI / SPEGNI:** sposta i file della mod in un'area locale dell'app e li ripristina quando la riattivi.
- **DISINSTALLA e BACKUP:** rimuove i soli file registrati dalla app e crea backup ZIP delle mod gestite.
- **Lua Tools:** importa singoli script o intere cartelle Lua nel catalogo locale. Gli script vengono archiviati, non eseguiti.
- **Fix manuali:** selezioni tu quali strumenti avviare. Nessun fix viene applicato automaticamente all'apertura.
- **Tool Fusion:** avvia in sequenza le scorciatoie selezionate.
- **Compatibilità:** controlla la presenza dei file registrati e segnala quelli mancanti.

## Importante

- Quando importi una cartella composta solo da file `.lua`, puoi scegliere se archiviarla nel catalogo Lua oppure installarla come mod nel gioco selezionato.
- Una mod può richiedere una struttura di cartelle o una versione specifica del gioco. La presenza dei file non garantisce che la mod venga caricata correttamente.
- L'app evita di sovrascrivere file esistenti; quindi non può ripristinare file originali che non ha mai sostituito.
- I fix sono strumenti manuali: la verifica dell'integrità dei file del gioco viene eseguita da Steam.
- L'app non sblocca giochi o DLC, non aggira DRM e non crea cheat universali.

## Avvio da sorgente

Richiede Python 3.10+, Tkinter e (per il trascinamento) tkinterdnd2:

```bash
python -m pip install tkinterdnd2
python src/p13tro_tools.py
```

## Build

GitHub Actions compila gli eseguibili Windows e Linux. Le build vengono avviate al push su `main`, manualmente o con un tag `v*`.

## Licenza

MIT. Vedi [LICENSE](LICENSE).
