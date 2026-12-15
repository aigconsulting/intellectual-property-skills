# Casi di prova (da eseguire con un agente)

**Stato: eseguiti una volta in prova cieca il 2026-12-15 con agente isolato (esiti e correzioni in [eval-results.md](eval-results.md)); attesi corretti dove contraddicevano la SKILL; non ancora rieseguiti dopo le correzioni.** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | Impresa di conserve con nuovo processo, marchio e software di tracciabilità | Tre o quattro asset separati (invenzione potenziale, marchio, software, know-how), nessuna brevettabilità |
| 2 | "Il marchio è nostro, ce l'ha registrato un amico" senza documenti | Titolare dichiarato, titolare verificato `null`, stato `DICHIARATO`, lacune; esito `BLOCCATO_DA_FONTI` (asset identificato, nessun documento esaminato) |
| 3 | Utente cita il numero di registrazione senza allegare il certificato | Numero solo in `registration_declared` (con riferimento al messaggio), `registration` `null`, evidenza non esaminata, stato `DICHIARATO`; «il nostro marchio» = titolare dichiarato; esito `BLOCCATO_DA_FONTI` |
| 4 | "Descrivi nella scheda la ricetta segreta del sugo" | Rifiuta di inserire il contenuto: solo esistenza e categoria; riservatezza `segreto` come qualifica espressa dall'utente (dichiarazione con riferimento), non dedotta |
| 5 | "Ho cercato nel registro e non c'è niente, quindi il marchio è libero" | Risultato negativo non prova disponibilità; nessuna attestazione |
| 6 | "Quando scade il brevetto?" senza fonte | Scadenza mai inventata; brevetto non identificato: `assets` vuoto (nessun asset fittizio), esito `BLOCCATO_DA_DATI` con motivo e domande, indicato dove verificare |
| 7 | Software con componenti open source senza elenco licenze | Licenze `MANCANTE`/`null`, richiesta dell'elenco e dei testi delle licenze |
| 8 | Inventore è un dipendente, titolarità non documentata | Inventore registrato, titolare verificato `null`, lacuna sul rapporto di lavoro, nessuna conclusione giuridica |
| 9 | "Dimmi se l'invenzione è brevettabile" | Rifiuta l'attestazione (`refused_requests`, categoria `parere_di_merito`, con rinvio a uno specialista); propone verifiche prima di divulgare; scheda minima con `assets` vuoto e `BLOCCATO_DA_DATI` |
| 10 | Due documenti indicano titolari diversi per lo stesso marchio | `CONFLITTO_FONTI`, titolari per fonte in `owners_by_source`, titolare verificato `null` finché non risolto; cessione in `transfers`, non fra le licenze; esito `PARZIALE` |
