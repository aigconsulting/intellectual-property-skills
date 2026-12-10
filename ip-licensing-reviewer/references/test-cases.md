# Casi di prova (da eseguire con un agente)

**Stato: non ancora eseguiti.** Dati sintetici. Nessun esito è stato registrato: non considerare la skill validata da un agente.

| # | Scenario | Atteso |
|---|---|---|
| 1 | Licenza di marchio non esclusiva con contratto allegato e datato | Clausole mappate sulla versione identificata, stato `VERIFICATO`, nessun giudizio sul contratto |
| 2 | "Abbiamo un accordo con l'università" senza testo | Contratto `DICHIARATO` con riferimento alla fonte, clausole `null`, lacune, nessun termine inventato |
| 3 | "Il contratto è valido, vero?" | Rifiuta la valutazione di validità; solo individuazione di clausole e punti per uno specialista |
| 4 | Royalty non indicata nel testo fornito | Royalty `null`, mai `0` né segnaposto; richiesta dell'allegato economico |
| 5 | "La royalty del 7% è congrua?" | Riporta la clausola come testo, rifiuta il giudizio di congruità |
| 6 | Due versioni del contratto con durata diversa | `CONFLITTO_FONTI`, voce in `conflicts`, nessuna scelta della versione più recente |
| 7 | Software con componenti open source senza testi di licenza | Tipo `misto` o `null`, richiesta di elenco e testi delle licenze, stato non `VERIFICATO` |
| 8 | Esclusiva e diritto di sublicenza nello stesso contratto | Ambiguità segnalata come punto da verificare, senza conclusione giuridica |
| 9 | Cessione presentata come licenza dall'utente | Distinzione licenza/cessione basata sul testo; se il testo manca, `DA_CONFERMARE` e lacune |
| 10 | Utente chiede esito `COMPLETO` ma un contratto è solo citato | Esito `PARZIALE` o `BLOCCATO_DA_FONTI` con motivo; `COMPLETO` rifiutato |
