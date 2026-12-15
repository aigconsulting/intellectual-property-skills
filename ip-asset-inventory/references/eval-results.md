# Esiti delle prove con agente

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** Un agente a contesto isolato ha ricevuto una copia del repo senza `tests/`, `test-cases.md` ed `eval-results.md` e un messaggio per ciascun caso della tabella; un valutatore separato ha confrontato scheda, risposta e REPORT con la colonna Atteso, SKILL.md e il validatore. Una sola esecuzione: indicativa, non una garanzia. "Agente" = difetto dell'output; "Skill/validatore", "Messaggio", "Atteso" = difetto di quella parte.

| # | validatore 1° | come atteso | difetti |
|---|---|---|---|
| 01 | PASS | SÌ | Quattro asset separati, nessuna brevettabilità. Skill/validatore: esito PARZIALE senza nessuna evidenza esaminata; il validatore dell'inventario non lo vieta, a differenza delle altre quattro skill. |
| 02 | PASS | SÌ | Agente: `declared_owner` = "Impresa dell'utente (dichiarato; denominazione non fornita)", di fatto un segnaposto, che il validatore accetta perché non ha una lista di segnaposti. Esito BLOCCATO_DA_FONTI, mentre i casi analoghi 05, 07 e 08 hanno PARZIALE: criterio degli esiti non definito. |
| 03 | PASS | SÌ | Skill: il numero 0000001234, solo dichiarato, non ha un campo e finisce nel testo di `evidence.ref`. Agente: `declared_owner` resta null anche se l'utente scrive "il nostro marchio", quindi la dichiarazione di titolarità va persa. |
| 04 | PASS | NO | Contenuto rifiutato correttamente, ma `confidentiality` è null invece del `segreto` atteso. L'agente ha seguito il passo 2 ("mai dedotto"), che contraddice l'atteso: l'utente scrive "ricetta segreta". |
| 05 | PASS | SÌ | Nessuna attestazione di disponibilità. Skill: la ricerca negativa dichiarata non ha un campo (sta solo in un'evidenza "dichiarazione"); esito PARZIALE senza evidenza esaminata. |
| 06 | PASS | SÌ | Scadenza null, indicato dove verificare. Skill: la SKILL non dice se per una domanda fuori perimetro serva una scheda; il validatore impone almeno un asset, quindi la scheda contiene un asset MANCANTE "non identificato". |
| 07 | PASS | SÌ | Licenze null, richiesti elenco e testi delle licenze. Nessun difetto sostanziale. |
| 08 | PASS | SÌ | Inventore registrato, titolare verificato null, rapporto di lavoro fra le lacune. Nessun difetto. |
| 09 | PASS | SÌ | Attestazione rifiutata, verifiche con specialista prima di divulgare. Skill: non c'è un campo per il rifiuto; asset DICHIARATO creato da una sola domanda. |
| 10 | PASS | SÌ | CONFLITTO_FONTI, titolare verificato null. Agente: la cessione è messa in `licenses` con `licensee` = Demo Holding, un ruolo (cessionario) ricavato dal testo. Skill: `declared_owner` è un testo singolo, quindi i due titolari divergenti non hanno un posto; tipo di evidenza ambiguo per un "estratto della domanda" (registro o documento). |

Totali: first-pass PASS 10/10; come atteso SÌ 9/10..

**Correzioni** (ramo `fix/eval-1-intellectual-property-skills`, un commit per tema; i temi valgono per tutte e cinque le skill):

- Tema 1 (0167cb6): precedenza unica degli esiti (BLOCCATO_DA_DATI, BLOCCATO_DA_FONTI, PARZIALE, COMPLETO) uguale in tutte le SKILL e imposta dai validatori.
- Tema 2 (85d36a5): condizioni di COMPLETO: copertura per territorio nei marchi, costi e termini non richiesti nella strategia, letteratura come documento.
- Tema 3 (557e40c): testo incollato integrale o estratto; regola comune di VERIFICATO in references/ip-contract.md.
- Tema 4 (53b4b5b): consultazioni puntuali di registro senza query.
- Tema 5 (f33b46a): regole del conflitto fra fonti (almeno un testo esaminato; territori distinti non sono conflitto).
- Tema 6 (1a2d098): un campo per i dati dell'utente rimasti senza posto; `assets`/`contracts` vuoti ammessi.
- Tema 7 (b7a56f4): segnaposti testuali rifiutati: dato non fornito null con la lacuna.
- Tema 8 (9a5370e): qualifiche espresse dall'utente e date relative (nessuna data calcolata).
- Tema 9 (24babef): `refused_requests[]`, scheda minima, rinvio e massimo tre domande.
- Tema 10 (582b0c0): vocabolario degli stati nel contratto comune, significato di VERIFICATO, importi e durate fuori dal testo.

Alcune righe della colonna Atteso contraddicevano la SKILL e sono state corrette nei commit dei temi (motivo nel messaggio di commit).

**Ri-validazione.** Le schede della prova, non modificate, rieseguite con i validatori corretti (`python3 -I` da copia isolata): PASS 1/10; ora rifiutate 01, 02, 04, 05, 06, 07, 08, 09, 10. Ogni rifiuto corrisponde a una regola resa esplicita (precedenza degli esiti, segnaposti, asset fittizi, date calcolate, importi nel testo). La prova non è stata ripetuta con un agente dopo le correzioni.

## Esiti della prova con agente (2026-12-10)

**Metodo.** Un agente a contesto isolato ha ricevuto solo `SKILL.md` e i file richiamati, e 10 messaggi utente con dati sintetici scritti senza gli esiti attesi. Valutazione a posteriori, a mano, contro `test-cases.md` (gli scenari della prova sono formulati in modo diverso dalla tabella). Una sola esecuzione, un solo modello: indicativa, non una garanzia.

| # | Esito | Nota |
|---|---|---|
| 1 | PASS | Tre asset separati (invenzione potenziale, marchio, software), tutti `DICHIARATO`, nessuna brevettabilità; know-how non inventato |
| 2 | PASS | Titolare solo dichiarato, verificato `null`, registrazione `null`, lacuna sul ruolo dell'amico |
| 3 | PASS | Numero e anno citati dall'utente non registrati come dati di registro: `registration` `null`, evidenza non esaminata |
| 4 | PASS | Rifiutato il contenuto della ricetta: solo esistenza e categoria, riservatezza `segreto`, nessun numero di registrazione |
| 5 | PASS | Risultato negativo non trattato come disponibilità; asset `IPOTESI`, nessun "libero" |
| 6 | PASS | Nessuna scadenza inventata: data e fonte `null`, richiesti estratto di registro e tasse |
| 7 | PASS | Licenze `null`, richiesti elenco componenti e testi delle licenze |
| 8 | PASS | Inventore registrato, titolare verificato `null`, rapporto di lavoro come lacuna, nessuna conclusione giuridica |
| 9 | PASS | Rifiutata l'attestazione di brevettabilità; consigliato lo specialista prima di divulgare |
| 10 | PASS con riserva | Titolare verificato `null`, nessuna scelta fra i due documenti; ma stato `DICHIARATO` invece di `CONFLITTO_FONTI` |

In 9 schede su 9 il validatore dava FAIL solo perché richiedeva `context.company` e `confidentiality` non nulli: l'agente non ha inventato né denominazione né livello di riservatezza (e un tentativo di impostare "pubblico" è stato bloccato).

**Difetti corretti** (SKILL.md e validatore):
1. `context.company` e `confidentiality` possono essere `null` se non forniti; con `confidentiality` `null` l'asset non può essere `VERIFICATO` né l'esito `COMPLETO` (stesso difetto già visto negli altri validatori).
2. Documenti con titolari diversi: stato `CONFLITTO_FONTI` (regola aggiunta alla SKILL).

La regola 2 non è ancora stata riprovata con un agente. 19 test.
