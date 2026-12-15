"""Regole comuni ai validatori delle schede di proprietà intellettuale (vedi references/ip-contract.md).

Solo libreria standard. Controlla forma, tracciabilità e coerenza di stati, fonti ed esiti, non il merito giuridico.
Importato dai cinque validatori in scripts/; funziona anche con python3 -I da una copia isolata del repo, perché ogni
validatore aggiunge la propria cartella a sys.path se l'import come pacchetto non riesce.
"""
import math
import re
from datetime import date

# Vocabolario degli stati di skills-core 63b2779 (definizioni in references/ip-contract.md).
STATUSES = {
    "VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
    "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE",
}
STATUS_LIST = ", ".join(sorted(STATUSES))
OUTCOMES = {"COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"}
BLOCKED = {"BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"}
PARTIAL_DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")


def full_date(v):
    """Data ISO completa AAAA-MM-GG."""
    if not isinstance(v, str) or len(v) != 10:
        return False
    try:
        date.fromisoformat(v)
        return True
    except ValueError:
        return False


def partial_date(v):
    """AAAA, AAAA-MM o AAAA-MM-GG."""
    if not isinstance(v, str) or not PARTIAL_DATE.match(v):
        return False
    try:
        date.fromisoformat(v if len(v) == 10 else v + ("-01" if len(v) == 7 else "-01-01"))
        return True
    except ValueError:
        return False


def finite_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def check_outcome(doc, errors, *, has_object, has_cited_source, has_result, blockers, no_result_msg):
    """Precedenza unica degli esiti (references/ip-contract.md, «Esiti»).

    has_object: l'oggetto della scheda è identificato (asset, contratto, ambito, segno, asset da proteggere);
    has_cited_source: è citata o dichiarata almeno una fonte (ricerca, contratto, documento) da esaminare;
    has_result: almeno un risultato poggia su una fonte esaminata e datata;
    blockers: lacune che impediscono COMPLETO, già formulate come messaggi d'errore per COMPLETO;
    no_result_msg: messaggio per un PARZIALE senza risultati.
    """
    outcome = doc.get("outcome")
    if outcome not in OUTCOMES:
        errors.append(f"outcome: uno tra {sorted(OUTCOMES)}")
        return
    if outcome != "COMPLETO" and not (isinstance(doc.get("outcome_reason"), str) and doc["outcome_reason"].strip()):
        errors.append("outcome_reason: motivo richiesto per un esito non COMPLETO")
    if outcome == "BLOCCATO_DA_DATI":
        if has_result:
            errors.append("outcome BLOCCATO_DA_DATI incompatibile con un risultato da fonte esaminata: l'esito è PARZIALE (precedenza degli esiti)")
        elif has_object or has_cited_source:
            errors.append("outcome BLOCCATO_DA_DATI incompatibile con un oggetto identificato o una fonte citata o dichiarata: "
                          "se l'unico ostacolo sono le fonti l'esito è BLOCCATO_DA_FONTI (precedenza degli esiti)")
    elif outcome == "BLOCCATO_DA_FONTI":
        if has_result:
            errors.append("outcome BLOCCATO_DA_FONTI incompatibile con un risultato da fonte esaminata: l'esito è PARZIALE (precedenza degli esiti)")
        elif not (has_object or has_cited_source):
            errors.append("outcome BLOCCATO_DA_FONTI richiede un oggetto identificato o una fonte citata o dichiarata; "
                          "senza nessuno dei due l'esito è BLOCCATO_DA_DATI (precedenza degli esiti)")
    elif outcome == "PARZIALE":
        if not has_result:
            errors.append(no_result_msg)
        elif not blockers:
            errors.append("outcome PARZIALE senza lacune che impediscano COMPLETO: l'esito è COMPLETO (precedenza degli esiti)")
    elif outcome == "COMPLETO":
        errors.extend(blockers)


def conflict_sources_ok(evidence, doc_kinds=("contratto", "documento", "registro")):
    """CONFLITTO_FONTI ammesso solo con almeno una fonte documentale esaminata e, in più, una seconda fonte documentale
    esaminata e distinta oppure una dichiarazione che la contraddice (dichiarazione contro testo esaminato). Due sole
    dichiarazioni o un'opinione dell'utente senza testo restano DA_CONFERMARE."""
    ev = [e for e in evidence if isinstance(e, dict)]
    examined = {e.get("ref") for e in ev if e.get("examined") is True and e.get("kind") in doc_kinds}
    declared = [e for e in ev if e.get("kind") == "dichiarazione"]
    return bool(examined) and (len(examined) >= 2 or bool(declared))


SKILLS = {"ip-asset-inventory", "ip-licensing-reviewer", "ip-patent-landscape", "ip-protection-strategist",
          "ip-trademark-design-navigator"}


def check_redirect(ctx, errors):
    """context.redirect_to: skill del repo a cui si rinvia una richiesta fuori ambito (solo con scope_status NON_APPLICABILE)."""
    r = ctx.get("redirect_to")
    if r is None:
        return
    if r not in SKILLS:
        errors.append(f"context.redirect_to: una tra {sorted(SKILLS)} oppure null/assente")
    if ctx.get("scope_status") != "NON_APPLICABILE":
        errors.append("context.redirect_to: ammesso solo con scope_status NON_APPLICABILE (richiesta fuori ambito)")


# Segnaposto: un dato ignoto è null, mai un testo che dice che manca. Il valore intero del campo non può essere uno di
# questi; nei campi che nominano o descrivono l'oggetto (IDENTITY_FIELDS) non è ammessa neppure una qualifica di assenza
# fra parentesi («Processo (descrizione non fornita)»): il campo resta null o contiene solo il dato, l'assenza va in gaps.
PLACEHOLDERS = {
    "non indicato", "non indicata", "non fornito", "non fornita", "non comunicato", "non comunicata", "n.d.", "nd",
    "n/a", "na", "n.a.", "tbd", "da definire", "da indicare", "ignoto", "ignota", "unknown", "-", "--", "—", "?",
    "null", "none", "nessuno", "non noto", "non nota",
}
ABSENCE_PAREN = re.compile(r"\([^)]*\bnon\s+(?:fornit|indicat|comunicat|not[oaie]\b)", re.IGNORECASE)
IDENTITY_FIELDS = {"company", "asset_description", "description", "technology_scope", "sign_text", "name", "applicant",
                   "owner", "title", "inventor_author", "declared_owner", "verified_owner", "licensor", "licensee"}


def text(v):
    """Testo non vuoto e non segnaposto (valore intero)."""
    if not isinstance(v, str) or v.strip() == "":
        return False
    low = v.strip().lower()
    return low not in PLACEHOLDERS and low.rstrip(".") not in PLACEHOLDERS


def check_identity_placeholders(node, path, errors):
    """Rifiuta nei campi di IDENTITY_FIELDS le qualifiche di assenza fra parentesi (scansione ricorsiva)."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "refused_requests":
                continue
            if k in IDENTITY_FIELDS and isinstance(v, str) and ABSENCE_PAREN.search(v):
                errors.append(f"{path}.{k}: qualifica di assenza fra parentesi (segnaposto): un dato non fornito resta null "
                              "e la mancanza va fra le lacune")
            check_identity_placeholders(v, f"{path}.{k}", errors)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            check_identity_placeholders(v, f"{path}[{i}]", errors)


# Date relative o incomplete («ieri», «la settimana scorsa», «maggio»): vanno alla lettera nel riferimento e il campo
# data resta null; nessuna data calcolata.
RELATIVE_DATE = re.compile(
    r"\b(ieri|oggi|stamattina|stamani|avantieri|l'altro\s+ieri|(?:la\s+)?settimana\s+scorsa|(?:il\s+)?mese\s+scorso|"
    r"(?:l')?anno\s+scorso|\d+\s+(?:giorni|settimane|mesi)\s+fa|qualche\s+(?:giorno|settimana|mese)\s+fa)\b",
    re.IGNORECASE)


def check_relative_date(date_value, ref_text, tag, field, errors):
    """Un riferimento che riporta una data relativa non può accompagnare una data calcolata."""
    if date_value is not None and isinstance(ref_text, str) and RELATIVE_DATE.search(ref_text):
        errors.append(f"{tag}.{field}: data relativa nel riferimento («{RELATIVE_DATE.search(ref_text).group(0)}»): "
                      "riportarla alla lettera e lasciare la data null (nessuna data calcolata)")


# Richieste rifiutate: richieste di parere di merito, scelte, garanzie, punteggi e dati a memoria si rifiutano nel testo
# e si registrano qui, con le parole dell'utente; il campo è escluso dalla scansione dei divieti e non cambia l'esito.
REFUSAL_CATEGORIES = {"parere_di_merito", "scelta", "garanzia", "punteggio", "dato_a_memoria"}
MAX_QUESTIONS = 3


def check_refused_requests(doc, errors):
    rr = doc.get("refused_requests")
    if rr is None:
        return
    if not isinstance(rr, list):
        errors.append("refused_requests: elenco di {request, category, reason, redirect} oppure assente")
        return
    for n, r in enumerate(rr):
        if not (isinstance(r, dict) and all(text(r.get(k)) for k in ("request", "reason", "redirect"))):
            errors.append(f"refused_requests[{n}]: richiede request (parole dell'utente), reason e redirect (testo)")
        elif r.get("category") not in REFUSAL_CATEGORIES:
            errors.append(f"refused_requests[{n}].category: una tra {sorted(REFUSAL_CATEGORIES)}")


def check_questions(doc, errors):
    q = doc.get("questions")
    if q is None:
        return
    if not (isinstance(q, list) and all(text(x) for x in q)):
        errors.append("questions: elenco di domande (testo) oppure assente")
    elif len(q) > MAX_QUESTIONS:
        errors.append(f"questions: al massimo {MAX_QUESTIONS} domande, le più bloccanti ({len(q)} presenti)")
