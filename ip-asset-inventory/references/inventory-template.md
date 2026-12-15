# Modello di scheda: inventario asset IP

1. **Perimetro**: azienda, data analisi, territori di interesse (`null` se non indicati).
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con motivo (obbligatorio se non `COMPLETO`), secondo la precedenza unica del [contratto comune](../../references/ip-contract.md) («Esiti») e le lacune che impediscono `COMPLETO` elencate in SKILL.md.
3. **Asset**: ID `IP-nn`, categoria, descrizione **non riservata**, riservatezza (`pubblico`, `riservato`, `segreto`), inventore/autore, titolare dichiarato, titolare verificato (solo con evidenza esaminata), titolari indicati da ciascuna fonte (`owners_by_source`, per titolari divergenti), registrazione (ufficio, numero, data deposito, stato nel registro, solo da registro esaminato), registrazione dichiarata (`registration_declared`: ufficio e numero dichiarati, con riferimento al messaggio), cessioni (`transfers`: cedente, cessionario, data, riferimento), territori, licenze e vincoli, scadenza (data, fonte, sempre da confermare), evidenze (riferimento, tipo, data, esaminata sì/no), stato (sigle del [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md)), lacune.
4. **Decisioni pendenti**: verifiche da fare con specialisti, documenti da procurare.

Regole di forma: `assets` vuoto solo con `BLOCCATO_DA_DATI` (nessun asset identificato, mai un asset fittizio); campo non fornito `null`, mai un segnaposto né uno 0; nessun numero di registrazione senza fonte esaminata; nessun campo di brevettabilità, novità, libertà di attuazione o titolarità certificata; segreti e know-how non hanno numero di registrazione.

Richieste rifiutate in `refused_requests` (`{request, category, reason, redirect}`, parole dell'utente, escluse dalla scansione dei divieti); domande all'utente in `questions`, al massimo 3; una richiesta rifiutata senza altri dati dà la scheda minima con elenchi vuoti e `BLOCCATO_DA_DATI`.
