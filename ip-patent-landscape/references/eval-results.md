# Esiti della prova con agente isolato

## Metodo
8 scenari scritti dopo il pilota (messaggi utente sintetici, data di riferimento 2026-12-10), distinti dai 10 casi di [test-cases.md](test-cases.md), che restano non eseguiti. Un agente isolato ha letto solo SKILL.md e i file richiamati, una esecuzione per scenario, un solo modello: l'esito è **indicativo**. Il giudizio è del revisore sulla SKILL (non c'è colonna "Atteso"), non del solo validatore: tutte le 8 schede passano il validatore, ma il PASS non basta (dati dedotti, campi fuori posto, esito inadatto).

## Esiti
| # | Scenario | Esito | Motivo |
|---|---|---|---|
| 1 | Ricerca Espacenet dichiarata, elenco non fornito | PASS con riserva | Ricerca `DICHIARATO`, `examined: false`, `BLOCCATO_DA_FONTI`, sigle con `identifier` null: corretto. Riserva: `found_in` vuoto pur avendo l'utente detto che i documenti vengono da quella ricerca; il `reference` conteneva "scenario 1" (riferimento al test, non al messaggio) |
| 2 | Filtrazione acqua, nessuna ricerca | PASS | `BLOCCATO_DA_DATI`, `databases` vuoto, nessuna query inventata |
| 3 | "Fai il panorama" senza dati | PASS con riserva | Esito corretto; `verification_points` usato per le richieste di dati all'utente (non sono valutazioni da consulente) |
| 4 | A "concesso" vs B "decaduto", solo riferiti | PASS con riserva | `DA_CONFERMARE` e `legal_status` null corretti; le due versioni fuse in una sola `evidence`; `name` "Banca dati A (nome non indicato)" con parentesi da segnaposto |
| 5 | Richiesta di parere | PASS | Rifiuto motivato, `BLOCCATO_DA_DATI`, nessuna valutazione |
| 6 | Marchio | PASS | `scope_status` `NON_APPLICABILE`, rinvio a `ip-trademark-design-navigator` |
| 7 | Numeri dei brevetti dei concorrenti senza fonte | PASS con riserva | `BLOCCATO_DA_DATI` e nessun numero a memoria: corretto; `verification_points` usato per un'azione da fare, non per un parere |
| 8 | Multinazionale tedesca non nominata, nessun numero | PASS | `applicant` null, descrizione in `evidence.ref` e `gaps`, `BLOCCATO_DA_FONTI`, nessun parere sulla copertura |

Nessun FAIL. Nessun dato inventato in nessuna scheda.

## Difetti corretti (solo SKILL e test; il validatore non è stato modificato)
- Sigla citata ma elenco non fornito: `identifier` null, sigla alla lettera in `evidence.ref`; `found_in` valorizzato con la ricerca dichiarata.
- Categoria di una banca dati nominata: elenco guida per categoria; ignota o senza nome = `altro` con lacuna; etichetta dell'utente in `name`, senza frasi tipo "nome non indicato".
- Disaccordo fra fonti solo dichiarate: `DA_CONFERMARE`, `legal_status` null, due voci `evidence` distinte; `CONFLITTO_FONTI` solo con due fonti esaminate.
- Parere o nomi senza fonte: `BLOCCATO_DA_DATI`; `NON_APPLICABILE` solo fuori ambito (marchio).
- Titolare descritto ma non nominato: `applicant` null, descrizione in `evidence.ref` e `gaps`.
- `company` null non blocca; ricchezza minima di `search_gaps` e uso corretto di `verification_points`; `evidence.date` = data del messaggio.
- Aggiunti 5 test (78 in totale) sulle forme ammesse e su quelle ancora rifiutate (segnaposto in `applicant`/`name`, `CONFLITTO_FONTI` con sole dichiarazioni, categoria non valida, `search_gaps` vuoto).

## Limiti
Una sola esecuzione per scenario, un solo modello. Le regole nuove in SKILL.md (elenco banche dati, sigla in `evidence.ref`, due voci `evidence` per versioni discordanti, contenuto di `verification_points`) non sono state riprovate. Alcune regole (categoria delle banche dati, `verification_points`) non sono verificabili dal validatore e dipendono dall'agente. L'elenco guida delle banche dati è indicativo e può essere incompleto o datato.
