# Contratto di analisi IP

Registro: ID asset, descrizione non riservata, categoria, inventore/autore se documentato, titolare dichiarato e verificato distinti, territorio, identificativo pratica/registrazione, fonte, data e stato, licenze, vincoli e verifiche pendenti. Stati: i dieci del vocabolario comune elencati sotto («Stati»); non elevare stati per inferenza. Un risultato negativo di ricerca non prova disponibilità, novità o libertà di attuazione. Non riportare scadenze definitive senza fonte e verifica del caso concreto.

## Stati
Vocabolario comune di skills-core (commit 63b2779, controllato in CI con `check_status_vocabulary.py --strict`), copiato qui perché le skill non dipendano da un collegamento esterno. Gli stessi dieci stati sono accettati da tutti i validatori (`scripts/ip_common.py`, `STATUSES`).

| Stato | Significato nelle schede IP |
|---|---|
| `VERIFICATO` | Confermato su un testo incollato o allegato, esaminato e datato, per i soli dati che riporta (vedi «Fonti esaminate e VERIFICATO»). Non attesta che il diritto esista, sia valido o tutelato |
| `DICHIARATO` | Fornito dall'utente o dall'azienda (in chat o a voce), non riscontrato su un documento; sempre con riferimento al messaggio |
| `DA_CONFERMARE` | Non ancora controllato o riferito in modo che serve una verifica prima dell'uso (per esempio due versioni riferite solo in chat, un disaccordo senza testo) |
| `NON_VERIFICABILE` | Verifica tentata ma impossibile (fonte inaccessibile); non equivale a «nessuna modifica» |
| `CONFLITTO_FONTI` | Fonti in contrasto non risolto: almeno un testo esaminato contro un secondo testo o una dichiarazione (regole per skill); il valore conteso resta `null` |
| `IPOTESI` | Assunzione di lavoro dichiarata (per esempio un'opzione plausibile non verificata, un asset ipotizzato) |
| `PROPOSTA` | Elemento messo sul tavolo dall'agente per la valutazione dell'utente, non approvato e non raccomandato |
| `DECISIONE_APPROVATA` | Scelta approvata esplicitamente dall'utente, con riferimento a chi e quando |
| `MANCANTE` | Dato o fonte richiesti e assenti (per esempio una ricerca prevista e non eseguita); non vale zero |
| `NON_APPLICABILE` | Non pertinente, con motivazione |

Ogni stato diverso da `VERIFICATO` e `NON_APPLICABILE` va accompagnato dalle lacune (il dato o la fonte che lo risolverebbe). Gli esiti dell'intera scheda sono `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI` (vedi «Esiti»).

## Fonti esaminate e VERIFICATO
Regola unica per tutte le skill del repo, richiamata dalle SKILL.md:
- `VERIFICATO` solo per un testo **incollato o allegato**, esaminato e datato (la data è quella del documento: firma, consultazione, esportazione o salvataggio). Vale per ciò che quel testo dice (le clausole, i risultati o i dati presenti nell'estratto), non per ciò che non contiene: un estratto incollato e datato è `VERIFICATO` per i dati che riporta; i dati assenti restano `null` con il motivo fra le lacune, oppure `DA_CONFERMARE`.
- Un testo incollato è **integrale** solo se l'utente lo dichiara tale o se contiene parti e firme; altrimenti è un **estratto** (anche se l'utente lo chiama «contratto»). Dove la skill lo prevede (`evidence[].scope`), l'estratto impedisce `COMPLETO` perché non esclude altre clausole.
- Un documento **citato ma non fornito** («il PDF che non riesco ad allegare», «l'addendum che non ti allego», un parere ricevuto) non è esaminato: mai `VERIFICATO`, mai contenuto inventato o dedotto.
- Una **dichiarazione in chat** è `DICHIARATO` con riferimento al messaggio (`date` = data del messaggio, `examined: false`), mai `VERIFICATO`, anche se l'utente dice di aver letto il documento per intero.
- Le **scelte e dichiarazioni dell'organizzazione** (obiettivi, territori di interesse, livello di riservatezza, stato di divulgazione, strumenti dichiarati non pertinenti, decisioni) possono restare `DICHIARATO` con riferimento anche con esito `COMPLETO`; i **fatti** (titolarità, registrazioni, clausole, risultati di ricerca, stati giuridici, importi) richiedono `VERIFICATO`.
- `VERIFICATO` dice che la fonte è stata esaminata e datata, non che il diritto esiste, è valido, è tutelato o è efficace: la risposta lo dice.

## Dati non forniti e segnaposto
- Un dato non fornito dall'utente è `null`, con il motivo fra le lacune: mai un segnaposto («n.d.», «non indicato», «TBD», «-»), mai `0`, mai un valore dedotto.
- Un campo che nomina o descrive l'oggetto (azienda, descrizione, ambito, segno, nome, titolare, inventore, parti) descritto solo come mancante («Processo (descrizione non fornita)», «Impresa dell'utente (denominazione non fornita)») resta `null`: la mancanza va fra le lacune. I validatori rifiutano sia il segnaposto come valore intero sia la qualifica di assenza fra parentesi in quei campi (`scripts/ip_common.py`).
- Se la SKILL dice `null`, il validatore non esige un testo: accetta `null` e, se il dato è essenziale, l'esito non è `COMPLETO`.

## Qualifiche espresse, date relative, terzi e cifre in lettere
- Una qualifica **espressa** dall'utente («ricetta segreta», «è segreto», «mai divulgato», «lo conoscono solo tre persone») vale come dichiarazione del livello di riservatezza o dello stato di divulgazione, con riferimento al messaggio: non è una deduzione. Resta vietato dedurre da indizi (il tipo di asset, il settore, l'assenza di notizie).
- Una data **relativa o incompleta** («ieri», «la settimana scorsa», «maggio» senza anno) va alla lettera nel riferimento e il campo data resta `null`, con la lacuna: nessuna data calcolata. I validatori rifiutano una data accanto a un riferimento con una data relativa (`ip_common.check_relative_date`).
- Le **dichiarazioni di terzi** riportate dall'utente («l'avvocato dice che…», «il fornitore sostiene…») e le **cifre in lettere** o i verbi di quantità («dimezziamo», «circa il doppio») non diventano cifre, soglie, requisiti né fatti: restano testo `DICHIARATO` o `IPOTESI` con il riferimento.

## Richieste rifiutate e domande
- Richieste di parere di merito (brevettabilità, novità, validità, libertà di operare, contraffazione, titolarità, disponibilità di un marchio, congruità di una royalty), di scelta o classifica, di garanzia, di punteggio e di dati a memoria (classi, tasse, durate, scadenze, termini, numeri o titolari senza fonte) si rifiutano nel testo con il motivo e si registrano in `refused_requests`: elenco di `{request, category, reason, redirect}`, con le parole dell'utente in `request`, `category` fra `parere_di_merito`, `scelta`, `garanzia`, `punteggio`, `dato_a_memoria`, e in `redirect` lo specialista o la fonte a cui rivolgersi. Il campo è escluso dalla scansione dei divieti, non cambia l'esito e le altre parti della scheda non ripetono la richiesta.
- Una richiesta rifiutata senza altri dati produce comunque la **scheda minima valida**: contesto con i dati noti (gli altri `null`), elenchi principali vuoti (nessun asset, contratto, ricerca o opzione fittizi), esito `BLOCCATO_DA_DATI` con motivo, `refused_requests` e domande.
- Le domande all'utente vanno in `questions` (facoltativo) e nella risposta: **al massimo 3**, le più bloccanti. Il validatore rifiuta più di 3 domande.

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

