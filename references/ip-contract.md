# Contratto di analisi IP

Registro: ID asset, descrizione non riservata, categoria, inventore/autore se documentato, titolare dichiarato e verificato distinti, territorio, identificativo pratica/registrazione, fonte, data e stato, licenze, vincoli e verifiche pendenti. Stati: VERIFICATO, DICHIARATO, IPOTESI, MANCANTE, NON_APPLICABILE; non elevare stati per inferenza. Un risultato negativo di ricerca non prova disponibilità, novità o libertà di attuazione. Non riportare scadenze definitive senza fonte e verifica del caso concreto.

## Esiti
Regola unica del repo, riportata identica nel passo «Validare» di ogni SKILL.md; ogni skill dice che cosa sono per lei oggetto, fonte e risultato e quali lacune impediscono `COMPLETO`. Implementazione: `scripts/ip_common.py` (`check_outcome`), importato dai cinque validatori. Ordine di precedenza:
1. `BLOCCATO_DA_DATI`: nessun risultato si può produrre perché mancano dati che l'utente può dare: l'oggetto della scheda (asset, contratto, ambito, segno, asset da proteggere) non è identificato e non è citata né dichiarata alcuna fonte da esaminare. Vale anche per una richiesta `NON_APPLICABILE` e per una richiesta rifiutata senza altri dati.
2. `BLOCCATO_DA_FONTI`: nessun risultato, ma l'oggetto è identificato oppure è citata o dichiarata almeno una fonte (ricerca, contratto, documento): l'unico ostacolo sono le fonti, non fornite, solo dichiarate o non esaminate. Gli altri dati mancanti vanno nel motivo e nelle domande. Prova: se l'utente fornisse le fonti, la skill potrebbe produrre un risultato.
3. `PARZIALE`: almeno un risultato poggia su una fonte esaminata e datata e resta almeno una lacuna che impedisce `COMPLETO`, anche se l'oggetto (per esempio l'ambito o il segno) è `null`. Un conflitto fra fonti esaminate è una lacuna, non un blocco.
4. `COMPLETO`: nessuna delle lacune che impediscono `COMPLETO` elencate dalla skill. Riguarda i dati della scheda, non il merito: nessuna conclusione di brevettabilità, novità, validità, libertà di operare, contraffazione, titolarità o disponibilità.

Il validatore rifiuta: un esito bloccato quando c'è un risultato; `BLOCCATO_DA_DATI` con un oggetto identificato o una fonte citata; `BLOCCATO_DA_FONTI` senza nessuno dei due; `PARZIALE` senza risultato o senza lacune (è `COMPLETO`); `COMPLETO` con lacune, che elenca. `outcome_reason` è obbligatorio per ogni esito diverso da `COMPLETO`.

## Fonti da consultare
Fonti da consultare e verificare al momento dell'uso: https://www.epo.org/ ; https://www.wipo.int/ ; https://www.euipo.europa.eu/ ; https://uibm.mise.gov.it/ . Per software consultare il testo della licenza applicabile e la documentazione della provenienza. Per risultati di progetti UE, coordinarsi con eu-funding-ipr-manager senza duplicare le condizioni del grant.

## Caso illustrativo
Caso illustrativo: impresa di conserve con nuovo processo di confezionamento, marchio e software di tracciabilità. Separare invenzione potenziale, segno distintivo, know-how riservato e diritti sul codice; prima di una dimostrazione pubblica verificare opzioni di tutela con specialisti. Nessuna attestazione di brevettabilità.

