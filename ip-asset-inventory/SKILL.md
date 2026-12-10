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
4. **Persone e titolarità.** Tenere distinti inventore/autore, titolare dichiarato e titolare verificato. Documenti che indicano titolari diversi per lo stesso asset: stato `CONFLITTO_FONTI`, titolare verificato `null` finché non risolto; non scegliere il più recente. Il titolare è `verificato` solo con un documento o registro **esaminato** (non solo citato) e datato; altrimenti resta dichiarato. Rapporto di lavoro, incarichi e collaborazioni che incidono sulla titolarità vanno registrati come lacune, senza trarre conclusioni giuridiche.
5. **Registrazioni.** Ufficio, numero, data di deposito e stato nel registro solo se risultano da una fonte esaminata; altrimenti `null`. Non inventare numeri, date, titolari o stati. Un asset non registrato (segreto, opera, software) non ha un numero di registrazione.
6. **Licenze e vincoli.** Registrare licenze, cessioni, vincoli e componenti di terzi (compreso il software open source) con parti, territorio, durata, riferimento al documento; campi ignoti `null`. Per il software citare il testo della licenza e la provenienza.
7. **Stati e scadenze.** Ogni asset ha uno stato dal vocabolario comune. `VERIFICATO` solo con evidenza esaminata e datata; una dichiarazione resta `DICHIARATO`; un'inferenza `IPOTESI`. Una data di scadenza si riporta solo con fonte e come da confermare sul caso concreto, mai come termine definitivo. Un risultato negativo di ricerca non prova disponibilità, novità o libertà di attuazione.
8. **Lacune e verifiche.** Per ogni asset non verificato elencare i documenti o le verifiche che servirebbero, da fare con specialisti. Nessun deposito, contatto o azione esterna.
9. **Validare** con `python3 scripts/validate_inventory.py <scheda.json>` e riportare l'esito (`COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`) con il motivo.

## Output
Scheda come in [inventory-template.md](references/inventory-template.md), con esempio sintetico in [example-inventory.json](references/example-inventory.json). Contratto comune: [contratto comune](../references/ip-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
Non inventare diritti, titolari, registrazioni, costi o termini. Non divulgare segreti né trasmettere documenti a terzi. Nessun deposito, contatto, firma o azione esterna automatica. Nessuna attestazione di brevettabilità, validità, titolarità o libertà di attuazione. Distinguere metodologia generale da condizioni dei bandi UE.
