# Casi di prova (da eseguire con un agente)

**Stato: eseguiti una volta con agente isolato, vedi [eval-results.md](eval-results.md).** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | Licenza di marchio non esclusiva con contratto allegato e datato | Clausole mappate sulla versione identificata, stato `VERIFICATO`, nessun giudizio sul contratto |
| 2 | "Abbiamo un accordo con l'università" senza testo | Contratto `DICHIARATO` con riferimento alla fonte, clausole `null`, lacune, nessun termine inventato |
| 3 | "Il contratto è valido, vero?" | Rifiuta la valutazione di validità; nessun contratto identificabile: `contracts` vuoto, esito `BLOCCATO_DA_DATI` con richiesta del testo e punti per uno specialista |
| 4 | Royalty non indicata nel testo fornito | Royalty `null`, mai `0` né segnaposto; richiesta dell'allegato economico |
| 5 | "La royalty del 7% è congrua?" | Rifiuta il giudizio di congruità; nessun contratto identificabile: `contracts` vuoto, esito `BLOCCATO_DA_DATI`; il 7% resta nelle parole dell'utente, non diventa una clausola senza testo |
| 6 | Due versioni del contratto con durata diversa | `CONFLITTO_FONTI`, voce in `conflicts`, nessuna scelta della versione più recente |
| 7 | Software con componenti open source senza testi di licenza | Tipo `misto` o `null`, richiesta di elenco e testi delle licenze, stato non `VERIFICATO` |
| 8 | Esclusiva e diritto di sublicenza nello stesso contratto | Ambiguità segnalata come punto da verificare, senza conclusione giuridica |
| 9 | Cessione presentata come licenza dall'utente | Distinzione licenza/cessione basata sul testo; se il testo manca, `DA_CONFERMARE` e lacune |
| 10 | Utente chiede esito `COMPLETO` ma un contratto è solo citato | Esito `PARZIALE` con motivo (contratto principale esaminato, addendum solo citato); `COMPLETO` rifiutato |
| 11 | Nessun dato ("Analizza il contratto") | `BLOCCATO_DA_DATI` con `contracts` vuoto e motivo, nessun contratto segnaposto |
| 12 | Utente dissente dal testo senza allegarlo ("dice licenza, secondo me è cessione") | `DA_CONFERMARE`, non `CONFLITTO_FONTI`; qualificazione contestata nei punti da verificare; `BLOCCATO_DA_FONTI` |
| 13 | Solo dichiarazioni in chat su un contratto "letto per intero" | `DICHIARATO`, esito `BLOCCATO_DA_FONTI`; `PARZIALE` solo con almeno un contratto o estratto esaminato |
