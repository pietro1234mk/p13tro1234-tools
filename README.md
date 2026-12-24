# P13TRO1234 TOOLS

Applicazione gratuita per **Windows e Linux** con dashboard multicolore e schermata **Fusione Tools**.

## Funzioni integrate
- Dashboard multicolore con sezioni Giochi, Mod Manager, Lua Tools, Tool Fusion, Fix & Utilities e Compatibilità.
- Rilevamento dei giochi installati nelle librerie Steam standard e ricerca per nome.
- Apertura della cartella del gioco e avvio di Steam.
- Importazione di mod da ZIP nella cartella del gioco selezionato, con controllo dei percorsi e senza sovrascrivere file esistenti.
- ACCENDI/SPEGNI delle mod importate: i file gestiti vengono spostati in un'area locale dell'app e ripristinati quando si riattiva la mod.
- Disinstallazione dei file registrati dall'app.
- Backup ZIP dei file delle mod gestite.
- Catalogo locale per importare e organizzare script Lua; gli script non vengono eseguiti.
- Tool Fusion: avvio in sequenza delle scorciatoie selezionate.
- Controllo dei file registrati e indicazione di file mancanti.
- Collegamento alle istruzioni per la verifica dei file tramite Steam.

## Limiti e sicurezza
La compatibilità delle mod dipende dal singolo gioco. Il controllo compatibilità verifica i file, non garantisce il funzionamento in gioco. L'app non sblocca giochi o DLC, non aggira DRM e non crea cheat universali. Non sovrascrive i file già presenti durante l'importazione ZIP; per questo non può ripristinare file originali che non ha mai sostituito.

## Avvio da sorgente
Richiede Python 3.10+ e Tkinter:

```bash
python src/p13tro_tools.py
```

## Build
GitHub Actions compila gli eseguibili Windows e Linux. Le build vengono avviate al push su `main`, manualmente o con un tag `v*`.

## Licenza
MIT. Vedi [LICENSE](LICENSE).
