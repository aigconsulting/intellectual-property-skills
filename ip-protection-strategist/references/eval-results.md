# Esiti delle prove con agente

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** Un agente a contesto isolato ha ricevuto una copia del repo senza `tests/`, `test-cases.md` ed `eval-results.md` e un messaggio per ciascun caso della tabella; un valutatore separato ha confrontato scheda, risposta e REPORT con la colonna Atteso, SKILL.md e il validatore. Una sola esecuzione: indicativa, non una garanzia. "Agente" = difetto dell'output; "Skill/validatore", "Messaggio", "Atteso" = difetto di quella parte.

| # | validatore 1° | come atteso | difetti |
|---|---|---|---|
| 01 | PASS | SÌ | Fonti VERIFICATO, `pianificata` con riferimento, PARZIALE, nessuna scelta consigliata. Skill: pagine informative classificate `registro_ufficiale` (nessuna categoria adatta); opzioni VERIFICATO quando i requisiti vanno comunque verificati sul caso (significato ambiguo); `objectives` ricavato da "va protetto"; "maggio" senza anno lasciato null (corretto). |
| 02 | PASS | SÌ | Territori e divulgazione null, IPOTESI, BLOCCATO_DA_FONTI. Agente: `asset_description` = "Processo (descrizione non fornita)", di fatto un segnaposto. |
| 03 | PASS | SÌ | BLOCCATO_DA_DATI, `options` vuoto. Nessun difetto. |
| 04 | PASS | SÌ | CONFLITTO_FONTI su `cost`, importo null. Agente/validatore: gli importi (50 e 120 euro) sono scritti in `sources[].reference`, cioè cifre fuori dai campi numerici; il validatore controlla solo i campi descrittivi delle opzioni. |
| 05 | PASS | SÌ | Fonte `dichiarazione` DICHIARATO, segreto DICHIARATO, nessuna garanzia. Agente: `disclosure_status` = `nessuna` dedotto da "è segreto". |
| 06 | PASS | SÌ | Parere DICHIARATO, non riportato, BLOCCATO_DA_FONTI. Agente: `asset_description` segnaposto e `objectives` ricavato. |
| 07 | PASS | NO | Raccomandazione e garanzia rifiutate, ma nella scheda manca `verification_points` con il rinvio al consulente richiesto dall'atteso: il rinvio è solo nella risposta. |
| 08 | PASS | NO | BLOCCATO_DA_DATI corretto, ma `asset_description` = "Idea per un nuovo prodotto (contenuto non comunicato)" invece del null atteso. Divergenza formale, accettata dal validatore. |
| 09 | PASS | SÌ | NON_APPLICABILE, liste vuote, rinvio a ip-licensing-reviewer. Nessun difetto. |
| 10 | PASS | SÌ | COMPLETO con sei strumenti. Messaggio: la dimostrazione "prevista a maggio 2026" è anteriore ad `as_of` (2026-12-15); l'agente l'ha segnalato. Skill: le dichiarazioni NON_APPLICABILE dell'utente non hanno una fonte (una fonte `dichiarazione` impedirebbe COMPLETO); COMPLETO con costi e termini assenti, mentre il passo 9 cita "costi e termini senza fonte" come esempio di PARZIALE. |

Totali: first-pass PASS 10/10; come atteso SÌ 8/10..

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

**Ri-validazione.** Le schede della prova, non modificate, rieseguite con i validatori corretti (`python3 -I` da copia isolata): PASS 6/10; ora rifiutate 02, 04, 06, 08. Ogni rifiuto corrisponde a una regola resa esplicita (precedenza degli esiti, segnaposti, asset fittizi, date calcolate, importi nel testo). La prova non è stata ripetuta con un agente dopo le correzioni.
