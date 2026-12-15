#!/usr/bin/env python3
"""Valida una scheda di confronto preliminare di strategie di protezione.

Controlla forma e coerenza, non il merito giuridico: nessuna raccomandazione, classifica, garanzia o
valutazione di brevettabilità, registrabilità, novità, libertà di operare o contraffazione.
Regole: VERIFICATO solo con fonte esaminata (examined true) e datata; DICHIARATO con riferimento;
CONFLITTO_FONTI solo con almeno due fonti documentali distinte esaminate e valore null; campi non forniti
null (mai segnaposto testuali né numeri inventati); importi e termini solo nei campi dedicati e con fonte;
esito diverso da COMPLETO richiede outcome_reason; COMPLETO incompatibile con perimetro, divulgazione o
fonti ignoti/non verificati e con strumenti non confrontati.
"""
import json
import math
import os
import re
import sys

try:
    from scripts import ip_common as ic
except ImportError:  # esecuzione diretta: python3 [-I] scripts/<validatore>.py scheda.json
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ip_common as ic

STATUSES = ic.STATUSES
OUTCOMES = ic.OUTCOMES
INSTRUMENTS = {"brevetto", "marchio", "design", "diritto_autore", "segreto", "contrattuale", "altro"}
REQUIRED_INSTRUMENTS = ("brevetto", "marchio", "design", "diritto_autore", "segreto", "contrattuale")
SOURCE_CATEGORIES = {"registro_ufficiale", "pagina_informativa_ufficiale", "normativa_ufficiale", "tariffario_ufficiale", "documento_azienda",
                     "contratto", "dichiarazione", "altro"}
DISCLOSURE_STATUSES = {"nessuna", "avvenuta", "pianificata"}
PERIOD_UNITS = {"giorni", "mesi", "anni"}
CONFLICT_TOPICS = {"cost", "deadline"}
FORBIDDEN_KEYS = {
    "raccomandazione", "raccomandata", "recommendation", "recommended", "scelta_consigliata", "opzione_migliore",
    "best_option", "preferred", "preferita", "ranking", "classifica", "score", "punteggio", "priorita", "priority",
    "convenienza", "costo_beneficio", "roi", "garanzia", "guarantee", "brevettabilita", "patentability",
    "registrabilita", "registrability", "novita", "novelty", "liberta_di_operare", "freedom_to_operate", "fto",
    "rischio_contraffazione", "infringement", "parere_legale", "validita", "valutazione", "conclusione",
}
SRC_ID = re.compile(r"^SRC-\d{2,}$")
OPT_ID = re.compile(r"^OP-\d{2,}$")
ASSET_RE = re.compile(r"^IP-\d{2,}$")
AMOUNT_RE = re.compile(r"(€\s*\d|\d[\d.,]*\s*(€|eur\b|euro\b|usd\b|\$))", re.I)
NUM_WORDS = (r"un|uno|una|due|tre|quattro|cinque|sei|sette|otto|nove|dieci|undici|dodici|quindici|diciotto|venti|"
             r"ventiquattro|trenta|trentasei|quaranta|cinquanta|sessanta|novanta|cento")
PERIOD_RE = re.compile(r"\b(?:\d+|" + NUM_WORDS + r")\s*(giorni|giorno|mesi|mese|anni|anno|settimane|settimana)\b", re.I)
STATUS_LIST = ic.STATUS_LIST


def _text(v):
    return ic.text(v)


def _text_or_null(v):
    return v is None or _text(v)


def _text_list_or_null(v):
    return v is None or (isinstance(v, list) and bool(v) and all(_text(x) for x in v))


_full_date = ic.full_date
_partial_date = ic.partial_date


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0


def _walk(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "refused_requests":  # parole dell'utente: escluse dalla scansione dei divieti
                continue
            if k in FORBIDDEN_KEYS:
                errors.append(f"{path}.{k}: campo non ammesso (nessuna raccomandazione, classifica, garanzia o valutazione di merito)")
            _walk(v, f"{path}.{k}", errors)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk(v, f"{path}[{i}]", errors)
    elif isinstance(node, float) and not math.isfinite(node):
        errors.append(f"{path}: numero non finito")


def validate(doc):
    errors = []
    if not isinstance(doc, dict):
        return ["radice: deve essere un oggetto"]
    _walk(doc, "$", errors)
    ic.check_identity_placeholders(doc, "$", errors)
    ic.check_refused_requests(doc, errors)
    ic.check_questions(doc, errors)

    ctx = doc.get("context")
    if not isinstance(ctx, dict):
        errors.append("context: mancante")
        ctx = {}
    as_of = ctx.get("as_of")
    if not _full_date(as_of):
        errors.append("context.as_of: data ISO completa richiesta")
    for f in ("company", "asset_description"):
        if not _text_or_null(ctx.get(f)):
            errors.append(f"context.{f}: testo oppure null se non fornito (non un segnaposto)")
    aid = ctx.get("asset_id")
    if aid is not None and not (isinstance(aid, str) and ASSET_RE.match(aid)):
        errors.append("context.asset_id: formato IP-nn oppure null se non noto")
    for f in ("objectives", "territories"):
        if not _text_list_or_null(ctx.get(f)):
            errors.append(f"context.{f}: elenco di testi oppure null se non indicati")
    ds = ctx.get("disclosure_status")
    if ds is not None and ds not in DISCLOSURE_STATUSES:
        errors.append(f"context.disclosure_status: uno tra {sorted(DISCLOSURE_STATUSES)} oppure null se non noto")
    dd = ctx.get("disclosure_date")
    if dd is not None and not _partial_date(dd):
        errors.append("context.disclosure_date: AAAA, AAAA-MM o AAAA-MM-GG oppure null se non nota")
    if not _text_or_null(ctx.get("disclosure_ref")):
        errors.append("context.disclosure_ref: testo oppure null")
    if ds is not None and ctx.get("disclosure_ref") is None:
        errors.append("context.disclosure_ref: lo stato di divulgazione dichiarato richiede il riferimento (messaggio e data o documento)")
    if ds is None and (dd is not None or ctx.get("disclosure_ref") is not None):
        errors.append("context.disclosure_status: data o riferimento di divulgazione presenti senza stato")
    ic.check_relative_date(dd, ctx.get("disclosure_ref"), "context", "disclosure_date", errors)
    if ds == "nessuna" and dd is not None:
        errors.append("context.disclosure_date: incompatibile con disclosure_status nessuna")
    scope_status = ctx.get("scope_status")
    if scope_status is not None and scope_status != "NON_APPLICABILE":
        errors.append("context.scope_status: assente oppure NON_APPLICABILE")
    ic.check_redirect(ctx, errors)

    outcome = doc.get("outcome")
    blocked = outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI")

    # fonti
    srcs = doc.get("sources")
    if not isinstance(srcs, list):
        errors.append("sources: elenco richiesto (vuoto se nessuna fonte)")
        srcs = []
    src_by_id = {}
    for n, s in enumerate(srcs):
        sid = s.get("id") if isinstance(s, dict) else None
        tag = sid if isinstance(sid, str) else f"sources[{n}]"
        if not isinstance(s, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(sid, str) or not SRC_ID.match(sid):
            errors.append(f"{tag}: id nel formato SRC-nn")
        elif sid in src_by_id:
            errors.append(f"{tag}: id duplicato")
        else:
            src_by_id[sid] = s
        status = s.get("status")
        cat = s.get("category")
        if cat not in SOURCE_CATEGORIES:
            errors.append(f"{tag}.category: uno tra {sorted(SOURCE_CATEGORIES)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        for f in ("name", "reference"):
            if not _text_or_null(s.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se ignoto (non un segnaposto)")
        sdt = s.get("date")
        if sdt is not None and not _partial_date(sdt):
            errors.append(f"{tag}.date: AAAA, AAAA-MM o AAAA-MM-GG oppure null se non nota")
        elif _full_date(sdt) and _full_date(as_of) and sdt > as_of:
            errors.append(f"{tag}.date: successiva a context.as_of")
        if not isinstance(s.get("examined"), bool):
            errors.append(f"{tag}.examined: true o false (fonte esaminata o solo citata)")
        if status == "VERIFICATO":
            if cat == "dichiarazione":
                errors.append(f"{tag}: una dichiarazione in chat non è mai VERIFICATO")
            elif not (s.get("examined") is True and sdt is not None and s.get("reference") is not None):
                errors.append(f"{tag}: VERIFICATO richiede fonte esaminata (examined true), datata e con riferimento")
        if status == "DICHIARATO":
            if s.get("reference") is None:
                errors.append(f"{tag}: DICHIARATO richiede il riferimento alla dichiarazione (messaggio e data)")
            if s.get("examined") is True:
                errors.append(f"{tag}: una fonte dichiarata non è esaminata (examined false); se esaminata usare VERIFICATO")
        for fld in ("reference", "gaps"):
            vals = s.get(fld)
            for t in ([vals] if isinstance(vals, str) else (vals if isinstance(vals, list) else [])):
                if isinstance(t, str) and AMOUNT_RE.search(t):
                    errors.append(f"{tag}.{fld}: importi solo in cost o in conflicts[].values, con fonte (non nel testo)")
        if status != "VERIFICATO":
            gaps = s.get("gaps")
            if not (isinstance(gaps, list) and gaps and all(_text(g) for g in gaps)):
                errors.append(f"{tag}.gaps: lacune richieste per una fonte non verificata")

    def src_ok(ref):
        return isinstance(ref, str) and ref in src_by_id

    # opzioni
    opts = doc.get("options")
    if not isinstance(opts, list):
        errors.append("options: elenco richiesto (vuoto solo con esito bloccato e outcome_reason)")
        opts = []
    elif not opts and not (blocked and _text(doc.get("outcome_reason"))):
        errors.append("options: elenco vuoto ammesso solo con esito BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI e outcome_reason (nessuna opzione segnaposto)")
    seen = set()
    covered = set()
    all_opts_ok = bool(opts)
    for n, o in enumerate(opts):
        oid = o.get("id") if isinstance(o, dict) else None
        tag = oid if isinstance(oid, str) else f"options[{n}]"
        if not isinstance(o, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            all_opts_ok = False
            continue
        if not isinstance(oid, str) or not OPT_ID.match(oid):
            errors.append(f"{tag}: id nel formato OP-nn")
        elif oid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(oid)
        status = o.get("status")
        inst = o.get("instrument")
        if inst not in INSTRUMENTS:
            errors.append(f"{tag}.instrument: uno tra {sorted(INSTRUMENTS)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        if not _text_or_null(o.get("description")):
            errors.append(f"{tag}.description: testo oppure null (non un segnaposto)")
        for f in ("prerequisites", "assumptions", "limits", "territories"):
            if not _text_list_or_null(o.get(f)):
                errors.append(f"{tag}.{f}: elenco di testi oppure null se non noti")
        for f in ("description", "prerequisites", "assumptions", "limits", "gaps", "na_reason"):
            val = o.get(f)
            for t in ([val] if isinstance(val, str) else (val if isinstance(val, list) else [])):
                if isinstance(t, str) and AMOUNT_RE.search(t):
                    errors.append(f"{tag}.{f}: importi solo nel campo cost, con fonte (non nel testo descrittivo)")
                if isinstance(t, str) and PERIOD_RE.search(t):
                    errors.append(f"{tag}.{f}: termini e periodi solo nel campo deadline, con fonte (non nel testo descrittivo)")
        refs = o.get("source_refs")
        if not (isinstance(refs, list) and all(isinstance(r, str) for r in refs)):
            errors.append(f"{tag}.source_refs: elenco di id fonte (SRC-nn), vuoto se nessuna")
            refs = []
        for r in refs:
            if not src_ok(r):
                errors.append(f"{tag}.source_refs: {r} non è una fonte elencata in sources")
        used = set(r for r in refs if src_ok(r))

        # costo
        cost = o.get("cost")
        if not isinstance(cost, dict):
            errors.append(f"{tag}.cost: oggetto con amount, currency, source_ref (valori null se ignoti)")
            cost = {}
        amount = cost.get("amount")
        if amount is not None and not _number(amount):
            errors.append(f"{tag}.cost.amount: numero finito non negativo oppure null se ignoto")
        if not _text_or_null(cost.get("currency")):
            errors.append(f"{tag}.cost.currency: testo oppure null")
        if amount is not None:
            if cost.get("currency") is None:
                errors.append(f"{tag}.cost: un importo richiede currency")
            if not src_ok(cost.get("source_ref")):
                errors.append(f"{tag}.cost: un importo richiede source_ref a una fonte elencata (nessun importo a memoria)")
        elif cost.get("currency") is not None or cost.get("source_ref") is not None:
            errors.append(f"{tag}.cost: currency o source_ref presenti senza amount")
        if src_ok(cost.get("source_ref")):
            used.add(cost["source_ref"])
            if cost["source_ref"] not in refs:
                errors.append(f"{tag}.cost.source_ref: deve comparire anche in source_refs")

        # termine
        dl = o.get("deadline")
        if not isinstance(dl, dict):
            errors.append(f"{tag}.deadline: oggetto con date, period_value, period_unit, source_ref, to_confirm")
            dl = {}
        ddate, pv, pu = dl.get("date"), dl.get("period_value"), dl.get("period_unit")
        if ddate is not None and not _full_date(ddate):
            errors.append(f"{tag}.deadline.date: data ISO completa oppure null")
        if pv is not None and not (isinstance(pv, int) and not isinstance(pv, bool) and pv > 0):
            errors.append(f"{tag}.deadline.period_value: intero positivo oppure null")
        if pu is not None and pu not in PERIOD_UNITS:
            errors.append(f"{tag}.deadline.period_unit: uno tra {sorted(PERIOD_UNITS)} oppure null")
        if (pv is None) != (pu is None):
            errors.append(f"{tag}.deadline: period_value e period_unit vanno insieme")
        has_dl = ddate is not None or pv is not None
        if has_dl:
            if not src_ok(dl.get("source_ref")):
                errors.append(f"{tag}.deadline: un termine richiede source_ref a una fonte elencata (nessun termine a memoria)")
            else:
                used.add(dl["source_ref"])
                if dl["source_ref"] not in refs:
                    errors.append(f"{tag}.deadline.source_ref: deve comparire anche in source_refs")
            if dl.get("to_confirm") is not True:
                errors.append(f"{tag}.deadline.to_confirm: true (il termine va sempre confermato sul caso concreto)")
        elif dl.get("source_ref") is not None:
            errors.append(f"{tag}.deadline: source_ref presente senza termine")
        if not isinstance(dl.get("to_confirm"), bool):
            errors.append(f"{tag}.deadline.to_confirm: booleano")

        # conflitti
        conflicts = o.get("conflicts")
        if not isinstance(conflicts, list):
            errors.append(f"{tag}.conflicts: elenco richiesto (vuoto se nessun conflitto)")
            conflicts = []
        for k in conflicts:
            srefs = k.get("sources") if isinstance(k, dict) else None
            ok = (isinstance(k, dict) and k.get("topic") in CONFLICT_TOPICS and isinstance(srefs, list)
                  and len(srefs) >= 2 and len(set(srefs)) == len(srefs) and all(src_ok(r) for r in srefs))
            if not ok:
                errors.append(f"{tag}.conflicts: ogni voce richiede topic tra {sorted(CONFLICT_TOPICS)} e almeno due id fonte distinti elencati in sources")
                continue
            if sum(1 for r in srefs if src_by_id[r].get("examined") is True and src_by_id[r].get("category") != "dichiarazione") < 2:
                errors.append(f"{tag}.conflicts: CONFLITTO_FONTI richiede almeno due fonti documentali esaminate (una dichiarazione o un'opinione non basta: usare DA_CONFERMARE)")
            vals = k.get("values")
            if vals is not None:
                if not (isinstance(vals, list) and vals):
                    errors.append(f"{tag}.conflicts.values: elenco non vuoto di {{source_ref, amount, currency}} oppure assente")
                else:
                    for v in vals:
                        if not (isinstance(v, dict) and v.get("source_ref") in srefs and _number(v.get("amount"))
                                and _text(v.get("currency")) and k["topic"] == "cost"):
                            errors.append(f"{tag}.conflicts.values: ogni voce richiede source_ref fra le fonti del conflitto, amount numerico e currency (solo per topic cost)")
            if k["topic"] == "cost" and amount is not None:
                errors.append(f"{tag}.cost.amount: in conflitto fra fonti il valore resta null (non scegliere una fonte)")
            if k["topic"] == "deadline" and has_dl:
                errors.append(f"{tag}.deadline: in conflitto fra fonti il valore resta null (non scegliere una fonte)")
        if conflicts and status != "CONFLITTO_FONTI":
            errors.append(f"{tag}.status: fonti discordanti richiedono CONFLITTO_FONTI")
        if status == "CONFLITTO_FONTI" and not conflicts:
            errors.append(f"{tag}.conflicts: CONFLITTO_FONTI richiede almeno un conflitto descritto")

        # stati
        decision = o.get("decision_ref")
        if not _text_or_null(decision):
            errors.append(f"{tag}.decision_ref: testo oppure null")
        if status == "DECISIONE_APPROVATA" and decision is None:
            errors.append(f"{tag}: DECISIONE_APPROVATA richiede decision_ref (chi ha deciso e quando, dal messaggio dell'utente)")
        if status != "DECISIONE_APPROVATA" and decision is not None:
            errors.append(f"{tag}.decision_ref: ammesso solo con DECISIONE_APPROVATA")
        nar = o.get("na_reason")
        if not _text_or_null(nar):
            errors.append(f"{tag}.na_reason: testo oppure null")
        if status == "NON_APPLICABILE" and nar is None:
            errors.append(f"{tag}: NON_APPLICABILE richiede na_reason")
        if status != "NON_APPLICABILE" and nar is not None:
            errors.append(f"{tag}.na_reason: ammesso solo con NON_APPLICABILE")
        if status == "VERIFICATO":
            if not used:
                errors.append(f"{tag}: VERIFICATO richiede almeno una fonte in source_refs")
            if any(src_by_id[r].get("status") != "VERIFICATO" for r in used):
                errors.append(f"{tag}: VERIFICATO richiede che tutte le fonti usate (source_refs, cost, deadline) siano VERIFICATO")
        if status == "DICHIARATO" and not used:
            errors.append(f"{tag}: DICHIARATO richiede il riferimento alla fonte della dichiarazione (source_refs)")
        if status not in ("VERIFICATO", "NON_APPLICABILE", "DECISIONE_APPROVATA"):
            gaps = o.get("gaps")
            if not (isinstance(gaps, list) and gaps and all(_text(g) for g in gaps)):
                errors.append(f"{tag}.gaps: lacune richieste per un'opzione non verificata")
        if status in ("VERIFICATO", "NON_APPLICABILE", "DECISIONE_APPROVATA") and not (
                isinstance(o.get("gaps"), list) and all(_text(g) for g in o["gaps"])):
            errors.append(f"{tag}.gaps: elenco di testi (anche vuoto)")
        if status in ("VERIFICATO", "NON_APPLICABILE"):
            pass
        else:
            all_opts_ok = False
        if inst in INSTRUMENTS:
            covered.add(inst)

    sg = doc.get("gaps")
    for t in (sg if isinstance(sg, list) else []):
        if isinstance(t, str) and AMOUNT_RE.search(t):
            errors.append("gaps: importi solo in cost o in conflicts[].values, con fonte (non nel testo)")
    if not (isinstance(sg, list) and all(_text(g) for g in sg)):
        errors.append("gaps: elenco di testi richiesto (lacune della scheda)")
        sg = []
    elif not sg and outcome != "COMPLETO":
        errors.append("gaps: lacune richieste per un esito non COMPLETO (elenco vuoto solo con COMPLETO)")

    vp = doc.get("verification_points")
    if vp is not None and not (isinstance(vp, list) and vp and all(_text(v) for v in vp)):
        errors.append("verification_points: elenco di testi non vuoto oppure assente (punti da sottoporre a uno specialista)")

    if scope_status == "NON_APPLICABILE":
        if opts or srcs or outcome != "BLOCCATO_DA_DATI":
            errors.append("context.scope_status NON_APPLICABILE richiede options e sources vuoti ed esito BLOCCATO_DA_DATI")

    verified_srcs = [s for s in src_by_id.values() if s.get("status") == "VERIFICATO"]
    blockers = []
    if not opts:
        blockers.append("outcome COMPLETO incompatibile con nessuna opzione confrontata")
    if scope_status is not None or any(ctx.get(f) is None for f in (
            "asset_description", "objectives", "territories", "disclosure_status")):
        blockers.append("outcome COMPLETO incompatibile con asset, obiettivi, territori o stato di divulgazione non indicati")
    # le dichiarazioni dell'utente (categoria dichiarazione, DICHIARATO) sono scelte dell'organizzazione: per esempio uno
    # strumento dichiarato non pertinente (NON_APPLICABILE) o una decisione; non impediscono COMPLETO se nessuna opzione
    # diversa da NON_APPLICABILE o DECISIONE_APPROVATA le usa come fonte
    def src_complete_ok(s):
        if s.get("status") == "VERIFICATO":
            return True
        if s.get("category") == "dichiarazione" and s.get("status") == "DICHIARATO":
            return all(o.get("status") in ("NON_APPLICABILE", "DECISIONE_APPROVATA") for o in opts
                       if isinstance(o, dict) and s.get("id") in (o.get("source_refs") or []))
        return False
    if not srcs or not any(isinstance(s, dict) and s.get("status") == "VERIFICATO" for s in srcs) or any(
            not src_complete_ok(s) for s in srcs if isinstance(s, dict)):
        blockers.append("outcome COMPLETO incompatibile con fonti assenti o non verificate (dichiarate, non esaminate o non datate)")
    if opts and not all_opts_ok:
        blockers.append("outcome COMPLETO richiede opzioni tutte VERIFICATO o NON_APPLICABILE (nessuna IPOTESI, PROPOSTA, DICHIARATO, DA_CONFERMARE, MANCANTE o in CONFLITTO_FONTI)")
    missing = [i for i in REQUIRED_INSTRUMENTS if i not in covered]
    if opts and missing:
        blockers.append(f"outcome COMPLETO incompatibile con strumenti non confrontati ({', '.join(missing)}): includerli, anche come NON_APPLICABILE con na_reason")
    has_object = scope_status is None and (ctx.get("asset_description") is not None or ctx.get("asset_id") is not None)
    ic.check_outcome(
        doc, errors, has_object=has_object, has_cited_source=bool(srcs), has_result=bool(verified_srcs and opts),
        blockers=blockers,
        no_result_msg="outcome PARZIALE richiede almeno una fonte VERIFICATO e almeno un'opzione; senza fonti verificate usare BLOCCATO_DA_FONTI, senza dati BLOCCATO_DA_DATI")
    return errors


def main(argv):
    if len(argv) != 2:
        print("uso: validate_protection_strategy.py <scheda.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}")
        return 1
    errors = validate(doc)
    for e in errors:
        print("ERRORE:", e)
    print("PASS" if not errors else f"FAIL: {len(errors)} errori")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
