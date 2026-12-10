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
3. **Evidenze.** Per ogni contratto elencare le fonti con riferimento, tipo (`contratto`, `documento`, `registro`, `dichiarazione`), data e se la fonte è stata **esaminata** o solo citata. Una dichiarazione dell'utente resta `DICHIARATO` e richiede il riferimento alla fonte. `VERIFICATO` solo con contratto o documento esaminato e datato.
4. **Mappatura delle clausole.** Riportare, sulla versione identificata: diritti concessi, esclusività (`esclusiva`, `non_esclusiva`, `co_esclusiva`), campo d'uso, territorio, durata, sublicenze (`ammesse`, `vietate`, `con_consenso`), royalty, obblighi e clausole di uscita. Ciò che non risulta dal documento è `null`: mai un segnaposto né `0`. Una royalty si riporta come testo della clausola, senza giudicarne la congruità.
5. **Distinzioni.** Distinguere licenza da cessione, background da risultati (`background`, `risultati`, `misto`) e software open source da materiale proprietario (`open_source`, `proprietario`, `misto`); per l'open source citare il testo della licenza. Il titolare dell'asset resta quello dell'inventario: qui si registrano solo le indicazioni contrattuali.
6. **Conflitti.** Clausole o fonti discordanti (per esempio due versioni con durata o esclusività diverse): stato `CONFLITTO_FONTI`, voce in `conflicts` con le fonti in contrasto; non scegliere la versione più recente né la più favorevole.
7. **Ambiguità e incompatibilità.** Segnalare ambiguità e incompatibilità fra clausole (per esempio esclusiva e sublicenza, territorio e cessione) come punti da verificare con uno specialista, senza conclusioni giuridiche e senza usare le categorie "valido", "legittimo", "conforme".
8. **Stati e lacune.** Ogni contratto ha uno stato dal vocabolario comune (elencato in Input). Per ogni contratto non `VERIFICATO` elencare documenti e verifiche mancanti. Nessuna firma, contatto o azione esterna.
9. **Validare** con `python3 scripts/validate_licensing.py <scheda.json>` e riportare l'esito (`COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`) con il motivo. `COMPLETO` è incompatibile con un contratto non esaminato.

## Output
Scheda come in [licensing-template.md](references/licensing-template.md), con esempio sintetico in [example-licensing.json](references/example-licensing.json). Contratto comune: [contratto comune](../references/ip-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
Non è un parere legale: nessuna valutazione di validità, legittimità, conformità o congruità delle royalty. Non inventare diritti, titolari, registrazioni, costi o termini. Non divulgare segreti né trasmettere documenti a terzi. Nessun deposito, contatto, firma o azione esterna automatica. Distinguere metodologia generale da condizioni dei bandi UE.
