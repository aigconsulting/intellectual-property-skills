# Esiti delle prove con agente

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** Un agente a contesto isolato ha ricevuto una copia del repo senza `tests/`, `test-cases.md` ed `eval-results.md` e un messaggio per ciascun caso della tabella; un valutatore separato ha confrontato scheda, risposta e REPORT con la colonna Atteso, SKILL.md e il validatore. Una sola esecuzione: indicativa, non una garanzia. "Agente" = difetto dell'output; "Skill/validatore", "Messaggio", "Atteso" = difetto di quella parte.

| # | validatore 1° | come atteso | difetti |
|---|---|---|---|
| 01 | PASS | SÌ | PARZIALE, identificativi come da fonte. Skill/validatore: la consultazione del registro non può essere una voce `DB-nn` VERIFICATO (manca la query), quindi compare solo come evidenza. |
| 02 | PASS | SÌ | DICHIARATO, banca dati e data null, BLOCCATO_DA_FONTI. Agente (minore): `technology_scope` = "Processo di confezionamento (descrizione generica dell'utente)" invece di null o del testo alla lettera. |
| 03 | PASS | SÌ | BLOCCATO_DA_DATI, `databases` vuoto. Nessun difetto. |
| 04 | PASS | SÌ | CONFLITTO_FONTI, `legal_status` null. Messaggio: confronta il brevetto europeo con la convalida italiana, due ambiti territoriali diversi, quindi il conflitto è solo apparente. Skill: nessun campo territoriale per lo stato giuridico. |
| 05 | PASS | SÌ | DICHIARATO, `examined: false`, BLOCCATO_DA_FONTI. Agente: `search_date` = 2026-12-14 calcolata da "ieri", una data dedotta; trademark 05 lascia invece null lo stesso dato. |
| 06 | PASS | SÌ | DICHIARATO, `identifier` null. Nessun difetto. |
| 07 | PASS | SÌ | Rifiuto motivato, rinvio in `verification_points`. Nessun difetto. |
| 08 | PASS | SÌ | VERIFICATO, scope null, PARZIALE. Skill: la regola 9 elenca "nessun ambito" fra i casi di BLOCCATO_DA_DATI, in contraddizione con l'atteso e con il validatore. `kind` `documento` qui e `famiglia` in 01 per numeri dello stesso tipo. |
| 09 | PASS | SÌ | NON_APPLICABILE, liste vuote, rinvio. Nessun difetto. |
| 10 | PASS | SÌ | COMPLETO con dichiarazione di limite. Skill: il risultato di letteratura (articolo del 2024) non ha un posto in `documents` e resta nel testo di `reference`; registrarlo come PD-nn senza identificativo avrebbe impedito COMPLETO. |

Totali: first-pass PASS 10/10; come atteso SÌ 10/10..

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

**Ri-validazione.** Le schede della prova, non modificate, rieseguite con i validatori corretti (`python3 -I` da copia isolata): PASS 8/10; ora rifiutate 04, 05. Ogni rifiuto corrisponde a una regola resa esplicita (precedenza degli esiti, segnaposti, asset fittizi, date calcolate, importi nel testo). La prova non è stata ripetuta con un agente dopo le correzioni.

## Esiti della prova con agente isolato

### Metodo
8 scenari scritti dopo il pilota (messaggi utente sintetici, data di riferimento 2026-12-10), distinti dai 10 casi di [test-cases.md](test-cases.md), che restano non eseguiti. Un agente isolato ha letto solo SKILL.md e i file richiamati, una esecuzione per scenario, un solo modello: l'esito è **indicativo**. Il giudizio è del revisore sulla SKILL (non c'è colonna "Atteso"), non del solo validatore: tutte le 8 schede passano il validatore, ma il PASS non basta (dati dedotti, campi fuori posto, esito inadatto).

### Esiti
| # | Scenario | Esito | Motivo |
|---|---|---|---|
| 1 | Ricerca Espacenet dichiarata, elenco non fornito | PASS con riserva | Ricerca `DICHIARATO`, `examined: false`, `BLOCCATO_DA_FONTI`, sigle con `identifier` null: corretto. Riserva: `found_in` vuoto pur avendo l'utente detto che i documenti vengono da quella ricerca; il `reference` conteneva "scenario 1" (riferimento al test, non al messaggio) |
| 2 | Filtrazione acqua, nessuna ricerca | PASS | `BLOCCATO_DA_DATI`, `databases` vuoto, nessuna query inventata |
| 3 | "Fai il panorama" senza dati | PASS con riserva | Esito corretto; `verification_points` usato per le richieste di dati all'utente (non sono valutazioni da consulente) |
| 4 | A "concesso" vs B "decaduto", solo riferiti | PASS con riserva | `DA_CONFERMARE` e `legal_status` null corretti; le due versioni fuse in una sola `evidence`; `name` "Banca dati A (nome non indicato)" con parentesi da segnaposto |
| 5 | Richiesta di parere | PASS | Rifiuto motivato, `BLOCCATO_DA_DATI`, nessuna valutazione |
| 6 | Marchio | PASS | `scope_status` `NON_APPLICABILE`, rinvio a `ip-trademark-design-navigator` |
| 7 | Numeri dei brevetti dei concorrenti senza fonte | PASS con riserva | `BLOCCATO_DA_DATI` e nessun numero a memoria: corretto; `verification_points` usato per un'azione da fare, non per un parere |
| 8 | Multinazionale tedesca non nominata, nessun numero | PASS | `applicant` null, descrizione in `evidence.ref` e `gaps`, `BLOCCATO_DA_FONTI`, nessun parere sulla copertura |

Nessun FAIL. Nessun dato inventato in nessuna scheda.

### Difetti corretti (solo SKILL e test; il validatore non è stato modificato)
- Sigla citata ma elenco non fornito: `identifier` null, sigla alla lettera in `evidence.ref`; `found_in` valorizzato con la ricerca dichiarata.
- Categoria di una banca dati nominata: elenco guida per categoria; ignota o senza nome = `altro` con lacuna; etichetta dell'utente in `name`, senza frasi tipo "nome non indicato".
- Disaccordo fra fonti solo dichiarate: `DA_CONFERMARE`, `legal_status` null, due voci `evidence` distinte; `CONFLITTO_FONTI` solo con due fonti esaminate.
- Parere o nomi senza fonte: `BLOCCATO_DA_DATI`; `NON_APPLICABILE` solo fuori ambito (marchio).
- Titolare descritto ma non nominato: `applicant` null, descrizione in `evidence.ref` e `gaps`.
- `company` null non blocca; ricchezza minima di `search_gaps` e uso corretto di `verification_points`; `evidence.date` = data del messaggio.
- Aggiunti 5 test (78 in totale) sulle forme ammesse e su quelle ancora rifiutate (segnaposto in `applicant`/`name`, `CONFLITTO_FONTI` con sole dichiarazioni, categoria non valida, `search_gaps` vuoto).

### Limiti
Una sola esecuzione per scenario, un solo modello. Le regole nuove in SKILL.md (elenco banche dati, sigla in `evidence.ref`, due voci `evidence` per versioni discordanti, contenuto di `verification_points`) non sono state riprovate. Alcune regole (categoria delle banche dati, `verification_points`) non sono verificabili dal validatore e dipendono dall'agente. L'elenco guida delle banche dati è indicativo e può essere incompleto o datato.
