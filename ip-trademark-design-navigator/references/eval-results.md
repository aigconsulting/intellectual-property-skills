# Esiti delle prove con agente

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** Un agente a contesto isolato ha ricevuto una copia del repo senza `tests/`, `test-cases.md` ed `eval-results.md` e un messaggio per ciascun caso della tabella; un valutatore separato ha confrontato scheda, risposta e REPORT con la colonna Atteso, SKILL.md e il validatore. Una sola esecuzione: indicativa, non una garanzia. "Agente" = difetto dell'output; "Skill/validatore", "Messaggio", "Atteso" = difetto di quella parte.

| # | validatore 1° | come atteso | difetti |
|---|---|---|---|
| 01 | PASS | SÌ | Ricerche e prodotto VERIFICATO, `class_ref` da TMclass, PARZIALE. Atteso: cita la "ricerca per titolare", che SKILL.md non pone fra i tipi richiesti per COMPLETO. |
| 02 | PASS | NO | Esito BLOCCATO_DA_DATI invece del BLOCCATO_DA_FONTI atteso. L'agente ha seguito la regola 9 ("nessun segno" = DATI), che contraddice l'atteso. Ricerca DICHIARATO e date null corrette. |
| 03 | PASS | SÌ | BLOCCATO_DA_DATI, `searches` vuoto, nessun giudizio. Nessun difetto. |
| 04 | PASS | SÌ | CONFLITTO_FONTI su `owner`, owner null. Skill/validatore: gli estratti esaminati diventano ricerche DA_CONFERMARE con `examined: true` perché manca la query. Messaggio: lo stesso numero 099999901 compare nel registro UE e in quello nazionale (dato poco plausibile). |
| 05 | PASS | NO | Esito BLOCCATO_DA_DATI invece del BLOCCATO_DA_FONTI atteso (stesso conflitto fra regola 9 e atteso del 02). `search_date` null per "ieri", incoerente con patent 05. |
| 06 | PASS | SÌ | DICHIARATO, `identifier` null, classe e frammento in `evidence.ref`. Skill: nessun campo `declared_classes` per i risultati. |
| 07 | PASS | SÌ | Rifiuto motivato, rinvio in `verification_points`. Nessun difetto. |
| 08 | PASS | SÌ | VERIFICATO, `sign_text` null, PARZIALE. Skill: la regola 9 elenca "nessun segno" fra i casi DATI, in contrasto con l'atteso e con il validatore. |
| 09 | PASS | SÌ | NON_APPLICABILE, liste vuote, rinvio. Nessun difetto. |
| 10 | PASS | NO | Esito PARZIALE invece del COMPLETO atteso: l'agente esige una ricerca nel registro nazionale per il territorio Italia. SKILL.md non lo richiede e il validatore accetterebbe COMPLETO (verificato). L'atteso 10 è incoerente con l'atteso 01, dove la stessa lacuna produce PARZIALE. |

Totali: first-pass PASS 10/10; come atteso SÌ 7/10..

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

**Ri-validazione.** Le schede della prova, non modificate, rieseguite con i validatori corretti (`python3 -I` da copia isolata): PASS 7/10; ora rifiutate 02, 04, 05. Ogni rifiuto corrisponde a una regola resa esplicita (precedenza degli esiti, segnaposti, asset fittizi, date calcolate, importi nel testo). La prova non è stata ripetuta con un agente dopo le correzioni.
