#!/usr/bin/env python3
"""Valida una scheda di verifica preliminare di marchi e design.

Controlla forma e coerenza, non il merito giuridico: nessun giudizio di registrabilità, distintività,
novità, carattere individuale, somiglianza o confondibilità, libertà di operare o rischio di contraffazione.
Regole: VERIFICATO solo con fonte esaminata (examined true) e datata; DICHIARATO con riferimento;
CONFLITTO_FONTI solo con almeno due fonti documentali distinte esaminate e valore null; campi non forniti
null (mai segnaposto testuali né 0); classi solo da una consultazione esaminata della classificazione
ufficiale (class_ref null altrimenti); nessun identificativo inventato; esito diverso da COMPLETO richiede
outcome_reason; COMPLETO incompatibile con perimetro ignoto, prodotti/servizi, ricerche, risultati o
divulgazioni non verificati e con tipi di ricerca richiesti mancanti (salvo not_applicable_search_types).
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
KINDS = {"marchio", "design"}
REPRESENTATIONS = {"denominativo", "figurativo", "misto", "tridimensionale", "sonoro", "altro"}
SEARCH_CATEGORIES = {"registro_ue_ufficiale", "registro_nazionale_ufficiale", "registro_internazionale_ufficiale",
                     "classificazione_ufficiale", "banca_dati_commerciale", "ricerca_web", "altro"}
OFFICIAL_REGISTERS = {"registro_ue_ufficiale", "registro_nazionale_ufficiale", "registro_internazionale_ufficiale"}
SEARCH_TYPES = {"testuale", "figurativa", "classificazione", "per_titolare", "consultazione_per_numero", "altro"}
RESULT_KINDS = {"marchio", "design", "domanda", "altro"}
EVIDENCE_KINDS = {"documento", "registro", "dichiarazione"}
CONFLICT_TOPICS = {"legal_status", "owner", "classes", "filing_date"}
DISCLOSURE_STATUSES = {"nessuna", "avvenuta"}
DISCLOSURE_KINDS = {"pubblicazione", "fiera", "vendita", "sito_web", "altro"}
FORBIDDEN_KEYS = {
    "registrabilita", "registrability", "distintivita", "distinctiveness", "liceita", "novita", "novelty",
    "carattere_individuale", "individual_character", "somiglianza", "similarity", "confondibilita",
    "likelihood_of_confusion", "rischio", "rischio_conflitto", "rischio_opposizione", "rischio_contraffazione",
    "infringement", "contraffazione", "liberta_di_operare", "freedom_to_operate", "fto", "anteriorita_bloccante",
    "parere_legale", "validita", "valutazione", "conclusione", "garanzia", "guarantee", "raccomandazione",
    "recommendation", "probabilita", "punteggio", "score", "ranking",
}
RS_ID = re.compile(r"^RS-\d{2,}$")
GS_ID = re.compile(r"^GS-\d{2,}$")
TM_ID = re.compile(r"^TM-\d{2,}$")
DV_ID = re.compile(r"^DV-\d{2,}$")
ASSET_RE = re.compile(r"^IP-\d{2,}$")
STATUS_LIST = ic.STATUS_LIST


def _text(v):
    return ic.text(v)


def _text_or_null(v):
    return v is None or _text(v)


def _text_list_or_null(v):
    return v is None or (isinstance(v, list) and bool(v) and all(_text(x) for x in v))


_full_date = ic.full_date
_partial_date = ic.partial_date


def _gaps_ok(g):
    return isinstance(g, list) and bool(g) and all(_text(x) for x in g)


def _walk(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "refused_requests":  # parole dell'utente: escluse dalla scansione dei divieti
                continue
            if k in FORBIDDEN_KEYS:
                errors.append(f"{path}.{k}: campo non ammesso (nessun giudizio di registrabilità, novità, somiglianza, confondibilità o contraffazione)")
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
    for f in ("company", "sign_text", "disclosure_ref"):
        if not _text_or_null(ctx.get(f)):
            errors.append(f"context.{f}: testo oppure null se non fornito (non un segnaposto)")
    aid = ctx.get("asset_id")
    if aid is not None and not (isinstance(aid, str) and ASSET_RE.match(aid)):
        errors.append("context.asset_id: formato IP-nn oppure null se non noto")
    kind = ctx.get("kind")
    if kind is not None and kind not in KINDS:
        errors.append(f"context.kind: uno tra {sorted(KINDS)} oppure null se non noto")
    rep = ctx.get("representation")
    if rep is not None and rep not in REPRESENTATIONS:
        errors.append(f"context.representation: uno tra {sorted(REPRESENTATIONS)} oppure null se non nota")
    for f in ("design_features", "territories"):
        if not _text_list_or_null(ctx.get(f)):
            errors.append(f"context.{f}: elenco di testi oppure null se non indicati")
    ds = ctx.get("disclosure_status")
    if ds is not None and ds not in DISCLOSURE_STATUSES:
        errors.append(f"context.disclosure_status: uno tra {sorted(DISCLOSURE_STATUSES)} oppure null se non noto")
    if ds is not None and ctx.get("disclosure_ref") is None:
        errors.append("context.disclosure_ref: lo stato di divulgazione dichiarato richiede il riferimento (messaggio e data o documento)")
    if ds is None and ctx.get("disclosure_ref") is not None:
        errors.append("context.disclosure_status: riferimento di divulgazione presente senza stato")
    scope_status = ctx.get("scope_status")
    if scope_status is not None and scope_status != "NON_APPLICABILE":
        errors.append("context.scope_status: assente oppure NON_APPLICABILE")
    ic.check_redirect(ctx, errors)

    outcome = doc.get("outcome")
    blocked = outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI")

    na_types = doc.get("not_applicable_search_types")
    if na_types is not None and not (isinstance(na_types, list) and na_types and len(set(na_types)) == len(na_types)
                                     and all(c in SEARCH_TYPES for c in na_types)):
        errors.append(f"not_applicable_search_types: elenco non vuoto senza duplicati di tipi tra {sorted(SEARCH_TYPES)} oppure assente")
        na_types = None

    # ricerche
    searches = doc.get("searches")
    if not isinstance(searches, list):
        errors.append("searches: elenco richiesto (vuoto solo con esito bloccato e outcome_reason)")
        searches = []
    elif not searches and not (blocked and _text(doc.get("outcome_reason"))):
        errors.append("searches: elenco vuoto ammesso solo con esito BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI e outcome_reason (nessuna ricerca segnaposto)")
    rs = {}
    lookups = []
    verified_searches = []
    all_searches_verified = bool(searches)
    for n, d in enumerate(searches):
        did = d.get("id") if isinstance(d, dict) else None
        tag = did if isinstance(did, str) else f"searches[{n}]"
        if not isinstance(d, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            all_searches_verified = False
            continue
        if not isinstance(did, str) or not RS_ID.match(did):
            errors.append(f"{tag}: id nel formato RS-nn")
        elif did in rs:
            errors.append(f"{tag}: id duplicato")
        else:
            rs[did] = d
        status = d.get("status")
        if d.get("category") not in SEARCH_CATEGORIES:
            errors.append(f"{tag}.category: uno tra {sorted(SEARCH_CATEGORIES)}")
        if d.get("search_type") not in SEARCH_TYPES:
            errors.append(f"{tag}.search_type: uno tra {sorted(SEARCH_TYPES)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        for f in ("name", "query", "reference", "territory"):
            if not _text_or_null(d.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se ignoto (non un segnaposto)")
        if not _text_list_or_null(d.get("classes_searched")):
            errors.append(f"{tag}.classes_searched: elenco di testi oppure null se non usate")
        sd = d.get("search_date")
        if sd is not None and not _full_date(sd):
            errors.append(f"{tag}.search_date: data ISO completa oppure null se non nota")
        elif sd is not None and _full_date(as_of) and sd > as_of:
            errors.append(f"{tag}.search_date: successiva a context.as_of")
        if status != "VERIFICATO":
            ic.check_relative_date(sd, d.get("reference"), tag, "search_date", errors)
        if not isinstance(d.get("examined"), bool):
            errors.append(f"{tag}.examined: true o false (risultati esaminati o solo citati)")
        if status == "VERIFICATO":
            # consultazione puntuale di un registro per numero (estratto): query non necessaria, purché esaminata,
            # datata, con riferimento e citata da almeno un risultato (found_in)
            lookup = d.get("search_type") == "consultazione_per_numero" and d.get("query") is None
            if not (d.get("examined") is True and sd is not None and (d.get("query") is not None or lookup)
                    and d.get("reference") is not None):
                errors.append(f"{tag}: VERIFICATO richiede ricerca esaminata (examined true), con data, query e riferimento ai risultati (esportazione, schermata, URL); query null solo per una consultazione_per_numero")
            else:
                verified_searches.append(d)
                if lookup:
                    lookups.append(did)
        else:
            all_searches_verified = False
        if status == "DICHIARATO":
            if d.get("reference") is None:
                errors.append(f"{tag}: DICHIARATO richiede il riferimento alla dichiarazione (messaggio e data)")
            if d.get("examined") is True:
                errors.append(f"{tag}: una ricerca dichiarata non è esaminata (examined false); se i risultati sono esaminati usare VERIFICATO")
        if status != "VERIFICATO" and not _gaps_ok(d.get("gaps")):
            errors.append(f"{tag}.gaps: lacune richieste per una ricerca non verificata")

    # prodotti e servizi
    gss = doc.get("goods_services")
    if not isinstance(gss, list):
        errors.append("goods_services: elenco richiesto (vuoto se non indicati)")
        gss = []
    seen = set()
    all_gs_verified = bool(gss)
    for n, g in enumerate(gss):
        gid = g.get("id") if isinstance(g, dict) else None
        tag = gid if isinstance(gid, str) else f"goods_services[{n}]"
        if not isinstance(g, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            all_gs_verified = False
            continue
        if not isinstance(gid, str) or not GS_ID.match(gid):
            errors.append(f"{tag}: id nel formato GS-nn")
        elif gid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(gid)
        status = g.get("status")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        for f in ("description", "class_ref", "declared_class", "reference"):
            if not _text_or_null(g.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se ignoto (non un segnaposto)")
        cref, csrc = g.get("class_ref"), g.get("class_source")
        if cref is not None:
            src = rs.get(csrc) if isinstance(csrc, str) else None
            if src is None:
                errors.append(f"{tag}.class_ref: una classe richiede class_source a una consultazione elencata in searches (nessuna classe a memoria; la classe indicata dall'utente va in declared_class)")
            elif not (src.get("category") == "classificazione_ufficiale" and src.get("status") == "VERIFICATO"):
                errors.append(f"{tag}.class_ref: class_source deve essere una consultazione VERIFICATO della classificazione ufficiale (category classificazione_ufficiale)")
        elif csrc is not None:
            errors.append(f"{tag}.class_source: presente senza class_ref")
        if status == "VERIFICATO" and (g.get("description") is None or cref is None):
            errors.append(f"{tag}: VERIFICATO richiede descrizione e class_ref da classificazione ufficiale esaminata")
        if status == "DICHIARATO" and g.get("reference") is None:
            errors.append(f"{tag}: DICHIARATO richiede il riferimento alla dichiarazione (messaggio e data)")
        if status != "VERIFICATO":
            all_gs_verified = False
            if not _gaps_ok(g.get("gaps")):
                errors.append(f"{tag}.gaps: lacune richieste per prodotti o servizi non verificati")

    # divulgazioni (design)
    discs = doc.get("disclosures")
    if not isinstance(discs, list):
        errors.append("disclosures: elenco richiesto (vuoto se nessuna)")
        discs = []
    seen = set()
    all_disc_verified = True
    for n, v in enumerate(discs):
        vid = v.get("id") if isinstance(v, dict) else None
        tag = vid if isinstance(vid, str) else f"disclosures[{n}]"
        if not isinstance(v, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            all_disc_verified = False
            continue
        if not isinstance(vid, str) or not DV_ID.match(vid):
            errors.append(f"{tag}: id nel formato DV-nn")
        elif vid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(vid)
        status = v.get("status")
        if v.get("kind") not in DISCLOSURE_KINDS:
            errors.append(f"{tag}.kind: uno tra {sorted(DISCLOSURE_KINDS)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        for f in ("description", "territory", "reference"):
            if not _text_or_null(v.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se ignoto (non un segnaposto)")
        dt = v.get("date")
        if dt is not None and not _partial_date(dt):
            errors.append(f"{tag}.date: AAAA, AAAA-MM o AAAA-MM-GG oppure null se non nota")
        if not isinstance(v.get("examined"), bool):
            errors.append(f"{tag}.examined: true o false")
        if status == "VERIFICATO":
            if not (v.get("examined") is True and dt is not None and v.get("reference") is not None):
                errors.append(f"{tag}: VERIFICATO richiede fonte esaminata (examined true), datata e con riferimento")
        if status == "DICHIARATO":
            if v.get("reference") is None:
                errors.append(f"{tag}: DICHIARATO richiede il riferimento alla dichiarazione (messaggio e data)")
            if v.get("examined") is True:
                errors.append(f"{tag}: una divulgazione dichiarata non è esaminata (examined false)")
        if status != "VERIFICATO":
            all_disc_verified = False
            if not _gaps_ok(v.get("gaps")):
                errors.append(f"{tag}.gaps: lacune richieste per una divulgazione non verificata")
    if ds == "avvenuta" and not discs:
        errors.append("disclosures: disclosure_status avvenuta richiede almeno una divulgazione elencata")
    if ds == "nessuna" and discs:
        errors.append("disclosures: incompatibile con disclosure_status nessuna")

    # risultati trovati nei registri
    results = doc.get("results")
    if not isinstance(results, list):
        errors.append("results: elenco richiesto (vuoto se nessun risultato è citato)")
        results = []
    seen, identifiers = set(), set()
    all_results_verified = True
    item_result = False
    for n, p in enumerate(results):
        pid = p.get("id") if isinstance(p, dict) else None
        tag = pid if isinstance(pid, str) else f"results[{n}]"
        if not isinstance(p, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            all_results_verified = False
            continue
        if not isinstance(pid, str) or not TM_ID.match(pid):
            errors.append(f"{tag}: id nel formato TM-nn")
        elif pid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(pid)
        status = p.get("status")
        if p.get("kind") not in RESULT_KINDS:
            errors.append(f"{tag}.kind: uno tra {sorted(RESULT_KINDS)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        for f in ("identifier", "sign_text", "owner", "territory", "legal_status"):
            if not _text_or_null(p.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se ignoto (mai segnaposto né 0)")
        # classi e frammenti del segno riferiti dall'utente (documento non fornito): alla lettera, mai in classes o sign_text
        if not _text_list_or_null(p.get("declared_classes")):
            errors.append(f"{tag}.declared_classes: elenco di testi come dichiarati dall'utente oppure null/assente")
        if not _text_or_null(p.get("declared_sign_fragment")):
            errors.append(f"{tag}.declared_sign_fragment: testo come dichiarato dall'utente oppure null/assente")
        if (p.get("declared_classes") or p.get("declared_sign_fragment")) and not any(
                isinstance(e, dict) and e.get("kind") == "dichiarazione" for e in (p.get("evidence") or [])):
            errors.append(f"{tag}: declared_classes e declared_sign_fragment richiedono un'evidenza dichiarazione con riferimento al messaggio")
        if not _text_list_or_null(p.get("classes")):
            errors.append(f"{tag}.classes: elenco di testi come riportato dalla fonte oppure null se ignote")
        ident = p.get("identifier")
        if isinstance(ident, str) and ident in identifiers:
            errors.append(f"{tag}.identifier: duplicato")
        if isinstance(ident, str):
            identifiers.add(ident)
        fd = p.get("filing_date")
        if fd is not None and not _partial_date(fd):
            errors.append(f"{tag}.filing_date: AAAA, AAAA-MM o AAAA-MM-GG oppure null se non nota")
        lsd = p.get("legal_status_date")
        if lsd is not None and not _full_date(lsd):
            errors.append(f"{tag}.legal_status_date: data ISO completa oppure null")
        if p.get("legal_status") is not None and lsd is None:
            errors.append(f"{tag}.legal_status: lo stato giuridico richiede legal_status_date (dato che cambia nel tempo)")
        if p.get("legal_status") is None and lsd is not None:
            errors.append(f"{tag}.legal_status_date: presente senza legal_status")
        found = p.get("found_in")
        if not (isinstance(found, list) and all(isinstance(x, str) for x in found)):
            errors.append(f"{tag}.found_in: elenco di id di ricerca (RS-nn), vuoto se non nota")
            found = []
        for x in found:
            if x not in rs:
                errors.append(f"{tag}.found_in: {x} non è una ricerca elencata in searches")

        conflicts = p.get("source_conflicts")
        if not isinstance(conflicts, list):
            errors.append(f"{tag}.source_conflicts: elenco richiesto (vuoto se nessun conflitto fra fonti)")
            conflicts = []
        for k in conflicts:
            ok = (isinstance(k, dict) and k.get("topic") in CONFLICT_TOPICS and isinstance(k.get("sources"), list)
                  and len(k["sources"]) >= 2 and all(_text(s) for s in k["sources"])
                  and len(set(k["sources"])) == len(k["sources"]))
            if not ok:
                errors.append(f"{tag}.source_conflicts: ogni voce richiede topic tra {sorted(CONFLICT_TOPICS)} e almeno due fonti distinte")
            else:
                field = {"legal_status": "legal_status", "owner": "owner", "classes": "classes", "filing_date": "filing_date"}[k["topic"]]
                if p.get(field) is not None:
                    errors.append(f"{tag}.{field}: in conflitto fra fonti il valore resta null (non scegliere una fonte)")
        if conflicts and status != "CONFLITTO_FONTI":
            errors.append(f"{tag}.status: fonti discordanti richiedono CONFLITTO_FONTI")
        if status == "CONFLITTO_FONTI" and not conflicts:
            errors.append(f"{tag}.source_conflicts: CONFLITTO_FONTI richiede almeno un conflitto descritto")

        evidence = p.get("evidence")
        if not isinstance(evidence, list):
            errors.append(f"{tag}.evidence: deve essere un elenco")
            evidence = []
        examined = []
        for e in evidence:
            if not isinstance(e, dict) or not _text(e.get("ref")) or e.get("kind") not in EVIDENCE_KINDS:
                errors.append(f"{tag}.evidence: ogni voce richiede ref e kind tra {sorted(EVIDENCE_KINDS)}")
                continue
            if e.get("date") is not None and not _partial_date(e.get("date")):
                errors.append(f"{tag}.evidence: data AAAA, AAAA-MM o AAAA-MM-GG oppure null se non nota")
            if not isinstance(e.get("examined"), bool):
                errors.append(f"{tag}.evidence: examined deve essere true o false")
            if e.get("examined") is True and e.get("kind") in ("documento", "registro"):
                examined.append(e)
                if e.get("date") is not None:
                    item_result = True
        if status == "CONFLITTO_FONTI" and len({e["ref"] for e in examined}) < 2:
            errors.append(f"{tag}: CONFLITTO_FONTI richiede almeno due fonti documentali distinte esaminate (una dichiarazione o un'opinione non basta: usare DA_CONFERMARE)")
        if status == "VERIFICATO":
            if not any(e.get("date") is not None for e in examined):
                errors.append(f"{tag}: VERIFICATO richiede una fonte esaminata (examined true) e datata")
            if ident is None:
                errors.append(f"{tag}: VERIFICATO richiede identifier (numero di domanda o registrazione dalla fonte)")
            if not any(x in rs for x in found):
                errors.append(f"{tag}: VERIFICATO richiede found_in con almeno una ricerca elencata")
            if p.get("legal_status") is not None and not any(e.get("kind") == "registro" and e.get("date") for e in examined):
                errors.append(f"{tag}: lo stato giuridico VERIFICATO richiede un registro esaminato e datato")
        if status == "DICHIARATO" and not any(isinstance(e, dict) and _text(e.get("ref")) for e in evidence):
            errors.append(f"{tag}: DICHIARATO richiede il riferimento alla fonte della dichiarazione")
        if status != "VERIFICATO":
            all_results_verified = False
            if not _gaps_ok(p.get("gaps")):
                errors.append(f"{tag}.gaps: lacune richieste per un risultato non verificato")

    found_all = {x for p in results if isinstance(p, dict) and isinstance(p.get("found_in"), list) for x in p["found_in"]}
    for did in lookups:
        if did not in found_all:
            errors.append(f"{did}: una consultazione per numero senza query è VERIFICATO solo se almeno un risultato la cita in found_in")

    sg = doc.get("search_gaps")
    if not (isinstance(sg, list) and all(_text(g) for g in sg)):
        errors.append("search_gaps: elenco di testi richiesto (lacune di ricerca)")
        sg = []
    elif not sg and outcome != "COMPLETO":
        errors.append("search_gaps: lacune di ricerca richieste per un esito non COMPLETO (elenco vuoto solo con COMPLETO)")

    vp = doc.get("verification_points")
    if vp is not None and not (isinstance(vp, list) and vp and all(_text(v) for v in vp)):
        errors.append("verification_points: elenco di testi non vuoto oppure assente (punti da sottoporre a uno specialista)")

    if scope_status == "NON_APPLICABILE":
        if searches or results or gss or discs or outcome != "BLOCCATO_DA_DATI":
            errors.append("context.scope_status NON_APPLICABILE richiede searches, results, goods_services e disclosures vuoti ed esito BLOCCATO_DA_DATI")

    blockers = []
    if not searches:
        blockers.append("outcome COMPLETO incompatibile con nessuna ricerca eseguita")
    perimeter_ok = kind is not None and ctx.get("territories") is not None and scope_status is None
    if kind == "marchio":
        perimeter_ok = perimeter_ok and rep is not None and (
            ctx.get("sign_text") is not None or rep in ("figurativo", "tridimensionale", "sonoro", "altro"))
    elif kind == "design":
        perimeter_ok = perimeter_ok and ctx.get("design_features") is not None and ds is not None
    if not perimeter_ok:
        blockers.append("outcome COMPLETO incompatibile con tipo, segno o caratteristiche, territori o divulgazione non indicati")
    if not gss:
        blockers.append("outcome COMPLETO incompatibile con prodotti e servizi non indicati")
    elif not all_gs_verified:
        blockers.append("outcome COMPLETO richiede prodotti e servizi tutti VERIFICATO (classe da classificazione ufficiale esaminata)")
    if searches and not all_searches_verified:
        blockers.append("outcome COMPLETO incompatibile con ricerche non verificate (dichiarate, non esaminate o non datate)")
    if results and not all_results_verified:
        blockers.append("outcome COMPLETO richiede risultati tutti VERIFICATO (nessuno DICHIARATO, DA_CONFERMARE, MANCANTE o in CONFLITTO_FONTI)")
    if discs and not all_disc_verified:
        blockers.append("outcome COMPLETO richiede divulgazioni tutte VERIFICATO")
    if not any(d.get("category") in OFFICIAL_REGISTERS for d in verified_searches):
        blockers.append("outcome COMPLETO incompatibile con l'assenza di una ricerca verificata in un registro ufficiale")
    required = []
    if kind == "marchio":
        required.append("testuale")
        if rep in ("figurativo", "misto", "tridimensionale"):
            required.append("figurativa")
    elif kind == "design":
        required.append("figurativa")
    covered = {d.get("search_type") for d in verified_searches if d.get("category") in OFFICIAL_REGISTERS}
    missing = [t for t in required if t not in covered and t not in (na_types or [])]
    if missing:
        blockers.append(f"outcome COMPLETO incompatibile con tipi di ricerca non eseguiti in un registro ufficiale ({', '.join(missing)}): eseguirli o dichiararli in not_applicable_search_types")
    # copertura per territorio: per ogni territorio di interesse almeno una ricerca verificata in un registro ufficiale
    # di un tipo richiesto (testuale per il marchio, figurativa per il design), con territory scritto come in context
    base_types = [t for t in required if t not in (na_types or [])] or list(SEARCH_TYPES)
    terr_cov = {d.get("territory").strip().lower() for d in verified_searches
                if d.get("category") in OFFICIAL_REGISTERS and d.get("search_type") in base_types
                and isinstance(d.get("territory"), str)}
    uncovered = [t for t in (ctx.get("territories") or []) if isinstance(t, str) and t.strip().lower() not in terr_cov]
    if uncovered and required:
        blockers.append(f"outcome COMPLETO incompatibile con territori senza una ricerca verificata in un registro ufficiale ({', '.join(uncovered)}): "
                        "per ogni territorio di context.territories serve una ricerca del tipo richiesto con lo stesso territory")
    disc_result = any(isinstance(v, dict) and v.get("status") == "VERIFICATO" for v in discs)
    has_object = scope_status is None and (ctx.get("sign_text") is not None or ctx.get("design_features") is not None)
    cited = bool(results) or bool(discs) or any(isinstance(d, dict) and d.get("status") != "MANCANTE" for d in searches)
    ic.check_outcome(
        doc, errors, has_object=has_object, has_cited_source=cited,
        has_result=bool(verified_searches) or item_result or disc_result, blockers=blockers,
        no_result_msg="outcome PARZIALE richiede almeno una ricerca verificata (VERIFICATO, esaminata e datata) o un risultato "
                      "esaminato e datato; con sole dichiarazioni usare BLOCCATO_DA_FONTI")
    return errors


def main(argv):
    if len(argv) != 2:
        print("uso: validate_trademark_navigator.py <scheda.json>", file=sys.stderr)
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
