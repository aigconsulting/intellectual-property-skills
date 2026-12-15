#!/usr/bin/env python3
"""Valida una scheda di revisione di licenze e trasferimento tecnologico.

Controlla forma e coerenza, non la correttezza giuridica: individua e confronta clausole, non
giudica validità, legittimità, conformità o congruità delle royalty.
Regole: VERIFICATO solo con contratto o documento esaminato e datato; DICHIARATO con riferimento
alla fonte; clausole o fonti discordanti CONFLITTO_FONTI; campi non forniti null (mai segnaposti né 0);
contracts vuoto ammesso solo con BLOCCATO_DA_DATI/BLOCCATO_DA_FONTI e outcome_reason; PARZIALE richiede almeno un
contratto o estratto esaminato; COMPLETO incompatibile con un contratto non esaminato, non VERIFICATO o con clausole principali ignote
(null) non dichiarate NON_APPLICABILI in not_applicable_clauses; punti da verificare in verification_points.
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
TYPES = {"licenza", "cessione", "sublicenza", "trasferimento_tecnologico", "altro"}
EXCLUSIVITY = {"esclusiva", "non_esclusiva", "co_esclusiva"}
SUBLICENSING = {"ammesse", "vietate", "con_consenso"}
BACKGROUND = {"background", "risultati", "misto"}
USER_ROLES = {"licenziante", "licenziatario", "cedente", "cessionario", "parte", "altro"}
SOFTWARE = {"open_source", "proprietario", "misto"}
EVIDENCE_KINDS = {"contratto", "documento", "registro", "dichiarazione"}
EVIDENCE_SCOPES = {"integrale", "estratto"}
PRINCIPAL_CLAUSES = ("exclusivity", "field_of_use", "territory", "term", "sublicensing", "royalty", "exit")
CLAUSE_TEXT = ("field_of_use", "territory", "term", "royalty", "exit", "consideration", "term_start")
FORBIDDEN_KEYS = {
    "parere_legale", "contratto_valido", "conforme", "royalty_congrua",
    "validita", "legittimo", "legittimita", "enforceable", "valutazione_economica",
}
ID_RE = re.compile(r"^LIC-\d{2,}$")
ASSET_RE = re.compile(r"^IP-\d{2,}$")
STATUS_LIST = ic.STATUS_LIST
_iso = ic.partial_date
_full_date = ic.full_date


def _text(v):
    return ic.text(v)


def _text_or_null(v):
    return v is None or _text(v)


def _walk(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "refused_requests":  # parole dell'utente: escluse dalla scansione dei divieti
                continue
            if k in FORBIDDEN_KEYS:
                errors.append(f"{path}.{k}: campo non ammesso (la skill non è un parere legale: nessuna valutazione di validità, legittimità, conformità o congruità delle royalty)")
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
    if not _text_or_null(ctx.get("company")):
        errors.append("context.company: testo oppure null se non fornita (non un segnaposto)")
    if not _full_date(ctx.get("as_of")):
        errors.append("context.as_of: data ISO richiesta")
    terr = ctx.get("territories")
    if terr is not None and not (isinstance(terr, list) and terr and all(_text(t) for t in terr)):
        errors.append("context.territories: elenco di testi oppure null se non indicati")

    contracts = doc.get("contracts")
    if not isinstance(contracts, list):
        errors.append("contracts: elenco richiesto (vuoto solo con BLOCCATO_DA_DATI: nessun contratto identificabile, nessun contratto segnaposto)")
        contracts = []
    all_examined = bool(contracts)
    any_contract_examined = False
    no_full_text = []

    seen = set()
    for n, c in enumerate(contracts):
        cid = c.get("id") if isinstance(c, dict) else None
        tag = cid if isinstance(cid, str) else f"contracts[{n}]"
        if not isinstance(c, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            all_examined = False
            continue
        if not isinstance(cid, str) or not ID_RE.match(cid):
            errors.append(f"{tag}: id nel formato LIC-nn")
        elif cid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(cid)
        status = c.get("status")
        if c.get("type") not in TYPES:
            errors.append(f"{tag}.type: uno tra {sorted(TYPES)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune; ammessi: {STATUS_LIST}")
        aid = c.get("asset_id")
        if aid is not None and not (isinstance(aid, str) and ASSET_RE.match(aid)):
            errors.append(f"{tag}.asset_id: formato IP-nn oppure null se non noto")
        for f in ("licensor", "licensee", "version"):
            if not _text_or_null(c.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se non noto (non un segnaposto)")
        for f, allowed in (("background_results", BACKGROUND), ("software_kind", SOFTWARE), ("user_role", USER_ROLES)):
            if c.get(f) is not None and c.get(f) not in allowed:
                errors.append(f"{tag}.{f}: uno tra {sorted(allowed)} oppure null se non noto")

        cl = c.get("clauses")
        if not isinstance(cl, dict):
            errors.append(f"{tag}.clauses: oggetto richiesto (campi ignoti null)")
            cl = {}
        if cl.get("exclusivity") is not None and cl.get("exclusivity") not in EXCLUSIVITY:
            errors.append(f"{tag}.clauses.exclusivity: uno tra {sorted(EXCLUSIVITY)} oppure null se non noto")
        if cl.get("sublicensing") is not None and cl.get("sublicensing") not in SUBLICENSING:
            errors.append(f"{tag}.clauses.sublicensing: uno tra {sorted(SUBLICENSING)} oppure null se non noto")
        for f in CLAUSE_TEXT:
            if not _text_or_null(cl.get(f)):
                errors.append(f"{tag}.clauses.{f}: testo oppure null se ignoto (mai segnaposto né 0)")
        ob = cl.get("obligations")
        if ob is not None and not (isinstance(ob, list) and ob and all(_text(o) for o in ob)):
            errors.append(f"{tag}.clauses.obligations: elenco di testi oppure null se ignoti")

        conflicts = c.get("conflicts")
        if not isinstance(conflicts, list):
            errors.append(f"{tag}.conflicts: elenco richiesto (vuoto se nessun conflitto)")
            conflicts = []
        for k in conflicts:
            if not (isinstance(k, dict) and _text(k.get("topic")) and isinstance(k.get("sources"), list)
                    and len(k["sources"]) >= 2 and all(_text(s) for s in k["sources"])):
                errors.append(f"{tag}.conflicts: ogni voce richiede topic e almeno due fonti discordanti")
        if conflicts and status != "CONFLITTO_FONTI":
            errors.append(f"{tag}.status: clausole o fonti discordanti richiedono CONFLITTO_FONTI")
        if status == "CONFLITTO_FONTI" and not conflicts:
            errors.append(f"{tag}.conflicts: CONFLITTO_FONTI richiede almeno un conflitto descritto")

        evidence = c.get("evidence")
        if not isinstance(evidence, list):
            errors.append(f"{tag}.evidence: deve essere un elenco")
            evidence = []
        examined = []
        for e in evidence:
            if not isinstance(e, dict) or not _text(e.get("ref")) or e.get("kind") not in EVIDENCE_KINDS:
                errors.append(f"{tag}.evidence: ogni voce richiede ref e kind tra {sorted(EVIDENCE_KINDS)}")
                continue
            if e.get("date") is not None and not _iso(e.get("date")):
                errors.append(f"{tag}.evidence: data AAAA, AAAA-MM o AAAA-MM-GG oppure null se non nota")
            if not isinstance(e.get("examined"), bool):
                errors.append(f"{tag}.evidence: examined deve essere true o false (esaminata o solo citata)")
            sc = e.get("scope")
            if sc is not None and sc not in EVIDENCE_SCOPES:
                errors.append(f"{tag}.evidence.scope: uno tra {sorted(EVIDENCE_SCOPES)} oppure null/assente (assente = estratto)")
            if sc is not None and e.get("examined") is not True:
                errors.append(f"{tag}.evidence.scope: solo per un testo esaminato (una dichiarazione o un testo citato non ha scope)")
            if e.get("examined") is True and e.get("kind") in ("contratto", "documento"):
                examined.append(e)
        if not any(e.get("kind") == "contratto" for e in examined):
            all_examined = False
        if any(e.get("kind") == "contratto" and e.get("date") is not None for e in examined):
            any_contract_examined = True

        if status == "CONFLITTO_FONTI" and not ic.conflict_sources_ok(evidence):
            errors.append(f"{tag}: CONFLITTO_FONTI richiede almeno un testo esaminato (contratto o documento) in contrasto con un secondo testo esaminato o con una dichiarazione; senza testo esaminato usare DA_CONFERMARE")
        if status == "VERIFICATO" and not any(e.get("date") is not None for e in examined):
            errors.append(f"{tag}: VERIFICATO richiede un contratto o documento esaminato e datato")
        if status == "DICHIARATO" and not any(isinstance(e, dict) and _text(e.get("ref")) for e in evidence):
            errors.append(f"{tag}: DICHIARATO richiede il riferimento alla fonte della dichiarazione")
        na_list = c.get("not_applicable_clauses") if isinstance(c.get("not_applicable_clauses"), list) else []
        if status == "VERIFICATO":
            # VERIFICATO vale per ciò che il testo esaminato dice: almeno una clausola mappata; le clausole assenti
            # (anche di un estratto) restano null e vanno fra le lacune
            if not any(cl.get(f) is not None for f in PRINCIPAL_CLAUSES):
                errors.append(f"{tag}: VERIFICATO richiede almeno una clausola principale mappata dal testo esaminato")
            elif any(cl.get(f) is None and f not in na_list for f in PRINCIPAL_CLAUSES) and not c.get("gaps"):
                errors.append(f"{tag}.gaps: un contratto VERIFICATO con clausole principali null (non presenti nel testo esaminato) deve elencarle fra le lacune")
        if any(e.get("kind") == "contratto" and e.get("scope") == "integrale" for e in examined):
            pass
        else:
            no_full_text.append(tag)

        na = c.get("not_applicable_clauses")
        if na is not None and not (isinstance(na, list) and na and all(n in PRINCIPAL_CLAUSES for n in na)
                                   and len(set(na)) == len(na)):
            errors.append(f"{tag}.not_applicable_clauses: elenco non vuoto senza duplicati di clausole tra {list(PRINCIPAL_CLAUSES)} oppure assente")
        elif na and any(cl.get(n) is not None for n in na):
            errors.append(f"{tag}.not_applicable_clauses: una clausola NON_APPLICABILE deve essere null in clauses")

        if status != "VERIFICATO":
            gaps = c.get("gaps")
            if not isinstance(gaps, list) or not gaps or not all(_text(g) for g in gaps):
                errors.append(f"{tag}.gaps: lacune e verifiche necessarie richieste per un contratto non verificato")

    vp = doc.get("verification_points")
    if vp is not None and not (isinstance(vp, list) and vp and all(_text(v) for v in vp)):
        errors.append("verification_points: elenco di testi non vuoto oppure assente (punti da verificare con uno specialista)")

    blockers = []
    if not contracts:
        blockers.append("outcome COMPLETO incompatibile con nessun contratto")
    if terr is None or ctx.get("company") is None:
        blockers.append("outcome COMPLETO incompatibile con territori o azienda non indicati")
    if contracts and not all_examined:
        blockers.append("outcome COMPLETO incompatibile con un contratto non esaminato")
    if any(isinstance(c, dict) and c.get("status") in ("CONFLITTO_FONTI", "MANCANTE") for c in contracts):
        blockers.append("outcome COMPLETO incompatibile con contratti in CONFLITTO_FONTI o MANCANTE")
    for c in contracts:
        if not isinstance(c, dict):
            continue
        if c.get("status") not in ("CONFLITTO_FONTI", "MANCANTE", "VERIFICATO"):
            blockers.append(f"{c.get('id')}: outcome COMPLETO richiede contratti VERIFICATO (una dichiarazione resta non verificata)")
        cl = c.get("clauses") if isinstance(c.get("clauses"), dict) else {}
        na = c.get("not_applicable_clauses") if isinstance(c.get("not_applicable_clauses"), list) else []
        missing = [f for f in PRINCIPAL_CLAUSES if cl.get(f) is None and f not in na]
        if missing:
            blockers.append(f"{c.get('id')}: outcome COMPLETO incompatibile con clausole principali ignote ({', '.join(missing)}): indicarle o dichiararle in not_applicable_clauses")
        if c.get("id") in no_full_text or (not isinstance(c.get("id"), str) and no_full_text):
            blockers.append(f"{c.get('id')}: outcome COMPLETO richiede il testo integrale esaminato (evidence scope integrale): un estratto non esclude altre clausole")
        if c.get("status") == "VERIFICATO" and c.get("gaps"):
            blockers.append(f"{c.get('id')}: outcome COMPLETO incompatibile con lacune aperte del contratto (gaps)")

    ic.check_outcome(
        doc, errors, has_object=bool(contracts), has_cited_source=bool(contracts), has_result=any_contract_examined,
        blockers=blockers,
        no_result_msg="outcome PARZIALE richiede almeno un contratto o estratto esaminato e datato (kind contratto, examined true); con sole dichiarazioni usare BLOCCATO_DA_FONTI")
    return errors


def main(argv):
    if len(argv) != 2:
        print("uso: validate_licensing.py <scheda.json>", file=sys.stderr)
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
