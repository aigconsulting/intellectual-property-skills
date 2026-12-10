# Modello di scheda: revisione licenze e trasferimento tecnologico

1. **Perimetro**: azienda, data analisi, territori di interesse (`null` se non indicati).
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con motivo (obbligatorio se non `COMPLETO`).
3. **Contratti**: ID `LIC-nn`, tipo, asset collegato (`IP-nn` o `null`), parti (licenziante, licenziatario), versione contrattuale identificata, background/risultati, software (open source/proprietario), clausole (esclusività, campo d'uso, territorio, durata, sublicenze, royalty come testo, obblighi, uscita), conflitti fra fonti, evidenze (riferimento, tipo, data, esaminata sì/no), stato (sigle del [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md)), lacune.
4. **Punti da verificare** (`verification_points`): ambiguità e incompatibilità da sottoporre a specialisti.

Regole di forma: campo non fornito `null`, mai un segnaposto né uno 0 (royalty, durata e territorio compresi); `VERIFICATO` solo con contratto o documento esaminato e datato; `DICHIARATO` con riferimento alla fonte; clausole discordanti `CONFLITTO_FONTI`; `COMPLETO` solo con tutti i contratti `VERIFICATO` ed esaminati e nessuna clausola principale ignota (salvo `not_applicable_clauses`). Nessun campo di parere legale, validità, conformità o congruità delle royalty.
