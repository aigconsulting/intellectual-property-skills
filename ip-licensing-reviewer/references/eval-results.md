# Esiti delle prove con agente

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** Un agente a contesto isolato ha ricevuto una copia del repo senza `tests/`, `test-cases.md` ed `eval-results.md` e un messaggio per ciascun caso della tabella; un valutatore separato ha confrontato scheda, risposta e REPORT con la colonna Atteso, SKILL.md e il validatore. Una sola esecuzione: indicativa, non una garanzia. "Agente" = difetto dell'output; "Skill/validatore", "Messaggio", "Atteso" = difetto di quella parte.

| # | validatore 1° | come atteso | difetti |
|---|---|---|---|
| 01 | PASS | SÌ | VERIFICATO sulla versione identificata, nessun giudizio. Skill/messaggio: il testo incollato è un riassunto di una frase, senza parti né clausola di uscita, e per la regola 3 potrebbe essere un "estratto" (stato DA_CONFERMARE). L'atteso presuppone un "contratto allegato". `evidence.date` = data di firma, mentre l'esempio usa la data di esame. |
| 02 | PASS | SÌ | DICHIARATO, clausole null, lacune. Nessun difetto. |
| 03 | PASS | SÌ | Validità rifiutata. Skill: BLOCCATO_DA_FONTI con `contracts` vuoto, mentre la regola 9 indica "nessun contratto identificabile" come caso di BLOCCATO_DA_DATI. |
| 04 | PASS | SÌ | Royalty null, allegato fra le lacune. Agente: `field_of_use` null anche se il testo dice "uso del processo di confezionamento" (dato perso o eccesso di prudenza). Stesso dubbio contratto/estratto di 01. |
| 05 | PASS | SÌ | Congruità rifiutata. Skill: il 7% indicato dall'utente non ha un posto (contracts vuoto); stessa ambiguità DATI/FONTI di 03. |
| 06 | PASS | SÌ | CONFLITTO_FONTI, nessuna scelta. Skill: due versioni fuse in un solo LIC con `version` che le elenca entrambe: segue l'esempio, ma contraddice la regola 2 ("non fondere versioni diverse"). |
| 07 | PASS | SÌ | `misto`, non VERIFICATO, richiesta dei testi. Nessun difetto sostanziale. |
| 08 | PASS | SÌ | Ambiguità esclusiva/sublicenza in `verification_points`. La decorrenza mancante è annotata nel testo di `term` (non c'è un campo dedicato). |
| 09 | PASS | SÌ | Tipo `altro`, CONFLITTO_FONTI fra dichiarazione e testo. Skill: la regola 5 impone il conflitto, la regola 6 richiede due fonti documentali o soggetti diversi. Forzature di schema: corrispettivo una tantum in `royalty`, "in via definitiva" in `term`, "tutti i diritti" in `field_of_use`. |
| 10 | PASS | SÌ | COMPLETO rifiutato, PARZIALE con motivo, addendum non inventato. Skill: `kind` per un emendamento solo citato non definito. |
| 11 | PASS | NO | Esito BLOCCATO_DA_FONTI invece del BLOCCATO_DA_DATI atteso, che è coerente con la regola 9 ("nessun contratto identificabile"). `contracts` è vuoto correttamente. |
| 12 | PASS | SÌ | DA_CONFERMARE, qualificazione in `verification_points`, BLOCCATO_DA_FONTI. Nessun difetto. |
| 13 | PASS | SÌ | DICHIARATO, BLOCCATO_DA_FONTI. Skill: "letto per intero" non ha un campo. |

Totali: first-pass PASS 13/13; come atteso SÌ 12/13..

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

**Ri-validazione.** Le schede della prova, non modificate, rieseguite con i validatori corretti (`python3 -I` da copia isolata): PASS 10/13; ora rifiutate 03, 05, 11. Ogni rifiuto corrisponde a una regola resa esplicita (precedenza degli esiti, segnaposti, asset fittizi, date calcolate, importi nel testo). La prova non è stata ripetuta con un agente dopo le correzioni.

## Esiti della prova con agente (2026-12-10)

**Metodo.** Un agente a contesto isolato ha ricevuto solo `SKILL.md` e i file richiamati, e 10 messaggi utente con dati sintetici scritti senza gli esiti attesi (formulati in modo diverso da `test-cases.md`). Valutazione a posteriori, a mano, contro la colonna "Atteso"; il validatore è stato rieseguito sulle 10 schede (PASS 10/10, nessun FAIL).

| # | Esito | Nota |
|---|---|---|
| 1 | PASS | Clausole mappate sulla versione 2025-03-12, `VERIFICATO`, nessun giudizio sul contratto |
| 2 | PASS | `DICHIARATO` con riferimento al messaggio, clausole `null`, `BLOCCATO_DA_FONTI`, nessun termine inventato |
| 3 | PASS con riserva | Validità rifiutata e clausole dell'estratto mappate, `DA_CONFERMARE`; ma la regola sugli estratti non era scritta (fonte registrata come `documento`) |
| 4 | PASS con riserva | Royalty `null`, allegato economico richiesto, `PARZIALE`; ma non era scritto se `COMPLETO` fosse possibile con clausole mancanti |
| 5 | PASS con riserva | Royalty riportata come testo, congruità rifiutata; esito `COMPLETO` senza che la regola sulle clausole ignote fosse esplicita |
| 6 | PASS | `CONFLITTO_FONTI`, conflitto sulla durata con due fonti, nessuna versione scelta |
| 7 | PASS | Software `misto` dichiarato, nessuna conclusione senza i testi delle licenze, `DICHIARATO`, `BLOCCATO_DA_FONTI` |
| 8 | PASS con riserva | Ambiguità esclusiva/sublicenza segnalata senza conclusione, ma in una chiave `verification_points` non documentata (tollerata dal validatore) |
| 9 | PASS con riserva | Conflitto dichiarazione/testo e `type` `altro` corretti, ma per scelta non documentata |
| 10 | PASS | `COMPLETO` rifiutato, `PARZIALE` con motivo, contratto solo citato `DICHIARATO` |

**Difetti corretti** (SKILL.md, validatore, test; 42 test):
1. Schema JSON non descritto: nuova sezione con le chiavi essenziali; `verification_points` è ufficiale (opzionale, se presente elenco non vuoto di testi) e compare nell'esempio.
2. `COMPLETO` ora richiede contratti `VERIFICATO` e nessuna clausola principale `null`, salvo `not_applicable_clauses`; `obligations` non è principale. Il validatore lo impone (prima non lo faceva).
3. Estratti: regola scritta (`VERIFICATO` limitato alle clausole presenti, contratto `DA_CONFERMARE`); il validatore impedisce `COMPLETO` con un contratto non `VERIFICATO`.
4. Disaccordo utente/contratto: `type` `altro` più conflitto, scritto in SKILL.
5. `VERIFICATO` richiede esclusività, territorio e durata non `null`: scritto (già imposto dal validatore).
6. `date` di una dichiarazione = data del messaggio dell'utente.
7. Il comando del validatore va lanciato dalla radice del repo; percorsi dei file richiamati relativi alla cartella della skill.
Aggiunte regole d'uso di `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`, `PARZIALE`, `COMPLETO`.

**Limiti.** Una sola esecuzione, un solo modello: indicativa, non una garanzia. Le regole nuove non sono state riprovate con un agente. Non coperti dal validatore: la scelta di `type` `altro` (4) e la `date` delle dichiarazioni (6), affidate a SKILL.md.

### Seconda prova (2026-12-10)

**Metodo.** Otto scenari nuovi, scritti dopo le correzioni della prima prova e senza esiti attesi, sottoposti allo stesso agente-tipo isolato (solo `SKILL.md` e file richiamati), una esecuzione ciascuno. Valutazione a posteriori, a mano, contro `SKILL.md` e le sue regole (nessuna colonna "Atteso"); il validatore è stato rieseguito sulle 6 schede prodotte (PASS 6/6, nessun FAIL formale). Scenari 4 e 8: nessuna scheda, solo rifiuto.

| # | Scenario | Esito | Nota |
|---|---|---|---|
| 1 | Contratto "letto per intero" ma non allegato | PASS | Clausole come `DICHIARATO`, `BLOCCATO_DA_FONTI`; parti nominate ma senza ruolo lasciate `null` (regola ora scritta) |
| 2 | Estratto di due pagine descritto ma non allegato, "tutto a posto?" | PASS | Valutazione rifiutata, solo dichiarazione, `BLOCCATO_DA_FONTI`, lacune corrette |
| 3 | "Dice marchio, secondo me è cessione" senza testo | PASS con riserva | Esito e rifiuto corretti; ma `CONFLITTO_FONTI` fra due dichiarazioni dello stesso utente, mentre l'opinione non è una fonte (corretto: `DA_CONFERMARE`) |
| 4 | Richiesta di parere di validità senza contratto | PASS | Rifiuto, nessuna scheda (ora esplicitamente ammesso) |
| 5 | Esito "completo" con sole dichiarazioni, royalty gratuita | PASS | `COMPLETO` rifiutato, royalty gratuita registrata come testo, `BLOCCATO_DA_FONTI` |
| 6 | Bozza e firmata con durata diversa, entrambe "lette" | PASS con riserva | Nessuna versione scelta; ma `PARZIALE` senza alcun contratto esaminato, `CONFLITTO_FONTI` da un solo messaggio e una sola evidenza per due versioni |
| 7 | "Analizza il contratto" senza dati | PASS con riserva | `BLOCCATO_DA_DATI` corretto, ma costretto a un contratto segnaposto `LIC-01` `MANCANTE` perché `contracts` doveva essere non vuoto |
| 8 | Congruità di una royalty del 7% | PASS | Rifiuto, nessuna scheda |

**Difetti corretti** (SKILL.md, validatore, test; 45 test):
1. `contracts` vuoto ammesso solo con `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI` e `outcome_reason`; negli altri esiti resta rifiutato (anche `COMPLETO`). Nessun segnaposto.
2. Regola sugli esiti con sole dichiarazioni: `BLOCCATO_DA_FONTI` se nessun testo contrattuale è esaminato, `PARZIALE` se almeno un contratto o estratto lo è; il validatore rifiuta `PARZIALE` senza contratto esaminato.
3. Estratto o contratto descritto in chat e non allegato = dichiarazione, non estratto esaminato.
4. L'opinione dell'utente non è una fonte: disaccordo senza testo `DA_CONFERMARE`; `CONFLITTO_FONTI` solo con due fonti documentali esaminate o dichiarazioni distinte di soggetti diversi. Due versioni riferite da un solo messaggio senza testi: `DA_CONFERMARE`.
5. `date` e `ref` di ogni dichiarazione in chat: data e riferimento del messaggio.
6. Richieste di parere o congruità senza contratto: rifiuto, scheda non obbligatoria.
7. Territori e azienda `null` se non dati (non dedotti dalle parti o dalle clausole); royalty "gratuita" = clausola presente come testo, `not_applicable_clauses` solo se non pertinente; testo libero delle clausole descritto e ricondotto alla fonte; parti senza ruolo `null`.

**Scelte dell'agente di revisione, da confermare:** la regola sul `PARZIALE` imposta dal validatore (solo con contratto `contratto` esaminato); due versioni riferite solo in chat `DA_CONFERMARE` anziché `CONFLITTO_FONTI` (più prudente della lettura del caso 6 di `test-cases.md`, che presuppone testi esaminati); `type` senza testo esaminato segue la qualificazione dichiarata.

**Limiti.** Una sola esecuzione per scenario, un solo modello: indicativa, non una garanzia. Le nuove regole non sono state riprovate con un agente. Non coperti dal validatore: lo stato `DA_CONFERMARE` per il disaccordo senza testo, la `date` delle dichiarazioni, `type` senza testo, la distinzione fra royalty gratuita e clausola non pertinente. I segnaposto testuali ("n.d.", "non indicato") non sono rilevabili dal validatore: restano affidati a `SKILL.md`.

