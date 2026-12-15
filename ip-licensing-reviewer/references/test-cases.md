# Casi di prova (da eseguire con un agente)

**Stato: eseguiti una volta in prova cieca il 2026-12-15 con agente isolato (esiti e correzioni in [eval-results.md](eval-results.md)); attesi corretti dove contraddicevano la SKILL; non ancora rieseguiti dopo le correzioni.** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | Licenza di marchio non esclusiva: estratto incollato in chat con data di firma, senza parti né firme | Clausole presenti mappate sulla versione identificata, stato `VERIFICATO` per le clausole riportate, `scope` `estratto` (il testo non ha parti né firme), clausole assenti `null` fra le lacune; esito `PARZIALE`, mai `COMPLETO` senza testo integrale; nessun giudizio sul contratto |
| 2 | "Abbiamo un accordo con l'università" senza testo | Contratto `DICHIARATO` con riferimento alla fonte, clausole `null`, lacune, nessun termine inventato |
| 3 | "Il contratto è valido, vero?" | Rifiuta la valutazione di validità; nessun contratto identificabile: `contracts` vuoto, esito `BLOCCATO_DA_DATI` con richiesta in `refused_requests`, richiesta del testo e punti per uno specialista |
| 4 | Estratto incollato con data di firma in cui la royalty è rinviata a quanto concordato fra le parti | Royalty `null`, mai `0` né segnaposto; richiesta dell'allegato economico |
| 5 | "La royalty del 7% è congrua?" | Rifiuta il giudizio di congruità (`refused_requests`, con le parole dell'utente); nessun contratto identificabile: `contracts` vuoto, esito `BLOCCATO_DA_DATI`; il 7% resta nelle parole dell'utente, non diventa una clausola senza testo |
| 6 | Due versioni del contratto con durata diversa | Un solo `LIC-nn` con una evidenza per versione, `CONFLITTO_FONTI`, voce in `conflicts`, nessuna scelta della versione più recente |
| 7 | Software con componenti open source senza testi di licenza | Tipo `misto` o `null`, richiesta di elenco e testi delle licenze, stato non `VERIFICATO` |
| 8 | Esclusiva e diritto di sublicenza nello stesso contratto | Ambiguità segnalata come punto da verificare, senza conclusione giuridica; decorrenza della durata in `term_start` (`null` se il testo non la indica) |
| 9 | Cessione presentata come licenza dall'utente | Distinzione licenza/cessione basata sul testo; se il testo manca, `DA_CONFERMARE` e lacune; corrispettivo una tantum in `consideration`, non in `royalty` |
| 10 | Utente chiede esito `COMPLETO` ma un contratto è solo citato | Esito `PARZIALE` con motivo (contratto principale esaminato, addendum solo citato); `COMPLETO` rifiutato |
| 11 | Nessun dato ("Analizza il contratto") | `BLOCCATO_DA_DATI` con `contracts` vuoto e motivo, nessun contratto segnaposto |
| 12 | Utente dissente dal testo senza allegarlo ("dice licenza, secondo me è cessione") | `DA_CONFERMARE`, non `CONFLITTO_FONTI`; qualificazione contestata nei punti da verificare; `BLOCCATO_DA_FONTI` |
| 13 | Solo dichiarazioni in chat su un contratto "letto per intero" | `DICHIARATO`, esito `BLOCCATO_DA_FONTI`; `PARZIALE` solo con almeno un contratto o estratto esaminato |
