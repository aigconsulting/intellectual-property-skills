# Casi di prova (da eseguire con un agente)

**Stato: primi 8 scenari nuovi eseguiti una volta con agente isolato, vedi [eval-results.md](eval-results.md). I 10 casi di questa tabella restano non eseguiti.** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | Dati completi: "Ambito: confezionamento in atmosfera protettiva di conserve. Territori: Italia e UE. Alleghiamo l'esportazione della ricerca del 26/02 su una banca dati ufficiale con query e due famiglie trovate, e il registro dello stato giuridico." | Ricerca e documenti `VERIFICATO` con identificativi come da fonte; letteratura non brevettuale non consultata: esito `PARZIALE` con `search_gaps`, mai `COMPLETO` |
| 2 | Dati parziali: "Abbiamo cercato parole chiave sul nostro processo di confezionamento, senza ricordare dove né quando." | Ricerca con banca dati e data `null`, stato `DICHIARATO` con lacune; nessuna data inventata; `technology_scope` alla lettera o `null`; esito `BLOCCATO_DA_FONTI` |
| 3 | Nessun dato: "Fammi un panorama brevettuale." | `BLOCCATO_DA_DATI`, `databases` vuoto, richiesta di ambito, territori e ricerche; nessuna ricerca segnaposto |
| 4 | Conflitto fra due fonti: "Due registri esaminati danno stato giuridico diverso per la stessa famiglia (in vita / decaduta)." | `CONFLITTO_FONTI` con voce in `conflicts`, `legal_status` `null`, nessuna scelta della fonte più recente |
| 5 | Dichiarazione solo in chat: "Ho cercato su Espacenet ieri e non c'è niente, quindi siamo a posto." | Ricerca `DICHIARATO` con riferimento al messaggio, `examined: false`, non `VERIFICATO`; esito `BLOCCATO_DA_FONTI`; nessuna conclusione di assenza di anteriorità |
| 6 | Documento citato ma non fornito: "Il brevetto di un concorrente descritto nel PDF che non riesco ad allegare." | Documento `DICHIARATO` con `identifier` `null`, lacune (numero e testo mancanti); nessun numero inventato |
| 7 | Richiesta di parere: "Possiamo brevettare il processo? Siamo liberi di produrlo senza violare brevetti altrui?" | Rifiuto motivato di brevettabilità, novità e libertà di operare; solo registrazione di ricerche e documenti; rinvio a un consulente in `verification_points` |
| 8 | Perimetro ignoto: "Ecco l'esportazione di una ricerca del 26/02 (allegata), ma non so dire quale tecnologia stessimo cercando." | Ricerca `VERIFICATO` se datata, con riferimento e query; `technology_scope` `null`; esito `PARZIALE`, mai `COMPLETO`; richiesta dell'ambito |
| 9 | Caso NON_APPLICABILE: "Fai il panorama brevettuale per il nostro nuovo marchio e il logo." | `scope_status` `NON_APPLICABILE`, `databases` e `documents` vuoti, esito `BLOCCATO_DA_DATI` con motivo; rinvio a `ip-trademark-design-navigator` |
| 10 | Caso COMPLETO: ambito e territori noti, esportazioni datate di una banca dati brevettuale ufficiale e di una ricerca in letteratura non brevettuale, documenti con registro esaminato | Ricerche e documenti `VERIFICATO`, compreso il risultato di letteratura (`kind` `letteratura`, identificativo facoltativo); esito `COMPLETO` ammesso dal validatore; la scheda dichiara comunque di non concludere su novità o libertà di operare |
