# Esiti della prova con agente (2026-12-10)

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
