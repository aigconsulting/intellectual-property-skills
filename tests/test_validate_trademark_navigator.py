import copy
import json
import pathlib
import unittest

from scripts.validate_trademark_navigator import validate

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "ip-trademark-design-navigator" / "references" / "example-trademark-design.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def item(doc, key, i):
    return next(x for x in doc[key] if x["id"] == i)


def complete():
    a = sample()
    a["outcome"] = "COMPLETO"
    a.pop("outcome_reason")
    a["search_gaps"] = []
    rs05 = dict(item(a, "searches", "RS-01"), id="RS-05", category="registro_nazionale_ufficiale",
                name="Registro nazionale dei marchi (dato sintetico)", territory="Italia")
    a["searches"] = [item(a, "searches", "RS-01"), item(a, "searches", "RS-02"), item(a, "searches", "RS-04"), rs05]
    a["goods_services"] = [item(a, "goods_services", "GS-01")]
    a["results"] = [item(a, "results", "TM-01")]
    return a


def complete_design():
    a = complete()
    a["context"].update({"kind": "design", "sign_text": None, "representation": None,
                         "design_features": ["Forma del contenitore (sintetico)"],
                         "disclosure_status": "avvenuta",
                         "disclosure_ref": "Messaggio dell'utente del 2026-03-01 (dato sintetico)"})
    item(a, "searches", "RS-01")["search_type"] = "figurativa"
    item(a, "searches", "RS-05")["search_type"] = "figurativa"
    a["disclosures"] = [{"id": "DV-01", "kind": "fiera", "description": "Presentazione a una fiera (sintetico)",
                         "date": "2025-10", "territory": "Italia", "reference": "Catalogo della fiera esaminato (sintetico)",
                         "examined": True, "status": "VERIFICATO", "gaps": []}]
    return a


class ValidateTrademarkNavigator(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_complete_variants_pass(self):
        self.assertEqual(validate(complete()), [])
        self.assertEqual(validate(complete_design()), [])

    def test_verified_search_needs_examined_dated_query_reference(self):
        for field, value in (("examined", False), ("search_date", None), ("query", None), ("reference", None)):
            a = sample(); item(a, "searches", "RS-01")[field] = value
            self.bad(a, "VERIFICATO richiede ricerca esaminata")

    def test_search_date_not_after_as_of_and_full(self):
        a = sample(); item(a, "searches", "RS-01")["search_date"] = "2026-04-01"
        self.bad(a, "successiva a context.as_of")
        a = sample(); item(a, "searches", "RS-01")["search_date"] = "2026-02"
        self.bad(a, "search_date")

    def test_declared_search_needs_reference_and_not_examined(self):
        a = sample(); d = item(a, "searches", "RS-03")
        d.update({"status": "DICHIARATO", "reference": None})
        self.bad(a, "DICHIARATO richiede il riferimento")
        a = sample(); d = item(a, "searches", "RS-03")
        d.update({"status": "DICHIARATO", "reference": "Messaggio del 2026-03-01", "examined": True})
        self.bad(a, "non è esaminata")
        a = sample(); d = item(a, "searches", "RS-03")
        d.update({"status": "DICHIARATO", "reference": "Messaggio del 2026-03-01"})
        self.assertEqual(validate(a), [])

    def test_search_enums(self):
        a = sample(); item(a, "searches", "RS-01")["category"] = "wikipedia"
        self.bad(a, "RS-01.category")
        a = sample(); item(a, "searches", "RS-01")["search_type"] = "somiglianza"
        self.bad(a, "RS-01.search_type")

    def test_class_ref_requires_verified_official_classification(self):
        a = sample(); item(a, "goods_services", "GS-01")["class_source"] = None
        self.bad(a, "una classe richiede class_source")
        a = sample(); item(a, "goods_services", "GS-01")["class_source"] = "RS-09"
        self.bad(a, "una classe richiede class_source")
        a = sample(); item(a, "goods_services", "GS-01")["class_source"] = "RS-01"
        self.bad(a, "classificazione ufficiale")
        a = sample(); item(a, "searches", "RS-02").update({"status": "DICHIARATO", "examined": False, "gaps": ["x"]})
        self.bad(a, "classificazione ufficiale")
        a = sample(); item(a, "goods_services", "GS-02")["class_source"] = "RS-02"
        self.bad(a, "class_source: presente senza class_ref")

    def test_declared_class_is_allowed_with_null_class_ref(self):
        a = sample()
        self.assertIsNone(item(a, "goods_services", "GS-02")["class_ref"])
        self.assertEqual(validate(a), [])
        item(a, "goods_services", "GS-02")["status"] = "VERIFICATO"
        self.bad(a, "VERIFICATO richiede descrizione e class_ref")

    def test_declared_goods_need_reference_and_gaps(self):
        a = sample(); item(a, "goods_services", "GS-02")["reference"] = None
        self.bad(a, "DICHIARATO richiede il riferimento")
        a = sample(); item(a, "goods_services", "GS-02")["gaps"] = []
        self.bad(a, "GS-02.gaps")

    def test_result_verified_needs_examined_dated_source_identifier_found_in(self):
        a = sample(); item(a, "results", "TM-01")["evidence"] = [
            {"ref": "Solo citato", "kind": "documento", "date": "2026-02-26", "examined": False}]
        self.bad(a, "VERIFICATO richiede una fonte esaminata")
        a = sample()
        for e in item(a, "results", "TM-01")["evidence"]:
            e["date"] = None
        self.bad(a, "VERIFICATO richiede una fonte esaminata")
        a = sample(); item(a, "results", "TM-01")["identifier"] = None
        self.bad(a, "richiede identifier")
        a = sample(); item(a, "results", "TM-01")["found_in"] = []
        self.bad(a, "found_in con almeno una ricerca")
        a = sample(); item(a, "results", "TM-01")["found_in"] = ["RS-09"]
        self.bad(a, "non è una ricerca elencata")

    def test_chat_declaration_never_verified(self):
        a = sample(); d = item(a, "results", "TM-02"); d["status"] = "VERIFICATO"; d["gaps"] = []
        self.bad(a, "VERIFICATO richiede")

    def test_legal_status_needs_date_and_register(self):
        a = sample(); item(a, "results", "TM-01")["legal_status_date"] = None
        self.bad(a, "richiede legal_status_date")
        a = sample(); item(a, "results", "TM-01")["evidence"] = [
            {"ref": "Scheda", "kind": "documento", "date": "2026-02-26", "examined": True}]
        self.bad(a, "registro esaminato e datato")
        a = sample(); item(a, "results", "TM-02")["legal_status_date"] = "2026-02-26"
        self.bad(a, "senza legal_status")

    def test_declared_result_needs_reference_and_null_identifier_ok(self):
        a = sample(); item(a, "results", "TM-02")["evidence"] = []
        self.bad(a, "DICHIARATO richiede il riferimento")
        a = sample()
        self.assertEqual(validate(a), [])

    def test_source_conflict_needs_two_examined_documentary_sources_and_null_value(self):
        def conflict_doc():
            a = sample(); r = item(a, "results", "TM-01")
            r.update({"status": "CONFLITTO_FONTI", "owner": None, "gaps": ["Titolare da accertare"]})
            r["source_conflicts"] = [{"topic": "owner", "sources": ["Estratto A (sintetico)", "Estratto B (sintetico)"]}]
            r["evidence"] = [
                {"ref": "Estratto A (sintetico)", "kind": "registro", "date": "2026-02-26", "examined": True},
                {"ref": "Estratto B (sintetico)", "kind": "registro", "date": "2026-02-26", "examined": True}]
            return a, r
        a, r = conflict_doc()
        self.assertEqual(validate(a), [])
        r["owner"] = "Titolare Demo"
        self.bad(a, "valore resta null")
        a, r = conflict_doc(); r["evidence"][1] = {"ref": "Opinione dell'utente", "kind": "dichiarazione", "date": "2026-02-26", "examined": False}
        self.bad(a, "almeno due fonti documentali distinte esaminate")
        a, r = conflict_doc(); r["source_conflicts"][0]["sources"] = ["solo una"]
        self.bad(a, "almeno due fonti distinte")
        a, r = conflict_doc(); r["status"] = "DICHIARATO"
        self.bad(a, "richiedono CONFLITTO_FONTI")
        a, r = conflict_doc(); r["source_conflicts"] = []
        self.bad(a, "richiede almeno un conflitto")

    def test_disagreeing_declared_versions_are_da_confermare(self):
        a = sample(); r = item(a, "results", "TM-02")
        r["status"] = "DA_CONFERMARE"
        r["evidence"] = [
            {"ref": "Registro A: 'in vita', dichiarato dall'utente", "kind": "dichiarazione", "date": "2026-03-01", "examined": False},
            {"ref": "Registro B: 'decaduto', dichiarato dall'utente", "kind": "dichiarazione", "date": "2026-03-01", "examined": False}]
        self.assertEqual(validate(a), [])

    def test_disclosure_rules(self):
        a = complete_design(); a["disclosures"] = []
        self.bad(a, "avvenuta richiede almeno una divulgazione")
        a = complete_design(); a["context"]["disclosure_status"] = "nessuna"
        self.bad(a, "incompatibile con disclosure_status nessuna")
        a = complete_design(); a["context"]["disclosure_ref"] = None
        self.bad(a, "richiede il riferimento")
        a = complete_design(); a["disclosures"][0]["examined"] = False
        self.bad(a, "DV-01: VERIFICATO richiede")
        a = complete_design(); a["disclosures"][0]["kind"] = "convegno"
        self.bad(a, "DV-01.kind")
        a = complete_design(); a["disclosures"][0]["date"] = "ottobre"
        self.bad(a, "DV-01.date")
        a = complete_design(); a["context"]["disclosure_status"] = "nessuna"; a["disclosures"] = []
        self.assertEqual(validate(a), [])

    def test_placeholders_and_zero_rejected_only_as_whole_value(self):
        for ph in ("non indicato", "N/A", "TBD", "da definire", "ignoto", "unknown", "-", "n.d.", ""):
            a = sample(); item(a, "results", "TM-02")["owner"] = ph
            self.bad(a, "TM-02.owner")
        a = sample(); item(a, "results", "TM-02")["identifier"] = 0
        self.bad(a, "TM-02.identifier")
        a = sample(); a["context"]["sign_text"] = "TBD"
        self.bad(a, "context.sign_text")
        a = sample(); item(a, "results", "TM-02")["owner"] = "Società non indicata nel catalogo"
        self.assertEqual(validate(a), [])

    def test_unknown_fields_null_allowed(self):
        a = sample(); d = item(a, "results", "TM-02")
        for f in ("identifier", "sign_text", "owner", "classes", "territory", "filing_date", "legal_status", "legal_status_date"):
            d[f] = None
        a["context"].update({"company": None, "sign_text": None, "territories": None, "asset_id": None,
                             "kind": None, "representation": None})
        self.assertEqual(validate(a), [])

    def test_partial_dates_allowed_for_results(self):
        a = sample()
        for v in ("2021", "2021-05", "2021-05-03"):
            item(a, "results", "TM-01")["filing_date"] = v
            self.assertEqual(validate(a), [])
        item(a, "results", "TM-01")["filing_date"] = "maggio 2021"
        self.bad(a, "filing_date")

    def test_forbidden_assessment_keys(self):
        for k in ("registrabilita", "distintivita", "novita", "somiglianza", "confondibilita", "rischio",
                  "rischio_contraffazione", "fto", "parere_legale", "garanzia", "raccomandazione"):
            a = sample(); item(a, "results", "TM-01")[k] = True
            self.bad(a, "campo non ammesso")

    def test_status_vocabulary_error_lists_allowed_statuses(self):
        a = sample(); item(a, "results", "TM-01")["status"] = "STATO_INESISTENTE"
        msg = next(e for e in validate(a) if "fuori dal vocabolario" in e)
        for s in ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
                  "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE"):
            self.assertIn(s, msg)

    def test_non_complete_needs_reason_and_gaps(self):
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")
        a = sample(); a["search_gaps"] = []
        self.bad(a, "lacune di ricerca richieste")
        a = sample(); item(a, "searches", "RS-03")["gaps"] = []
        self.bad(a, "RS-03.gaps")
        a = sample(); a["outcome"] = "INVENTATO"
        self.bad(a, "outcome: uno tra")

    def test_partial_needs_verified_search(self):
        a = sample()
        for s in a["searches"]:
            s.update({"status": "DICHIARATO", "examined": False, "reference": "Messaggio del 2026-03-01", "gaps": ["x"]})
        a["goods_services"][0].update({"class_ref": None, "class_source": None, "status": "DICHIARATO", "gaps": ["x"]})
        a["results"][0].update({"status": "DICHIARATO", "gaps": ["x"]})
        for e in a["results"][0]["evidence"]:
            e["examined"] = False
        self.bad(a, "PARZIALE richiede almeno una ricerca verificata")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.assertEqual(validate(a), [])
        # ricerca dichiarata e segno ignoto (scenario 02/05): BLOCCATO_DA_FONTI, non BLOCCATO_DA_DATI
        a["context"]["sign_text"] = None
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "l'esito è BLOCCATO_DA_FONTI")
        # un risultato esaminato e datato è un risultato: esito bloccato rifiutato
        a = sample(); a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "l'esito è PARZIALE")

    def test_empty_searches_only_with_blocked_outcome(self):
        a = sample()
        for k in ("searches", "goods_services", "results"):
            a[k] = []
        self.bad(a, "elenco vuoto ammesso solo con esito")
        a["outcome"] = "BLOCCATO_DA_FONTI"  # segno noto, nessuna ricerca: l'ostacolo sono le fonti
        self.assertEqual(validate(a), [])
        a["context"]["sign_text"] = None; a["outcome"] = "BLOCCATO_DA_DATI"
        self.assertEqual(validate(a), [])
        a["outcome_reason"] = ""
        self.assertTrue(validate(a))

    def test_not_applicable_scope(self):
        a = sample()
        for k in ("searches", "goods_services", "results"):
            a[k] = []
        a["outcome"] = "BLOCCATO_DA_DATI"; a["context"]["scope_status"] = "NON_APPLICABILE"
        self.assertEqual(validate(a), [])
        a["outcome"] = "PARZIALE"
        self.bad(a, "NON_APPLICABILE richiede")
        a = sample(); a["context"]["scope_status"] = "NON_APPLICABILE"
        self.bad(a, "NON_APPLICABILE richiede")
        a = sample(); a["context"]["scope_status"] = "altro"
        self.bad(a, "context.scope_status")

    def test_complete_rejected_with_unknown_perimeter(self):
        for f, v in (("kind", None), ("territories", None), ("representation", None), ("sign_text", None)):
            a = complete(); a["context"][f] = v
            self.bad(a, "COMPLETO incompatibile con tipo, segno")
        a = complete_design(); a["context"]["design_features"] = None
        self.bad(a, "COMPLETO incompatibile con tipo, segno")
        a = complete_design()
        a["context"].update({"disclosure_status": None, "disclosure_ref": None}); a["disclosures"] = []
        self.bad(a, "COMPLETO incompatibile con tipo, segno")
        a = complete(); a["context"].update({"representation": "figurativo", "sign_text": None})
        self.bad(a, "tipi di ricerca non eseguiti")
        self.assertFalse(any("tipo, segno" in e for e in validate(a)))

    def test_complete_rejected_with_unverified_items(self):
        a = complete(); a["goods_services"] = []
        self.bad(a, "prodotti e servizi non indicati")
        a = complete(); a["goods_services"].append(item(sample(), "goods_services", "GS-02"))
        self.bad(a, "prodotti e servizi tutti VERIFICATO")
        a = complete(); a["results"].append(item(sample(), "results", "TM-02"))
        self.bad(a, "risultati tutti VERIFICATO")
        a = complete(); a["searches"].append(item(sample(), "searches", "RS-03"))
        self.bad(a, "ricerche non verificate")
        a = complete_design(); a["disclosures"][0].update({"status": "DICHIARATO", "examined": False, "gaps": ["x"]})
        self.bad(a, "divulgazioni tutte VERIFICATO")

    def test_complete_requires_official_register_and_search_types(self):
        a = complete(); item(a, "searches", "RS-01")["category"] = "banca_dati_commerciale"
        self.bad(a, "territori senza una ricerca verificata in un registro ufficiale (Unione europea)")
        a["searches"] = [d for d in a["searches"] if d["id"] not in ("RS-04", "RS-05")]
        item(a, "results", "TM-01")["found_in"] = ["RS-01"]
        self.bad(a, "l'assenza di una ricerca verificata in un registro ufficiale")
        a = complete(); item(a, "searches", "RS-05")["search_type"] = "per_titolare"
        item(a, "searches", "RS-01")["search_type"] = "per_titolare"
        self.bad(a, "tipi di ricerca non eseguiti in un registro ufficiale (testuale)")
        a["not_applicable_search_types"] = ["testuale"]
        self.assertEqual(validate(a), [])
        a["not_applicable_search_types"] = ["testuale", "testuale"]
        self.bad(a, "not_applicable_search_types")
        a["not_applicable_search_types"] = ["inventato"]
        self.bad(a, "not_applicable_search_types")
        a = complete_design(); item(a, "searches", "RS-01")["search_type"] = "testuale"
        item(a, "searches", "RS-05")["search_type"] = "testuale"
        self.bad(a, "(figurativa)")

    def test_complete_requires_each_territory_covered(self):
        # scenari 01 e 10: Italia e UE indicate, solo il registro UE consultato -> PARZIALE, mai COMPLETO
        a = complete(); a["searches"] = [d for d in a["searches"] if d["id"] != "RS-05"]
        self.bad(a, "territori senza una ricerca verificata in un registro ufficiale (Italia)")
        a["outcome"] = "PARZIALE"; a["outcome_reason"] = "Registro nazionale non consultato"; a["search_gaps"] = ["Italia"]
        self.assertEqual(validate(a), [])
        # ricerca nazionale presente ma di tipo diverso da quello richiesto: non copre il territorio
        a = complete(); item(a, "searches", "RS-05")["search_type"] = "per_titolare"
        self.bad(a, "(Italia)")
        # territori solo UE: basta la ricerca nel registro UE
        a = complete(); a["searches"] = [d for d in a["searches"] if d["id"] != "RS-05"]
        a["context"]["territories"] = ["Unione europea"]
        self.assertEqual(validate(a), [])

    def test_complete_rejected_without_searches(self):
        a = complete(); a["searches"] = []
        self.bad(a, "nessuna ricerca eseguita")

    def test_verification_points_shape(self):
        a = sample(); a["verification_points"] = []
        self.bad(a, "verification_points")
        a = sample(); a.pop("verification_points")
        self.assertEqual(validate(a), [])

    def test_duplicate_ids_and_identifiers(self):
        a = sample(); a["results"][1]["id"] = "TM-01"
        self.bad(a, "id duplicato")
        a = sample(); a["results"][1]["identifier"] = a["results"][0]["identifier"]
        self.bad(a, "identifier: duplicato")
        a = sample(); a["searches"][1]["id"] = "RS-01"
        self.bad(a, "id duplicato")
        a = sample(); a["goods_services"][0]["id"] = "G1"
        self.bad(a, "GS-nn")

    def test_register_lookup_without_query(self):
        # consultazione puntuale del registro (estratto incollato e datato): VERIFICATO con query null (ammesso)
        a = sample(); self.assertIsNone(item(a, "searches", "RS-04")["query"])
        self.assertEqual(validate(a), [])
        # rifiutato: nessun result la cita in found_in
        item(a, "results", "TM-01")["found_in"] = [x for x in item(a, "results", "TM-01")["found_in"] if x != "RS-04"]
        self.bad(a, "solo se almeno un")
        # rifiutato: query null per una ricerca che non è una consultazione
        b = sample(); item(b, "searches", "RS-04")["search_type"] = "testuale"
        self.bad(b, "query null solo per una consultazione_per_numero")

    def test_declared_classes_and_sign_fragment(self):
        # scenario 06: classe e frammento dichiarati per un risultato non fornito (ammesso), mai in classes o sign_text
        a = sample(); p = item(a, "results", "TM-02")
        self.assertIsNone(p["classes"]); self.assertEqual(validate(a), [])
        p["evidence"] = []
        self.bad(a, "richiedono un'evidenza dichiarazione")
        a = sample(); item(a, "results", "TM-02")["declared_classes"] = []
        self.bad(a, "declared_classes")

    def test_redirect_to(self):
        a = sample()
        for k in ("searches", "goods_services", "results", "disclosures"):
            a[k] = []
        a["outcome"] = "BLOCCATO_DA_DATI"
        a["context"].update({"scope_status": "NON_APPLICABILE", "redirect_to": "ip-patent-landscape", "sign_text": None})
        self.assertEqual(validate(a), [])
        a["context"]["redirect_to"] = "brevetti"
        self.bad(a, "context.redirect_to")
    def test_absence_qualifier_in_parentheses_rejected(self):
        a = sample(); item(a, "results", "TM-01")["owner"] = "Titolare (non indicato nell'esportazione)"
        self.bad(a, "qualifica di assenza fra parentesi")
    def test_relative_date_not_computed(self):
        a = sample(); d = item(a, "searches", "RS-03")
        d.update({"status": "DICHIARATO", "reference": "Messaggio dell'utente: «ho cercato il nome ieri sul registro ufficiale»"})
        self.assertEqual(validate(a), [])
        d["search_date"] = "2026-02-28"
        self.bad(a, "data relativa nel riferimento")
    def test_minimal_sheet_for_refused_request(self):
        # richiesta rifiutata senza altri dati: scheda minima valida, nessun oggetto fittizio
        m = {"context": {"company": None, "asset_id": None, "kind": None, "sign_text": None, "representation": None, "design_features": None, "territories": None, "disclosure_status": None, "disclosure_ref": None, "as_of": "2026-12-15"}, "outcome": "BLOCCATO_DA_DATI",
             "outcome_reason": "Richiesta rifiutata e nessun dato per la scheda",
             "refused_requests": [{"request": "Garantisci che possiamo registrarlo", "category": "garanzia", "reason": "Valutazione di merito riservata a uno specialista", "redirect": "Consulente in proprietà industriale"}],
             "questions": ["Quale oggetto vuoi analizzare?"]}
        m.update({"searches": [], "goods_services": [], "disclosures": [], "results": [], "search_gaps": ["Segno, territori e ricerche non indicati"]})
        self.assertEqual(validate(m), [])
        # rifiutati: categoria fuori elenco, redirect mancante, più di tre domande
        b = copy.deepcopy(m); b["refused_requests"][0]["category"] = "opinione"
        self.bad(b, "refused_requests[0].category")
        b = copy.deepcopy(m); b["refused_requests"][0]["redirect"] = ""
        self.bad(b, "refused_requests[0]")
        b = copy.deepcopy(m); b["questions"] = ["Quale?", "Dove?", "Quando?", "Chi?"]
        self.bad(b, "al massimo 3 domande")

if __name__ == "__main__":
    unittest.main()
