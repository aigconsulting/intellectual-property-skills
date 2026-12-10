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
