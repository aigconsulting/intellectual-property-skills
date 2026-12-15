#!/usr/bin/env python3
"""Valida una scheda di inventario di asset di proprietà intellettuale.

Controlla forma e coerenza, non la correttezza giuridica.
Regole: titolare verificato solo con evidenza esaminata e datata; numero di registrazione solo con
fonte esaminata e mai per segreti, know-how, opere e software non registrati; scadenza solo con fonte
e mai VERIFICATO; campi non forniti null (mai segnaposti né 0); nessun campo di brevettabilità,
novità, libertà di attuazione o attestazione; un'iniziativa può dare più asset distinti.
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
CATEGORIES = {"invenzione", "marchio", "design", "software", "opera", "know_how", "segreto_commerciale", "altro"}
UNREGISTERED = {"know_how", "segreto_commerciale"}
CONFIDENTIALITY = {"pubblico", "riservato", "segreto"}
EVIDENCE_KINDS = {"registro", "contratto", "documento", "dichiarazione"}
FORBIDDEN_KEYS = {
    "brevettabile", "brevettabilita", "patentable", "patentability", "novita", "novelty",
    "libero", "disponibile", "freedom_to_operate", "fto", "libera_attuazione",
    "titolarita_certificata", "validita", "conforme", "valore", "valutazione_economica",
}
ID_RE = re.compile(r"^IP-\d{2,}$")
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
                errors.append(f"{path}.{k}: campo non ammesso (nessuna attestazione di brevettabilità, novità, libertà di attuazione o valore)")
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

    outcome = doc.get("outcome")
    blockers = []
    if terr is None or ctx.get("company") is None:
        blockers.append("outcome COMPLETO incompatibile con territori o azienda non indicati")

    assets = doc.get("assets")
    if not isinstance(assets, list):
        errors.append("assets: elenco richiesto (vuoto solo con BLOCCATO_DA_DATI: nessun asset identificato, nessun asset fittizio)")
        assets = []
    if not assets:
        blockers.append("outcome COMPLETO incompatibile con nessun asset identificato")
    has_cited = has_result = False

    seen = set()
    for n, a in enumerate(assets):
        aid = a.get("id") if isinstance(a, dict) else None
        tag = aid if isinstance(aid, str) else f"assets[{n}]"
        if not isinstance(a, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(aid, str) or not ID_RE.match(aid):
            errors.append(f"{tag}: id nel formato IP-nn")
        elif aid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(aid)
        cat, status, conf = a.get("category"), a.get("status"), a.get("confidentiality")
        if cat not in CATEGORIES:
            errors.append(f"{tag}.category: una tra {sorted(CATEGORIES)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune")
        if conf is not None and conf not in CONFIDENTIALITY:
            errors.append(f"{tag}.confidentiality: uno tra {sorted(CONFIDENTIALITY)} oppure null se non indicato")
        elif conf is None and status == "VERIFICATO":
            errors.append(f"{tag}.confidentiality: null incompatibile con asset VERIFICATO o esito COMPLETO")
        elif conf is None:
            blockers.append(f"{tag}.confidentiality: null incompatibile con asset VERIFICATO o esito COMPLETO")
        if not _text(a.get("description")):
            errors.append(f"{tag}.description: descrizione non riservata richiesta")
        for f in ("inventor_author", "declared_owner", "verified_owner"):
            if not _text_or_null(a.get(f)):
                errors.append(f"{tag}.{f}: testo oppure null se non noto (non un segnaposto)")

        evidence = a.get("evidence") or []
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
            has_cited = True
            if e.get("examined") is True and e.get("kind") != "dichiarazione":
                examined.append(e)
                if e.get("date") is not None:
                    has_result = True

        # titolari indicati da ciascuna fonte (dichiarazione o documento), per titolari divergenti
        obs = a.get("owners_by_source")
        owners = set()
        if obs is not None:
            if not (isinstance(obs, list) and obs):
                errors.append(f"{tag}.owners_by_source: elenco non vuoto di {{owner, source_ref}} oppure null/assente")
            else:
                refs = {e.get("ref") for e in evidence if isinstance(e, dict)}
                for o in obs:
                    if not (isinstance(o, dict) and _text(o.get("owner")) and _text(o.get("source_ref"))):
                        errors.append(f"{tag}.owners_by_source: ogni voce richiede owner e source_ref (testo)")
                        continue
                    if o["source_ref"] not in refs:
                        errors.append(f"{tag}.owners_by_source: source_ref deve essere il ref di un'evidenza dell'asset")
                    owners.add(o["owner"].strip().lower())
        if len(owners) >= 2 and status != "CONFLITTO_FONTI":
            errors.append(f"{tag}.status: fonti che indicano titolari diversi richiedono CONFLITTO_FONTI")
        if status == "CONFLITTO_FONTI":
            if a.get("verified_owner") is not None:
                errors.append(f"{tag}.verified_owner: in conflitto fra fonti resta null (non scegliere il documento più recente)")
            if not ic.conflict_sources_ok(evidence):
                errors.append(f"{tag}: CONFLITTO_FONTI richiede almeno un documento esaminato in contrasto con un secondo documento esaminato o con una dichiarazione; senza documenti esaminati usare DA_CONFERMARE")

        # titolarità
        if a.get("verified_owner") is not None:
            if not any(e.get("date") is not None and e.get("kind") in ("registro", "contratto", "documento") for e in examined):
                errors.append(f"{tag}.verified_owner: titolare verificato solo con registro, contratto o documento esaminato e datato")
            if status != "VERIFICATO":
                errors.append(f"{tag}.status: con un titolare verificato lo stato dell'asset è VERIFICATO")
        if status == "VERIFICATO" and a.get("verified_owner") is None and not any(
                e.get("date") is not None for e in examined):
            errors.append(f"{tag}: VERIFICATO richiede un'evidenza esaminata e datata")

        # registrazione
        reg = a.get("registration")
        if reg is not None:
            if not isinstance(reg, dict):
                errors.append(f"{tag}.registration: oggetto oppure null")
            else:
                for f in ("office", "number", "register_status"):
                    if not _text_or_null(reg.get(f)):
                        errors.append(f"{tag}.registration.{f}: testo oppure null se non noto")
                if reg.get("filing_date") is not None and not _iso(reg.get("filing_date")):
                    errors.append(f"{tag}.registration.filing_date: data parziale valida oppure null")
                if any(reg.get(f) is not None for f in ("number", "filing_date", "register_status")):
                    if cat in UNREGISTERED:
                        errors.append(f"{tag}.registration: know-how e segreti commerciali non hanno numero di registrazione")
                    if not any(e.get("kind") == "registro" for e in examined):
                        errors.append(f"{tag}.registration: dati di registrazione solo con un registro esaminato tra le evidenze")
        if conf == "segreto" and isinstance(reg, dict) and reg.get("number") is not None:
            errors.append(f"{tag}: un asset segreto non può avere un numero di registrazione")

        # dati di registrazione dichiarati dall'utente (numero citato senza certificato): mai dati di registro verificati
        rd = a.get("registration_declared")
        if rd is not None:
            if not (isinstance(rd, dict) and _text(rd.get("ref")) and _text_or_null(rd.get("office"))
                    and _text_or_null(rd.get("number")) and (rd.get("office") is not None or rd.get("number") is not None)):
                errors.append(f"{tag}.registration_declared: oggetto {{office, number, ref}} con ref al messaggio e almeno ufficio o numero, oppure null")
            elif cat in UNREGISTERED and rd.get("number") is not None:
                errors.append(f"{tag}.registration_declared: know-how e segreti commerciali non hanno numero di registrazione")

        # cessioni (trasferimenti di titolarità), distinte dalle licenze
        tr = a.get("transfers")
        if tr is not None:
            if not isinstance(tr, list):
                errors.append(f"{tag}.transfers: elenco oppure null")
            else:
                for t in tr:
                    if not (isinstance(t, dict) and _text(t.get("ref")) and _text_or_null(t.get("assignor"))
                            and _text_or_null(t.get("assignee"))
                            and (t.get("date") is None or _iso(t.get("date")))):
                        errors.append(f"{tag}.transfers: ogni voce richiede ref, assignor e assignee (testo o null) e date valida o null")

        # scadenza
        exp = a.get("expiry")
        if exp is not None:
            if not isinstance(exp, dict):
                errors.append(f"{tag}.expiry: oggetto oppure null")
            else:
                if exp.get("date") is not None:
                    if not _iso(exp.get("date")):
                        errors.append(f"{tag}.expiry.date: data valida oppure null")
                    if not _text(exp.get("source")):
                        errors.append(f"{tag}.expiry: scadenza senza fonte")
                    if exp.get("status") != "DA_CONFERMARE":
                        errors.append(f"{tag}.expiry.status: la scadenza è sempre DA_CONFERMARE sul caso concreto")

        # licenze
        lic = a.get("licenses")
        if lic is not None:
            if not isinstance(lic, list):
                errors.append(f"{tag}.licenses: elenco oppure null")
            else:
                for L in lic:
                    if not isinstance(L, dict) or not _text(L.get("ref")):
                        errors.append(f"{tag}.licenses: ogni voce richiede ref")
                        continue
                    for f in ("licensor", "licensee", "territory", "scope", "term"):
                        if not _text_or_null(L.get(f)):
                            errors.append(f"{tag}.licenses.{f}: testo oppure null se non noto")

        gaps = a.get("gaps")
        if status != "VERIFICATO":
            blockers.append(f"{tag}: outcome COMPLETO richiede asset tutti VERIFICATO (stato {status})")
            if not isinstance(gaps, list) or not gaps or not all(_text(g) for g in gaps):
                errors.append(f"{tag}.gaps: lacune e verifiche necessarie richieste per un asset non verificato")
        elif isinstance(gaps, list) and gaps:
            blockers.append(f"{tag}: outcome COMPLETO incompatibile con lacune aperte dell'asset (gaps)")

    ic.check_outcome(
        doc, errors, has_object=bool(assets), has_cited_source=has_cited, has_result=has_result, blockers=blockers,
        no_result_msg="outcome PARZIALE richiede almeno un'evidenza documentale esaminata e datata (registro, contratto o "
                      "documento); con sole dichiarazioni usare BLOCCATO_DA_FONTI")
    return errors


def main(argv):
    if len(argv) != 2:
        print("uso: validate_inventory.py <scheda.json>", file=sys.stderr)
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
