---
name: ip-licensing-reviewer
description: Analizza preliminarmente licenze, titolarità e trasferimento tecnologico con evidenze documentali e limiti espliciti.
---
# Analizza preliminarmente licenze, titolarità e trasferimento tecnologico

## Scopo
Supporto preliminare alla revisione di licenze, cessioni e accordi di trasferimento tecnologico, indipendente dai bandi. Individua e confronta clausole; **non è un parere legale**: nessuna valutazione di validità, legittimità, conformità o congruità economica del contratto.

## Input
Contratti o estratti autorizzati (con versione e data), asset coinvolti, parti, territori, obiettivi e vincoli di riservatezza. Distinguere fatti documentati, dichiarazioni, ipotesi e decisioni. Stati dal [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md): `VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`.

## Procedura
1. **Perimetro.** Registrare azienda, data dell'analisi e territori di interesse. Dati non forniti restano `null`, non si presumono.
2. **Identificazione del contratto.** Per ogni accordo: tipo (`licenza`, `cessione`, `sublicenza`, `trasferimento_tecnologico`, `altro`), parti, asset collegato (ID `IP-nn` se noto) e **versione contrattuale identificata** (data, numero di emendamento). Versione non nota: `null`. Non fondere versioni diverse.
3. **Evidenze.** Per ogni contratto elencare le fonti con riferimento, tipo (`contratto`, `documento`, `registro`, `dichiarazione`), data e se la fonte è stata **esaminata** o solo citata. Una dichiarazione dell'utente in chat è sempre `DICHIARATO`, mai `VERIFICATO`, con riferimento al messaggio e `date` = data del messaggio dell'utente (`examined: false`). `VERIFICATO` solo con contratto o documento esaminato e datato, ed esclusività, territorio e durata non `null`. Un contratto esaminato solo come **estratto** si registra come fonte `contratto` con `ref` che indica l'estratto (articoli e data): `VERIFICATO` vale solo per le clausole presenti nell'estratto, ma lo stato del contratto è `DA_CONFERMARE` e le lacune elencano il testo integrale e le clausole mancanti.
4. **Mappatura delle clausole.** Riportare, sulla versione identificata: diritti concessi, esclusività (`esclusiva`, `non_esclusiva`, `co_esclusiva`), campo d'uso, territorio, durata, sublicenze (`ammesse`, `vietate`, `con_consenso`), royalty, obblighi e clausole di uscita. Ciò che non risulta dal documento è `null` (per esempio una royalty rinviata a un allegato non fornito): mai un segnaposto né `0`; l'allegato mancante va nelle lacune. Una royalty si riporta come testo della clausola, senza giudicarne la congruità.
5. **Distinzioni.** Distinguere licenza da cessione, background da risultati (`background`, `risultati`, `misto`) e software open source da materiale proprietario (`open_source`, `proprietario`, `misto`); per l'open source citare il testo della licenza. Il titolare dell'asset resta quello dell'inventario: qui si registrano solo le indicazioni contrattuali. Se l'utente qualifica l'accordo in modo diverso dal testo (per esempio "licenza" ma il testo cede la titolarità), `type` è `"altro"` e si registra un conflitto fra la dichiarazione e l'articolo, con stato `CONFLITTO_FONTI`.
6. **Conflitti.** Clausole o fonti discordanti (per esempio due versioni con durata o esclusività diverse): stato `CONFLITTO_FONTI`, voce in `conflicts` con le fonti in contrasto; non scegliere la versione più recente né la più favorevole.
7. **Ambiguità e incompatibilità.** Segnalare ambiguità e incompatibilità fra clausole (per esempio esclusiva e sublicenza, territorio e cessione) come punti da verificare con uno specialista nella chiave di primo livello `verification_points` (elenco di testi), senza conclusioni giuridiche e senza usare le categorie "valido", "legittimo", "conforme".
8. **Stati e lacune.** Ogni contratto ha uno stato dal vocabolario comune (elencato in Input). Per ogni contratto non `VERIFICATO` elencare documenti e verifiche mancanti. Nessuna firma, contatto o azione esterna.
9. **Validare** dalla **radice del repo**: `python3 scripts/validate_licensing.py <scheda.json>` (l'esempio è `ip-licensing-reviewer/references/example-licensing.json`) e riportare l'esito con il motivo (`outcome_reason` obbligatorio se non `COMPLETO`):
   - `BLOCCATO_DA_DATI`: nessun risultato producibile per mancanza di dati (per esempio nessun contratto identificabile).
   - `BLOCCATO_DA_FONTI`: manca un documento necessario, non fornito o non esaminabile (solo dichiarazioni o citazioni).
   - `PARZIALE`: risultati con lacune dichiarate (estratti, clausole ignote, conflitti, contratti solo citati).
   - `COMPLETO`: solo se azienda e territori sono indicati, ogni contratto è `VERIFICATO` con contratto esaminato, nessun contratto è in `CONFLITTO_FONTI` o `MANCANTE` e nessuna clausola principale (esclusività, campo d'uso, territorio, durata, sublicenze, royalty, uscita) è `null`, salvo se elencata in `not_applicable_clauses` del contratto. Con una royalty mancante l'esito non è `COMPLETO`.

## Schema JSON (chiavi essenziali)
- Radice: `context` (`company`, `as_of` data ISO completa, `territories` o `null`), `outcome`, `outcome_reason`, `contracts` (elenco non vuoto), `verification_points` (opzionale; se presente elenco non vuoto di testi).
- Ogni contratto: `id` (`LIC-nn`), `type`, `asset_id` (`IP-nn` o `null`), `licensor`, `licensee`, `version`, `background_results`, `software_kind`, `clauses`, `conflicts` (`topic` e almeno due `sources`; `[]` se nessuno), `evidence`, `status`, `gaps` (obbligatorie se non `VERIFICATO`), `not_applicable_clauses` (opzionale).
- `clauses`: `exclusivity`, `sublicensing` (valori ammessi sopra), `field_of_use`, `territory`, `term`, `royalty`, `exit` (testo o `null`), `obligations` (elenco o `null`). Tutte le chiavi sono presenti; l'ignoto è `null`.
- `evidence`: `ref`, `kind`, `date` (AAAA, AAAA-MM, AAAA-MM-GG o `null`), `examined` (booleano).
- Sono rifiutati i campi di parere (validità, conformità, congruità).

## Output
Scheda come in [licensing-template.md](references/licensing-template.md), con esempio sintetico in [example-licensing.json](references/example-licensing.json). Contratto comune: [contratto comune](../references/ip-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
Non è un parere legale: nessuna valutazione di validità, legittimità, conformità o congruità delle royalty. Non inventare diritti, titolari, registrazioni, costi o termini. Non divulgare segreti né trasmettere documenti a terzi. Nessun deposito, contatto, firma o azione esterna automatica. Distinguere metodologia generale da condizioni dei bandi UE.
