# Esiti della prova con agente (2026-12-10)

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

## Seconda prova (2026-12-10)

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

