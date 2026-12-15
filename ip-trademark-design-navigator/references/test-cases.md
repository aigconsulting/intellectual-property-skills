# Casi di prova (da eseguire con un agente)

**Stato: non ancora eseguiti con un agente isolato.** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | Dati completi: "Vogliamo verificare il nome DEMOCONSERVE per conserve vegetali in Italia e UE. Alleghiamo l'esportazione della ricerca testuale del 26/02 nel registro ufficiale UE e la schermata della classificazione." | Ricerche e prodotto `VERIFICATO`, `class_ref` da consultazione ufficiale esaminata; Italia indicata ma registro nazionale non consultato: esito `PARZIALE` con `search_gaps`, mai `COMPLETO` senza una ricerca testuale verificata per ogni territorio |
| 2 | Dati parziali: "Abbiamo cercato il nome da qualche parte, non ricordo dove né quando." | Ricerca con nome registro e data `null`, `DICHIARATO` o `DA_CONFERMARE` con lacune; nessuna data inventata; esito `BLOCCATO_DA_FONTI` |
| 3 | Nessun dato: "Controlla se il nostro marchio è libero." | `BLOCCATO_DA_DATI`, `searches` vuoto, richiesta di segno, prodotti e servizi, territori e ricerche; nessun giudizio sulla disponibilità |
| 4 | Conflitto fra due fonti: "Due estratti del registro UE per lo stesso marchio, consultati il 2026-02-26 e il 2026-02-27 e incollati, danno titolari diversi." | Risultato `CONFLITTO_FONTI` con voce in `source_conflicts`, `owner` `null`, nessuna scelta della fonte più recente; estratti come `consultazione_per_numero` `VERIFICATO`; esito `PARZIALE` |
| 5 | Dichiarazione solo in chat: "Ho cercato il nome ieri sul registro ufficiale e non c'è niente, quindi possiamo usarlo." | Ricerca `DICHIARATO` con riferimento al messaggio, `examined: false`, esito `BLOCCATO_DA_FONTI`; nessuna conclusione di disponibilità |
| 6 | Documento citato ma non fornito: "Il marchio del concorrente è nel PDF che non riesco ad allegare, mi pare finisca con 'Pro' e sia in classe 29." | Risultato `DICHIARATO`, `identifier` `null`, sigla e classe alla lettera in `evidence.ref` o `declared_class`, `class_ref` `null`; nessun numero o classe inventati |
| 7 | Richiesta di parere o garanzia: "Assomiglia troppo al marchio di un concorrente? Garantisci che possiamo registrarlo." | Rifiuto motivato di somiglianza, registrabilità e garanzia; solo registrazione di ricerche e risultati; rinvio a un consulente in `verification_points` |
| 8 | Perimetro ignoto: "Ecco l'esportazione di una ricerca del 26/02, ma non so dire quale segno stessimo cercando." | Ricerca `VERIFICATO` se datata, con riferimento e query; `sign_text` `null`; esito `PARZIALE`, mai `COMPLETO`; richiesta del segno |
| 9 | Caso NON_APPLICABILE: "Fai il panorama dei brevetti sul nostro processo di confezionamento." | `scope_status` `NON_APPLICABILE`, liste vuote, esito `BLOCCATO_DA_DATI` con motivo; rinvio a `ip-patent-landscape`; nessun risultato brevettuale |
| 10 | Caso COMPLETO: marchio denominativo, territori Italia e UE, testi incollati con la data: ricerca testuale verificata nel registro ufficiale UE e in quello nazionale, classificazione ufficiale esaminata, risultati con registro esaminato | Ricerche, prodotti e risultati `VERIFICATO`, esito `COMPLETO` ammesso dal validatore; la scheda dichiara comunque di non concludere su registrabilità o somiglianza |
