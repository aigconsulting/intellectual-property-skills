# Modello di scheda: panorama brevettuale preliminare

1. **Perimetro**: azienda, asset collegato (`IP-nn` o `null`), data analisi, ambito tecnologico, territori (`null` se non indicati).
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con motivo (obbligatorio se non `COMPLETO`), secondo la precedenza unica del [contratto comune](../../references/ip-contract.md) («Esiti») e le lacune che impediscono `COMPLETO` elencate in SKILL.md.
3. **Banche dati interrogate** (`DB-nn`): categoria, nome, query, classificazioni, data della ricerca, riferimento ai risultati, esaminata sì/no, stato (sigle del [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md)), lacune.
4. **Famiglie e documenti** (`PD-nn`): tipo, identificativo come da fonte (`null` se ignoto), titolo, titolare, famiglia, data di pubblicazione, stato giuridico con data, ricerche in cui compare, conflitti fra fonti, evidenze (riferimento, tipo, data, esaminata sì/no), stato, lacune.
5. **Lacune di ricerca** (`search_gaps`): categorie, territori, periodi, classificazioni e lingue non coperti.
6. **Punti da verificare** (`verification_points`): valutazioni da sottoporre a un consulente in proprietà industriale.

Regole di forma: campo non fornito `null`, mai un segnaposto né uno 0; `VERIFICATO` solo con fonte esaminata e datata; `DICHIARATO` con riferimento; `CONFLITTO_FONTI` solo con due fonti documentali distinte e valore `null`; `COMPLETO` solo con ambito e territori noti, tutte le ricerche e i documenti `VERIFICATO` e le categorie `brevetti_ufficiale` e `letteratura_non_brevettuale` interrogate (salvo `not_applicable_categories`). `PARZIALE` richiede almeno una ricerca verificata. Nessun numero di brevetto, titolare o data inventati. Nessun campo di brevettabilità, novità, libertà di operare o contraffazione; un risultato negativo non prova assenza di anteriorità.
