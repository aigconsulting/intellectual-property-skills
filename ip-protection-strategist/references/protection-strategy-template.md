# Modello di scheda: confronto preliminare di strategie di protezione

1. **Perimetro**: azienda, asset collegato (`IP-nn` o `null`), descrizione non riservata, obiettivi, territori, stato di divulgazione (`nessuna`, `avvenuta`, `pianificata` o `null`) con data e riferimento, data analisi.
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con motivo (obbligatorio se non `COMPLETO`), secondo la precedenza unica del [contratto comune](../../references/ip-contract.md) («Esiti») e le lacune che impediscono `COMPLETO` elencate in SKILL.md.
3. **Fonti** (`SRC-nn`): categoria (`pagina_informativa_ufficiale` per le pagine degli uffici, `registro_ufficiale` per i registri), nome, riferimento, data, esaminata sì/no, stato (sigle del vocabolario comune: [contratto comune](../../references/ip-contract.md), «Stati»), lacune.
4. **Opzioni a confronto** (`OP-nn`): strumento (`brevetto`, `marchio`, `design`, `diritto_autore`, `segreto`, `contrattuale`, `altro`), descrizione, territori, requisiti da verificare, ipotesi, limiti, costo (importo, valuta, fonte), termine (data o periodo, fonte, sempre da confermare), fonti, conflitti (con gli importi per fonte in `values`), stato, lacune. Nessuna raccomandazione, nessuna classifica.
5. **Lacune** (`gaps`): ciò che manca per un confronto completo.
6. **Punti da verificare** (`verification_points`): valutazioni da sottoporre a un consulente in proprietà industriale.

Regole di forma: campo non fornito `null`, mai un segnaposto né uno 0; importi e termini solo nei campi dedicati e con una fonte elencata, mai nel testo descrittivo; `VERIFICATO` solo con fonte esaminata e datata; `DICHIARATO` con riferimento; `CONFLITTO_FONTI` solo con due fonti documentali esaminate e valore `null`; `DECISIONE_APPROVATA` solo con `decision_ref`. `COMPLETO` solo con perimetro e divulgazione noti (costi e termini non sono richiesti), fonti e opzioni `VERIFICATO` o `NON_APPLICABILE` e tutti i sei strumenti confrontati. Nessun campo di raccomandazione, brevettabilità, registrabilità, novità, libertà di operare o contraffazione.

Richieste rifiutate in `refused_requests` (`{request, category, reason, redirect}`, parole dell'utente, escluse dalla scansione dei divieti); domande all'utente in `questions`, al massimo 3; una richiesta rifiutata senza altri dati dà la scheda minima con elenchi vuoti e `BLOCCATO_DA_DATI`.
