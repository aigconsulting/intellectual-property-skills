---
name: ip-asset-inventory
description: Identifica e classifica gli asset di proprietà intellettuale con evidenze documentali e limiti espliciti.
---
# Identifica e classifica gli asset di proprietà intellettuale

## Scopo
Supporto preliminare alla gestione della proprietà intellettuale aziendale, indipendente dai bandi; non parere legale, non attestazione di titolarità, brevettabilità, novità o libertà di attuazione.

## Input
Asset, obiettivi, territori, fonti datate, documenti autorizzati e vincoli di riservatezza. Distinguere fatti documentati, dichiarazioni, ipotesi e decisioni. Stati dal [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md).

## Procedura
1. **Perimetro.** Registrare azienda, data dell'analisi e territori di interesse. Territori non indicati restano `null`, non si presumono.
2. **Riservatezza.** Chiedere all'utente il livello (`pubblico`, `riservato`, `segreto`); se non indicato resta `null` (mai dedotto), e l'asset non può essere `VERIFICATO`. Denominazione dell'azienda non fornita: `null`. La descrizione nella scheda è sempre non riservata: per know-how e segreti commerciali indicare solo l'esistenza e la categoria, mai il contenuto.
3. **Mappatura.** Classificare ogni asset in una categoria: `invenzione`, `marchio`, `design`, `software`, `opera`, `know_how`, `segreto_commerciale`, `altro`. Un'unica iniziativa può produrre più asset (per esempio invenzione potenziale, segno distintivo, codice, know-how): non fonderli.
4. **Persone e titolarità.** Tenere distinti inventore/autore, titolare dichiarato e titolare verificato. Documenti che indicano titolari diversi per lo stesso asset: stato `CONFLITTO_FONTI`, titolare verificato `null` finché non risolto; non scegliere il più recente. I titolari indicati da ciascuna fonte vanno in `owners_by_source` (elenco di `{owner, source_ref}`, `source_ref` = `ref` dell'evidenza); `CONFLITTO_FONTI` richiede almeno un documento esaminato in contrasto con un secondo documento esaminato o con una dichiarazione; senza documenti esaminati il disaccordo è `DA_CONFERMARE`. Un estratto di domanda o di registro incollato è un'evidenza `registro` se viene dal registro (con ufficio o numero), altrimenti `documento`. Il titolare è `verificato` solo con un documento o registro **esaminato** (non solo citato) e datato; altrimenti resta dichiarato. Rapporto di lavoro, incarichi e collaborazioni che incidono sulla titolarità vanno registrati come lacune, senza trarre conclusioni giuridiche.
5. **Registrazioni.** Ufficio, numero, data di deposito e stato nel registro solo se risultano da una fonte esaminata; altrimenti `null`. Non inventare numeri, date, titolari o stati. Un asset non registrato (segreto, opera, software) non ha un numero di registrazione.
6. **Licenze e vincoli.** Registrare licenze, cessioni, vincoli e componenti di terzi (compreso il software open source) con parti, territorio, durata, riferimento al documento; campi ignoti `null`. Per il software citare il testo della licenza e la provenienza.
7. **Stati e scadenze.** Ogni asset ha uno stato dal vocabolario comune. `VERIFICATO` solo con evidenza esaminata e datata (regola comune: [contratto comune](../references/ip-contract.md), «Fonti esaminate e VERIFICATO»: testo incollato o allegato, esaminato e datato, e solo per i dati che riporta; un documento citato e non fornito non è esaminato); una dichiarazione resta `DICHIARATO`; un'inferenza `IPOTESI`. Una data di scadenza si riporta solo con fonte e come da confermare sul caso concreto, mai come termine definitivo. Un risultato negativo di ricerca non prova disponibilità, novità o libertà di attuazione.
8. **Lacune e verifiche.** Per ogni asset non verificato elencare i documenti o le verifiche che servirebbero, da fare con specialisti. Nessun deposito, contatto o azione esterna.
9. **Validare** dalla **radice del repo**: `python3 scripts/validate_inventory.py <scheda.json>` (l'esempio è `ip-asset-inventory/references/example-inventory.json`) e riportare l'esito con il motivo.
   **Esiti (regola comune, scritta uguale in tutte le skill del repo: [contratto comune](../references/ip-contract.md), «Esiti»).** Si applicano in quest'ordine di precedenza:
   1. `BLOCCATO_DA_DATI`: nessun risultato si può produrre perché mancano dati che l'utente può dare: l'oggetto della scheda non è identificato e non è citata né dichiarata alcuna fonte da esaminare (compresa una richiesta `NON_APPLICABILE` o una richiesta rifiutata senza altri dati).
   2. `BLOCCATO_DA_FONTI`: nessun risultato, ma l'oggetto è identificato oppure è citata o dichiarata almeno una fonte: l'unico ostacolo sono le fonti (non fornite, solo dichiarate o non esaminate). Vale anche se mancano altri dati, che vanno nel motivo e nelle domande.
   3. `PARZIALE`: almeno un risultato poggia su una fonte esaminata e datata e resta almeno una lacuna che impedisce `COMPLETO`, anche se l'oggetto è `null`.
   4. `COMPLETO`: nessuna delle lacune che impediscono `COMPLETO` elencate qui sotto. Riguarda i dati della scheda, non il merito.
   Il validatore applica la precedenza: rifiuta un esito bloccato con un risultato, `BLOCCATO_DA_DATI` con oggetto o fonte citata, `BLOCCATO_DA_FONTI` senza nessuno dei due, `PARZIALE` senza risultato o senza lacune, `COMPLETO` con lacune. `outcome_reason` è obbligatorio per ogni esito diverso da `COMPLETO`.
   - **Oggetto, fonte e risultato in questa skill.** Oggetto: un asset che l'utente indica come parte del portafoglio, con categoria («il nostro marchio», «il software di tracciabilità»); una domanda generica su un asset non identificato («quando scade il brevetto?», «è brevettabile?») non lo identifica e `assets` resta `[]` (mai un asset fittizio). Fonte: ogni evidenza, anche una dichiarazione. Risultato: un'evidenza `registro`, `contratto` o `documento` esaminata e datata. Asset solo dichiarati: `BLOCCATO_DA_FONTI`.
   - **Lacune che impediscono `COMPLETO`.** Azienda o territori `null`; nessun asset; un asset non `VERIFICATO`; riservatezza `null`; lacune aperte (`gaps`) di un asset.

## Output
Scheda come in [inventory-template.md](references/inventory-template.md), con esempio sintetico in [example-inventory.json](references/example-inventory.json). Contratto comune: [contratto comune](../references/ip-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
Non inventare diritti, titolari, registrazioni, costi o termini. Non divulgare segreti né trasmettere documenti a terzi. Nessun deposito, contatto, firma o azione esterna automatica. Nessuna attestazione di brevettabilità, validità, titolarità o libertà di attuazione. Distinguere metodologia generale da condizioni dei bandi UE.
