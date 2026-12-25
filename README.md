# P13TRO1234 TOOLS

Applicazione gratuita **solo per Windows e Linux**. La versione 1.0.0.0.7 usa i moduli già presenti nel progetto come base; non incorpora copie dei programmi esterni. La versione **1.0.0.0.7** integra in un unico menu le aree compatibili DDI Tools, Lua Tools, Steam Tools e Project Light, con dashboard multicolore **Fusione Tools**.

## Interfaccia

- **Navigazione laterale** ispirata all'organizzazione di SteamTools, con pagine Home, Game Store, Libreria, Mod Manager, Lua Tools, Fix, Compatibilità, Tool Fusion e Impostazioni.
- **Moduli del progetto riutilizzati:** il catalogo Lua online già presente, la libreria giochi, la gestione mod, i backup e la diagnostica restano implementati nel codice di P13TRO1234 TOOLS. Le funzioni esterne vengono integrate come comportamenti compatibili, non copiando codice senza autorizzazione.

## Personalizzazione e lingue

- **Lingua interfaccia:** 10 opzioni selezionabili (Italiano, English, Español, Français, Deutsch, Português, Polski, Русский, 日本語 e 中文). Le traduzioni integrate coprono le principali schede, etichette e azioni; alcuni messaggi tecnici e dialoghi possono rimanere nella lingua originale o in inglese.
- **Sfondo personalizzato:** scegli dal computer un'immagine PNG, JPG, GIF, BMP o WebP; puoi rimuoverla in qualsiasi momento.
- **Preferenze locali:** lingua e percorso dello sfondo sono salvati in `settings.json` dentro la cartella dati dell'app. L'immagine non viene caricata online.

## Funzioni

- **Game Store:** cerca il catalogo Steam per nome o AppID, mostra schede con dettagli e apre la pagina ufficiale del gioco. Non scarica giochi.
- **Libreria Giochi:** rileva i giochi Steam installati, mostra il relativo AppID e permette di cercare per nome o ID.
- **Collega gioco:** associa un risultato dello Store alla cartella di installazione già presente sul computer; i giochi non vengono scaricati dall'app.
- **Giochi non Steam:** aggiungi manualmente un gioco scegliendo la sua cartella; puoi anche associargli uno Steam AppID.
- **Importazione cartelle:** dalla Libreria locale o dall'area drag-and-drop dello Store importa cartelle con mod/Lua o archivi ZIP. Prima seleziona il gioco di destinazione; l'app chiede conferma prima di copiare i file.
- **Mod Manager:** importa ZIP o cartelle nel gioco selezionato; controlla i percorsi e non sovrascrive i file già esistenti.
- **ACCENDI / SPEGNI:** sposta i file della mod in un'area locale dell'app e li ripristina quando la riattivi.
- **DISINSTALLA e BACKUP:** rimuove i soli file registrati dalla app e crea backup ZIP delle mod gestite.
- **Lua Tools Online:** cerca repository Lua pubblici su GitHub, mostra la licenza dichiarata e scarica i file `.lua` nel catalogo locale. Il download richiede conferma; gli script vengono archiviati e non eseguiti.
- **Fix manuali:** scegli quali strumenti eseguire oppure importa manualmente un pacchetto fix da ZIP/cartella nel gioco selezionato. L'app chiede conferma e non applica fix all'avvio.
- **Tool Fusion 1.0.0.0.5:** menu unificato con collegamenti funzionanti a diagnostica DDI, catalogo Lua, Game Store e libreria Steam, fix manuali Project Light, Mod Manager e backup. Le voci aprono le funzioni interne corrispondenti; non sono copie o integrazioni binarie dei software originali.
- **Compatibilità:** controlla la presenza dei file registrati e segnala quelli mancanti.

## Importante

- Quando importi una cartella composta solo da file `.lua`, puoi scegliere se archiviarla nel catalogo Lua oppure installarla come mod nel gioco selezionato.
- Una mod può richiedere una struttura di cartelle o una versione specifica del gioco. La presenza dei file non garantisce che la mod venga caricata correttamente.
- L'app evita di sovrascrivere file esistenti; quindi non può ripristinare file originali che non ha mai sostituito.
- I fix vengono installati solo quando li selezioni e confermi: puoi importarli da ZIP o cartella nel gioco scelto. Non esiste un fix universale: usa pacchetti compatibili con quel gioco e quella versione. La verifica dell'integrità dei file viene eseguita da Steam.
- La ricerca nello Store usa i servizi JSON del catalogo Steam: richiede Internet e può essere soggetta a modifiche o limitazioni del servizio.
- L'app non sblocca giochi o DLC, non aggira DRM e non crea cheat universali.

## Avvio da sorgente

Richiede Python 3.10+, Tkinter, Pillow e (per il trascinamento) tkinterdnd2:

```bash
python -m pip install tkinterdnd2 Pillow
python src/p13tro_tools.py
```

## Build

GitHub Actions compila gli eseguibili Windows e Linux. Le build vengono avviate al push su `main`, manualmente o con un tag `v*`.

## Licenza

MIT. Vedi [LICENSE](LICENSE).
