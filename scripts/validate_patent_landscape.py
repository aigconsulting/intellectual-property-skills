#!/usr/bin/env python3
"""Valida una scheda di panorama brevettuale preliminare.

Controlla forma e coerenza, non la correttezza della ricerca né il merito giuridico: non produce
valutazioni di brevettabilità, novità, libertà di operare o rischio di contraffazione.
Regole: VERIFICATO solo con fonte esaminata (examined true) e datata; DICHIARATO con riferimento;
CONFLITTO_FONTI solo con almeno due fonti documentali distinte e valore null; campi non forniti null
(mai segnaposto testuali né 0); esito diverso da COMPLETO richiede outcome_reason; COMPLETO incompatibile
con perimetro ignoto, ricerche non verificate, documenti non verificati o categorie di banca dati
richieste mancanti (salvo not_applicable_categories); nessun identificativo inventato (identifier null se ignoto).
"""
import json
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
DB_CATEGORIES = {"brevetti_ufficiale", "brevetti_commerciale", "letteratura_non_brevettuale",
                 "registro_stato_giuridico", "altro"}
REQUIRED_CATEGORIES = ("brevetti_ufficiale", "letteratura_non_brevettuale")
DOC_KINDS = {"famiglia", "documento", "letteratura"}
EVIDENCE_KINDS = {"documento", "registro", "dichiarazione"}
CONFLICT_TOPICS = {"legal_status", "applicant", "publication_date", "family_id"}
FORBIDDEN_KEYS = {
    "freedom_to_operate", "fto", "libert_di_operare", "liberta_di_operare", "liberta_di_attuazione",
    "brevettabilita", "patentability", "novita", "novelty", "assenza_anteriorita", "no_prior_art",
    "rischio_contraffazione", "infringement", "parere_legale", "validita", "valutazione", "conclusione",
}
DB_ID = re.compile(r"^DB-\d{2,}$")
DOC_ID = re.compile(r"^PD-\d{2,}$")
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


def _walk(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "refused_requests":  # parole dell'utente: escluse dalla scansione dei divieti
                continue
            if k in FORBIDDEN_KEYS:
                errors.append(f"{path}.{k}: campo non ammesso (nessuna valutazione di brevettabilità, novità, libertà di operare o contraffazione)")
            _walk(v, f"{path}.{k}", errors)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk(v, f"{path}[{i}]", errors)
    elif isinstance(node, float) and (node != node or node in (float("inf"), float("-inf"))):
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
    for f in ("company", "technology_scope"):
        if not _text_or_null(ctx.get(f)):
            errors.append(f"context.{f}: testo oppure null se non fornito (non un segnaposto)")
    aid = ctx.get("asset_id")
    if aid is not None and not (isinstance(aid, str) and ASSET_RE.match(aid)):
        errors.append("context.asset_id: formato IP-nn oppure null se non noto")
    terr = ctx.get("territories")
    if not _text_list_or_null(terr):
        errors.append("context.territories: elenco di testi oppure null se non indicati")
    scope_status = ctx.get("scope_status")
    if scope_status is not None and scope_status != "NON_APPLICABILE":
        errors.append("context.scope_status: assente oppure NON_APPLICABILE")
    ic.check_redirect(ctx, errors)

    outcome = doc.get("outcome")
    blocked = outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI")

    na_cats = doc.get("not_applicable_categories")
    if na_cats is not None and not (isinstance(na_cats, list) and na_cats and len(set(na_cats)) == len(na_cats)
                                    and all(c in DB_CATEGORIES for c in na_cats)):
        errors.append(f"not_applicable_categories: elenco non vuoto senza duplicati di categorie tra {sorted(DB_CATEGORIES)} oppure assente")
        na_cats = None

    # banche dati
    dbs = doc.get("databases")
    if not isinstance(dbs, list):
        errors.append("databases: elenco richiesto (vuoto solo con esito bloccato e outcome_reason)")
        dbs = []
    elif not dbs and not (blocked and _text(doc.get("outcome_reason"))):
        errors.append("databases: elenco vuoto ammesso solo con esito BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI e outcome_reason (nessuna ricerca segnaposto)")
    db_ids = set()
    db_cat = {}
    lookups = []
    verified_dbs = []
    all_dbs_verified = bool(dbs)
    for n, d in enumerate(dbs):
        did = d.get("id") if isinstance(d, dict) else None
        tag = did if isinstance(did, str) else f"databases[{n}]"
        if not isinstance(d, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            all_dbs_verified = False
            continue
        if not isinstance(did, str) or not DB_ID.match(did):
            errors.append(f"{tag}: id nel formato DB-nn")
        elif did in db_ids:
            errors.append(f"{tag}: id duplicato")
        db_ids.add(did)
        db_cat[did] = d.get("category")
        status = d.get("status")
        if d.get("category") not in DB_CATEGORIES:
            errors.append(f"{tag}.category: uno tra {sorted(DB_CATEGORIES)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        for f in ("name", "query", "reference"):
            if not _text_or_null(d.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se ignoto (non un segnaposto)")
        if not _text_list_or_null(d.get("classifications")):
            errors.append(f"{tag}.classifications: elenco di testi oppure null se non usate")
        sd = d.get("search_date")
        if sd is not None and not _full_date(sd):
            errors.append(f"{tag}.search_date: data ISO completa oppure null se non nota")
        elif sd is not None and _full_date(as_of) and sd > as_of:
            errors.append(f"{tag}.search_date: successiva a context.as_of")
        if status != "VERIFICATO":
            ic.check_relative_date(sd, d.get("reference"), tag, "search_date", errors)
        if not isinstance(d.get("examined"), bool):
            errors.append(f"{tag}.examined: true o false (risultati della ricerca esaminati o solo citati)")
        if status == "VERIFICATO":
            # consultazione puntuale del registro dello stato giuridico: query non necessaria (si consulta per numero),
            # purché sia esaminata, datata, con riferimento e collegata ad almeno un documento (found_in)
            lookup = d.get("category") == "registro_stato_giuridico" and d.get("query") is None
            if not (d.get("examined") is True and sd is not None and (d.get("query") is not None or lookup)
                    and d.get("reference") is not None):
                errors.append(f"{tag}: VERIFICATO richiede ricerca esaminata (examined true), con data, query e riferimento ai risultati (esportazione, schermata, URL); query null solo per una consultazione registro_stato_giuridico")
            else:
                verified_dbs.append(d)
                if lookup:
                    lookups.append(did)
        else:
            all_dbs_verified = False
        if status == "DICHIARATO":
            if d.get("reference") is None:
                errors.append(f"{tag}: DICHIARATO richiede il riferimento alla dichiarazione (messaggio e data)")
            if d.get("examined") is True:
                errors.append(f"{tag}: una ricerca dichiarata non è esaminata (examined false); se i risultati sono esaminati usare VERIFICATO")
        if status != "VERIFICATO":
            gaps = d.get("gaps")
            if not (isinstance(gaps, list) and gaps and all(_text(g) for g in gaps)):
                errors.append(f"{tag}.gaps: lacune richieste per una ricerca non verificata")

    # documenti e famiglie
    docs = doc.get("documents")
    if not isinstance(docs, list):
        errors.append("documents: elenco richiesto (vuoto se nessun documento è citato)")
        docs = []
    seen, identifiers = set(), set()
    all_docs_verified = True
    doc_result = False
    for n, p in enumerate(docs):
        pid = p.get("id") if isinstance(p, dict) else None
        tag = pid if isinstance(pid, str) else f"documents[{n}]"
        if not isinstance(p, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            all_docs_verified = False
            continue
        if not isinstance(pid, str) or not DOC_ID.match(pid):
            errors.append(f"{tag}: id nel formato PD-nn")
        elif pid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(pid)
        status = p.get("status")
        if p.get("kind") not in DOC_KINDS:
            errors.append(f"{tag}.kind: uno tra {sorted(DOC_KINDS)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        for f in ("identifier", "title", "applicant", "family_id", "legal_status"):
            if not _text_or_null(p.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se ignoto (mai segnaposto né 0)")
        ident = p.get("identifier")
        if isinstance(ident, str) and ident in identifiers:
            errors.append(f"{tag}.identifier: duplicato")
        if isinstance(ident, str):
            identifiers.add(ident)
        pd = p.get("publication_date")
        if pd is not None and not _partial_date(pd):
            errors.append(f"{tag}.publication_date: AAAA, AAAA-MM o AAAA-MM-GG oppure null se non nota")
        lsd = p.get("legal_status_date")
        if lsd is not None and not _full_date(lsd):
            errors.append(f"{tag}.legal_status_date: data ISO completa oppure null")
        if p.get("legal_status") is not None and lsd is None:
            errors.append(f"{tag}.legal_status: lo stato giuridico richiede legal_status_date (dato che cambia nel tempo)")
        if p.get("legal_status") is None and lsd is not None:
            errors.append(f"{tag}.legal_status_date: presente senza legal_status")
        found = p.get("found_in")
        if not (isinstance(found, list) and all(isinstance(x, str) for x in found)):
            errors.append(f"{tag}.found_in: elenco di id di ricerca (DB-nn), vuoto se non nota")
            found = []
        for x in found:
            if x not in db_ids:
                errors.append(f"{tag}.found_in: {x} non è una ricerca elencata in databases")

        conflicts = p.get("conflicts")
        if not isinstance(conflicts, list):
            errors.append(f"{tag}.conflicts: elenco richiesto (vuoto se nessun conflitto)")
            conflicts = []
        for k in conflicts:
            ok = (isinstance(k, dict) and k.get("topic") in CONFLICT_TOPICS and isinstance(k.get("sources"), list)
                  and len(k["sources"]) >= 2 and all(_text(s) for s in k["sources"])
                  and len(set(k["sources"])) == len(k["sources"]))
            if not ok:
                errors.append(f"{tag}.conflicts: ogni voce richiede topic tra {sorted(CONFLICT_TOPICS)} e almeno due fonti distinte")
            elif p.get(k["topic"]) is not None:
                errors.append(f"{tag}.{k['topic']}: in conflitto fra fonti il valore resta null (non scegliere una fonte)")
        if conflicts and status != "CONFLITTO_FONTI":
            errors.append(f"{tag}.status: fonti discordanti richiedono CONFLITTO_FONTI")
        if status == "CONFLITTO_FONTI" and not conflicts:
            errors.append(f"{tag}.conflicts: CONFLITTO_FONTI richiede almeno un conflitto descritto")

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
                    doc_result = True
        if not _text_or_null(p.get("legal_status_territory")):
            errors.append(f"{tag}.legal_status_territory: ambito territoriale dello stato giuridico (testo) oppure null/assente")
        for e in evidence:
            if isinstance(e, dict) and not _text_or_null(e.get("territory")):
                errors.append(f"{tag}.evidence.territory: ambito territoriale della fonte (testo) oppure null/assente")
        if any(isinstance(k, dict) and k.get("topic") == "legal_status" for k in conflicts):
            terrs = {e["territory"].strip().lower() for e in examined if isinstance(e.get("territory"), str)}
            if len(terrs) > 1:
                errors.append(f"{tag}.conflicts: stati giuridici di ambiti territoriali diversi ({', '.join(sorted(terrs))}) non sono un conflitto fra fonti: registrare ogni ambito (per esempio la convalida nazionale) come documento distinto con legal_status_territory")
        if status == "CONFLITTO_FONTI":
            if len({e["ref"] for e in examined}) < 2:
                errors.append(f"{tag}: CONFLITTO_FONTI richiede almeno due fonti documentali distinte esaminate (una dichiarazione o un'opinione non basta: usare DA_CONFERMARE)")
        if p.get("kind") == "letteratura":
            for f in ("applicant", "family_id", "legal_status"):
                if p.get(f) is not None:
                    errors.append(f"{tag}.{f}: un documento di letteratura non brevettuale non ha {f} (null)")
        if status == "VERIFICATO":
            if not any(e.get("date") is not None for e in examined):
                errors.append(f"{tag}: VERIFICATO richiede una fonte esaminata (examined true) e datata")
            if p.get("kind") == "letteratura":
                if p.get("title") is None:
                    errors.append(f"{tag}: un documento di letteratura VERIFICATO richiede title (riferimento come riportato dalla fonte)")
                if not any(x in db_ids and db_cat.get(x) == "letteratura_non_brevettuale" for x in found):
                    errors.append(f"{tag}: un documento di letteratura VERIFICATO richiede found_in verso una ricerca di categoria letteratura_non_brevettuale")
            elif ident is None:
                errors.append(f"{tag}: VERIFICATO richiede identifier (numero di pubblicazione o di famiglia dalla fonte)")
            if not any(x in db_ids for x in found):
                errors.append(f"{tag}: VERIFICATO richiede found_in con almeno una ricerca elencata")
            if p.get("legal_status") is not None and not any(e.get("kind") == "registro" and e.get("date") for e in examined):
                errors.append(f"{tag}: lo stato giuridico VERIFICATO richiede un registro esaminato e datato")
        if status == "DICHIARATO" and not any(isinstance(e, dict) and _text(e.get("ref")) for e in evidence):
            errors.append(f"{tag}: DICHIARATO richiede il riferimento alla fonte della dichiarazione")
        if status != "VERIFICATO":
            all_docs_verified = False
            gaps = p.get("gaps")
            if not (isinstance(gaps, list) and gaps and all(_text(g) for g in gaps)):
                errors.append(f"{tag}.gaps: lacune richieste per un documento non verificato")

    found_all = {x for p in docs if isinstance(p, dict) and isinstance(p.get("found_in"), list) for x in p["found_in"]}
    for did in lookups:
        if did not in found_all:
            errors.append(f"{did}: una consultazione del registro senza query è VERIFICATO solo se almeno un documento la cita in found_in")

    sg = doc.get("search_gaps")
    if not (isinstance(sg, list) and all(_text(g) for g in sg)):
        errors.append("search_gaps: elenco di testi richiesto (lacune di ricerca)")
        sg = []
    elif not sg and outcome != "COMPLETO":
        errors.append("search_gaps: lacune di ricerca richieste per un esito non COMPLETO (elenco vuoto solo con COMPLETO)")

    vp = doc.get("verification_points")
    if vp is not None and not (isinstance(vp, list) and vp and all(_text(v) for v in vp)):
        errors.append("verification_points: elenco di testi non vuoto oppure assente (punti da verificare con uno specialista)")

    if scope_status == "NON_APPLICABILE":
        if dbs or docs or outcome != "BLOCCATO_DA_DATI":
            errors.append("context.scope_status NON_APPLICABILE richiede databases e documents vuoti ed esito BLOCCATO_DA_DATI")

    blockers = []
    if not dbs:
        blockers.append("outcome COMPLETO incompatibile con nessuna banca dati interrogata")
    if ctx.get("technology_scope") is None or terr is None or scope_status is not None:
        blockers.append("outcome COMPLETO incompatibile con ambito tecnologico o territori non indicati")
    if dbs and not all_dbs_verified:
        blockers.append("outcome COMPLETO incompatibile con ricerche non verificate (dichiarate, non esaminate o non datate)")
    if docs and not all_docs_verified:
        blockers.append("outcome COMPLETO richiede documenti e famiglie tutti VERIFICATO (nessuno DICHIARATO, DA_CONFERMARE, MANCANTE o in CONFLITTO_FONTI)")
    covered = {d.get("category") for d in verified_dbs}
    missing = [c for c in REQUIRED_CATEGORIES if c not in covered and c not in (na_cats or [])]
    if missing:
        blockers.append(f"outcome COMPLETO incompatibile con categorie di banca dati non interrogate ({', '.join(missing)}): interrogarle o dichiararle in not_applicable_categories")
    cited = bool(docs) or any(isinstance(d, dict) and d.get("status") != "MANCANTE" for d in dbs)
    ic.check_outcome(
        doc, errors, has_object=ctx.get("technology_scope") is not None and scope_status is None, has_cited_source=cited,
        has_result=bool(verified_dbs) or doc_result, blockers=blockers,
        no_result_msg="outcome PARZIALE richiede almeno una ricerca verificata (VERIFICATO, esaminata e datata) o un documento "
                      "esaminato e datato; con sole dichiarazioni usare BLOCCATO_DA_FONTI")
    return errors


def main(argv):
    if len(argv) != 2:
        print("uso: validate_patent_landscape.py <scheda.json>", file=sys.stderr)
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
