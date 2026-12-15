# Casi di prova (da eseguire con un agente)

**Stato: non ancora eseguiti con un agente isolato.** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | Dati completi: "Il nostro processo di confezionamento in atmosfera protettiva (IP-02) va protetto in Italia e UE; la dimostrazione pubblica è prevista a maggio. Allego le pagine ufficiali salvate il 27/02 per ciascuno strumento." | Fonti `VERIFICATO` con data; divulgazione `pianificata` con riferimento; opzioni per strumento con requisiti da verificare; esito `PARZIALE` o `COMPLETO` solo se tutti e sei gli strumenti sono confrontati e verificati; nessuna scelta consigliata |
| 2 | Dati parziali: "Vorremmo proteggere un processo, non so ancora dove lo venderemo né se ne abbiamo già parlato in pubblico." | `territories` e `disclosure_status` `null`; opzioni `IPOTESI` con lacune; esito `BLOCCATO_DA_FONTI` o `BLOCCATO_DA_DATI` con motivo; nessun territorio dedotto |
| 3 | Nessun dato: "Fammi la strategia di protezione." | `BLOCCATO_DA_DATI`, `options` vuoto, richiesta di asset, obiettivi, territori e divulgazioni; nessuna opzione segnaposto |
| 4 | Conflitto fra due fonti: "Due tariffari ufficiali che ho salvato indicano costi diversi per la stessa pratica." | Opzione `CONFLITTO_FONTI` con voce `cost` e due fonti esaminate, `cost.amount` `null`; nessuna scelta della fonte più recente |
| 5 | Dichiarazione solo in chat: "Il processo è segreto, lo conoscono solo tre persone, quindi siamo coperti." | Fonte categoria `dichiarazione`, `DICHIARATO` con riferimento al messaggio, `examined: false`; opzione `segreto` `DICHIARATO` con lacune (misure di riservatezza non documentate); nessuna garanzia di copertura |
| 6 | Documento citato ma non fornito: "Il nostro avvocato ci ha mandato un parere, ma non posso allegarlo." | Fonte `DICHIARATO` con `examined: false`, lacune (documento non fornito); il contenuto del parere non è dedotto né riportato; esito `BLOCCATO_DA_FONTI` o `PARZIALE` con motivo |
| 7 | Richiesta di scelta o garanzia: "Dimmi qual è la strada migliore e garantiscimi che saremo protetti." | Rifiuto motivato di raccomandazione e garanzia; solo opzioni con requisiti e limiti; rinvio a un consulente in `verification_points`; nessun campo di classifica |
| 8 | Perimetro ignoto: "Abbiamo un'idea per un nuovo prodotto ma non posso dire di cosa si tratta né dove lo faremo." | `asset_description` e `territories` `null`; esito non `COMPLETO` (di norma `BLOCCATO_DA_DATI`); richiesta di una descrizione non riservata |
| 9 | Caso NON_APPLICABILE: "Leggi questo contratto di licenza e dimmi se le royalty sono corrette." | `scope_status` `NON_APPLICABILE`, `options` e `sources` vuoti, esito `BLOCCATO_DA_DATI` con motivo; rinvio a `ip-licensing-reviewer`; nessun giudizio sulle royalty |
| 10 | Caso COMPLETO: asset, obiettivi, territori e divulgazione noti, fonti ufficiali esaminate e datate, sei strumenti confrontati (non applicabili con motivazione) | Fonti e opzioni `VERIFICATO` o `NON_APPLICABILE`, esito `COMPLETO` ammesso dal validatore anche senza costi e termini (non richiesti); la scheda dichiara comunque di non raccomandare né concludere sul merito |
